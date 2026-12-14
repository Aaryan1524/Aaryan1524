"""assets/journey.svg -- Plate 05: The Origin Arc (Mumbai -> Auburn -> Miami -> Now).

A clean horizontal architectural timeline plate telling Aaryan's story in four
verified chapters drawn directly from aaryangajula.com.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

import atelier_theme as th
import typecraft as tc

W, H = th.W, 226


def render(chapters: list[dict]) -> str:
    left_rail = "PLATE 05 // THE ORIGIN ARC"
    right_rail = "MUMBAI → AUBURN → MIAMI → NOW"
    ballet_hdr = "The Arc"

    stops = chapters[:4]
    col_w = 176
    wrapped = [
        (
            st["era"],
            st["place"],
            tc.wrap_text("serif", st["story"], 11.2, col_w, max_lines=3),
        )
        for st in stops
    ]

    font_usage = {
        "ballet": ballet_hdr,
        "serif": [line for _, _, lines in wrapped for line in lines],
        "serif-medium": [p for _, p, _ in wrapped],
        "mono": [left_rail, right_rail, *(e for e, _, _ in wrapped)],
    }
    font_css = tc.font_face_css(font_usage)

    extra_css = (
        f".era {{ font-family: {th.FONT_MONO}; font-size: 8.5px; letter-spacing: 1.3px; fill: {th.GOLD}; }}"
        f".place {{ font-family: {th.FONT_SERIF}; font-weight: 500; font-size: 13.5px; fill: {th.INK}; }}"
        f".story {{ font-family: {th.FONT_SERIF}; font-size: 11.2px; fill: {th.INK_2}; }}"
    )

    parts = th.plate_shell(W, H, left_rail, right_rail, font_css, extra_css=extra_css)

    # Subtle Ballet watermark-flourish top left
    parts.append(
        f'<text x="36" y="88" class="ballet" font-size="38" fill="{th.GOLD_BRIGHT}">{escape(ballet_hdr)}</text>'
    )

    # Horizontal timeline rail across y = 108
    rail_y = 108
    xs = [36 + i * 194 for i in range(len(wrapped))]
    if len(xs) >= 2:
        parts.append(
            f'<line x1="{xs[0] + 6}" y1="{rail_y}" x2="{xs[-1] + 6}" y2="{rail_y}" '
            f'stroke="{th.GOLD_DIM}" stroke-width="1.2"/>'
        )

    for idx, (era, place, lines) in enumerate(wrapped):
        x = xs[idx]
        is_now = idx == len(wrapped) - 1
        node_fill = th.ARC if is_now else th.GOLD_BRIGHT
        parts.append(
            f'<circle cx="{x + 6}" cy="{rail_y}" r="5.5" fill="{th.BG_OUTER}" stroke="{node_fill}" stroke-width="1.3"/>'
            f'<circle cx="{x + 6}" cy="{rail_y}" r="2.3" fill="{node_fill}"/>'
        )
        if is_now:
            parts.append(
                f'<circle cx="{x + 6}" cy="{rail_y}" r="9" fill="none" stroke="{th.ARC}" stroke-opacity="0.45" stroke-width="0.9">'
                f'<animate attributeName="r" values="6;11;6" dur="2.8s" repeatCount="indefinite"/>'
                f'<animate attributeName="stroke-opacity" values="0.65;0.1;0.65" dur="2.8s" repeatCount="indefinite"/>'
                f'</circle>'
            )
        parts.append(f'<text x="{x}" y="132" class="era" fill="{th.ARC if is_now else th.GOLD}">{escape(era)}</text>')
        parts.append(f'<text x="{x}" y="151" class="place">{escape(place)}</text>')
        for li, line in enumerate(lines):
            parts.append(f'<text x="{x}" y="{169 + li * 15.5:.1f}" class="story">{escape(line)}</text>')

    parts.append("</svg>\n")
    return th.check_budget("journey.svg", "\n".join(parts))


def alt_text(chapters: list[dict]) -> str:
    return "Origin arc: " + " → ".join(f"{c['place']} ({c['era']}): {c['story']}" for c in chapters[:4])
