"""assets/rows/<slug>.svg -- Atelier HUD open-source catalog row (840 x 56)."""

from __future__ import annotations

import re
from xml.sax.saxutils import escape

import atelier_theme as th
import typecraft as tc

W, H = th.W, 56
ROW_BUDGET = 60 * 1024


def slug(title: str) -> str:
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", title.lower())).strip("-")


def _age_label(age_days: int | None) -> str:
    if age_days is None:
        return ""
    if age_days <= 0:
        return "TODAY"
    if age_days == 1:
        return "1D AGO"
    if age_days < 30:
        return f"{age_days}D AGO"
    months = age_days // 30
    return f"{months}MO AGO"


def render(title: str, line: str, meta: dict, declared_layers: set[str] | None = None) -> str:
    stars = int(meta.get("stars") or 0)
    lang = meta.get("language") or ""
    age = _age_label(meta.get("age_days"))

    right_bits = []
    if stars > 0:
        right_bits.append((f"★ {stars:,}", th.GOLD_BRIGHT))
    if lang:
        right_bits.append((lang.upper(), th.INK_2))
    if age:
        right_bits.append((age, th.INK_3))

    # Measure right telemetry strip so description never overlaps it
    right_w = sum(tc.measure_text("mono", txt, 9.5, 1.0) + 18 for txt, _ in right_bits)
    desc_max_w = max(220.0, W - 48 - right_w - 28)
    desc_lines = tc.wrap_text("serif", line, 11.5, max_width=desc_max_w, max_lines=1)
    desc = desc_lines[0] if desc_lines else ""

    font_usage = {
        "serif": [desc],
        "serif-medium": [title],
        "mono": [*(txt for txt, _ in right_bits), "↗"],
    }
    font_css = tc.font_face_css(font_usage)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">',
        "<defs><style>",
        font_css,
        f".r-title {{ font-family: {th.FONT_SERIF}; font-weight: 500; font-size: 14px; fill: {th.INK}; }}",
        f".r-desc {{ font-family: {th.FONT_SERIF}; font-size: 11.5px; fill: {th.INK_2}; }}",
        f".r-meta {{ font-family: {th.FONT_MONO}; font-size: 9.5px; letter-spacing: 1px; }}",
        "</style></defs>",
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" '
        f'fill="{th.BG_CARD}" stroke="{th.BORDER}" stroke-width="1"/>',
        f'<rect x="0.5" y="12" width="2.5" height="32" rx="1" fill="{th.GOLD if stars >= 10 else th.RULE_MID}"/>',
        f'<text x="24" y="25" class="r-title">{escape(title)}</text>',
        f'<text x="24" y="43" class="r-desc">{escape(desc)}</text>',
    ]

    # Right-aligned telemetry pills + subtle arrow
    rx = float(W - 24)
    parts.append(f'<text x="{rx:.1f}" y="31.5" text-anchor="end" class="r-meta" fill="{th.GOLD_SOFT}">↗</text>')
    rx -= 20.0
    for txt, col in reversed(right_bits):
        tw = tc.measure_text("mono", txt, 9.5, 1.0) + 16
        rx -= tw
        stroke = th.GOLD_DIM if col == th.GOLD_BRIGHT else th.RULE_MID
        parts.append(
            f'<rect x="{rx:.1f}" y="17" width="{tw:.1f}" height="22" rx="11" '
            f'fill="{th.BG_WELL}" stroke="{stroke}" stroke-width="0.9"/>'
            f'<text x="{rx + tw / 2:.1f}" y="31" text-anchor="middle" class="r-meta" fill="{col}">{escape(txt)}</text>'
        )
        rx -= 8.0

    parts.append("</svg>\n")
    return th.check_budget(f"row-{slug(title)}.svg", "\n".join(parts), limit=ROW_BUDGET)


def alt_text(title: str, line: str, meta: dict) -> str:
    bits = [title]
    if line:
        bits.append(line)
    if meta.get("stars"):
        bits.append(f"{meta['stars']:,} stars")
    if meta.get("language"):
        bits.append(meta["language"])
    return " — ".join(bits[:2]) + (" · " + " · ".join(bits[2:]) if len(bits) > 2 else "") + "."
