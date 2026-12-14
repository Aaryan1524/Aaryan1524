"""assets/craft-curiosity.svg -- Plate 04: Storytelling Diptych (Mastered vs Exploring).

Answers two questions in a single glance:
  Left  -- What Aaryan is genuinely great at (backed by production systems).
  Right -- What Aaryan has been curious about & exploring lately (studio notes).
"""

from __future__ import annotations

from xml.sax.saxutils import escape

import atelier_theme as th
import typecraft as tc

W, H = th.W, 430


def render(craft_cfg: dict) -> str:
    left_rail = "PLATE 04 // CRAFT & CURIOSITY"
    right_rail = "WHAT I'M GREAT AT · WHAT I'M EXPLORING"

    mastered_items = craft_cfg.get("mastered") or []
    exploring_items = craft_cfg.get("exploring") or []

    left_ballet = "Mastered"
    right_ballet = "Exploring"
    left_sub = "04A // PROVEN IN PRODUCTION"
    right_sub = "04B // STUDIO NOTES · LATE 2026"

    # Pre-wrap every description with real IBM Plex Serif metrics so nothing clips
    col_inner_w = 344
    m_wrapped = [
        (it["title"], tc.wrap_text("serif", it["body"], 11.8, col_inner_w, max_lines=3), it.get("proof", ""))
        for it in mastered_items[:3]
    ]
    e_wrapped = [
        (it["title"], tc.wrap_text("serif", it["body"], 11.8, col_inner_w, max_lines=3), it.get("proof", ""))
        for it in exploring_items[:3]
    ]

    font_usage = {
        "ballet": [left_ballet, right_ballet],
        "serif": [
            *(line for _, lines, _ in m_wrapped for line in lines),
            *(line for _, lines, _ in e_wrapped for line in lines),
        ],
        "serif-medium": [*(t for t, _, _ in m_wrapped), *(t for t, _, _ in e_wrapped)],
        "serif-italic": [*(p for _, _, p in m_wrapped), *(p for _, _, p in e_wrapped)],
        "mono": [left_rail, right_rail, left_sub, right_sub, "01", "02", "03", "◇"],
    }
    font_css = tc.font_face_css(font_usage)

    extra_css = (
        f".sub-kicker {{ font-family: {th.FONT_MONO}; font-size: 8.5px; letter-spacing: 1.5px; fill: {th.GOLD}; }}"
        f".idx-num {{ font-family: {th.FONT_MONO}; font-size: 9px; fill: {th.GOLD_SOFT}; }}"
        f".item-t {{ font-family: {th.FONT_SERIF}; font-weight: 500; font-size: 14px; fill: {th.INK}; }}"
        f".item-b {{ font-family: {th.FONT_SERIF}; font-size: 11.8px; fill: {th.INK_2}; }}"
        f".item-p {{ font-family: {th.FONT_SERIF}; font-style: italic; font-size: 10.8px; fill: {th.INK_3}; }}"
    )

    parts = th.plate_shell(W, H, left_rail, right_rail, font_css, extra_css=extra_css)

    # Center architectural divider spine with ◇ philosophy emblem
    mid = W / 2.0
    parts.append(
        f'<line x1="{mid:.0f}" y1="62" x2="{mid:.0f}" y2="228" stroke="{th.RULE_MID}" stroke-width="1"/>'
        f'<text x="{mid:.0f}" y="242" text-anchor="middle" class="mono" font-size="11" fill="{th.GOLD}">◇</text>'
        f'<line x1="{mid:.0f}" y1="252" x2="{mid:.0f}" y2="404" stroke="{th.RULE_MID}" stroke-width="1"/>'
    )

    def _draw_col(x0: float, ballet_word: str, kicker: str,
                  items: list[tuple[str, list[str], str]], accent: str) -> None:
        parts.append(f'<text x="{x0:.0f}" y="68" class="sub-kicker" fill="{accent}">{escape(kicker)}</text>')
        parts.append(f'<text x="{x0:.0f}" y="122" class="ballet" font-size="42" fill="{th.INK}">{escape(ballet_word)}</text>')
        parts.append(
            f'<line x1="{x0:.0f}" y1="154" x2="{x0 + 360:.0f}" y2="154" stroke="{th.RULE}" stroke-width="1"/>'
        )
        y_cursor = 178
        for i, (title, lines, proof) in enumerate(items, start=1):
            parts.append(f'<text x="{x0:.0f}" y="{y_cursor}" class="idx-num" fill="{accent}">{i:02d}</text>')
            parts.append(f'<text x="{x0 + 22:.0f}" y="{y_cursor}" class="item-t">{escape(title)}</text>')
            for li, line in enumerate(lines):
                parts.append(
                    f'<text x="{x0 + 22:.0f}" y="{y_cursor + 18 + li * 16.5:.1f}" class="item-b">{escape(line)}</text>'
                )
            if proof:
                py = y_cursor + 18 + len(lines) * 16.5 + 2
                parts.append(
                    f'<text x="{x0 + 22:.0f}" y="{py:.1f}" class="item-p">{escape(proof)}</text>'
                )
            y_cursor += 80

    _draw_col(36, left_ballet, left_sub, m_wrapped, th.GOLD)
    _draw_col(444, right_ballet, right_sub, e_wrapped, th.ARC)

    parts.append("</svg>\n")
    return th.check_budget("craft-curiosity.svg", "\n".join(parts))


def alt_text(craft_cfg: dict) -> str:
    m = ", ".join(it["title"] for it in (craft_cfg.get("mastered") or []))
    e = ", ".join(it["title"] for it in (craft_cfg.get("exploring") or []))
    return f"Craft & Curiosity — Mastered: {m}. Currently exploring: {e}."
