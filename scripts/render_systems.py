"""assets/systems.svg -- Transparent, unboxed Selected Systems plate with real math diagrams.

Five hairline-separated editorial rows. Each flagship build is described in tight,
concrete engineering prose paired with the actual mathematical/physical abstraction
under its hood (ℝ³→ℝ² orthographic projection + damped oscillator, periodic T=5h
reset waveform, directed knowledge graph G=(V,E), regret convergence R(T), and
dual-agent acoustic waveform). Zero boxes, zero cards.
"""

from __future__ import annotations

import math
from xml.sax.saxutils import escape

import atelier_theme as th
import typecraft as tc

W, H = th.W, 504


def _diag_visualize(x0: float, y0: float) -> str:
    """Orthographic ℝ³→ℝ² axes + damped harmonic oscillator mẍ + cẋ + kx = 0."""
    # Left: miniature orthographic cube/axes
    ox, oy = x0 + 34, y0 + 34
    out = [
        f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy - 22}" stroke="var(--gold)" stroke-width="1"/>',
        f'<line x1="{ox}" y1="{oy}" x2="{ox + 20}" y2="{oy + 11}" stroke="var(--gold)" stroke-width="1"/>',
        f'<line x1="{ox}" y1="{oy}" x2="{ox - 20}" y2="{oy + 11}" stroke="var(--gold)" stroke-width="1"/>',
        f'<polygon points="{ox},{oy - 14} {ox + 13},{oy - 7} {ox},{oy} {ox - 13},{oy - 7}" '
        f'fill="none" stroke="var(--ink2)" stroke-width="0.9" stroke-opacity="0.75"/>',
        f'<polyline points="{ox - 13},{oy - 7} {ox - 13},{oy + 8} {ox},{oy + 15} {ox + 13},{oy + 8} {ox + 13},{oy - 7}" '
        f'fill="none" stroke="var(--ink2)" stroke-width="0.9" stroke-opacity="0.55"/>',
        f'<circle cx="{ox}" cy="{oy - 14}" r="1.8" fill="var(--crimson)"/>',
    ]
    # Right: damped spring waveform
    wx0, wy0 = x0 + 74, y0 + 30
    pts = []
    for k in range(36):
        t = k / 35.0
        px = wx0 + t * 88
        py = wy0 - math.exp(-2.6 * t) * math.cos(t * 4.5 * math.pi) * 16.0
        pts.append(f"{px:.1f},{py:.1f}")
    out.append(f'<line x1="{wx0}" y1="{wy0}" x2="{wx0 + 88}" y2="{wy0}" stroke="var(--rule)" stroke-width="0.8"/>')
    out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="var(--gold)" stroke-width="1.25"/>')
    out.append(f'<text x="{x0 + 162}" y="{y0 + 55}" text-anchor="end" class="diag-eq">ℝ³→ℝ² · mẍ+cẋ+kx=0</text>')
    return "\n".join(out)


def _diag_rezt(x0: float, y0: float) -> str:
    """Periodic 5-hour usage window sawtooth + crimson reset impulse."""
    bx, by, bw = x0 + 14, y0 + 38, 148
    out = [f'<line x1="{bx}" y1="{by}" x2="{bx + bw}" y2="{by}" stroke="var(--rule)" stroke-width="0.8"/>']
    pts = []
    for cyc in range(3):
        sx = bx + cyc * 48
        pts.append(f"M {sx} {by} L {sx + 44} {by - 24} L {sx + 44} {by}")
        out.append(f'<circle cx="{sx + 44}" cy="{by - 24}" r="2.2" fill="var(--crimson)"/>')
        out.append(f'<line x1="{sx + 44}" y1="{by - 24}" x2="{sx + 44}" y2="{by}" stroke="var(--crimson)" stroke-width="0.9" stroke-dasharray="2 2"/>')
    out.append(f'<path d="{" ".join(pts)}" fill="none" stroke="var(--gold)" stroke-width="1.25"/>')
    out.append(f'<text x="{x0 + 162}" y="{y0 + 55}" text-anchor="end" class="diag-eq">T = 5h · δ(t − nT)</text>')
    return "\n".join(out)


def _diag_tevarta(x0: float, y0: float) -> str:
    """Directed knowledge graph G = (V, E) with crimson query frontier node."""
    nodes = [
        (x0 + 24, y0 + 26), (x0 + 58, y0 + 12), (x0 + 62, y0 + 38),
        (x0 + 98, y0 + 20), (x0 + 126, y0 + 34), (x0 + 146, y0 + 14),
    ]
    edges = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (3, 5), (4, 5)]
    out = []
    for u, v in edges:
        out.append(
            f'<line x1="{nodes[u][0]}" y1="{nodes[u][1]}" x2="{nodes[v][0]}" y2="{nodes[v][1]}" '
            f'stroke="var(--gold-dim)" stroke-width="1.1"/>'
        )
    for i, (nx, ny) in enumerate(nodes):
        fill = "var(--crimson)" if i == 3 else ("var(--gold)" if i in (0, 5) else "var(--ink2)")
        r = 3.2 if i == 3 else 2.2
        out.append(f'<circle cx="{nx}" cy="{ny}" r="{r}" fill="{fill}"/>')
    out.append(f'<text x="{x0 + 162}" y="{y0 + 55}" text-anchor="end" class="diag-eq">G = (V, E) · Neo4j</text>')
    return "\n".join(out)


def _diag_regret(x0: float, y0: float) -> str:
    """Sublinear regret decay curve R(T)/T → 0 + deterministic verifier gate."""
    bx, by, bw = x0 + 18, y0 + 38, 144
    pts = []
    for k in range(32):
        t = k / 31.0
        px = bx + t * bw
        py = by - 26.0 / (1.0 + 5.2 * t)
        pts.append(f"{px:.1f},{py:.1f}")
    out = [
        f'<line x1="{bx}" y1="{by}" x2="{bx + bw}" y2="{by}" stroke="var(--rule)" stroke-width="0.8"/>',
        f'<line x1="{bx}" y1="{by}" x2="{bx}" y2="{by - 28}" stroke="var(--rule)" stroke-width="0.8"/>',
        f'<line x1="{bx}" y1="{by - 4}" x2="{bx + bw}" y2="{by - 4}" stroke="var(--gold-dim)" stroke-width="0.8" stroke-dasharray="2 3"/>',
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="var(--gold)" stroke-width="1.35"/>',
        f'<circle cx="{bx + bw:.1f}" cy="{by - 4.2:.1f}" r="2.3" fill="var(--crimson)"/>',
        f'<text x="{x0 + 162}" y="{y0 + 55}" text-anchor="end" class="diag-eq">R(T)/T → 0 · 8/8 caught</text>',
    ]
    return "\n".join(out)


def _diag_remivoice(x0: float, y0: float) -> str:
    """Acoustic speech envelope s(t) with dual-agent carrier modulation."""
    bx, by, bw = x0 + 16, y0 + 25, 146
    pts = []
    for k in range(45):
        t = k / 44.0
        env = math.sin(t * math.pi) ** 1.4
        px = bx + t * bw
        py = by - env * math.sin(t * 11 * math.pi) * 15.0
        pts.append(f"{px:.1f},{py:.1f}")
    out = [
        f'<line x1="{bx}" y1="{by}" x2="{bx + bw}" y2="{by}" stroke="var(--rule)" stroke-width="0.8"/>',
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="var(--gold)" stroke-width="1.2"/>',
        f'<circle cx="{bx + bw * 0.5:.1f}" cy="{by}" r="2.5" fill="var(--arc)"/>',
        f'<text x="{x0 + 162}" y="{y0 + 55}" text-anchor="end" class="diag-eq">s(t) · arXiv:2608.15273</text>',
    ]
    return "\n".join(out)


DIAGRAMS = {
    "visualize": _diag_visualize,
    "rezt": _diag_rezt,
    "te-varta": _diag_tevarta,
    "accountable": _diag_regret,
    "remivoice": _diag_remivoice,
}


def render(systems: list[dict], ledger: dict, theme: str | None = None) -> str:
    vis = ledger.get("visualize", {})
    vis_stars = int(vis.get("stars", 2012))
    vis_forks = int(vis.get("forks", 228))

    ballet_hdr = "Selected Systems"
    right_hdr = "PRODUCTION BUILDS & FORMAL MODELS"

    rows_data = []
    for item in systems[:5]:
        metric = item["metric"].replace("{VIS_STARS}", f"{vis_stars:,}").replace("{VIS_FORKS}", f"{vis_forks:,}")
        desc_lines = tc.wrap_text("serif", item["desc"], 12.2, max_width=590, max_lines=2)
        rows_data.append((item["key"], item["title"], metric, desc_lines, item["stack"]))

    diag_eqs = [
        "ℝ³→ℝ² · mẍ+cẋ+kx=0",
        "T = 5h · δ(t − nT)",
        "G = (V, E) · Neo4j",
        "R(T)/T → 0 · 8/8 caught",
        "s(t) · arXiv:2608.15273",
    ]

    font_css = tc.font_face_css({
        "ballet": ballet_hdr,
        "serif": [line for _, _, _, lines, _ in rows_data for line in lines],
        "serif-medium": [t for _, t, _, _, _ in rows_data],
        "mono": [right_hdr, *(m for _, _, m, _, _ in rows_data), *(st for _, _, _, _, st in rows_data), *diag_eqs],
    })

    extra_css = (
        f".hdr-r {{ font-family: {th.FONT_MONO}; font-size: 9.2px; letter-spacing: 1.4px; fill: var(--muted); }}"
        f".s-title {{ font-family: {th.FONT_SERIF}; font-weight: 500; font-size: 16px; fill: var(--ink); }}"
        f".s-met {{ font-family: {th.FONT_MONO}; font-size: 9.5px; letter-spacing: 0.9px; fill: var(--gold); }}"
        f".s-desc {{ font-family: {th.FONT_SERIF}; font-size: 12.2px; fill: var(--ink2); }}"
        f".s-stack {{ font-family: {th.FONT_MONO}; font-size: 8.8px; letter-spacing: 0.6px; fill: var(--muted); }}"
        f".diag-eq {{ font-family: {th.FONT_MONO}; font-size: 8.2px; letter-spacing: 0.4px; fill: var(--muted); }}"
    )

    parts = th.open_svg(W, H, font_css, extra_css=extra_css, theme=theme)
    parts += [
        '<line x1="0" y1="1" x2="840" y2="1" stroke="var(--rule)" stroke-width="1"/>',
        '<line x1="0" y1="1" x2="48" y2="1" stroke="var(--crimson)" stroke-width="1.5"/>',
        f'<text x="0" y="60" class="ballet" font-size="44">{escape(ballet_hdr)}</text>',
        f'<text x="840" y="46" text-anchor="end" class="hdr-r">{escape(right_hdr)}</text>',
    ]

    y = 94
    row_h = 80
    for idx, (key, title, metric, lines, stack) in enumerate(rows_data):
        if idx > 0:
            parts.append(f'<line x1="0" y1="{y - 10}" x2="840" y2="{y - 10}" stroke="var(--rule-soft)" stroke-width="1"/>')
        title_w = tc.measure_text("serif-medium", title, 16)
        parts.append(f'<text x="0" y="{y + 14}" class="s-title">{escape(title)}</text>')
        met_col = "var(--crimson)" if idx == 0 else "var(--gold)"
        parts.append(
            f'<text x="{title_w + 16:.1f}" y="{y + 13}" class="s-met" style="fill:{met_col}">{escape(metric)}</text>'
        )
        for li, line in enumerate(lines):
            parts.append(f'<text x="0" y="{y + 34 + li * 16.5:.1f}" class="s-desc">{escape(line)}</text>')
        parts.append(f'<text x="0" y="{y + 34 + len(lines) * 16.5 + 3:.1f}" class="s-stack">{escape(stack)}</text>')

        diag_fn = DIAGRAMS.get(key)
        if diag_fn:
            parts.append(diag_fn(676.0, float(y - 2)))
        y += row_h

    parts.append("</svg>\n")
    return th.check_budget("systems.svg", "\n".join(parts))


def alt_text(systems: list[dict]) -> str:
    return "Selected Systems: " + "; ".join(f"{s['title']} — {s['desc']}" for s in systems[:5])
