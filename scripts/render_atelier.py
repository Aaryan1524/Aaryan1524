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
         first: bool, star: bool = False, short: str | None = None) -> str:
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
    # On a phone the tile renders ~85px wide and 12.5px text shrinks to ~5px: swap in a short label, sized to fit.
    short = short or label
    s_size = min(24.0, 196 / max(1.0, tc.measure_text("sans", short, 1)))
    body.append(f'<text x="{W / 2}" y="110" text-anchor="middle" class="s">{escape(short)}</text>')
    css = (f".n{{font-family:{SANS};font-weight:600;font-size:28px;letter-spacing:-0.7px;fill:var(--ink)}}"
           f".l{{font-family:{SANS};font-weight:400;font-size:12.5px;letter-spacing:0.06px;fill:var(--muted)}}"
           f".s{{display:none;font-family:{SANS};font-weight:400;font-size:{s_size:.1f}px;fill:var(--muted)}}"
           "@media (max-width:150px){.l{display:none}.s{display:inline}}")
    return _svg(W, H, {"sans-semibold": number, "sans": label + short}, css, body, f"{number} {label}")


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
    g_big = min(32.0, (W - 8 - x) / max(1.0, tc.measure_text("sans", f"({gloss})", 1)))
    sw = max(150, word_w * 0.72)
    body.append(_img(stroke, word_x + 20, base + 8, sw, 11))
    css = (f".num{{font-family:{DEVA};font-size:20px;fill:var(--gold)}}"
           f".word{{font-family:{BALLET};font-size:54px;fill:var(--ink)}}"
           f".deva{{font-family:{DEVA};font-size:18px;fill:var(--muted)}}"
           f".gloss{{font-family:{SANS};font-size:15px;letter-spacing:0.15px;fill:var(--muted)}}"
           f"@media (max-width:500px){{.gloss{{font-size:{g_big:.1f}px;letter-spacing:0}}}}")
    return _svg(W, H, {"deva": numeral + deva, "ballet": word, "sans": f"({gloss})"}, css, body,
                f"{word} ({gloss})")


# ── Sākṣī: proof of use, from GitHub traffic ─────────────────────────────────

def saksi(fortnight: dict, rows: list[tuple[str, int]], strokes: bytes, strokes_size: tuple[int, int],
          emblem: bytes, emblem_size: tuple[int, int]) -> str:
    """Visualize's traffic: the repo is named and pictured, so it never reads as profile stats."""
    W = 840
    row = 30
    top = 58
    H = max(top + row * len(rows), 268) + 14
    ratio = fortnight["cloners"] / max(1, fortnight["visitors"])
    share = f"1 in {round(1 / ratio)}" if ratio >= 0.1 else f"{ratio:.0%}"
    when = f"{_md(fortnight['from'])} – {_md(fortnight['to'])}" if fortnight.get("from") else ""
    sub = f"busiest 14 days{', ' + when if when else ''} · from GitHub's repo traffic data"
    figs = [
        (f"{fortnight['visitors']:,}", "unique visitors to the repo", "ink"),
        (f"{fortnight['cloners']:,}", "unique people cloned it", "ink"),
        (share, "visitors cloned it to run it", "gold"),
    ]
    ew = emblem_size[0] * 30 / emblem_size[1]
    name_x = ew + 10
    body = [
        _img(emblem, 0, 2, ew, 30),
        f'<text x="{name_x:.1f}" y="23" class="h">Visualize</text>',
        f'<text x="{name_x:.1f}" y="46" class="k">{escape(sub[0].upper() + sub[1:])}</text>',
    ]
    for i, (n, label, tone) in enumerate(figs):
        y = 98 + i * 64
        body.append(f'<g class="g{i}"><text x="0" y="{y}" class="f {tone}">{escape(n)}</text>'
                    f'<text x="0" y="{y + 21}" class="l">{escape(label)}</text></g>')
    sx = 452
    sw = 340
    body.append(f'<g class="rc"><text x="{sx - 118}" y="23" class="k">How people found Visualize</text>')
    body.append(_img(strokes, sx, top, sw, sw * strokes_size[1] / strokes_size[0]))
    mx = max(1, max(v for _, v in rows))
    for i, (name, v) in enumerate(rows):
        y = top + i * row + row / 2 + 4.5
        body.append(f'<text x="{sx - 12}" y="{y:.1f}" text-anchor="end" class="r">{escape(name)}</text>')
        body.append(f'<text x="{sx + max(36 / 1000 * sw, sw * v / mx) + 8:.1f}" y="{y:.1f}" class="v">{v:,}</text>')
    body.append('</g>')
    css = (f".h{{font-family:{SANS};font-weight:600;font-size:18px;letter-spacing:-0.2px;fill:var(--ink)}}"
           f".k{{font-family:{SANS};font-size:12.5px;fill:var(--muted)}}"
           f".f{{font-family:{SANS};font-weight:600;font-size:34px;letter-spacing:-0.8px}}"
           ".ink{fill:var(--ink)} .gold{fill:var(--gold)}"
           f".l{{font-family:{SANS};font-size:12.5px;fill:var(--ink2)}}"
           f".r{{font-family:{SANS};font-weight:500;font-size:12.5px;fill:var(--ink2)}}"
           f".v{{font-family:{SANS};font-size:12px;fill:var(--muted)}}"
           "@media (max-width:520px){.rc{display:none}.h{font-size:30px}.k{font-size:20px}"
           ".f{font-size:44px;letter-spacing:-1px}.l{font-size:22px;transform:translateY(6px)}"
           ".g0{transform:translateY(-6px)}.g1{transform:translateY(4px)}.g2{transform:translateY(14px)}}")
    label = (f"Visualize, busiest 14 days{' (' + when + ')' if when else ''}: {fortnight['visitors']:,} unique visitors to the repo, "
             f"{fortnight['cloners']:,} unique people cloned it ({share} visitors). How people found Visualize: "
             + ", ".join(f"{n} {v:,}" for n, v in rows) + ".")
    return _svg(W, H, {"sans-semibold": "Visualize" + "".join(n for n, _, _ in figs),
                       "sans": sub[0].upper() + sub + "".join(l for _, l, _ in figs) + "How people found Visualize"
                               + "".join(f"{v:,}" for _, v in rows),
                       "sans-medium": "".join(n for n, _ in rows)}, css, body, label)


def _md(day: str) -> str:
    import datetime as _dt
    d = _dt.date.fromisoformat(day)
    return f"{d.strftime('%b')} {d.day}"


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
