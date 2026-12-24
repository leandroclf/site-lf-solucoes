"""Page-specific illustrations and examples; standard-library only."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORIES = json.loads((ROOT / "data/editorial-media.json").read_text(encoding="utf-8"))
INKS = ("#154f87", "#2f625c", "#81502a", "#5b4974")
MARKS = ("#e9b367", "#c6d1a3", "#e3ab9c", "#c6bbdf")


def panel(key, prefix="../"):
    story = STORIES[key]
    e = escape
    media = prefix + "assets/media/"
    steps = story["steps"]
    transcript = "".join(f"<li><strong>{e(label)}</strong>: {e(desc.strip())}</li>" for label, desc in steps)
    chapters = "".join(
        f'<details name="capitulos-{key}"><summary><span class="media-number" aria-hidden="true">{i:02}</span> {e(label)}</summary>'
        f'<p>{e(desc.strip())}</p></details>' for i, (label, desc) in enumerate(steps, 1)
    )
    clip = story.get("video")
    player = ""
    if clip:
        player = f'''<details class="media-player">
  <summary>Ver vídeo ilustrativo <small>14 s · sem áudio</small></summary>
  <video controls playsinline preload="none" width="960" height="540" poster="{media}{key}.svg" aria-label="{e(story["title"])}">
    <source src="{media}{clip}.mp4" type="video/mp4">
    <p><a href="{media}{clip}.mp4">Abrir o vídeo MP4</a></p>
  </video>
  <details><summary>Descrição do vídeo em texto</summary><ol>{transcript}</ol></details>
</details>'''
    labels = e(", ".join(label.lower() for label, _ in steps))
    return f'''<section class="media-story" id="exemplo-visual" aria-labelledby="titulo-exemplo-visual">
  <div class="media-wrap">
    <div class="media-intro"><p class="field-label">Exemplo ilustrativo</p><h2 id="titulo-exemplo-visual">{e(story["title"])}</h2></div>
    <div class="media-layout">
      <figure><img src="{media}{key}.svg" width="960" height="540" loading="lazy" decoding="async" alt="Diagrama das três etapas: {labels}."></figure>
      <div class="media-chapters" aria-label="Explore as etapas">{chapters}{player}</div>
    </div>
  </div>
</section>'''


def artwork(key, story):
    e = escape
    pick = sha256(key.encode()).digest()[0] % 4
    ink, mark = INKS[pick], MARKS[pick]
    glyphs = [
        '<path d="M25 31h35l6 8h42v52H25z M25 49h83 M37 65h30"/>',
        '<circle cx="63" cy="56" r="23"/><path d="m80 74 22 22 M51 56h24 M63 44v24"/>',
        '<path d="M35 28h56l16 16v52H35z M91 28v17h16 M52 72l11 11 26-28"/>',
        '<path d="M27 34h84v51H63L40 101V85H27z M43 52h51 M43 67h34"/>',
        '<path d="M30 91h81 M40 83V63h14v20 M62 83V51h14v32 M84 83V33h14v50"/>',
        '<path d="M68 97s31-23 31-44a31 31 0 0 0-62 0c0 21 31 44 31 44z"/><circle cx="68" cy="53" r="10"/>',
    ]
    words = " ".join([key, *[step[0] for step in story["steps"]]]).lower()
    seq = (5, 1, 4) if any(k in words for k in ("mapa", "país", "viag")) else (3, 1, 2) if any(k in words for k in ("pergunta", "whatsapp", "coach")) else (0, 1, 2)
    cards = []
    for i, ((label, _), icon) in enumerate(zip(story["steps"], seq), 1):
        x = 44 + (i - 1) * 298
        cards.append(f'''<g transform="translate({x} 138)">
<path d="M0 0h272v278H0z" fill="{ink if i == 2 else '#fffaf1'}" stroke="{ink}"/>
<path d="M0 0h272" stroke="{mark}" stroke-width="9"/>
<text x="22" y="43" fill="{mark if i == 2 else ink}" font-family="monospace" font-size="22">0{i}</text>
<g transform="translate(70 78)" fill="none" stroke="{mark if i == 2 else ink}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">{glyphs[icon]}</g>
<path d="M22 220h228" stroke="{mark if i == 2 else ink}" opacity=".4"/>
<text x="22" y="254" fill="{'#fffaf1' if i == 2 else ink}" font-family="Georgia,serif" font-size="23">{e(label)}</text>
</g>''')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540">
<rect width="960" height="540" fill="#f6f3eb"/><path d="M44 41h868 M44 471h868" stroke="{ink}" opacity=".45"/>
<text x="44" y="80" fill="{ink}" font-family="monospace" font-size="20" letter-spacing="2">LF SOLUÇÕES / GUIA VISUAL</text>
<path d="M317 260h24 M615 260h24" stroke="{ink}" stroke-width="3" stroke-dasharray="4 4"/>
{''.join(cards)}
<text x="44" y="503" fill="{ink}" font-family="monospace" font-size="17" letter-spacing="1">TRÊS ETAPAS · EXEMPLO ILUSTRATIVO</text>
</svg>'''


NON_CATALOG = {
    "inicio": ROOT / "index.html", "solucoes": ROOT / "solucoes/index.html",
    "nossa-equipe": ROOT / "sobre/nossa-equipe.html", "dashboards": ROOT / "dashboards/index.html",
    "ferramentas": ROOT / "ferramentas/index.html",
    "como-contratar": ROOT / "como-contratar/index.html", "contato": ROOT / "contato/index.html",
    **{p.stem: p for p in (ROOT / "solucoes").glob("*.html") if p.stem != "index"},
}


def refresh(check=False):
    problems = []
    for key, story in STORIES.items():
        dest = ROOT / "assets/media" / (key + ".svg")
        expected = artwork(key, story) + "\n"
        if check:
            if not dest.is_file() or dest.read_text(encoding="utf-8") != expected:
                problems.append(f"{key}: imagem desatualizada")
        else:
            dest.write_text(expected, encoding="utf-8")
        if key not in NON_CATALOG:
            continue
        path = NON_CATALOG[key]
        html = path.read_text(encoding="utf-8")
        prefix = "./" if key == "inicio" else "../"
        block = panel(key, prefix)
        if check:
            if block not in html:
                problems.append(f"{key}: painel desatualizado")
        else:
            begin, end = "<!-- media:begin -->", "<!-- media:end -->"
            if begin in html:
                before = html[:html.index(begin)]
                after = html[html.index(end) + len(end):]
            else:
                section = html.index("</section>", html.index("<main")) + len("</section>")
                before, after = html[:section] + "\n", html[section:]
            path.write_text(before + begin + "\n" + block + "\n" + end + after, encoding="utf-8")
    if problems:
        raise SystemExit("\n".join(problems))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    refresh(check=parser.parse_args().check)
