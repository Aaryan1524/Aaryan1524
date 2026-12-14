"""assets/divider-<key>.svg -- Compact Ballet + HUD chapter divider ribbons (840 x 52)."""

from __future__ import annotations

from xml.sax.saxutils import escape

import atelier_theme as th
import typecraft as tc

W, H = th.W, 68


def render(key: str, code: str, title: str, right_note: str) -> str:
    font_usage = {
        "ballet": title,
        "mono": [code, right_note],
    }
    font_css = tc.font_face_css(font_usage)
    code_w = tc.measure_text("mono", code, 9, 1.5)
    title_x = 22 + code_w + 18
    tw = tc.measure_text("ballet", title, 34)
    line_start = min(580.0, title_x + tw + 30)
    line_end = W - 22 - tc.measure_text("mono", right_note, 9, 1.4) - 18

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">',
        "<defs><style>",
        font_css,
        f".d-code {{ font-family: {th.FONT_MONO}; font-size: 9px; letter-spacing: 1.5px; fill: {th.GOLD}; }}",
        f".d-title {{ font-family: {th.FONT_BALLET}; font-size: 34px; fill: {th.INK}; }}",
        f".d-note {{ font-family: {th.FONT_MONO}; font-size: 9px; letter-spacing: 1.4px; fill: {th.INK_3}; }}",
        "</style></defs>",
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="{th.BG_OUTER}" stroke="{th.BORDER}" stroke-width="1"/>',
        f'<text x="22" y="38" class="d-code">{escape(code)}</text>',
        f'<text x="{title_x:.1f}" y="44" class="d-title">{escape(title)}</text>',
    ]
    if line_end > line_start + 24:
        parts.append(
            f'<line x1="{line_start:.1f}" y1="35" x2="{line_end:.1f}" y2="35" '
            f'stroke="{th.RULE_MID}" stroke-width="1"/>'
        )
    parts.append(
        f'<text x="{W - 22}" y="38" text-anchor="end" class="d-note">{escape(right_note)}</text>'
    )
    parts.append("</svg>\n")
    return th.check_budget(f"divider-{key}.svg", "\n".join(parts), limit=60 * 1024)
