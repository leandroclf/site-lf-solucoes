"""Artifact contract: published modules exist, internal files stay out, headers are declared."""
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urljoin

import build_cloudflare_pages as site

IMPORT = re.compile(r"""\bimport\s+(?:[^'"();]*?\s+from\s+)?["']([^"']+)["']""")


class PublicationBoundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._tmp.cleanup)
        cls.root = Path(cls._tmp.name) / "dist"
        with patch.object(site, "OUTPUT", cls.root):
            site.build()

    def test_module_imports_resolve_inside_the_artifact(self):
        sources = [*self.root.rglob("*.html"), *self.root.rglob("*.js")]
        found = 0
        for source in sources:
            route = "/" + source.relative_to(self.root).as_posix()
            text = source.read_text(encoding="utf-8")
            blocks = re.findall(r"<script\b[^>]*>(.*?)</script>", text, flags=re.S) if source.suffix == ".html" else [text]
            for target in (match for block in blocks for match in IMPORT.findall(block)):
                found += 1
                with self.subTest(source=route, target=target):
                    path = urljoin(site.public_route(route), target)
                    self.assertTrue((self.root / path.lstrip("/")).is_file(), "módulo ausente em dist")
        self.assertGreaterEqual(found, 3)

    def test_docker_context_carries_every_public_source(self):
        allowed = set((site.ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines())
        sources = [*site.PUBLIC_SCRIPTS, *(f"{name}/" for name in site.STATIC_DIRS if name != "dashboards")]
        self.assertEqual([source for source in sources if f"!{source}" not in allowed], [])

    def test_every_page_declares_its_icon(self):
        for page in self.root.rglob("*.html"):
            with self.subTest(page=page.relative_to(self.root).as_posix()):
                markup = page.read_text(encoding="utf-8")
                self.assertIsNotNone(re.search(r'<link rel="icon"[^>]* href="[^"]*/assets/[^"]+[.]svg"', markup), "página sem ícone")

    def test_only_allowlisted_scripts_are_published(self):
        published = {p.relative_to(self.root).as_posix() for p in (self.root / "scripts").rglob("*") if p.is_file()}
        self.assertEqual(published, set(site.PUBLIC_SCRIPTS))

    def test_internal_files_are_absent(self):
        for name in ("data", "docs", "serverless", "openspec", ".github", "docker",
                     "dashboards/data", "dashboards/script.js", "package.json", "wrangler.jsonc"):
            with self.subTest(name=name):
                self.assertFalse((self.root / name).exists())

    def test_security_headers_apply_to_every_route(self):
        lines = (self.root / "_headers").read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], "/*")
        headers = dict(line.strip().split(": ", 1) for line in lines[1:])
        self.assertEqual(headers, site.SECURITY_HEADERS)
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(headers["Referrer-Policy"], "strict-origin-when-cross-origin")
        self.assertEqual(headers["Content-Security-Policy"], "frame-ancestors 'self'")
        self.assertIn("geolocation=()", headers["Permissions-Policy"])


if __name__ == "__main__":
    unittest.main()
