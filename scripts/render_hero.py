"""assets/hero-text.svg -- Transparent, unboxed editorial hero typography.

Pairs stepped Ballet calligraphy with sharp, zero-fluff IBM Plex Serif copy
and bare JetBrains Mono metrics, sitting directly beside the Alla Prima
impasto oil painting of Iron Man on GitHub Dark & Light mode.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

import atelier_theme as th
import typecraft as tc

W, H = 520, 412


def render(ledger: dict, version: str, theme: str | None = None) -> str:
    acc = ledger.get("account", {})
    vis = ledger.get("visualize", {})
    contrib = ledger.get("contributions", {})

    vis_stars = int(vis.get("stars", 2012))
    vis_forks = int(vis.get("forks", 228))
    vis_age = int(vis.get("age_days", 33))
    total_contrib = int(contrib.get("total", 2420))
    fs_ratio = (vis_forks / vis_stars * 100.0) if vis_stars else 0.0

    role = "ENGINEER  ·  RESEARCHER  ·  ARTIST"
    first = "Aaryan"
    last = "Gajula"
    line1 = "Building agent tooling, visual compilers, and graph systems."
    line2 = "Creator of Visualize · Founder, REZT · Co-founder, Te Vārtā · FIU CS '27"
    footnote = f"r = L sin²θ  ·  Miami, FL  ·  {version}"

    stats = [
        (f"{vis_stars:,} ★", f"Visualize ({vis_age}d)"),
        (f"{total_contrib:,}", "commits / yr"),
        (f"{vis_forks:,}", f"forks · {fs_ratio:.1f}% F/S"),
        ("1st", "Cal Hacks · MSFT"),
    ]

    font_css = tc.font_face_css({
        "ballet": [first, last],
        "serif": [line1, *(s[1] for s in stats)],
        "serif-italic": [line2],
        "mono": [role, footnote],
        "mono-medium": [*(s[0] for s in stats)],
    })

    extra_css = (
        f".role {{ font-family: {th.FONT_MONO}; font-size: 9.5px; letter-spacing: 1.8px; fill: var(--muted); }}"
        f".name {{ font-family: {th.FONT_BALLET}; font-size: 74px; fill: var(--ink); }}"
        f".thesis {{ font-family: {th.FONT_SERIF}; font-size: 16.5px; fill: var(--ink); }}"
        f".sub {{ font-family: {th.FONT_SERIF}; font-style: italic; font-size: 13px; fill: var(--ink2); }}"
        f".num {{ font-family: {th.FONT_MONO}; font-size: 15.5px; font-weight: 500; fill: var(--ink); }}"
        f".num-gold {{ font-family: {th.FONT_MONO}; font-size: 15.5px; font-weight: 500; fill: var(--gold); }}"
        f".lbl {{ font-family: {th.FONT_SERIF}; font-size: 11px; fill: var(--muted); }}"
        f".foot {{ font-family: {th.FONT_MONO}; font-size: 8.8px; letter-spacing: 1px; fill: var(--faint); }}"
    )

    parts = th.open_svg(W, H, font_css, extra_css=extra_css, theme=theme)
    parts += [
        '<circle cx="7" cy="24.5" r="3" fill="var(--crimson)"/>',
        f'<text x="18" y="28" class="role">{escape(role)}</text>',
        f'<text x="2" y="114" class="name">{escape(first)}</text>',
        f'<text x="148" y="192" class="name">{escape(last)}</text>',
        f'<text x="4" y="260" class="thesis">{escape(line1)}</text>',
        f'<text x="4" y="286" class="sub">{escape(line2)}</text>',
        '<line x1="4" y1="318" x2="500" y2="318" stroke="var(--rule)" stroke-width="1"/>',
        '<line x1="4" y1="318" x2="54" y2="318" stroke="var(--crimson)" stroke-width="1.5"/>',
    ]

    col_x = [4, 146, 260, 384]
    for (val, lbl), x in zip(stats, col_x):
        cls = "num-gold" if "★" in val else "num"
        parts.append(f'<text x="{x}" y="350" class="{cls}">{escape(val)}</text>')
        parts.append(f'<text x="{x}" y="369" class="lbl">{escape(lbl)}</text>')

    parts.append(f'<text x="4" y="400" class="foot">{escape(footnote)}</text>')
    parts.append("</svg>\n")
    return th.check_budget("hero-text.svg", "\n".join(parts))


def alt_text(ledger: dict) -> str:
    vis = ledger.get("visualize", {})
    contrib = ledger.get("contributions", {})
    return (
        f"Aaryan Gajula — Engineer, Researcher, Artist. "
        f"Building agent tooling, visual compilers, and graph systems. "
        f"Visualize: {vis.get('stars', 2012):,} stars and {vis.get('forks', 228):,} forks; "
        f"{contrib.get('total', 2420):,} contributions in the last year; "
        f"1st place Microsoft track at Cal Hacks 13.0."
    )
