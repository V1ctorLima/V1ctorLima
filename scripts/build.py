"""Draw the pictures of the profile README: python3 scripts/build.py

Needs `pip install fonttools brotli`. Every picture comes out in English and Portuguese, light and
dark. The identity is the one of https://vlima.in: dot-grid paper, cobalt ink, a yellow marker, IBM
Plex and the 8-bit scenes of its home page (scenes.json is exported from src/data/pixel-scenes.js
there; assets/maps*.webp are renders of the cover of its maps project). Text is drawn as outlines,
because GitHub shows SVGs as images and they cannot load fonts.
"""
import json
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
SCENES = json.loads((HERE / "scenes.json").read_text())
H1 = json.loads((HERE / "hackerone.json").read_text())


def sans(weight):
    font = TTFont(HERE / "fonts/ibm-plex-sans-latin-wght-normal.woff2")
    return instantiateVariableFont(font, {"wght": weight})


SEMI, REGULAR = sans(600), sans(400)
MONO = TTFont(HERE / "fonts/ibm-plex-mono-latin-500-normal.woff2")

THEMES = {
    "light": dict(bg="#ffffff", dot="#d5dbe6", text="#0e1525", soft="#2b3445", muted="#5b6478", line="#c9d0db",
                  accent="#1a44bd", marker="#ffe066", marker_opacity=1),
    "dark": dict(bg="#0c1018", dot="#232c3d", text="#e8ecf3", soft="#c6cdd9", muted="#9aa4b8", line="#323c4f",
                 accent="#9cb4ff", marker="#e8c547", marker_opacity=0.45),
}
PIXELS = {
    "light": {"sky": "#eef2fb", "dot": "#c3cee4", "ink": "#0e1525", "cobalt": "#1f4fd8", "cobalt-dark": "#1539a3",
              "marker": "#ffd43b", "marker-dark": "#d9a514", "white": "#ffffff", "grey": "#aab4c6", "paper": "#ffffff",
              "print": "#7d97e8", "bug": "#d9480f", "glow": "#fff0a8", "rubber": "#3a465e"},
    "dark": {"sky": "#101a33", "dot": "#35466f", "ink": "#050810", "cobalt": "#4f78f5", "cobalt-dark": "#3156c4",
             "marker": "#ffd43b", "marker-dark": "#c9930c", "white": "#e8ecf3", "grey": "#8390aa", "paper": "#dfe7fd",
             "print": "#6f8be0", "bug": "#ff6b35", "glow": "#5c5a3a", "rubber": "#2b3650"},
}
# The same animations as the site; they stop for people who ask for less motion.
MOTION = """@media (prefers-reduced-motion:no-preference){
.px-blink{animation:blink 2.4s steps(1) infinite}.px-stamp{animation:stamp 2.4s steps(1) infinite}
.px-tread{animation:tread 1.2s steps(8) infinite}.px-belt{animation:belt 3.6s steps(24) infinite}
.px-pop{animation:pop 3.6s steps(1) infinite}.px-hop{animation:hop 1s steps(1) infinite}}
@keyframes blink{0%,100%{opacity:1}88%{opacity:.35}92%{opacity:1}95%{opacity:.35}97%{opacity:1}}
@keyframes stamp{0%,100%{transform:translateY(0)}40%{transform:translateY(-2px)}55%{transform:translateY(1px)}60%{transform:translateY(4px)}75%{transform:translateY(1px)}}
@keyframes tread{to{transform:translateX(8px)}}@keyframes belt{to{transform:translateX(24px)}}
@keyframes pop{0%{opacity:0}35%,90%{opacity:1}}@keyframes hop{0%,100%{transform:translate(0,0)}50%{transform:translate(1px,-1px)}}"""

W = 864
COPY = {
    "en": dict(
        hello="Hi, I'm Victor.", role="SECURITY ENGINEER",
        lines=["I build the systems a security team uses to notice", "an attack and respond to it."],
        scenes=[("triage", "Agentic triage"), ("code", "Detection as code"), ("hunting", "Threat hunting")],
        stats=["Reputation", "Signal", "Impact", "Impact percentile"], bounty="BUG BOUNTY ON HACKERONE",
        months="Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec", as_of="as of {} {}", ordinal="th", comma=".",
        h1_label="HackerOne"),
    "pt": dict(
        hello="Oi, eu sou o Victor.", role="ENGENHEIRO DE SEGURANÇA",
        lines=["Construo os sistemas que um time de segurança usa", "para perceber um ataque e responder a ele."],
        scenes=[("triage", "Triagem com agentes"), ("code", "Detecção como código"), ("hunting", "Threat hunting")],
        stats=["Reputação", "Signal", "Impact", "Percentil de impact"], bounty="BUG BOUNTY NO HACKERONE",
        months="jan fev mar abr mai jun jul ago set out nov dez", as_of="em {} de {}", ordinal="º", comma=",",
        h1_label="HackerOne"),
}


def text(font, s, x, y, size, fill, spacing=0, anchor="start"):
    """Text as one path; returns the path and where it ends."""
    glyphs, cmap, scale = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    names = [cmap[ord(c)] for c in s]
    width = sum(glyphs[n].width * scale + spacing for n in names) - spacing
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    end = x + width
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        glyphs[n].draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += glyphs[n].width * scale + spacing
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', end


def page(height, label, theme, body, style=""):
    t = THEMES[theme]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-label="{label}">
<style>{style}</style>
<defs><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1.1" fill="{t['dot']}"/></pattern>
<clipPath id="page"><rect width="{W}" height="{height}" rx="8"/></clipPath><clipPath id="scene"><rect width="72" height="45"/></clipPath></defs>
<g clip-path="url(#page)"><rect width="{W}" height="{height}" fill="{t['bg']}"/><rect width="{W}" height="{height}" fill="url(#dots)"/>
{body}</g>
<rect x=".5" y=".5" width="{W - 1}" height="{height - 1}" rx="7.5" fill="none" stroke="{t['line']}"/>
</svg>
"""


def scene(name, x, y, scale, theme):
    colours = PIXELS[theme]
    out = [f'<g transform="translate({x} {y}) scale({scale})" clip-path="url(#scene)" shape-rendering="crispEdges">',
           f'<rect width="72" height="45" fill="{colours["sky"]}"/>']
    for layer in SCENES[name]:
        out.append(f'<g class="px-{layer["anim"]}">' if layer.get("anim") else "<g>")
        out += [f'<rect x="{a}" y="{b}" width="{w}" height="{h}" fill="{colours[c]}"/>' for a, b, w, h, c in layer["runs"]]
        out.append("</g>")
    return "".join(out) + "</g>"


def header(lang, theme):
    c, t = COPY[lang], THEMES[theme]
    role, _ = text(MONO, c["role"], 40, 52, 17, t["accent"], 1.6)
    site, _ = text(MONO, "vlima.in", W - 40, 52, 17, t["muted"], anchor="end")
    hello, end = text(SEMI, c["hello"], 40, 116, 56, t["text"], -1)
    body = [role, site, f'<rect x="34" y="94" width="{end - 28:.1f}" height="27" fill="{t["marker"]}" opacity="{t["marker_opacity"]}"/>', hello]
    body += [text(REGULAR, line, 40, 164 + i * 32, 24, t["soft"])[0] for i, line in enumerate(c["lines"])]
    top, panel = 232, W // 3  # three panels of 72 x 45 pixels, four times as large
    for i, (name, caption) in enumerate(c["scenes"]):
        body.append(scene(name, i * panel, top, panel // 72, theme))
        body.append(text(SEMI, caption, i * panel + panel / 2, top + 213, 21, t["text"], anchor="middle")[0])
        if i:
            body.append(f'<path d="M{i * panel} {top}V{top + 236}" stroke="{t["line"]}"/>')
    body.append(f'<path d="M0 {top}H{W}M0 {top + 180}H{W}" stroke="{t["line"]}"/>')
    label = f'{c["hello"]} {" ".join(c["lines"])} {", ".join(s[1] for s in c["scenes"])}.'
    return page(top + 236, label, theme, "\n".join(body), MOTION)


def hackerone(lang, theme):
    c, t = COPY[lang], THEMES[theme]
    year, month = H1["as_of"].split("-")
    as_of = c["as_of"].format(c["months"].split()[int(month) - 1], year)
    values = [str(H1["reputation"]), f'{H1["signal"]:.2f}'.replace(".", c["comma"]),
              f'{H1["impact"]:.2f}'.replace(".", c["comma"]), f'{H1["impact_percentile"]}{c["ordinal"]}']
    body = [text(MONO, c["bounty"], 40, 46, 17, t["accent"], 1.6)[0],
            text(MONO, f'@{H1["username"]} · {as_of}', W - 40, 46, 16, t["muted"], anchor="end")[0]]
    for i, (value, label) in enumerate(zip(values, c["stats"])):
        x = 40 + i * 200
        number, end = text(SEMI, value, x, 108, 44, t["text"], -0.5)
        if i == 3:
            body.append(f'<rect x="{x - 4}" y="91" width="{end - x + 8:.1f}" height="21" fill="{t["marker"]}" opacity="{t["marker_opacity"]}"/>')
        body += [number, text(REGULAR, label, x, 138, 19, t["muted"])[0]]
    alt = f'{c["h1_label"]}: ' + ", ".join(f"{l} {v}" for l, v in zip(c["stats"], values))
    return page(164, alt, theme, "\n".join(body))


for lang, suffix in (("en", ""), ("pt", ".pt")):
    for theme in THEMES:
        (OUT / f"header-{theme}{suffix}.svg").write_text(header(lang, theme))
        (OUT / f"hackerone-{theme}{suffix}.svg").write_text(hackerone(lang, theme))
