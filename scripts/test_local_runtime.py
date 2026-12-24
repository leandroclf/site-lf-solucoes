"""Deploy decisions: only a verified release may stay up or be restored."""
import contextlib
from email.message import Message
import io
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import build_cloudflare_pages as site
import local_runtime as runtime

NEW, OLD = "b" * 40, "a" * 40


class Start(unittest.TestCase):
    def run_start(self, verified, checks, broken_up=(), healthy=True):
        calls = []

        def compose(revision, *args, **_):
            calls.append((revision, args[0]))
            if args[0] == "up" and revision in broken_up:
                raise subprocess.CalledProcessError(1, "docker")

        with patch.object(runtime, "compose", compose), \
                patch.object(runtime, "verified_revision", lambda: verified), \
                patch.object(runtime, "current_port", lambda: 8088), \
                patch.object(runtime, "tag_verified", lambda revision: calls.append((revision, "tag"))), \
                patch.object(runtime, "restore_tag", lambda revision: calls.append((revision, "retag"))), \
                patch.object(runtime, "verify", lambda revision, port: checks[revision]), \
                patch.object(runtime, "healthy", lambda revision, port: healthy), \
                contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            return runtime.start(NEW, 8088), calls

    def test_verified_release_is_recorded(self):
        self.assertEqual(self.run_start(OLD, {NEW: True}), (0, [(NEW, "up"), (NEW, "tag")]))

    def test_rejected_release_gives_way_to_the_last_verified_one(self):
        code, calls = self.run_start(OLD, {NEW: False, OLD: False})
        self.assertEqual((code, calls), (1, [(NEW, "up"), (OLD, "retag"), (OLD, "up")]))

    def test_first_release_is_removed_when_rejected(self):
        self.assertEqual(self.run_start(None, {NEW: False}), (1, [(NEW, "up"), (NEW, "down")]))

    def test_rebuild_of_the_same_commit_restores_the_verified_image(self):
        code, calls = self.run_start(NEW, {NEW: False})
        self.assertEqual((code, calls), (1, [(NEW, "up"), (NEW, "retag"), (NEW, "up")]))

    def test_failed_restore_leaves_nothing_unverified_running(self):
        code, calls = self.run_start(OLD, {NEW: False}, healthy=False)
        self.assertEqual(code, 1)
        self.assertEqual(calls[-1], (OLD, "down"))
        code, calls = self.run_start(OLD, {NEW: False}, broken_up=(OLD,))
        self.assertEqual(calls[-1], (OLD, "down"))


    def test_failure_to_restore_the_tag_stops_the_rejected_release(self):
        calls = []
        def broken(_):
            raise subprocess.CalledProcessError(1, ["docker", "tag"])

        with patch.object(runtime, "compose", lambda revision, *args, **_: calls.append((revision, args[0]))), \
                patch.object(runtime, "verified_revision", lambda: OLD), patch.object(runtime, "current_port", lambda: 8088), \
                patch.object(runtime, "restore_tag", broken), patch.object(runtime, "verify", lambda *_: False), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(runtime.start(NEW, 8088), 1)
        self.assertEqual(calls, [(NEW, "up"), (OLD, "down")])

    def test_interrupting_the_restore_does_not_stop_the_verified_release(self):
        def interrupted(*_):
            os.kill(os.getpid(), signal.SIGINT)
            return True

        calls = []
        before = signal.getsignal(signal.SIGINT)
        with patch.object(runtime, "compose", lambda revision, *args, **options: calls.append((revision, args[0], options.get("start_new_session")))), \
                patch.object(runtime, "verified_revision", lambda: OLD), patch.object(runtime, "current_port", lambda: 8088), \
                patch.object(runtime, "restore_tag", lambda _: None), patch.object(runtime, "verify", lambda *_: False), \
                patch.object(runtime, "healthy", interrupted), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(runtime.start(NEW, 8088), 1)
        self.assertEqual(calls, [(NEW, "up", False), (OLD, "up", True)])
        self.assertIs(signal.getsignal(signal.SIGINT), before)


class Port(unittest.TestCase):
    def test_empty_or_missing_variable_uses_the_running_port_then_the_default(self):
        for value in ({}, {"SITE_PORT": ""}):
            with patch.dict(runtime.os.environ, value, clear=True):
                with patch.object(runtime, "current_port", lambda: 9099):
                    self.assertEqual(runtime.target_port(), 9099)
                with patch.object(runtime, "current_port", lambda: None):
                    self.assertEqual(runtime.target_port(), 8088)
        with patch.dict(runtime.os.environ, {"SITE_PORT": "8090"}):
            self.assertEqual(runtime.target_port(), 8090)


    def test_interrupted_check_counts_as_rejection(self):
        def interrupted(*_):
            raise KeyboardInterrupt

        with patch.object(runtime, "compose", lambda *_, **__: None), contextlib.redirect_stderr(io.StringIO()):
            self.assertFalse(runtime.serve(NEW, 8088, interrupted))


class CheckHttp(unittest.TestCase):
    """The checker must fail when the served site differs from the artifact."""

    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.dist = Path(tmp.name) / "dist"
        with patch.object(site, "OUTPUT", cls.dist), contextlib.redirect_stdout(io.StringIO()):
            site.build()
        cls.aliases = dict(line.split()[:2] for line in (cls.dist / "_redirects").read_text().splitlines())

    def fetch(self, _, target):
        path, _, query = target.partition("?")
        headers = Message()
        for name, value in site.SECURITY_HEADERS.items():
            headers[name] = value
        if path == "/healthz":
            return 200, headers, json.dumps({"revision": NEW}).encode()
        if path in self.aliases:
            headers["Location"] = self.aliases[path] + "?" + query
            return 301, headers, b""
        if path.endswith("/index"):
            folder = path.removesuffix("index")
            headers["Location"] = folder if (self.dist / folder.lstrip("/") / "index.html").is_file() else folder.rstrip("/")
            return 307, headers, b""
        name = path.lstrip("/") + ("index.html" if path.endswith("/") else "")
        file = next((self.dist / n for n in (name, name + ".html") if (self.dist / n).is_file()), None)
        if file is None or path in runtime.INTERNAL:
            return 404, headers, (self.dist / "404.html").read_bytes()
        headers["Content-Type"] = {".html": "text/html", ".js": "text/javascript"}.get(file.suffix, "text/plain")
        return 200, headers, file.read_bytes()

    def problems(self, change=lambda path, answer: answer):
        with patch.object(runtime, "fetch", lambda port, path: change(path, self.fetch(port, path))), \
                contextlib.redirect_stdout(io.StringIO()):
            return runtime.check_http(self.dist, NEW, 8088)

    def test_matching_site_passes(self):
        self.assertEqual(self.problems(), [])

    def test_differences_are_reported(self):
        def without_header(path, answer):
            del answer[1]["X-Content-Type-Options"]
            return answer

        cases = {
            "conteúdo diferente": lambda path, a: (a[0], a[1], b"x") if path == "/produtos/" else a,
            "/styles.css": lambda path, a: (a[0], a[1], b"x") if path == "/styles.css" else a,
            "página 404 diferente": lambda path, a: (a[0], a[1], b"x") if path == "/rota-inexistente" else a,
            "X-Content-Type-Options": without_header,
            "esperado 404": lambda path, a: (200, a[1], b"{}") if path == "/data/product-catalog.json" else a,
            "302": lambda path, a: (302, *a[1:]) if a[0] == 301 else a,
            "revisão diferente": lambda path, a: (200, a[1], b'{"revision": "x"}') if path == "/healthz" else a,
        }
        for message, change in cases.items():
            with self.subTest(message=message):
                self.assertTrue(any(message in problem for problem in self.problems(change)))


class CheckIsolation(unittest.TestCase):
    def problems(self, address="127.0.0.1", user="101:101"):
        info = [{"Config": {"User": user}, "State": {"Health": {"Status": "healthy"}},
                 "HostConfig": {"ReadonlyRootfs": True, "CapDrop": ["ALL"], "CapAdd": None,
                                "SecurityOpt": ["no-new-privileges:true"],
                                "PortBindings": {"8080/tcp": [{"HostIp": address, "HostPort": "8088"}]}}}]
        with patch.object(runtime, "container", lambda: "id"), \
                patch.object(runtime, "output", lambda *_: json.dumps(info)):
            return runtime.check_isolation()

    def test_exposed_or_root_container_is_reported(self):
        self.assertEqual(self.problems(), [])
        self.assertEqual(self.problems(address="0.0.0.0"), ["contêiner: bind somente em 127.0.0.1"])
        self.assertEqual(self.problems(user=""), ["contêiner: usuário sem root"])


class Guards(unittest.TestCase):
    def test_dirty_tree_blocks_the_build(self):
        with patch.object(runtime.sys, "argv", ["local_runtime.py", "deploy"]), \
                patch.object(runtime, "output", lambda *_: " M index.html"), \
                patch.object(runtime, "compose", side_effect=AssertionError("não deveria construir")), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(runtime.main(), 2)


if __name__ == "__main__":
    unittest.main()
