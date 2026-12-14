"""Shared Atelier HUD design tokens and architectural SVG frame primitives.

Every plate shares one coordinate system (W = 840 full-width, W_HALF = 414 paired),
one obsidian-and-tungsten-gold palette, and consistent architectural registration
marks so the entire GitHub README reads like one cohesive art-directed monograph.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

# Master dimensions (matches GitHub's ~896px README column cleanly at 100%)
W = 840
W_HALF = 414
PAD_X = 36

# Palette: Obsidian & Tungsten Gold (Stark Blueprint meets Fine Calligraphy)
BG_OUTER = "#0c0c0f"
BG_CARD = "#121217"
BG_WELL = "#08080b"
BORDER = "#24232c"
RULE = "#1d1c24"
RULE_MID = "#2f2d38"

GOLD = "#d9a05b"
GOLD_BRIGHT = "#f2c98a"
GOLD_SOFT = "#a47a46"
GOLD_DIM = "#4a3924"

ARC = "#7eb8da"
ARC_DIM = "#2b4658"
CRIMSON = "#cf5c54"

INK = "#f1ece0"
INK_2 = "#b5ae9f"
INK_3 = "#777269"
INK_4 = "#4c4944"

FONT_BALLET = "'Ballet', Georgia, cursive"
FONT_SERIF = "'IBM Plex Serif', Georgia, serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, monospace"

BUDGET = 220 * 1024  # Keep every plate fast and crisp on GitHub


def corner_brackets(x: float, y: float, w: float, h: float,
                    size: float = 9, color: str = GOLD, opacity: float = 0.55) -> str:
    """Four crisp L-shaped architectural registration marks inside a bounding box."""
    x2 = x + w
    y2 = y + h
    s = size
    d = (
        f"M {x} {y + s} L {x} {y} L {x + s} {y} "
        f"M {x2 - s} {y} L {x2} {y} L {x2} {y + s} "
        f"M {x} {y2 - s} L {x} {y2} L {x + s} {y2} "
        f"M {x2 - s} {y2} L {x2} {y2} L {x2} {y2 - s}"
    )
    return (
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1" '
        f'stroke-opacity="{opacity}" stroke-linecap="square"/>'
    )


def hud_grid_defs(grid_id: str = "hudGrid") -> str:
    """Subtle architectural blueprint micro-grid + warm top radial sheen."""
    return (
        f'<pattern id="{grid_id}" width="28" height="28" patternUnits="userSpaceOnUse">'
        f'<path d="M 28 0 L 0 0 0 28" fill="none" stroke="#ffffff" stroke-opacity="0.022" stroke-width="0.6"/>'
        f'</pattern>'
        '<radialGradient id="topSheen" cx="22%" cy="0%" r="70%">'
        '<stop offset="0%" stop-color="#d9a05b" stop-opacity="0.09"/>'
        '<stop offset="55%" stop-color="#7eb8da" stop-opacity="0.02"/>'
        '<stop offset="100%" stop-color="#0c0c0f" stop-opacity="0"/>'
        '</radialGradient>'
    )


def plate_shell(w: int, h: int, left_rail: str, right_rail: str,
                font_css: str, extra_defs: str = "", extra_css: str = "",
                grid: bool = True, pad: int = PAD_X,
                rail_y: int = 28, top_rule_y: int = 44) -> list[str]:
    """Open an SVG plate with consistent outer obsidian frame, grid, brackets, and HUD rail."""
    grid_id = f"hudGrid_{w}_{h}"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img">',
        "<defs>",
        hud_grid_defs(grid_id),
        extra_defs,
        "<style>",
        font_css,
        f".rail {{ font-family: {FONT_MONO}; font-size: 9.5px; letter-spacing: 1.5px; fill: {INK_3}; }}",
        f".rail-gold {{ font-family: {FONT_MONO}; font-size: 9.5px; letter-spacing: 1.5px; fill: {GOLD}; }}",
        f".ballet {{ font-family: {FONT_BALLET}; font-weight: 400; fill: {INK}; }}",
        f".serif {{ font-family: {FONT_SERIF}; font-weight: 400; fill: {INK}; }}",
        f".serif-med {{ font-family: {FONT_SERIF}; font-weight: 500; fill: {INK}; }}",
        f".serif-semi {{ font-family: {FONT_SERIF}; font-weight: 600; fill: {INK}; }}",
        f".serif-it {{ font-family: {FONT_SERIF}; font-style: italic; font-weight: 400; fill: {INK_2}; }}",
        f".mono {{ font-family: {FONT_MONO}; font-weight: 400; fill: {INK_2}; }}",
        f".mono-med {{ font-family: {FONT_MONO}; font-weight: 500; fill: {INK}; }}",
        extra_css,
        "</style>",
        "</defs>",
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{BG_OUTER}" stroke="{BORDER}" stroke-width="1"/>',
    ]
    if grid:
        parts.append(f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13.5" fill="url(#{grid_id})"/>')
    parts.append(f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13.5" fill="url(#topSheen)"/>')
    parts.append(corner_brackets(14, 14, w - 28, h - 28, size=8, color=GOLD, opacity=0.45))

    if left_rail or right_rail:
        if left_rail:
            parts.append(f'<text x="{pad}" y="{rail_y}" class="rail">{escape(left_rail)}</text>')
        if right_rail:
            parts.append(
                f'<text x="{w - pad}" y="{rail_y}" text-anchor="end" class="rail">{escape(right_rail)}</text>'
            )
        parts.append(
            f'<line x1="{pad}" y1="{top_rule_y}" x2="{w - pad}" y2="{top_rule_y}" '
            f'stroke="{RULE}" stroke-width="1"/>'
        )
    return parts


def check_budget(name: str, svg: str, limit: int = BUDGET) -> str:
    size = len(svg.encode("utf-8"))
    if size > limit:
        raise SystemExit(f"{name} is {size // 1024} KB, over the {limit // 1024} KB budget.")
    return svg
