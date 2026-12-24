#!/usr/bin/env python3
"""Deploy, verify and roll back the site in local Docker."""
import argparse
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
IMAGE = "site-lf-solucoes/release"
PORT = int(os.environ.get("SITE_PORT", "8088"))
INTERNAL = ("/data/product-catalog.json", "/docs/BRAND_SYSTEM.md", "/serverless/proposal-value-worker.js",
            "/openspec/roadmap.md", "/dashboards/script.js", "/dashboards/data/kanban.json",
            "/scripts/local_runtime.py", "/package.json", "/Dockerfile", "/nginx.conf",
            "/_redirects", "/_headers", "/404.html", "/.git/config", "/..%2f..%2fetc/passwd")


def run(*command, **kwargs):
    return subprocess.run(command, cwd=ROOT, check=True, text=True, **kwargs)


def output(*command):
    return run(*command, stdout=subprocess.PIPE).stdout.strip()


def compose(revision, *args, **kwargs):
    return run("docker", "compose", *args, env={**os.environ, "RELEASE_SHA": revision}, **kwargs)


def container():
    return output("docker", "ps", "-q", "--filter", "label=com.docker.compose.project=site-lf-solucoes",
                  "--filter", "label=com.docker.compose.service=site")


def running_revision():
    current = container()
    if not current:
        return None
    return output("docker", "inspect", "-f", '{{index .Config.Labels "org.opencontainers.image.revision"}}', current)


def has_image(revision):
    return subprocess.run(["docker", "image", "inspect", f"{IMAGE}:{revision}"], cwd=ROOT,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def expected_artifact(revision, folder):
    """Build dist/ from the deployed commit, not from the working tree."""
    archive = folder / "source.tar"
    run("git", "archive", "--format=tar", "-o", str(archive), revision)
    with tarfile.open(archive) as tar:
        tar.extractall(folder / "source", filter="data")
    run(sys.executable, "-B", str(folder / "source/scripts/build_cloudflare_pages.py"), stdout=subprocess.DEVNULL)
    return folder / "source/dist"


def get(path):
    connection = HTTPConnection("127.0.0.1", PORT, timeout=5)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        return response.status, response.headers, response.read()
    finally:
        connection.close()


def check_http(dist, revision):
    problems = []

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


def verify(revision):
    with tempfile.TemporaryDirectory() as tmp:
        problems = check_http(expected_artifact(revision, Path(tmp)), revision) + check_isolation()
    for problem in problems:
        print("-", problem, file=sys.stderr)
    return not problems


def start(revision):
    """Start and verify a revision; on failure, put the previous one back."""
    previous = running_revision()
    try:
        compose(revision, "up", "-d", "--no-build", "--wait", "--wait-timeout", "60")
        ok = verify(revision)
    except (subprocess.CalledProcessError, OSError, ValueError) as error:
        print("-", error, file=sys.stderr)
        ok = False
    if ok:
        print(f"OK: {revision} em http://127.0.0.1:{PORT}/")
        return 0
    if previous and previous != revision and has_image(previous):
        compose(previous, "up", "-d", "--no-build", "--wait", "--wait-timeout", "60")
        print(f"FALHA: {revision} rejeitada; {previous} restaurada", file=sys.stderr)
    else:
        print(f"FALHA: {revision} não passou na verificação; não há versão anterior para restaurar", file=sys.stderr)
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
        compose(revision, "build")
        return start(revision)
    if args.command == "rollback":
        revision = output("git", "rev-parse", "--verify", args.revision + "^{commit}")
        if not has_image(revision):
            print(f"ROLLBACK_BLOCKED: imagem {revision} não existe", file=sys.stderr)
            return 2
        return start(revision)

    revision = running_revision()
    if not revision:
        print("O site não está em execução.")
        return 0 if args.command == "down" else 1
    if args.command == "verify":
        return 0 if verify(revision) else 1
    if args.command == "status":
        print(f"{revision} em http://127.0.0.1:{PORT}/")
        return 0
    compose(revision, "down")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.exit(f"ERRO: {' '.join(map(str, error.cmd))} terminou com código {error.returncode}")
