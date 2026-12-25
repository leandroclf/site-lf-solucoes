"""Public pages describe what exists. Lists hold wording already found on published pages."""
import contextlib
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

import build_cloudflare_pages as site
from test_public_copy import VisibleText

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "data/product-catalog.json").read_text(encoding="utf-8"))["products"]
# Results without measurement, and conditions nobody approved (price, deadline, SLA).
FORBIDDEN = [re.compile(rule, re.I) for rule in (
    r"24/7", r"drasticamente", r"significativamente", r"garant(?:indo|a|ir|imos)\b", r"tempo real",
    r"nenhum dado", r"de ponta\b", r"melhores modelos", r"alta precisão", r"\+\d+ ?%", r"\bmaximiz",
    r"\brobust[ao]s?\b", r"API de produção", r"URL de produção", r"qualquer (?:sistema|ferramenta)",
    r"SLA (?:de )?\d", r"R\$ ?\d", r"\b(?:\d+|uma?|duas|dois|três) (?:dias?|semanas?|m[êe]s(?:es)?)\b", r"\bgarantias?\b",
    r"suporte (?:contínuo|24|ilimitado|gratuito)", r"(?:reduzir|elimin\w+) (?:o )?retrabalho", r"aumentar (?:a )?(?:produtividade|previsibilidade)",
    r"(?:indicadores|fluxos) confiáveis", r"foco em (?:eficiência|produtividade)", r"transformar? (?:sua|seu|suas|seus)\b",
    r"on-premise", r"conhecer agora")]
# Statements the API code contradicts.
FALSE_CLAIMS = {
    "openalex": ("metadados acadêmicos", "dados acadêmicos", "sinais de pesquisa", "contexto acadêmico"),
    "worldbank": ("PIB", "desenvolvimento humano", "estabilidade política", "200 países", "previsão de indicadores",
                  "séries públicas", "risco de crédito"),
    "wikidata": ("conexões ocultas", "padrões internacionais", "fonte única de verdade"),
}
API_HOSTS = {
    "solucoes/openalex-enrichment.html": "https://lf-openalex-enrichment-mvp.onrender.com",
    "solucoes/wikidata-entity-graph.html": "https://lf-wikidata-entity-graph.onrender.com",
}


class PublicArtifact(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        dist = Path(tmp.name) / "dist"
        with patch.object(site, "OUTPUT", dist), contextlib.redirect_stdout(io.StringIO()):
            site.build()
        cls.pages = {p.relative_to(dist).as_posix(): p.read_text(encoding="utf-8") for p in sorted(dist.rglob("*.html"))}

    def report(self, check):
        """Run check(name, markup) on every page and fail once, listing every page with problems."""
        found = {name: problems for name, markup in self.pages.items() if (problems := check(name, markup))}
        self.assertEqual(found, {})


def text_of(markup):
    structured = re.findall(r'<script type="application/ld\+json">(.*?)</script>', markup, re.S)
    return " ".join(" ".join([*VisibleText(markup).chunks, *structured]).split())


class Claims(PublicArtifact):
    def test_unmeasured_results_and_unapproved_conditions_are_absent(self):
        self.report(lambda _, markup: [rule.pattern for rule in FORBIDDEN if rule.search(text_of(markup))])

    def test_structured_data_has_no_offer(self):
        self.report(lambda _, markup: re.findall(r'"(?:offers|price)"', markup))

    def test_data_products_match_their_apis(self):
        self.report(lambda name, markup: [claim for product, claims in FALSE_CLAIMS.items() if product in name
                                         for claim in claims if claim.casefold() in text_of(markup).casefold()])
        for name in ("solucoes/openalex-enrichment.html", "produtos/lf-openalex-enrichment-mvp.html"):
            self.assertIn("não consulta o OpenAlex", text_of(self.pages[name]))

    def test_no_link_to_private_repositories(self):
        self.report(lambda _, markup: re.findall(r"github\.com/leandroclf/lf-[\w-]+", markup))

    def test_every_product_has_evidence(self):
        evidence = (ROOT / "docs/comercial/evidencias-produtos.md").read_text(encoding="utf-8")
        for product in CATALOG:
            with self.subTest(product=product["id"]):
                self.assertRegex(evidence, rf"\| `{product['id']}` \|.*\d{{4}}-\d{{2}}-\d{{2}} \|")


class Allowances(PublicArtifact):
    def test_pages_only_allow_the_api_host_they_use(self):
        def check(name, markup):
            policy = re.search(r'http-equiv="Content-Security-Policy" content="([^"]*)"', markup)
            hosts = re.findall(r"https://[\w.*-]*(?:onrender\.com|formspree\.io)", policy[1]) if policy else []
            return hosts if hosts != ([API_HOSTS[name]] if name in API_HOSTS else []) else []
        self.report(check)

    def test_console_only_on_pages_with_an_approved_api(self):
        with_console = {name for name, markup in self.pages.items() if re.search(r"scripts/(?:api-sandbox|console-[\w-]+)\.js", markup)}
        self.assertEqual(with_console, set(API_HOSTS))

    def test_console_calls_the_host_its_page_allows(self):
        for name, host in API_HOSTS.items():
            with self.subTest(page=name):
                source = re.search(r'<script type="module" src="\.\./(scripts/console-[\w-]+\.js)"></script>', self.pages[name])
                self.assertIsNotNone(source, "console ausente")
                self.assertIn(f"baseUrl: '{host}'", (ROOT / source[1]).read_text(encoding="utf-8"))

    def test_pages_run_only_scripts_from_files(self):
        def check(_, markup):
            inline = [attrs for attrs in re.findall(r"<script\b([^>]*)>", markup, re.I)
                      if "src=" not in attrs and "application/ld+json" not in attrs]
            handlers = re.findall(r"<[^>]*\s(on[a-z]+)\s*=", markup, re.I)
            links = re.findall(r"""(?:href|src|action)\s*=\s*["']?\s*javascript:""", markup, re.I)
            return [f"<script{attrs}>" for attrs in inline] + handlers + links
        self.report(check)

    def test_policy_refuses_inline_scripts(self):
        def check(_, markup):
            policies = re.findall(r'http-equiv="Content-Security-Policy" content="([^"]*)"', markup)
            if len(policies) != 1:
                return [f"{len(policies)} políticas"]
            rules = {name: values for name, *values in (rule.split() for rule in policies[0].split(";") if rule.strip())}
            return [value for value in rules.get("script-src", rules["default-src"]) if value not in ("'self'", "https://plausible.io")]
        self.report(check)

    def test_analytics_host_only_where_analytics_loads(self):
        def check(_, markup):
            policy = re.search(r'http-equiv="Content-Security-Policy" content="([^"]*)"', markup)[1]
            state = (policy.count("https://plausible.io"), 'src="https://plausible.io/' in markup,
                     bool(re.search(r'src="\.\.?/scripts/analytics\.js"', markup)))
            return [] if state in ((0, False, False), (2, True, True)) else [state]
        self.report(check)

    def test_company_registration_is_on_every_page(self):
        self.report(lambda name, markup: [] if "29.274.997/0001-50" in markup or name == "404.html" else ["CNPJ ausente"])


class _Nesting(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.stack, self.nested = [], []
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "section":
            if self.stack:
                self.nested.append(dict(attrs).get("id") or dict(attrs).get("class"))
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "section":
            self.stack.pop()


class Structure(PublicArtifact):
    def test_structured_data_is_valid(self):
        for name, markup in self.pages.items():
            for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', markup, re.S):
                with self.subTest(page=name):
                    json.loads(block)

    def test_sections_are_not_nested(self):
        self.report(lambda name, markup: _Nesting(markup).nested if name.startswith("solucoes/") else [])


if __name__ == "__main__":
    unittest.main()
