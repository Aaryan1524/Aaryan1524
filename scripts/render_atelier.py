"""SVG plates for the Atelier profile: stats, section titles, the Tapas palette, the signature.

Every plate is transparent, adapts its ink to GitHub dark or light through
prefers-color-scheme, embeds its painting as a WebP data URI, and embeds only
the glyphs it uses (Ballet for display, Figtree for text, Tiro for Devanagari).
"""

from __future__ import annotations

import base64
from html import escape

import atelier_theme as th
import typecraft as tc

SANS = "'Figtree', system-ui, sans-serif"
BALLET = "'Ballet', cursive"
DEVA = "'Tiro Devanagari Sanskrit', serif"


def _img(data: bytes, x: float, y: float, w: float, h: float) -> str:
    b64 = base64.b64encode(data).decode("ascii")
    return f'<image href="data:image/webp;base64,{b64}" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" preserveAspectRatio="none"/>'


def _svg(w: int, h: int, fonts: dict[str, str], css: str, body: list[str], label: str) -> str:
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label, quote=True)}">',
        "<defs><style>",
        th.theme_css(),
        tc.font_face_css(fonts),
        css,
        "</style></defs>",
        *body,
        "</svg>",
    ]) + "\n"


def _star(cx: float, cy: float, r: float) -> str:
    import math
    pts = []
    for i in range(10):
        rad = r if i % 2 == 0 else r * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{cx + rad * math.cos(a):.2f},{cy + rad * math.sin(a):.2f}")
    return f'<polygon points="{" ".join(pts)}" style="fill:var(--gold)"/>'


# ── Stat labels: four quiet gallery labels in one row ────────────────────────

def stat(art: bytes, art_size: tuple[int, int], art_h: float, number: str, label: str,
         first: bool, star: bool = False) -> str:
    W, H = 206, 118
    aw = art_size[0] * art_h / art_size[1]
    n_w = tc.measure_text("sans-semibold", number, 28) - 0.7 * (len(number) - 1)
    star_w = 17 if star else 0
    nx = (W - n_w - star_w) / 2
    body = []
    if not first:
        body.append('<line x1="0.5" y1="12" x2="0.5" y2="106" style="stroke:var(--rule)"/>')
    body.append(_img(art, (W - aw) / 2, 6 + (40 - art_h) / 2, aw, art_h))
    body.append(f'<text x="{nx:.1f}" y="86" class="n">{escape(number)}</text>')
    if star:
        body.append(_star(nx + n_w + 10, 70, 7))
    body.append(f'<text x="{W / 2}" y="106" text-anchor="middle" class="l">{escape(label)}</text>')
    css = (f".n{{font-family:{SANS};font-weight:600;font-size:28px;letter-spacing:-0.7px;fill:var(--ink)}}"
           f".l{{font-family:{SANS};font-weight:400;font-size:12.5px;letter-spacing:0.06px;fill:var(--muted)}}")
    return _svg(W, H, {"sans-semibold": number, "sans": label}, css, body, f"{number} {label}")


# ── Section titles: numeral · Ballet word · Devanagari · (gloss) ─────────────

def title(numeral: str, word: str, deva: str, gloss: str, stroke: bytes) -> str:
    W, H, base = 840, 92, 62
    x = 12
    body = [f'<text x="{x}" y="{base}" class="num">{escape(numeral)}</text>']
    x += tc.measure_text("deva", numeral, 20) + 18
    word_x = x
    word_w = tc.measure_text("ballet", word, 54)
    body.append(f'<text x="{x:.1f}" y="{base}" class="word">{escape(word)}</text>')
    x += word_w + 20
    body.append(f'<text x="{x:.1f}" y="{base}" class="deva">{escape(deva)}</text>')
    x += tc.measure_text("deva", deva, 18) + 16
    body.append(f'<text x="{x:.1f}" y="{base}" class="gloss">({escape(gloss)})</text>')
    sw = max(150, word_w * 0.72)
    body.append(_img(stroke, word_x + 20, base + 8, sw, 11))
    css = (f".num{{font-family:{DEVA};font-size:20px;fill:var(--gold)}}"
           f".word{{font-family:{BALLET};font-size:54px;fill:var(--ink)}}"
           f".deva{{font-family:{DEVA};font-size:18px;fill:var(--muted)}}"
           f".gloss{{font-family:{SANS};font-size:15px;letter-spacing:0.15px;fill:var(--muted)}}")
    return _svg(W, H, {"deva": numeral + deva, "ballet": word, "sans": f"({gloss})"}, css, body,
                f"{word} ({gloss})")


# ── Tapas: the year as strata of paint, one layer per project ───────────────

def tapas(art: bytes, art_size: tuple[int, int], labels: list[tuple[str, float, float]],
          colours: dict[str, tuple[int, int, int]], months: list[str], caption: str) -> str:
    W = 840
    sc = W / art_size[0]
    ph = art_size[1] * sc
    H = int(ph + 62)
    body = [_img(art, 0, 0, W, ph)]
    dark_text, light_text = [], []
    for name, x, y in labels:
        r, g, b = colours[name]
        on_light = (0.299 * r + 0.587 * g + 0.114 * b) > 150
        cls = "ld" if on_light else "ll"
        (dark_text if on_light else light_text).append(name)
        body.append(f'<text x="{x * sc:.1f}" y="{y * sc + 4:.1f}" text-anchor="middle" class="{cls}">{escape(name)}</text>')
    body.append(f'<line x1="0" y1="{ph + 2:.1f}" x2="{W}" y2="{ph + 2:.1f}" style="stroke:var(--rule)"/>')
    step = (W - 36) / max(1, len(months) - 1)
    for i, m in enumerate(months):
        body.append(f'<text x="{18 + i * step:.1f}" y="{ph + 20:.1f}" text-anchor="middle" class="m">{m}</text>')
    body.append(f'<text x="{W / 2}" y="{H - 6}" text-anchor="middle" class="c">{escape(caption)}</text>')
    css = (f".ld{{font-family:{SANS};font-weight:600;font-size:11.5px;letter-spacing:0.2px;fill:#241a12}}"
           f".ll{{font-family:{SANS};font-weight:600;font-size:11.5px;letter-spacing:0.2px;fill:rgba(255,248,236,.95);"
           f"paint-order:stroke;stroke:rgba(0,0,0,.28);stroke-width:2px}}"
           f".m{{font-family:{SANS};font-size:11.5px;fill:var(--muted)}}"
           f".c{{font-family:{SANS};font-size:12.5px;fill:var(--muted)}}")
    return _svg(W, H, {"sans-semibold": "".join(n for n, _, _ in labels), "sans": "".join(months) + caption},
                css, body, caption)


# ── Signature: इति, then the name signed in Ballet ───────────────────────────

def signature(stroke: bytes, place: str) -> str:
    W, H = 240, 124
    body = [
        f'<text x="{W - 14}" y="24" text-anchor="end" class="iti">इति</text>',
        f'<text x="{W - 10}" y="78" text-anchor="end" class="sig">Aaryan</text>',
        _img(stroke, W - 182, 84, 170, 10),
        f'<text x="{W - 10}" y="118" text-anchor="end" class="p">{escape(place)}</text>',
    ]
    css = (f".iti{{font-family:{DEVA};font-size:22px;fill:var(--gold)}}"
           f".sig{{font-family:{BALLET};font-size:50px;fill:var(--ink)}}"
           f".p{{font-family:{SANS};font-size:12.5px;fill:var(--muted)}}")
    return _svg(W, H, {"deva": "इति", "ballet": "Aaryan", "sans": place}, css, body, "Signed, Aaryan")
