"""The engagement page, contact topics and sales material stay consistent."""
from pathlib import Path
import re
import unittest

from test_public_claims import CATALOG, FORBIDDEN, PublicArtifact, text_of

ROOT = Path(__file__).resolve().parents[1]
STAGES = ("Mapear", "Testar", "Colocar em operação")
MATERIAL = sorted([*(ROOT / "docs/comercial").glob("*.md"), *(ROOT / "divulgacao").glob("*.md")])
UNSUPPORTED = [re.compile(rule, re.I) for rule in (
    r"production-ready", r"free forever", r"\d+ ?ms\b", r"milissegundos", r"\$ ?\d",
    r"\d+M\+")]


class Engagement(PublicArtifact):
    def test_stages_state_work_deliverable_and_decision(self):
        markup = self.pages["como-contratar/index.html"]
        stages = re.findall(r'<article class="card stage">(.*?)</article>', markup, re.S)
        self.assertEqual(len(stages), len(STAGES))
        for stage, name in zip(stages, STAGES):
            with self.subTest(stage=name):
                self.assertIn(name, stage)
                for label in ("O que fazemos", "O que você recebe", "O que dá para decidir"):
                    self.assertIn(label, stage)

    def test_deliverables_match_the_approved_table(self):
        design = (ROOT / "openspec/changes/define-engagement-model/design.md").read_text(encoding="utf-8")
        approved = re.findall(r"^\| (Mapear|Testar|Operar) \| (.+?) \|", design, re.M)
        stages = re.findall(r'<article class="card stage">(.*?)</article>', self.pages["como-contratar/index.html"], re.S)
        published = [(name, item) for name, stage in zip(("Mapear", "Testar", "Operar"), stages)
                     for item in re.findall(r"<li>(.*?)</li>", stage)]
        self.assertEqual(published, approved)

    def test_page_is_reachable(self):
        for page in ("index.html", "solucoes/index.html"):
            self.assertRegex(self.pages[page], r'href="\.{1,2}/como-contratar/"')

    def test_price_is_explained_without_a_value(self):
        text = text_of(self.pages["como-contratar/index.html"])
        self.assertIn("O que altera o valor", text)
        self.assertNotRegex(text, r"R\$ ?\d")


class ContactTopics(PublicArtifact):
    def test_every_topic_link_exists_in_the_form(self):
        options = set(re.findall(r'<option value="([^"]+)"', self.pages["contato/index.html"].split('id="brief-assunto"')[1].split("</select>")[0]))
        links = {name: set(re.findall(r"/contato/\?assunto=([\w-]+)", markup)) for name, markup in self.pages.items()}
        self.assertEqual(set().union(*links.values()) - options, set())
        for name, topics in links.items():
            if re.match(r"(?:solucoes|produtos)/(?!index)", name):
                with self.subTest(page=name):
                    self.assertTrue(topics)
        self.assertLessEqual({product["id"] for product in CATALOG}, options)

    def test_direct_links_do_not_depend_on_scripts(self):
        markup = self.pages["contato/index.html"]
        self.assertRegex(markup, r'<form id="brief-form"[^>]* hidden')
        direct = markup.split('id="contato-direto"')[1]
        self.assertIn("https://wa.me/5561992491132", direct)
        self.assertIn("mailto:", direct)


class SalesMaterial(unittest.TestCase):
    def test_material_has_no_unsupported_promise(self):
        for path in MATERIAL:
            with self.subTest(file=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertEqual([rule.pattern for rule in (*FORBIDDEN, *UNSUPPORTED) if rule.search(text)], [])


if __name__ == "__main__":
    unittest.main()
