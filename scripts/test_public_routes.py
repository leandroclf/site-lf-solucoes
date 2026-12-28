"""Check the built site using the same URL shape as Workers Static Assets."""
from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

import build_cloudflare_pages as site
from verify_public_catalog import expected


class Markup(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.references = []
        self.canonicals = []
        self.icons = []
        self.social_urls = []
        self.meta = {}
        self.title = ""
        self._in_title = False
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        self.references.extend(attrs[key] for key in ("href", "src", "poster") if attrs.get(key))
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href"))
        if tag == "link" and attrs.get("rel") == "icon":
            self.icons.append(attrs.get("href"))
        if tag == "meta" and attrs.get("property") == "og:url":
            self.social_urls.append(attrs.get("content"))
        if tag == "meta":
            key = attrs.get("property") or attrs.get("name")
            if key:
                self.meta.setdefault(key, []).append(attrs.get("content"))
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


class PublicRoutes(unittest.TestCase):
    def test_sitemap_canonicals_assets_and_fragments(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(site, "OUTPUT", Path(tmp) / "dist"):
            site.build()
            root = site.OUTPUT
            pages = {
                site.public_route("/" + path.relative_to(root).as_posix()): Markup(path)
                for path in root.rglob("*.html") if path.name != "404.html"
            }
            urls = [node.text for node in ET.parse(root / "sitemap.xml").iterfind(".//{*}loc")]
            self.assertCountEqual(urls, [site.ORIGIN + path for path in pages])
            for path, markup in pages.items():
                with self.subTest(path=path):
                    self.assertEqual(markup.canonicals, [site.ORIGIN + path])
                    self.assertEqual(markup.social_urls, [site.ORIGIN + path])
                    title = markup.title.strip()
                    description = markup.meta["description"]
                    self.assertEqual(len(description), 1)
                    for key, expected in (
                        ("og:type", "website"), ("og:title", title),
                        ("og:description", description[0]),
                        ("og:site_name", "LF Soluções"),
                        ("og:locale", "pt_BR"),
                        ("og:image", site.ORIGIN + "/assets/logo-lf-oficial.jpg"),
                        ("twitter:card", "summary_large_image"),
                        ("twitter:image", site.ORIGIN + "/assets/logo-lf-oficial.jpg"),
                        ("twitter:title", title),
                        ("twitter:description", description[0]),
                    ):
                        self.assertEqual(markup.meta.get(key), [expected], key)
                    self.assertEqual(markup.meta.get("theme-color"), ["#061B4F"])
                    self.assertEqual(len(markup.icons), 1)
                    self.assertTrue(markup.icons[0].endswith(("assets/lf-mark.svg", "assets/logo-lf.svg")))

            rules = (root / "_redirects").read_text(encoding="utf-8").splitlines()
            redirects = {old: (new, code) for old, new, code in map(str.split, rules)}
            self.assertEqual(len(redirects), len(rules))
            expected_redirects = {}
            for path in pages:
                if path.endswith("/"):
                    expected_redirects[path + "index.html"] = (path, "301")
                    if path != "/":
                        expected_redirects[path.rstrip("/")] = (path, "301")
                else:
                    expected_redirects[path + ".html"] = (path, "301")
                    expected_redirects[path + "/"] = (path, "301")
            self.assertEqual(redirects, expected_redirects)
            self.assertTrue(redirects.keys().isdisjoint(pages))

            pages["/exemplo/rota-inexistente"] = Markup(root / "404.html")
            for path, markup in pages.items():
                for link in markup.references:
                    url = urlsplit(urljoin(site.ORIGIN + path, link))
                    if url.netloc != urlsplit(site.ORIGIN).netloc:
                        continue
                    with self.subTest(page=path, link=link):
                        self.assertFalse(url.path.endswith(".html"), "link pede redirecionamento")
                        if url.path in pages:
                            if url.fragment:
                                self.assertIn(unquote(url.fragment), pages[url.path].ids)
                        else:
                            self.assertTrue((root / url.path.lstrip("/")).is_file(), "arquivo ausente")

    def test_catalog_groups_and_contact(self):
        catalog = Markup(site.ROOT / "produtos/index.html")
        self.assertTrue({"grupo-1", "grupo-2", "grupo-3"} <= catalog.ids)
        self.assertTrue({"#grupo-1", "#grupo-2", "#grupo-3"} <= set(catalog.references))
        for product in expected():
            page = site.ROOT / "produtos" / (product["slug"] + ".html")
            label = "Acessar produto" if product["product_url"] else "Pedir informações ou demonstração"
            self.assertIn(label, page.read_text(encoding="utf-8"))
