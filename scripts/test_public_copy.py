"""Public copy keeps Portuguese accents. The list holds forms already found on published pages."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAGES = [page for folder in (".", "sobre", "solucoes", "produtos", "dashboards", "ferramentas",
                                "como-contratar", "contato")
         for page in sorted((ROOT / folder).glob("*.html"))]
UNACCENTED = set("""
acao aderencia area analitica aplicacao aprovacao ativacao atualizacao automacoes
avancados conclusao confianca confiaveis confiavel consistencia consolidacao criterio
decisao definicao desnecessario dicionario documentacao economica estruturacao evolucao
execucao expansao frequencia governanca historica manutencao medio numeros operacao
padronizacao paineis politicas prioritarias prioritario prioritarios proprietario
publicacao rapida relatorios resolucao responsavel revisoes seguranca selecao sensiveis
servicos solucoes supervisao tendencias unica
""".split())
TEXT_ATTRS = ("alt", "aria-label", "placeholder", "title")
TEXT_META = {"description", "og:title", "og:description", "twitter:title", "twitter:description"}


class VisibleText(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.chunks = []
        self._hidden = 0
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self._hidden += tag in ("script", "style", "code", "pre")
        self.chunks.extend(attrs[key] for key in TEXT_ATTRS if attrs.get(key))
        if tag == "meta" and (attrs.get("name") or attrs.get("property")) in TEXT_META:
            self.chunks.append(attrs.get("content") or "")

    def handle_endtag(self, tag):
        self._hidden -= tag in ("script", "style", "code", "pre")

    def handle_data(self, data):
        if not self._hidden:
            self.chunks.append(data)


class PublicCopy(unittest.TestCase):
    def test_known_unaccented_forms_do_not_return(self):
        for page in PAGES:
            words = re.findall(r"[a-zà-ÿ]+", " ".join(VisibleText(page.read_text(encoding="utf-8")).chunks).lower())
            with self.subTest(page=page.relative_to(ROOT).as_posix()):
                self.assertEqual(sorted(UNACCENTED.intersection(words)), [])


if __name__ == "__main__":
    unittest.main()
