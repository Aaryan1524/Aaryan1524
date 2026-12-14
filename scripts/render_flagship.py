"""assets/flagship-<key>.svg -- Atelier HUD paired editorial plates (414 x 252).

Two cards sit side-by-side at 49% width directly beneath the Visualize spotlight,
each framed with architectural corner brackets, IBM Plex Serif typography, and
tabular JetBrains Mono telemetry facts.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

import atelier_theme as th
import typecraft as tc

W, H = th.W_HALF, 252
MAX_FACTS = 3
FACT_Y = (158, 181, 204)


def render(flag: dict, number: int) -> str:
    tag = str(flag.get("tag") or "flagship").upper()
    num_str = f"{number:02d}"
    title = str(flag["title"])
    dek = str(flag.get("dek") or "")
    facts = (flag.get("facts") or [])[:MAX_FACTS]
    link_label = str(flag.get("link_label") or "explore ↗").upper()
    has_link = bool(flag.get("url") or flag.get("poster"))
    badge = str(flag.get("badge") or "")

    title_size = 28
    if tc.measure_text("serif-medium", title, title_size) > 350:
        title_size = 24

    dek_lines = tc.wrap_text("serif-italic", dek, 13.5, max_width=362, max_lines=2)

    font_usage = {
        "serif": [str(v) for _, v in facts],
        "serif-medium": [title],
        "serif-italic": dek_lines,
        "mono": [tag, num_str, badge, link_label, *(str(k).upper() for k, _ in facts)],
    }
    font_css = tc.font_face_css(font_usage)

    extra_css = (
        f".f-tag {{ font-family: {th.FONT_MONO}; font-size: 8.5px; letter-spacing: 1.4px; fill: {th.GOLD}; }}"
        f".f-num {{ font-family: {th.FONT_MONO}; font-size: 9px; letter-spacing: 1.2px; fill: {th.INK_3}; }}"
        f".f-title {{ font-family: {th.FONT_SERIF}; font-weight: 500; font-size: {title_size}px; fill: {th.INK}; }}"
        f".f-dek {{ font-family: {th.FONT_SERIF}; font-style: italic; font-size: 13.5px; fill: {th.INK_2}; }}"
        f".f-k {{ font-family: {th.FONT_MONO}; font-size: 8.5px; letter-spacing: 1.1px; fill: {th.INK_3}; }}"
        f".f-v {{ font-family: {th.FONT_SERIF}; font-size: 12px; fill: {th.INK}; }}"
        f".f-link {{ font-family: {th.FONT_MONO}; font-size: 9px; letter-spacing: 1.3px; fill: {th.GOLD_BRIGHT if has_link else th.INK_3}; }}"
    )

    parts = th.plate_shell(
        W, H, left_rail="", right_rail="", font_css=font_css, extra_css=extra_css,
        grid=True, pad=24,
    )

    # Top metadata rail
    parts.append(f'<text x="24" y="34" class="f-tag">{escape(tag)}</text>')
    parts.append(f'<text x="{W - 24}" y="34" text-anchor="end" class="f-num">{num_str}</text>')
    parts.append(f'<line x1="24" y1="45" x2="{W - 24}" y2="45" stroke="{th.RULE}" stroke-width="0.9"/>')

    # Title + optional ◇ philosophy marker
    parts.append(f'<text x="24" y="84" class="f-title">{escape(title)}</text>')
    if badge:
        parts.append(
            f'<text x="{W - 24}" y="82" text-anchor="end" class="f-tag" fill="{th.ARC}">{escape(badge)}</text>'
        )

    for li, line in enumerate(dek_lines):
        parts.append(f'<text x="24" y="{107 + li * 17}" class="f-dek">{escape(line)}</text>')

    parts.append(f'<line x1="24" y1="136" x2="{W - 24}" y2="136" stroke="{th.RULE_MID}" stroke-width="0.9"/>')

    for (k, v), y in zip(facts, FACT_Y):
        parts.append(
            f'<text x="24" y="{y}" class="f-k">{escape(str(k).upper())}</text>'
            f'<text x="108" y="{y}" class="f-v">{escape(str(v))}</text>'
        )

    parts.append(
        f'<text x="{W - 24}" y="232" text-anchor="end" class="f-link">{escape(link_label)}</text>'
    )
    parts.append("</svg>\n")
    return th.check_budget(f"flagship-{flag['key']}.svg", "\n".join(parts))


def alt_text(flag: dict) -> str:
    facts = ", ".join(f"{k} {v}" for k, v in (flag.get("facts") or []))
    return f'{flag["title"]}: {flag["dek"]} {facts}.'
