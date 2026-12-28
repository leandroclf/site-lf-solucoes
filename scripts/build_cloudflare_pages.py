#!/usr/bin/env python3
"""Build the public site for Cloudflare Workers Static Assets."""
from html import escape, unescape
from pathlib import Path
import re
import shutil
import sys
from urllib.parse import urljoin, urlsplit, urlunsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dist"
TOP_LEVEL = ("index.html", "404.html", "styles.css", "brand-system.css",
             "contrast-fix.css", "site-editorial.css", "script.js", "robots.txt")
STATIC_DIRS = ("assets", "produtos", "solucoes", "dashboards", "sobre", "ferramentas",
               "como-contratar", "contato")
# Browser scripts loaded by public pages. The rest of scripts/ is internal.
PUBLIC_SCRIPTS = ("scripts/analytics.js", "scripts/api-sandbox.js", "scripts/console-openalex.js",
                  "scripts/console-wikidata.js", "scripts/contact-brief.js", "scripts/diagnostic.js",
                  "scripts/roi-simulator.js")
SECURITY_HEADERS = {
    "Content-Security-Policy": "frame-ancestors 'self'",
    "Permissions-Policy": "camera=(), geolocation=(), microphone=(), payment=()",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "SAMEORIGIN",
}
PUBLIC_DASHBOARD = {"index.html", "styles.css", "styles-base.css"}
ORIGIN = "https://lfsolucoes.etc.br"
ALLOWED = {".html", ".css", ".js", ".svg", ".png", ".jpg", ".jpeg",
           ".webp", ".ico", ".woff", ".woff2", ".ttf", ".txt", ".xml", ".pdf"}

def public_route(path):
    """Mirror Workers' auto-trailing-slash for HTML files, not for assets."""
    if path.endswith("/index.html"):
        return path[:-len("index.html")]
    return path.removesuffix(".html")


def public_dashboard(markup):
    markup, count = re.subn(r"<!-- operacao-local:inicio -->.*?<!-- operacao-local:fim -->", "", markup, flags=re.S)
    if count != 2:
        raise ValueError("dashboard public boundary missing")
    return (markup.replace("Planejamento e operação da LF Soluções", "Planejamento da LF Soluções")
            .replace(" e painel de operação", " e prioridades públicas")
            .replace('href="#painel-geral">Acompanhar a operação do site', 'href="#exemplo-visual">Explorar o exemplo visual')
            .replace('<script src="./script.js" defer></script>', '<script src="../script.js" defer></script>'))



SOCIAL_META = ("og:type", "og:title", "og:description", "og:url",
               "og:site_name", "og:locale", "og:image", "twitter:card",
               "twitter:image", "twitter:title", "twitter:description")


def social_meta(markup, official):
    """Derive social tags from each page title/description, replacing stale copies."""
    title = re.search(r"<title>(.*?)</title>", markup, flags=re.S)
    description = re.search(
        r'<meta\b[^>]*\bname="description"[^>]*\bcontent="([^"]*)"', markup, flags=re.S)
    if not title or not description:
        raise ValueError("public page missing title or meta description")
    title = escape(unescape(title.group(1)).strip(), quote=True)
    description = escape(unescape(description.group(1)).strip(), quote=True)
    for key in SOCIAL_META:
        attr = "property" if key.startswith("og:") else "name"
        markup = re.sub(rf'<meta\b[^>]*\b{attr}="{re.escape(key)}"[^>]*>\s*', "", markup)
    markup = re.sub(r'<meta\b[^>]*\bname="theme-color"[^>]*>\s*', "", markup)
    # Pages without their own favicon get the brand mark; existing icons stay.
    favicon = "" if re.search(r'<link\b[^>]*\brel="icon"', markup) else \
        '<link rel="icon" href="/assets/lf-mark.svg" type="image/svg+xml">\n'
    tags = (
        f'<link rel="canonical" href="{official}">\n'
        '<meta property="og:type" content="website">\n'
        f'<meta property="og:title" content="{title}">\n'
        f'<meta property="og:description" content="{description}">\n'
        f'<meta property="og:url" content="{official}">\n'
        '<meta property="og:site_name" content="LF Soluções">\n'
        '<meta property="og:locale" content="pt_BR">\n'
        '<meta property="og:image" content="https://lfsolucoes.etc.br/assets/logo-lf-oficial.jpg">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        '<meta name="twitter:image" content="https://lfsolucoes.etc.br/assets/logo-lf-oficial.jpg">\n'
        f'<meta name="twitter:title" content="{title}">\n'
        f'<meta name="twitter:description" content="{description}">\n'
        '<meta name="theme-color" content="#061B4F">\n'
        + favicon
    )
    return markup.replace("</head>", tags + "</head>", 1)


def publish_routes():
    pages = sorted(p for p in OUTPUT.rglob("*.html") if p.name != "404.html")
    routes = {"/" + p.relative_to(OUTPUT).as_posix() for p in pages}
    redirects = {}
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for page in pages:
        path = "/" + page.relative_to(OUTPUT).as_posix()
        route = public_route(path)
        official = ORIGIN + route
        redirects[path] = route
        if route != "/":
            redirects[route.rstrip("/") if route.endswith("/") else route + "/"] = route
        markup = page.read_text(encoding="utf-8")
        if path == "/dashboards/index.html":
            markup = public_dashboard(markup)

        def normalize_link(match):
            link = urlsplit(urljoin(ORIGIN + route, match[2]))
            if link.netloc != urlsplit(ORIGIN).netloc or link.path not in routes:
                return match[0]
            clean = public_route(link.path)
            absolute = bool(urlsplit(match[2]).netloc)
            return match[1] + urlunsplit((link.scheme if absolute else "", link.netloc if absolute else "",
                                         clean, link.query, link.fragment)) + match[3]

        markup = re.sub(r"""(\bhref=["'])([^"']+)(["'])""", normalize_link, markup)
        markup = re.sub(r'<link\b[^>]*\brel="canonical"[^>]*>\s*', "", markup)
        markup = social_meta(markup, official)
        page.write_text(markup, encoding="utf-8")
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = official
    (OUTPUT / "_redirects").write_text(
        "".join(f"{alias} {target} 301\n" for alias, target in sorted(redirects.items())),
        encoding="utf-8",
    )
    ET.indent(sitemap)
    ET.ElementTree(sitemap).write(OUTPUT / "sitemap.xml", encoding="utf-8", xml_declaration=True)


def build():
    if OUTPUT.is_symlink():
        raise ValueError("symlink build output forbidden")
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()
    for name in (*TOP_LEVEL, *PUBLIC_SCRIPTS):
        source = ROOT / name
        if not source.is_file() or source.is_symlink():
            raise ValueError(f"required file missing or linked: {name}")
        target = OUTPUT / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    for dirname in STATIC_DIRS:
        directory = ROOT / dirname
        if not directory.is_dir() or directory.is_symlink():
            raise ValueError(f"static directory missing or linked: {dirname}")
        for file in directory.rglob("*"):
            if file.is_symlink():
                raise ValueError("symlinks forbidden in public site")
            if not file.is_file():
                continue
            if dirname == "dashboards" and file.relative_to(directory).as_posix() not in PUBLIC_DASHBOARD:
                continue
            suffix = file.suffix.lower()
            editorial_clip = suffix == ".mp4" and file.parent == ROOT / "assets/media"
            if suffix not in ALLOWED and not editorial_clip:
                continue  # Internal Markdown and other source files are never published.
            target = OUTPUT / file.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file, target)
    catalog = OUTPUT / "produtos/index.html"
    if not catalog.is_file():
        raise ValueError("catalog was not included in public output")
    publish_routes()
    (OUTPUT / "_headers").write_text(
        "/*\n" + "".join(f"  {name}: {value}\n" for name, value in SECURITY_HEADERS.items()),
        encoding="utf-8",
    )
    print("Static public site ready:", OUTPUT)

if __name__ == "__main__":
    try:
        build()
    except (OSError, ValueError) as exc:
        print("BUILD_BLOCKED:", exc, file=sys.stderr)
        sys.exit(2)
