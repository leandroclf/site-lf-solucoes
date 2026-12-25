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
        self.report(lambda _, markup: _Scripts(markup).inline)

    def test_policy_allows_exactly_what_the_page_uses(self):
        def check(name, markup):
            policies = re.findall(r'http-equiv="Content-Security-Policy" content="([^"]*)"', markup)
            if len(policies) != 1:
                return [f"{len(policies)} políticas"]
            rules = [rule.lower().split() for rule in policies[0].split(";") if rule.strip()]
            names = [rule[0] for rule in rules]
            # O navegador aplica a primeira ocorrência; script-src-elem e script-src-attr prevalecem sobre script-src.
            problems = [name for name in set(names) if names.count(name) > 1 or name.startswith("script-src-")]
            policy = {name: set(values) for name, *values in rules}
            loaded = _Scripts(markup).sources
            analytics = {"https://plausible.io"} if any(source.startswith("https://plausible.io/") for source in loaded) else set()
            hosts = analytics | ({API_HOSTS[name]} if name in API_HOSTS else set())
            if policy["default-src"] != {"'self'"}:
                problems.append("default-src")
            if policy.get("script-src", {"'self'"}) != {"'self'"} | analytics:
                problems.append("script-src")
            if policy.get("connect-src", {"'self'"}) not in ([{"'self'"} | hosts] if hosts else [{"'self'"}, {"'none'"}]):
                problems.append("connect-src")
            return problems
        self.report(check)

    def test_analytics_is_started_where_it_loads(self):
        def check(_, markup):
            loaded = _Scripts(markup).sources
            return [] if (any(source.startswith("https://plausible.io/") for source in loaded)
                          == any(source.endswith("/scripts/analytics.js") for source in loaded)) else ["analytics.js"]
        self.report(check)

    def test_company_registration_is_on_every_page(self):
        self.report(lambda name, markup: [] if "29.274.997/0001-50" in markup or name == "404.html" else ["CNPJ ausente"])


class _Scripts(HTMLParser):
    """Collect script sources and every piece of JavaScript written in the markup."""
    def __init__(self, markup):
        super().__init__()
        self.sources, self.inline = [], []
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "script" and values.get("src"):
            self.sources.append(values["src"])
        elif tag == "script" and values.get("type") != "application/ld+json":
            self.inline.append("<script>")
        self.inline += [name for name, value in attrs
                        if name.startswith("on") or (value or "").strip().lower().startswith("javascript:")]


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
