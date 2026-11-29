"""Editorial coverage for every published HTML page."""
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import build_cloudflare_pages as site


class EditorialSite(unittest.TestCase):
    def test_public_artifact_includes_styles_and_the_roadmap(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(site, "OUTPUT", Path(tmp) / "dist"):
            site.build()
            pages = list(site.OUTPUT.rglob("*.html"))
            self.assertGreaterEqual(len(pages), 23)
            for path in pages:
                with self.subTest(page=path.relative_to(site.OUTPUT)):
                    markup = path.read_text(encoding="utf-8")
                    href = re.search(r'href="([^"]*site-editorial\.css)"', markup)
                    self.assertIsNotNone(href)
                    self.assertEqual(((site.OUTPUT / href[1].lstrip("/")) if href[1].startswith("/") else (path.parent / href[1])).resolve(),
                                     (site.OUTPUT / "site-editorial.css").resolve())
            dashboard = (site.OUTPUT / "dashboards/index.html").read_text()
            self.assertIn('href="#planejamento"', dashboard)
            self.assertIn('id="planejamento"', dashboard)
            self.assertNotIn('id="painel-geral"', dashboard)
            self.assertNotIn('id="handoff"', dashboard)
            self.assertFalse((site.OUTPUT / "dashboards/data").exists())
            self.assertFalse((site.OUTPUT / "dashboards/script.js").exists())
            self.assertIn('id="painel-geral"', (site.ROOT / "dashboards/index.html").read_text())
            self.assertFalse((site.OUTPUT / "data").exists())
            self.assertFalse((site.OUTPUT / "package.json").exists())
