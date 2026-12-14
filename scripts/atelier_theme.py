"""Shared minimal editorial palette & typography tokens (transparent, unboxed).

Derived directly from Aaryan's Alla Prima oil-painted Iron Man:
  - Warm Ivory / Deep Obsidian ink
  - Stark Gold (headline metrics, splines, subtle mathematical constructions)
  - Suit Crimson (used sparingly: live dot, peak extremum, hairline ticks)
  - Arc Glow (reserved for the Arc Reactor & active 'Now' node)

Every SVG canvas is 100% transparent (no outer boxes, no borders, no HUD frames)
and adapts cleanly between GitHub Dark (#0d1117) and GitHub Light (#ffffff) via
CSS prefers-color-scheme (with optional theme override for static previews).
"""

from __future__ import annotations

W = 840

# Dark mode (GitHub #0d1117)
DARK = {
    "ink": "#f3f0e9",
    "ink2": "#b7b3aa",
    "muted": "#7d7a73",
    "faint": "#4d4b46",
    "gold": "#eab963",
    "gold_dim": "rgba(234, 185, 99, 0.28)",
    "crimson": "#e03a4b",
    "arc": "#8ee6ff",
    "rule": "rgba(255, 255, 255, 0.11)",
    "rule_soft": "rgba(255, 255, 255, 0.06)",
    "well": "rgba(255, 255, 255, 0.025)",
}

# Light mode (GitHub #ffffff)
LIGHT = {
    "ink": "#161614",
    "ink2": "#4a4843",
    "muted": "#706d65",
    "faint": "#a39f96",
    "gold": "#a67924",
    "gold_dim": "rgba(166, 121, 36, 0.24)",
    "crimson": "#c42838",
    "arc": "#2388b0",
    "rule": "rgba(0, 0, 0, 0.11)",
    "rule_soft": "rgba(0, 0, 0, 0.06)",
    "well": "rgba(0, 0, 0, 0.025)",
}

FONT_BALLET = "'Ballet', Georgia, cursive"
FONT_SERIF = "'IBM Plex Serif', Georgia, serif"
FONT_MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, monospace"

BUDGET = 180 * 1024


def theme_css(theme: str | None = None) -> str:
    """Emit CSS custom-property rules for adaptive dark/light or forced preview mode."""
    base = LIGHT if theme == "light" else DARK
    lines = [":root {"]
    for k, v in base.items():
        lines.append(f"  --{k.replace('_', '-')}: {v};")
    lines.append("}")
    if theme is None:
        lines.append("@media (prefers-color-scheme: light) { :root {")
        for k, v in LIGHT.items():
            lines.append(f"  --{k.replace('_', '-')}: {v};")
        lines.append("}}")
    return "\n".join(lines)


def open_svg(w: int, h: int, font_css: str, extra_css: str = "",
             extra_defs: str = "", theme: str | None = None) -> list[str]:
    """Open a clean, 100% transparent SVG with embedded WOFF2 fonts and adaptive ink."""
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
        "<defs>",
        extra_defs,
        "<style>",
        theme_css(theme),
        font_css,
        f".ballet {{ font-family: {FONT_BALLET}; font-weight: 400; fill: var(--ink); }}",
        f".serif {{ font-family: {FONT_SERIF}; font-weight: 400; fill: var(--ink); }}",
        f".serif-med {{ font-family: {FONT_SERIF}; font-weight: 500; fill: var(--ink); }}",
        f".serif-it {{ font-family: {FONT_SERIF}; font-style: italic; font-weight: 400; fill: var(--ink2); }}",
        f".mono {{ font-family: {FONT_MONO}; font-weight: 400; fill: var(--muted); }}",
        f".mono-med {{ font-family: {FONT_MONO}; font-weight: 500; fill: var(--ink); }}",
        f".ink {{ fill: var(--ink); }} .ink2 {{ fill: var(--ink2); }} .muted {{ fill: var(--muted); }}",
        f".gold {{ fill: var(--gold); }} .crimson {{ fill: var(--crimson); }} .arc {{ fill: var(--arc); }}",
        extra_css,
        "</style>",
        "</defs>",
    ]


def check_budget(name: str, svg: str, limit: int = BUDGET) -> str:
    size = len(svg.encode("utf-8"))
    if size > limit:
        raise SystemExit(f"{name} is {size // 1024} KB, over the {limit // 1024} KB budget.")
    return svg
