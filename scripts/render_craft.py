"""assets/exploring.svg -- Transparent, unboxed Currently Exploring + Origin Phase-Line.

Clean 3-column unboxed technical curiosities (zero AI slop, peer-level vocabulary)
above a minimal horizontal origin trajectory (Mumbai -> Auburn -> Miami -> Now).
"""

from __future__ import annotations

from xml.sax.saxutils import escape

import atelier_theme as th
import typecraft as tc

W, H = th.W, 392


def render(exploring: list[dict], journey: list[dict], theme: str | None = None) -> str:
    ballet_hdr = "Currently Exploring"
    right_hdr = "OPEN PROBLEMS & TRAJECTORY"

    cols = []
    for item in exploring[:3]:
        lines = tc.wrap_text("serif", item["body"], 11.8, max_width=252, max_lines=4)
        cols.append((item["num"], item["title"], lines, item["refs"]))

    stops = []
    for st in journey[:4]:
        lines = tc.wrap_text("serif", st["story"], 11.0, max_width=186, max_lines=3)
        stops.append((st["era"], st["place"], lines))

    font_css = tc.font_face_css({
        "ballet": ballet_hdr,
        "serif": [
            *(l for _, _, lines, _ in cols for l in lines),
            *(l for _, _, lines in stops for l in lines),
        ],
        "serif-medium": [*(t for _, t, _, _ in cols), *(p for _, p, _ in stops)],
        "serif-italic": [*(r for _, _, _, r in cols)],
        "mono": [right_hdr, *(n for n, _, _, _ in cols), *(e for e, _, _ in stops), "ORIGIN TRAJECTORY · x(t)"],
    })

    extra_css = (
        f".hdr-r {{ font-family: {th.FONT_MONO}; font-size: 9.2px; letter-spacing: 1.4px; fill: var(--muted); }}"
        f".c-num {{ font-family: {th.FONT_MONO}; font-size: 9px; letter-spacing: 1.2px; fill: var(--gold); }}"
        f".c-title {{ font-family: {th.FONT_SERIF}; font-weight: 500; font-size: 14px; fill: var(--ink); }}"
        f".c-body {{ font-family: {th.FONT_SERIF}; font-size: 11.8px; fill: var(--ink2); }}"
        f".c-ref {{ font-family: {th.FONT_SERIF}; font-style: italic; font-size: 10.6px; fill: var(--muted); }}"
        f".era {{ font-family: {th.FONT_MONO}; font-size: 8.5px; letter-spacing: 1.2px; fill: var(--gold); }}"
        f".place {{ font-family: {th.FONT_SERIF}; font-weight: 500; font-size: 13.5px; fill: var(--ink); }}"
        f".story {{ font-family: {th.FONT_SERIF}; font-size: 11px; fill: var(--ink2); }}"
    )

    parts = th.open_svg(W, H, font_css, extra_css=extra_css, theme=theme)
    parts += [
        '<line x1="0" y1="1" x2="840" y2="1" stroke="var(--rule)" stroke-width="1"/>',
        '<line x1="0" y1="1" x2="48" y2="1" stroke="var(--crimson)" stroke-width="1.5"/>',
        f'<text x="0" y="60" class="ballet" font-size="44">{escape(ballet_hdr)}</text>',
        f'<text x="840" y="46" text-anchor="end" class="hdr-r">{escape(right_hdr)}</text>',
    ]

    # Top 3-column unboxed curiosities (y = 94 .. 232)
    col_xs = [0, 292, 584]
    for idx, ((num, title, lines, refs), x) in enumerate(zip(cols, col_xs)):
        tick_col = "var(--crimson)" if idx == 0 else "var(--gold)"
        parts.append(f'<line x1="{x}" y1="94" x2="{x + 28}" y2="94" stroke="{tick_col}" stroke-width="1.3"/>')
        parts.append(f'<text x="{x + 36}" y="97" class="c-num">{escape(num)}</text>')
        parts.append(f'<text x="{x}" y="122" class="c-title">{escape(title)}</text>')
        for li, line in enumerate(lines):
            parts.append(f'<text x="{x}" y="{143 + li * 16.5:.1f}" class="c-body">{escape(line)}</text>')
        parts.append(f'<text x="{x}" y="{143 + len(lines) * 16.5 + 8:.1f}" class="c-ref">{escape(refs)}</text>')

    # Bottom phase-line trajectory: Mumbai -> Auburn -> Miami -> Now (y = 256 .. 382)
    parts.append('<line x1="0" y1="250" x2="840" y2="250" stroke="var(--rule-soft)" stroke-width="1"/>')
    parts.append('<text x="0" y="270" class="hdr-r">ORIGIN TRAJECTORY · x(t)</text>')

    rail_y = 292
    s_xs = [0, 214, 428, 642]
    parts.append(f'<line x1="{s_xs[0] + 6}" y1="{rail_y}" x2="{s_xs[-1] + 6}" y2="{rail_y}" stroke="var(--rule)" stroke-width="1.2"/>')
    for idx, ((era, place, lines), x) in enumerate(zip(stops, s_xs)):
        is_now = idx == len(stops) - 1
        col = "var(--crimson)" if is_now else "var(--gold)"
        parts.append(
            f'<circle cx="{x + 6}" cy="{rail_y}" r="4.5" fill="none" stroke="{col}" stroke-width="1.3"/>'
            f'<circle cx="{x + 6}" cy="{rail_y}" r="2" fill="{col}"/>'
        )
        era_fill = ' style="fill:var(--crimson)"' if is_now else ""
        parts.append(f'<text x="{x}" y="315" class="era"{era_fill}>{escape(era)}</text>')
        parts.append(f'<text x="{x}" y="334" class="place">{escape(place)}</text>')
        for li, line in enumerate(lines):
            parts.append(f'<text x="{x}" y="{351 + li * 15:.1f}" class="story">{escape(line)}</text>')

    parts.append("</svg>\n")
    return th.check_budget("exploring.svg", "\n".join(parts))


def alt_text(exploring: list[dict], journey: list[dict]) -> str:
    ex = "; ".join(f"{e['title']}: {e['body']}" for e in exploring[:3])
    arc = " → ".join(f"{j['place']} ({j['era']})" for j in journey[:4])
    return f"Currently Exploring: {ex}. Origin trajectory: {arc}."
