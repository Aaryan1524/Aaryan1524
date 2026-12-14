"""assets/hero-atelier.svg -- Plate 01: The Atelier HUD opening hero.

Fuses Aaryan's artist typography (Ballet calligraphy + IBM Plex Serif narrative)
with a mathematically projected 3D rotating armor-geodesic sculpture and
counter-rotating Stark-style gyroscope reticle, anchored by a 4-column live
headline telemetry rail.
"""

from __future__ import annotations

import math
from xml.sax.saxutils import escape

import atelier_theme as th
import typecraft as tc

W, H = th.W, 476
DUR = "36s"
FRAMES = 18


def _r(val: float) -> str:
    return str(int(round(val)))


def _polyhedron_mesh() -> tuple[list[tuple[float, float, float]], list[tuple[int, int]]]:
    """Sculptural faceted helmet-inspired geodesic octa-icosahedron mesh.

    Produces a clean, unmistakably architectural 3D wireframe with horizontal
    visor/cheek rings and meridian ribs that rotate gracefully around the Y axis.
    """
    verts: list[tuple[float, float, float]] = []
    edges: set[tuple[int, int]] = set()

    # Sculptural latitude rings: (y, rx, rz, n_pts, phase)
    rings = [
        (0.95, 0.24, 0.22, 6, 0.0),     # crown cap
        (0.64, 0.64, 0.58, 8, 0.39),    # upper brow
        (0.24, 0.85, 0.77, 10, 0.0),    # visor ridge
        (-0.18, 0.76, 0.68, 10, 0.31),  # cheekbone contour
        (-0.58, 0.50, 0.44, 8, 0.0),    # jawline
        (-0.92, 0.22, 0.19, 6, 0.52),   # chin apex
    ]
    ring_indices: list[list[int]] = []
    for y, rx, rz, count, phase in rings:
        idxs = []
        for i in range(count):
            a = phase + 2.0 * math.pi * i / count
            verts.append((rx * math.cos(a), y, rz * math.sin(a)))
            idxs.append(len(verts) - 1)
        ring_indices.append(idxs)
        for i in range(count):
            u, v = idxs[i], idxs[(i + 1) % count]
            edges.add((min(u, v), max(u, v)))

    # Connect adjacent latitude rings cleanly for crisp geometric facets
    for r_i in range(len(ring_indices) - 1):
        upper = ring_indices[r_i]
        lower = ring_indices[r_i + 1]
        for u in upper:
            ux, uy, uz = verts[u]
            dists = sorted(
                (((ux - verts[v][0]) ** 2 + (uz - verts[v][2]) ** 2, v) for v in lower)
            )
            edges.add((min(u, dists[0][1]), max(u, dists[0][1])))
            if r_i in (1, 2):
                edges.add((min(u, dists[1][1]), max(u, dists[1][1])))

    return verts, sorted(edges)


def _render_3d_sculpture(cx: float, cy: float, radius: float) -> str:
    """Render SMIL-animated 3D wireframe sculpture + counter-rotating HUD rings."""
    verts, edges = _polyhedron_mesh()
    tilt = 0.24  # subtle forward nod

    # Precompute projected 2D coords and depth for every vertex across all keyframes
    proj: list[list[tuple[float, float, float]]] = []
    for vx, vy, vz in verts:
        frames = []
        for k in range(FRAMES + 1):
            ang = 2.0 * math.pi * k / FRAMES
            ca, sa = math.cos(ang), math.sin(ang)
            rx = vx * ca + vz * sa
            rz = -vx * sa + vz * ca
            ry2 = vy * math.cos(tilt) - rz * math.sin(tilt)
            rz2 = vy * math.sin(tilt) + rz * math.cos(tilt)
            persp = 3.2 / (3.2 - rz2 * 0.55)
            sx = cx + radius * rx * persp
            sy = cy - radius * ry2 * persp
            frames.append((sx, sy, rz2))
        proj.append(frames)

    out: list[str] = []

    # Ambient arc-core radial glow behind sculpture
    out.append(f'<circle cx="{cx}" cy="{cy}" r="118" fill="url(#coreGlow)"/>')

    # Outer precision HUD degree ring + tick marks (static frame)
    out.append(
        f'<circle cx="{cx}" cy="{cy}" r="126" fill="none" stroke="{th.RULE_MID}" stroke-width="0.9"/>'
    )
    ticks = []
    for deg in range(0, 360, 10):
        rad = math.radians(deg)
        r_in = 120 if deg % 30 == 0 else 123
        r_out = 126
        x1, y1 = cx + r_in * math.cos(rad), cy + r_in * math.sin(rad)
        x2, y2 = cx + r_out * math.cos(rad), cy + r_out * math.sin(rad)
        ticks.append(f"M {_r(x1)} {_r(y1)} L {_r(x2)} {_r(y2)}")
    out.append(
        f'<path d="{" ".join(ticks)}" stroke="{th.GOLD_DIM}" stroke-width="0.9"/>'
    )

    # Counter-rotating segmented tungsten-gold gyroscope ring
    out.append(
        f'<g><circle cx="{cx}" cy="{cy}" r="112" fill="none" stroke="{th.GOLD}" '
        f'stroke-opacity="0.48" stroke-width="1.2" stroke-dasharray="42 18 10 24"/>'
        f'<animateTransform attributeName="transform" type="rotate" '
        f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="48s" repeatCount="indefinite"/></g>'
    )
    # Inner counter-rotating arc-blue precision ring
    out.append(
        f'<g><circle cx="{cx}" cy="{cy}" r="96" fill="none" stroke="{th.ARC}" '
        f'stroke-opacity="0.34" stroke-width="1" stroke-dasharray="16 28 6 20"/>'
        f'<animateTransform attributeName="transform" type="rotate" '
        f'from="360 {cx} {cy}" to="0 {cx} {cy}" dur="32s" repeatCount="indefinite"/></g>'
    )

    # Crosshair axis lines
    out.append(
        f'<line x1="{cx - 138}" y1="{cy}" x2="{cx - 128}" y2="{cy}" stroke="{th.GOLD}" stroke-opacity="0.55" stroke-width="1"/>'
        f'<line x1="{cx + 128}" y1="{cy}" x2="{cx + 138}" y2="{cy}" stroke="{th.GOLD}" stroke-opacity="0.55" stroke-width="1"/>'
        f'<line x1="{cx}" y1="{cy - 138}" x2="{cx}" y2="{cy - 128}" stroke="{th.GOLD}" stroke-opacity="0.55" stroke-width="1"/>'
        f'<line x1="{cx}" y1="{cy + 128}" x2="{cx}" y2="{cy + 138}" stroke="{th.GOLD}" stroke-opacity="0.55" stroke-width="1"/>'
    )

    # Breathing central arc-reactor core
    out.append(
        f'<circle cx="{cx}" cy="{cy}" r="16" fill="none" stroke="{th.ARC}" stroke-width="1.1" stroke-opacity="0.55">'
        f'<animate attributeName="r" values="14;18;14" dur="4.2s" repeatCount="indefinite"/>'
        f'<animate attributeName="stroke-opacity" values="0.35;0.8;0.35" dur="4.2s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<circle cx="{cx}" cy="{cy}" r="5.5" fill="{th.ARC}" opacity="0.85">'
        f'<animate attributeName="opacity" values="0.55;1;0.55" dur="4.2s" repeatCount="indefinite"/>'
        f'</circle>'
    )

    # 3D animated wireframe edges (color/opacity driven by average depth)
    for u, v in edges:
        pu, pv = proj[u], proj[v]
        x1s = ";".join(_r(p[0]) for p in pu)
        y1s = ";".join(_r(p[1]) for p in pu)
        x2s = ";".join(_r(p[0]) for p in pv)
        y2s = ";".join(_r(p[1]) for p in pv)
        ops = ";".join(
            f"{0.10 + 0.62 * max(0.0, min(1.0, ((pu[k][2] + pv[k][2]) * 0.5 + 1.0) * 0.5)):.2f}"
            for k in range(FRAMES + 1)
        )
        # Highlight visor ring edges in brighter gold-ivory
        is_visor = abs(verts[u][1] - 0.24) < 0.05 and abs(verts[v][1] - 0.24) < 0.05
        stroke = th.GOLD_BRIGHT if is_visor else th.GOLD
        sw = "1.25" if is_visor else "0.8"
        out.append(
            f'<line x1="{_r(pu[0][0])}" y1="{_r(pu[0][1])}" '
            f'x2="{_r(pv[0][0])}" y2="{_r(pv[0][1])}" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-opacity="{ops.split(";")[0]}">'
            f'<animate attributeName="x1" values="{x1s}" dur="{DUR}" repeatCount="indefinite"/>'
            f'<animate attributeName="y1" values="{y1s}" dur="{DUR}" repeatCount="indefinite"/>'
            f'<animate attributeName="x2" values="{x2s}" dur="{DUR}" repeatCount="indefinite"/>'
            f'<animate attributeName="y2" values="{y2s}" dur="{DUR}" repeatCount="indefinite"/>'
            f'<animate attributeName="stroke-opacity" values="{ops}" dur="{DUR}" repeatCount="indefinite"/>'
            f'</line>'
        )

    # Key luminous vertices on the visor and crown
    for idx in range(0, len(verts), 2):
        p = proj[idx]
        cxs = ";".join(_r(pt[0]) for pt in p)
        cys = ";".join(_r(pt[1]) for pt in p)
        ops = ";".join(
            f"{0.18 + 0.80 * max(0.0, min(1.0, (pt[2] + 1.0) * 0.5)):.2f}"
            for pt in p
        )
        fill = th.ARC if idx % 6 == 0 else th.INK
        out.append(
            f'<circle cx="{_r(p[0][0])}" cy="{_r(p[0][1])}" r="1.6" fill="{fill}" opacity="{ops.split(";")[0]}">'
            f'<animate attributeName="cx" values="{cxs}" dur="{DUR}" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{cys}" dur="{DUR}" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="{ops}" dur="{DUR}" repeatCount="indefinite"/>'
            f'</circle>'
        )

    return "\n".join(out)


def render(ledger: dict, version: str) -> str:
    acc = ledger.get("account", {})
    vis = ledger.get("visualize", {})
    contrib = ledger.get("contributions", {})

    total_stars = int(acc.get("total_stars", 2055))
    total_forks = int(acc.get("total_forks", 230))
    public_repos = int(acc.get("public_repos", 51))
    vis_stars = int(vis.get("stars", 2012))
    total_contrib = int(contrib.get("total", 2420))
    peak_day = int(contrib.get("peak_count", 116))

    left_rail = "PLATE 01 // AARYAN1524 · MUMBAI → MIAMI"
    right_rail = f"{version} · FIU CS '27"

    name_text = "Aaryan Gajula"
    role_kicker = "SOFTWARE ENGINEER · APPLIED AI · ARTIST"
    thesis_1 = "I turn ambitious ideas into systems that work."
    thesis_2 = "Deterministic where it matters, generative where it delights."
    origin_note = "Iron Man got me into building. That part hasn't changed."
    status_label = "NOW BUILDING  VISUALIZE · REZT · TE VĀRTĀ"
    hud_tag_top = f"VISUALIZE · {vis_stars:,} ★"
    hud_tag_bot = "MARK IV // 3D CORE"

    kpis = [
        (f"{total_stars:,} ★", "TOTAL GITHUB STARS", f"{vis_stars:,} on Visualize"),
        (f"{total_contrib:,}", "CONTRIBUTIONS (12 MO)", f"Peak {peak_day} in one day"),
        (f"{total_forks:,}", "OPEN-SOURCE FORKS", f"{public_repos} public repos"),
        ("1ST", "CAL HACKS 13.0 · MSFT", "+ 1st-Author arXiv '26"),
    ]

    # Collect exact glyphs for minimal WOFF2 subsetting
    font_usage = {
        "ballet": name_text,
        "serif": [thesis_1, kpis[0][2], kpis[1][2], kpis[2][2], kpis[3][2]],
        "serif-italic": [thesis_2, origin_note],
        "serif-medium": [thesis_1],
        "mono": [
            left_rail, right_rail, role_kicker, status_label,
            hud_tag_top, hud_tag_bot,
            *(k[1] for k in kpis),
        ],
        "mono-medium": [*(k[0] for k in kpis)],
    }
    font_css = tc.font_face_css(font_usage)

    extra_defs = (
        '<radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#7eb8da" stop-opacity="0.22"/>'
        '<stop offset="42%" stop-color="#d9a05b" stop-opacity="0.09"/>'
        '<stop offset="100%" stop-color="#0c0c0f" stop-opacity="0"/>'
        '</radialGradient>'
        '<linearGradient id="goldFade" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="{th.GOLD}" stop-opacity="0.75"/>'
        f'<stop offset="100%" stop-color="{th.GOLD}" stop-opacity="0"/>'
        '</linearGradient>'
    )
    extra_css = (
        f".kicker {{ font-family: {th.FONT_MONO}; font-size: 9.5px; letter-spacing: 1.8px; fill: {th.GOLD}; }}"
        f".status-txt {{ font-family: {th.FONT_MONO}; font-size: 9.5px; letter-spacing: 1.2px; fill: {th.INK_2}; }}"
        f".hud-call {{ font-family: {th.FONT_MONO}; font-size: 8.5px; letter-spacing: 1.3px; fill: {th.INK_3}; }}"
        f".kpi-val {{ font-family: {th.FONT_MONO}; font-weight: 500; font-size: 21px; fill: {th.INK}; }}"
        f".kpi-lbl {{ font-family: {th.FONT_MONO}; font-size: 8.5px; letter-spacing: 1.3px; fill: {th.INK_3}; }}"
        f".kpi-sub {{ font-family: {th.FONT_SERIF}; font-size: 11px; fill: {th.INK_2}; }}"
    )

    parts = th.plate_shell(W, H, left_rail, right_rail, font_css, extra_defs, extra_css)

    # Left Editorial Narrative Column (x = 36 .. 486)
    parts.append(f'<text x="36" y="78" class="kicker">{escape(role_kicker)}</text>')

    # Ballet Calligraphic Signature -- sized for crisp open channel beside 3D sculpture
    parts.append(
        f'<text x="34" y="154" class="ballet" font-size="58">{escape(name_text)}</text>'
    )
    # Fine gold calligraphic accent rule beneath signature (below descender zone at y=198)
    parts.append('<rect x="36" y="198" width="168" height="1" fill="url(#goldFade)"/>')

    # IBM Plex Serif Storytelling Thesis
    parts.append(
        f'<text x="36" y="230" class="serif-med" font-size="18">{escape(thesis_1)}</text>'
    )
    parts.append(
        f'<text x="36" y="256" class="serif-it" font-size="14.5">{escape(thesis_2)}</text>'
    )
    parts.append(
        f'<text x="36" y="288" class="serif-it" font-size="12.5" fill="{th.INK_3}">{escape(origin_note)}</text>'
    )

    # Active build status pill with live pulsing arc beacon
    pill_w = tc.measure_text("mono", status_label, 9.5, 1.2) + 38
    parts.append(
        f'<rect x="36" y="314" width="{pill_w:.0f}" height="28" rx="14" '
        f'fill="{th.BG_CARD}" stroke="{th.RULE_MID}" stroke-width="1"/>'
        f'<circle cx="52" cy="328" r="3.5" fill="{th.ARC}">'
        f'<animate attributeName="opacity" values="0.35;1;0.35" dur="2.4s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<text x="64" y="331.5" class="status-txt">{escape(status_label)}</text>'
    )

    # Right Kinetic 3D Sculpture (centered at x = 656, y = 204)
    sx, sy = 656.0, 206.0
    parts.append(_render_3d_sculpture(sx, sy, radius=78.0))

    # Micro HUD telemetry captions cleanly centered above & below the gyroscope reticle
    parts.append(
        f'<text x="{sx:.0f}" y="66" text-anchor="middle" class="hud-call" fill="{th.GOLD}">{escape(hud_tag_top)}</text>'
        f'<text x="{sx:.0f}" y="355" text-anchor="middle" class="hud-call">{escape(hud_tag_bot)}</text>'
    )

    # Bottom 4-Column Live Telemetry Strip (y = 374 .. 454)
    parts.append(f'<line x1="36" y1="370" x2="804" y2="370" stroke="{th.RULE_MID}" stroke-width="1"/>')
    col_w = (804 - 36) / 4.0
    for idx, (val, lbl, sub) in enumerate(kpis):
        x0 = 36 + idx * col_w
        if idx > 0:
            parts.append(
                f'<line x1="{x0:.1f}" y1="384" x2="{x0:.1f}" y2="448" stroke="{th.RULE}" stroke-width="1"/>'
            )
        tx = x0 + (0 if idx == 0 else 18)
        val_fill = th.GOLD_BRIGHT if idx == 0 else th.INK
        parts.append(f'<text x="{tx:.1f}" y="405" class="kpi-val" fill="{val_fill}">{escape(val)}</text>')
        parts.append(f'<text x="{tx:.1f}" y="423" class="kpi-lbl">{escape(lbl)}</text>')
        parts.append(f'<text x="{tx:.1f}" y="443" class="kpi-sub">{escape(sub)}</text>')

    parts.append("</svg>\n")
    return th.check_budget("hero-atelier.svg", "\n".join(parts))


def alt_text(ledger: dict) -> str:
    acc = ledger.get("account", {})
    vis = ledger.get("visualize", {})
    contrib = ledger.get("contributions", {})
    return (
        f"Aaryan Gajula — Software Engineer, Applied AI, Artist. "
        f"I turn ambitious ideas into systems that work. "
        f"{acc.get('total_stars', 2055):,} GitHub stars ({vis.get('stars', 2012):,} on Visualize), "
        f"{contrib.get('total', 2420):,} contributions in the last year, "
        f"{acc.get('total_forks', 230):,} forks, 1st place Microsoft track at Cal Hacks 13.0."
    )
