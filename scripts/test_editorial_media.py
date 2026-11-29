"""Validate that the published illustrations, interactions and optional clips travel together."""
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import build_cloudflare_pages as site
from editorial_media import refresh


class EditorialMedia(unittest.TestCase):
    def test_generated_illustrations_and_explainers_are_current(self):
        refresh(check=True)

    def test_public_pages_publish_accessible_media_without_autoplay(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(site, "OUTPUT", Path(tmp) / "dist"):
            site.build()
            images, clips = set(), set()
            pages = [page for page in site.OUTPUT.rglob("*.html") if page.name != "404.html"]
            self.assertGreaterEqual(len(pages), 23)
            for path in pages:
                markup = path.read_text(encoding="utf-8")
                with self.subTest(page=path.relative_to(site.OUTPUT)):
                    figure = re.search(r'<img src="([^"]+/assets/media/[^"]+\.svg)"[^>]+alt="([^"]+)"', markup)
                    self.assertIsNotNone(figure)
                    self.assertTrue(figure[2].startswith("Diagrama"))
                    asset = (path.parent / figure[1]).resolve()
                    self.assertTrue(asset.is_file())
                    images.add(asset)
                    self.assertEqual(markup.count('id="exemplo-visual"'), 1)
                    self.assertEqual(len(re.findall(r'<details name="capitulos-', markup)), 3)
                    for video in re.findall(r'<video[^>]+>.*?</video>', markup, re.S):
                        attributes = video.split(">", 1)[0]
                        self.assertIn(" controls ", attributes)
                        self.assertIn('preload="none"', attributes)
                        self.assertNotIn("autoplay", attributes)
                        self.assertIn("Descrição do vídeo em texto", markup)
                        source = re.search(r'<source src="([^"]+\.mp4)" type="video/mp4">', video)
                        self.assertIsNotNone(source)
                        clip = (path.parent / source[1]).resolve()
                        self.assertTrue(clip.is_file())
                        self.assertEqual(clip.read_bytes()[4:8], b"ftyp")
                        clips.add(clip)
            self.assertEqual(len(images), len(pages))
            self.assertGreaterEqual(len(clips), 5)
            self.assertLess(sum(p.stat().st_size for p in clips), 1_000_000)
            self.assertFalse((site.OUTPUT / "data/editorial-media.json").exists())
