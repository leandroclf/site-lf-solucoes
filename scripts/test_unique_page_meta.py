"""Public pages must not share <title> or meta description.

Product detail pages once reused the exact title of the matching solution
page (OpenAlex Enrichment, World Bank Risk Pricing), and one pair also
shared the meta description, which confuses search results and sharing.
The build derives og:/twitter: tags from title and description, so
uniqueness here covers the social meta too.
"""
from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Head(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.title = ""
        self.descriptions = []
        self._in_title = False
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self._in_title = True
        if tag == "meta" and attrs.get("name") == "description":
            self.descriptions.append(attrs.get("content") or "")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


class UniquePageMeta(unittest.TestCase):
    def test_titles_and_descriptions_are_unique(self):
        pages = [p for p in ROOT.rglob("*.html")
                 if p.name != "404.html" and "dist" not in p.parts]
        self.assertGreater(len(pages), 10)
        titles, descriptions = {}, {}
        for page in pages:
            head = Head(page)
            rel = page.relative_to(ROOT).as_posix()
            title = head.title.strip()
            self.assertTrue(title, rel)
            self.assertEqual(len(head.descriptions), 1, rel)
            description = head.descriptions[0].strip()
            self.assertTrue(description, rel)
            self.assertNotIn(title, titles,
                             f"{rel} shares its title with {titles.get(title)}")
            self.assertNotIn(
                description, descriptions,
                f"{rel} shares its description with {descriptions.get(description)}")
            titles[title] = rel
            descriptions[description] = rel


if __name__ == "__main__":
    unittest.main()
