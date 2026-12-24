#!/usr/bin/env python3
"""Deploy, verify and roll back the site in local Docker."""
import argparse
import contextlib
from functools import partial
from http.client import HTTPConnection, HTTPException
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tarfile
import tempfile
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
IMAGE = "site-lf-solucoes/release"
VERIFIED = f"{IMAGE}:verified"
REVISION_LABEL = '{{index .Config.Labels "org.opencontainers.image.revision"}}'
INTERNAL = ("/data/product-catalog.json", "/docs/BRAND_SYSTEM.md", "/serverless/proposal-value-worker.js",
            "/openspec/roadmap.md", "/dashboards/script.js", "/dashboards/data/kanban.json",
            "/scripts/local_runtime.py", "/package.json", "/Dockerfile", "/nginx.conf",
            "/_redirects", "/_headers", "/404.html", "/.git/config", "/..%2f..%2fetc/passwd")


def run(*command, **kwargs):
    return subprocess.run(command, cwd=ROOT, check=True, text=True, **kwargs)


def output(*command):
    return run(*command, stdout=subprocess.PIPE).stdout.strip()


def inspect(kind, name, template):
    """Return the rendered template, or None when the object does not exist."""
    result = subprocess.run(["docker", kind, "inspect", "-f", template, name], cwd=ROOT, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return result.stdout.strip() if result.returncode == 0 else None


def compose(revision, *args, port=8088, context=ROOT, **options):
    return run("docker", "compose", *args, **options, env={**os.environ, "RELEASE_SHA": revision,
                                                "SITE_PORT": str(port), "BUILD_CONTEXT": str(context)})


def container():
    return output("docker", "ps", "-q", "--filter", "label=com.docker.compose.project=site-lf-solucoes",
                  "--filter", "label=com.docker.compose.service=site")


def running_revision():
    current = container()
    return inspect("container", current, REVISION_LABEL) if current else None


def current_port():
    current = container()
    bindings = inspect("container", current, '{{json (index .HostConfig.PortBindings "8080/tcp")}}') if current else None
    return int(json.loads(bindings)[0]["HostPort"]) if bindings else None


def target_port():
    return int(os.environ.get("SITE_PORT") or current_port() or 8088)


def verified_revision():
    return inspect("image", VERIFIED, REVISION_LABEL)


def tag_verified(revision):
    run("docker", "tag", f"{IMAGE}:{revision}", VERIFIED)


def restore_tag(revision):
    """A rebuild may have moved the commit tag; point it back to the verified image."""
    run("docker", "tag", VERIFIED, f"{IMAGE}:{revision}", start_new_session=True)


def export_source(revision, folder):
    """Extract the commit, so ignored or untracked files never reach the image."""
    archive = folder / "source.tar"
    run("git", "archive", "--format=tar", "-o", str(archive), revision)
    with tarfile.open(archive) as tar:
        tar.extractall(folder / "source", filter="data")
    return folder / "source"


def expected_artifact(revision, folder):
    source = export_source(revision, folder)
    run(sys.executable, "-B", str(source / "scripts/build_cloudflare_pages.py"), stdout=subprocess.DEVNULL)
    return source / "dist"


def fetch(port, path):
    connection = HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        return response.status, response.headers, response.read()
    finally:
        connection.close()


def check_http(dist, revision, port):
    problems = []
    get = partial(fetch, port)

    def expect(condition, message):
        if not condition:
            problems.append(message)

    status, _, body = get("/healthz")
    expect(status == 200 and json.loads(body)["revision"] == revision, "healthz: revisão diferente da implantada")

    declared = dict(line.strip().split(": ", 1)
                    for line in (dist / "_headers").read_text(encoding="utf-8").splitlines()[1:])
    not_found = (dist / "404.html").read_bytes()

    def expect_headers(path, headers):
        for name, value in declared.items():
            expect(headers.get_all(name) == [value], f"{path}: cabeçalho {name} ausente ou diferente")

    routes = [urlsplit(node.text).path for node in ET.parse(dist / "sitemap.xml").iterfind(".//{*}loc")]
    for route in routes:
        source = dist / (route.lstrip("/") + ("index.html" if route.endswith("/") else ".html"))
        status, headers, body = get(route)
        expect(status == 200 and body == source.read_bytes(), f"{route}: resposta {status} ou conteúdo diferente")
        expect(headers.get_content_type() == "text/html", f"{route}: tipo {headers.get_content_type()}")
        expect_headers(route, headers)

    assets = [p for p in dist.rglob("*") if p.is_file() and p.suffix != ".html" and p.name not in ("_headers", "_redirects")]
    for asset in assets:
        path = "/" + asset.relative_to(dist).as_posix()
        status, headers, body = get(path)
        expect(status == 200 and body == asset.read_bytes(), f"{path}: resposta {status} ou conteúdo diferente")
        if asset.suffix == ".js":
            expect("javascript" in headers.get_content_type(), f"{path}: tipo {headers.get_content_type()}")

    redirects = [line.split() for line in (dist / "_redirects").read_text(encoding="utf-8").splitlines()]
    for source, target, code in redirects:
        status, headers, _ = get(source + "?origem=teste")
        expect((status, headers.get("Location")) == (int(code), target + "?origem=teste"),
               f"{source}: {status} {headers.get('Location')}")

    for path, target in (("/index", "/"), ("/solucoes/index", "/solucoes/"),
                         ("/sobre/nossa-equipe/index", "/sobre/nossa-equipe")):
        status, headers, _ = get(path)
        expect((status, headers.get("Location")) == (307, target), f"{path}: {status} {headers.get('Location')}")

    for path in (*INTERNAL, "/rota-inexistente", "/produtos/rota/inexistente"):
        status, headers, body = get(path)
        expect(status in (400, 404), f"{path}: resposta {status}, esperado 404")
        if status == 404:
            expect(body == not_found, f"{path}: página 404 diferente")
            expect_headers(path, headers)

    print(f"rotas={len(routes)} arquivos={len(assets)} redirecionamentos={len(redirects)} "
          f"bloqueados={len(INTERNAL)} problemas={len(problems)}")
    return problems


def check_isolation():
    info = json.loads(output("docker", "inspect", container()))[0]
    host = info["HostConfig"]
    bindings = [item["HostIp"] for ports in host["PortBindings"].values() for item in ports]
    checks = {
        "usuário sem root": info["Config"]["User"] == "101:101",
        "sistema de arquivos somente leitura": host["ReadonlyRootfs"],
        "sem capabilities": host["CapDrop"] == ["ALL"] and not host["CapAdd"],
        "no-new-privileges": "no-new-privileges:true" in (host["SecurityOpt"] or []),
        "bind somente em 127.0.0.1": bindings == ["127.0.0.1"],
        "saudável": info["State"]["Health"]["Status"] == "healthy",
    }
    return [f"contêiner: {name}" for name, ok in checks.items() if not ok]


def verify(revision, port):
    with tempfile.TemporaryDirectory() as tmp:
        problems = check_http(expected_artifact(revision, Path(tmp)), revision, port) + check_isolation()
    for problem in problems:
        print("-", problem, file=sys.stderr)
    return not problems


def healthy(revision, port):
    status, _, body = fetch(port, "/healthz")
    return status == 200 and json.loads(body)["revision"] == revision


@contextlib.contextmanager
def uninterrupted():
    """Ctrl+C must not turn a restore of a healthy release into a shutdown."""
    handler = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        yield
    finally:
        signal.signal(signal.SIGINT, handler)


def serve(revision, port, check, restoring=False):
    try:
        if restoring:
            restore_tag(revision)
        # A new session keeps the terminal's Ctrl+C from reaching docker.
        compose(revision, "up", "-d", "--no-build", "--wait", "--wait-timeout", "60", port=port, start_new_session=restoring)
        return check(revision, port)
    except (subprocess.CalledProcessError, OSError, ValueError, KeyError, HTTPException,
            ET.ParseError, tarfile.TarError, KeyboardInterrupt) as error:
        print("-", str(error) or type(error).__name__, file=sys.stderr)
        return False


def start(revision, port):
    """Keep a release only if it passes; otherwise return to the last verified one."""
    previous, previous_port = verified_revision(), current_port() or port
    if serve(revision, port, verify):
        tag_verified(revision)
        print(f"OK: {revision} em http://127.0.0.1:{port}/")
        return 0
    with uninterrupted():
        if previous:
            # It already passed the full check; newer rules must not take a healthy release down.
            if serve(previous, previous_port, healthy, restoring=True):
                print(f"FALHA: {revision} rejeitada; {previous} restaurada", file=sys.stderr)
                return 1
        compose(previous or revision, "down", start_new_session=True)
    print(f"FALHA: {revision} rejeitada; o site foi parado por falta de versão verificada", file=sys.stderr)
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("deploy", "verify", "status", "down"):
        commands.add_parser(name)
    commands.add_parser("rollback").add_argument("revision")
    args = parser.parse_args()

    if args.command == "deploy":
        if output("git", "status", "--porcelain"):
            print("DEPLOY_BLOCKED: há alterações não commitadas", file=sys.stderr)
            return 2
        revision = output("git", "rev-parse", "HEAD")
        with tempfile.TemporaryDirectory() as tmp:
            compose(revision, "build", context=export_source(revision, Path(tmp)))
        return start(revision, target_port())
    if args.command == "rollback":
        revision = output("git", "rev-parse", "--verify", args.revision + "^{commit}")
        if inspect("image", f"{IMAGE}:{revision}", "{{.Id}}") is None:
            print(f"ROLLBACK_BLOCKED: imagem {revision} não existe", file=sys.stderr)
            return 2
        return start(revision, target_port())
    if args.command == "down":
        compose("removal", "down")
        return 0

    revision = running_revision()
    if not revision:
        print("O site não está em execução.")
        return 1
    if args.command == "verify":
        return 0 if verify(revision, current_port()) else 1
    print(f"{revision} em http://127.0.0.1:{current_port()}/")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.exit(f"ERRO: {' '.join(map(str, error.cmd))} terminou com código {error.returncode}")
