"""assets/spotlight-visualize.svg -- Plate 03: Flagship Breakout Spotlight (Visualize).

Full-width clickable plate dedicated to Aaryan1524/Visualize (2,000+ stars),
pairing Ballet calligraphy and IBM Plex Serif narrative on the left with a clean
animated blueprint schematic of Visualize's 2-Engine Studio architecture on the right.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

import atelier_theme as th
import typecraft as tc

W, H = th.W, 316


def render(ledger: dict) -> str:
    vis = ledger.get("visualize", {})
    stars = int(vis.get("stars", 2012))
    forks = int(vis.get("forks", 228))
    vel = float(vis.get("stars_per_day", 61.0))
    age = int(vis.get("age_days", 33))

    left_rail = "PLATE 03 // FLAGSHIP BREAKOUT · AGENT SKILL"
    right_rail = f"{stars:,} ★ · {forks:,} FORKS · {age} DAYS LIVE"

    title_ballet = "Visualize"
    subtitle = "One-line prompt → interactive 3D/2D visual explanation."
    body = (
        "An open-source Agent Skill that turns any concept into a standalone, "
        "offline interactive model — checked by dual visual-QA verifiers, "
        "narrated by Kokoro voice, with predict-then-practise checks."
    )
    body_lines = tc.wrap_text("serif", body, 12.5, max_width=408, max_lines=4)

    chips = [
        f"{stars:,} ★",
        f"{vel:.0f} ★/day",
        "Claude Code · Codex · Antigravity",
    ]
    cta = "GITHUB.COM/AARYAN1524/VISUALIZE ↗"

    # Blueprint schematic labels (right well)
    diag_hdr = "2-ENGINE STUDIO ARCHITECTURE"
    node_prompt = "ONE-LINE REQUEST"
    node_router = "DETERMINISTIC ROUTER"
    node_eng_a = "ENGINE A · 3D CAD"
    node_eng_a_sub = "Three.js matte-clay"
    node_eng_c = "ENGINE C · 2D STUDIO"
    node_eng_c_sub = "Tactile rails & springs"
    node_qa = "DUAL QA + KOKORO VOICE"
    node_out = "OFFLINE INTERACTIVE ARTIFACT"

    font_usage = {
        "ballet": title_ballet,
        "serif": [*body_lines, node_eng_a_sub, node_eng_c_sub],
        "serif-italic": [subtitle],
        "mono": [
            left_rail, right_rail, *chips, cta, diag_hdr,
            node_prompt, node_router, node_eng_a, node_eng_c, node_qa, node_out,
        ],
        "mono-medium": [chips[0], chips[1], node_out],
    }
    font_css = tc.font_face_css(font_usage)

    extra_css = (
        f".chip-txt {{ font-family: {th.FONT_MONO}; font-size: 9.5px; fill: {th.INK}; }}"
        f".diag-hdr {{ font-family: {th.FONT_MONO}; font-size: 8.5px; letter-spacing: 1.4px; fill: {th.GOLD}; }}"
        f".node-t {{ font-family: {th.FONT_MONO}; font-size: 8.5px; letter-spacing: 0.9px; fill: {th.INK}; }}"
        f".node-s {{ font-family: {th.FONT_SERIF}; font-size: 9.5px; fill: {th.INK_2}; }}"
    )

    parts = th.plate_shell(W, H, left_rail, right_rail, font_css, extra_css=extra_css)

    # LEFT EDITORIAL COLUMN (x = 36 .. 456)
    parts.append(
        f'<text x="36" y="102" class="ballet" font-size="58" fill="{th.GOLD_BRIGHT}">{escape(title_ballet)}</text>'
    )
    parts.append(
        f'<text x="36" y="146" class="serif-it" font-size="14" fill="{th.INK}">{escape(subtitle)}</text>'
    )
    for i, line in enumerate(body_lines):
        parts.append(
            f'<text x="36" y="{173 + i * 19}" class="serif" font-size="12.5" fill="{th.INK_2}">{escape(line)}</text>'
        )

    # Metric & compatibility pills (y = 248)
    cx = 36.0
    for idx, ch in enumerate(chips):
        pw = tc.measure_text("mono", ch, 9.5) + 20
        stroke = th.GOLD_DIM if idx < 2 else th.RULE_MID
        fill_txt = th.GOLD_BRIGHT if idx == 0 else th.INK
        parts.append(
            f'<rect x="{cx:.1f}" y="242" width="{pw:.1f}" height="24" rx="12" '
            f'fill="{th.BG_CARD}" stroke="{stroke}" stroke-width="1"/>'
            f'<text x="{cx + pw / 2:.1f}" y="257.5" text-anchor="middle" class="chip-txt" fill="{fill_txt}">{escape(ch)}</text>'
        )
        cx += pw + 8

    # Action link cue at bottom left
    parts.append(
        f'<text x="36" y="293" class="rail-gold" letter-spacing="1.4">{escape(cta)}</text>'
    )

    # RIGHT ARCHITECTURAL SCHEMATIC WELL (x = 472 .. 804, y = 62 .. 294)
    wx, wy, ww, wh = 472, 62, 332, 232
    parts.append(
        f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="10" '
        f'fill="{th.BG_WELL}" stroke="{th.RULE_MID}" stroke-width="1"/>'
        f'<text x="{wx + 16}" y="{wy + 20}" class="diag-hdr">{escape(diag_hdr)}</text>'
        f'<line x1="{wx + 16}" y1="{wy + 28}" x2="{wx + ww - 16}" y2="{wy + 28}" stroke="{th.RULE}" stroke-width="0.8"/>'
    )

    mid = wx + ww / 2.0  # 638

    # Node 1: One-Line Request (y = 102)
    parts.append(
        f'<rect x="{mid - 84:.1f}" y="100" width="168" height="24" rx="5" fill="{th.BG_CARD}" stroke="{th.RULE_MID}" stroke-width="0.9"/>'
        f'<text x="{mid:.1f}" y="115.5" text-anchor="middle" class="node-t">{escape(node_prompt)}</text>'
    )
    # Connector 1 -> 2
    parts.append(f'<line x1="{mid:.1f}" y1="124" x2="{mid:.1f}" y2="138" stroke="{th.GOLD_SOFT}" stroke-width="1"/>')

    # Node 2: Deterministic Router (y = 138)
    parts.append(
        f'<rect x="{mid - 96:.1f}" y="138" width="192" height="24" rx="5" fill="{th.BG_CARD}" stroke="{th.GOLD_DIM}" stroke-width="1"/>'
        f'<text x="{mid:.1f}" y="153.5" text-anchor="middle" class="node-t" fill="{th.GOLD_BRIGHT}">{escape(node_router)}</text>'
    )

    # Branching lines to Engine A (left) and Engine C (right)
    left_c = wx + 86.0
    right_c = wx + ww - 86.0
    parts.append(
        f'<path d="M {mid:.1f} 162 L {mid:.1f} 171 L {left_c:.1f} 171 L {left_c:.1f} 180" fill="none" stroke="{th.GOLD_SOFT}" stroke-width="0.9"/>'
        f'<path d="M {mid:.1f} 162 L {mid:.1f} 171 L {right_c:.1f} 171 L {right_c:.1f} 180" fill="none" stroke="{th.ARC_DIM}" stroke-width="0.9"/>'
    )

    # Engine A & Engine C side-by-side boxes (y = 180 .. 218)
    parts.append(
        f'<rect x="{wx + 16}" y="180" width="140" height="38" rx="6" fill="{th.BG_CARD}" stroke="{th.GOLD_DIM}" stroke-width="0.9"/>'
        f'<text x="{left_c:.1f}" y="196" text-anchor="middle" class="node-t" fill="{th.GOLD}">{escape(node_eng_a)}</text>'
        f'<text x="{left_c:.1f}" y="210" text-anchor="middle" class="node-s">{escape(node_eng_a_sub)}</text>'
    )
    parts.append(
        f'<rect x="{wx + ww - 156}" y="180" width="140" height="38" rx="6" fill="{th.BG_CARD}" stroke="{th.ARC_DIM}" stroke-width="0.9"/>'
        f'<text x="{right_c:.1f}" y="196" text-anchor="middle" class="node-t" fill="{th.ARC}">{escape(node_eng_c)}</text>'
        f'<text x="{right_c:.1f}" y="210" text-anchor="middle" class="node-s">{escape(node_eng_c_sub)}</text>'
    )

    # Re-converge lines to QA & Output
    parts.append(
        f'<path d="M {left_c:.1f} 218 L {left_c:.1f} 227 L {mid:.1f} 227 L {mid:.1f} 234" fill="none" stroke="{th.GOLD_SOFT}" stroke-width="0.9"/>'
        f'<path d="M {right_c:.1f} 218 L {right_c:.1f} 227 L {mid:.1f} 227 L {mid:.1f} 234" fill="none" stroke="{th.ARC_DIM}" stroke-width="0.9"/>'
    )

    # Node 4: Dual QA + Voice (y = 234)
    parts.append(
        f'<rect x="{mid - 104:.1f}" y="234" width="208" height="22" rx="5" fill="{th.BG_CARD}" stroke="{th.RULE_MID}" stroke-width="0.9"/>'
        f'<text x="{mid:.1f}" y="248.5" text-anchor="middle" class="node-t">{escape(node_qa)}</text>'
    )
    parts.append(f'<line x1="{mid:.1f}" y1="256" x2="{mid:.1f}" y2="264" stroke="{th.GOLD}" stroke-width="1"/>')

    # Node 5: Offline Interactive Artifact (y = 264)
    parts.append(
        f'<rect x="{mid - 118:.1f}" y="264" width="236" height="22" rx="5" fill="#1a1711" stroke="{th.GOLD}" stroke-width="1"/>'
        f'<text x="{mid:.1f}" y="278.5" text-anchor="middle" class="node-t" fill="{th.GOLD_BRIGHT}">{escape(node_out)}</text>'
    )

    # Subtle animated signal pulse travelling down the central spine
    parts.append(
        f'<circle cx="{mid:.1f}" cy="100" r="2.4" fill="{th.GOLD_BRIGHT}">'
        f'<animate attributeName="cy" values="100;150;198;245;275" dur="4.5s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;1;0.9;1;0" dur="4.5s" repeatCount="indefinite"/>'
        f'</circle>'
    )

    parts.append("</svg>\n")
    return th.check_budget("spotlight-visualize.svg", "\n".join(parts))


def alt_text(ledger: dict) -> str:
    vis = ledger.get("visualize", {})
    return (
        f"Visualize ({vis.get('stars', 2012):,} stars, {vis.get('forks', 228):,} forks): "
        "An open-source Agent Skill turning a one-line prompt into a step-through interactive "
        "3D/2D visual explanation with Kokoro voice narration and dual visual-QA verification."
    )
