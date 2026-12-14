"""assets/dynamics.svg -- Transparent, unboxed dynamical-systems telemetry plate.

Presents Aaryan's real GitHub output as a continuous signal c(t) and cumulative
integral ∫c(t)dt with real milestone annotations, adoption velocity ⟨dS/dt⟩,
fork-to-star conversion ratio F/S, burstiness (Q4 share), and stack footprint.
Zero boxes, zero rounded dashboard cards.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

import analytics
import atelier_theme as th
import typecraft as tc

W, H = th.W, 322
MONTHS = {
    "01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr",
    "05": "May", "06": "Jun", "07": "Jul", "08": "Aug",
    "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec",
}


def _spline(pts: list[tuple[float, float]]) -> str:
    if not pts:
        return ""
    cmds = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        cx = (x0 + x1) * 0.5
        cmds.append(f"C {cx:.1f} {y0:.1f} {cx:.1f} {y1:.1f} {x1:.1f} {y1:.1f}")
    return " ".join(cmds)


def render(ledger: dict, theme: str | None = None) -> str:
    acc = ledger.get("account", {})
    vis = ledger.get("visualize", {})
    contrib = ledger.get("contributions", {})
    langs = ledger.get("languages", [])
    traffic = analytics.traffic_totals(ledger)

    monthly = contrib.get("monthly") or []
    total = int(contrib.get("total", 2420))
    peak_c = int(contrib.get("peak_count", 116))
    peak_dt = contrib.get("peak_date") or "2026-11-18"
    streak = int(contrib.get("longest_streak", 15))
    active = int(contrib.get("active_days", 143))
    last90 = int(contrib.get("last_90_days", 1640))
    q4_pct = int(round((last90 / max(1, total)) * 100))

    vis_stars = int(vis.get("stars", 2012))
    vis_forks = int(vis.get("forks", 228))
    vis_age = int(vis.get("age_days", 33))
    vis_vel = float(vis.get("stars_per_day", 61.0))
    fs_pct = (vis_forks / max(1, vis_stars)) * 100.0

    ballet_hdr = "Dynamics"
    eq_right = f"c(t) · 12-month output  |  ∫ c(t) dt = {total:,}"

    # Unboxed signal telemetry rows on right side (real ratios top engineers care about)
    if traffic["views"] > 0:
        ledger_rows = [
            ("⟨dS/dt⟩  Visualize", f"{vis_vel:.1f} ★/day", f"{vis_stars:,} ★ in {vis_age}d"),
            ("F / S  conversion", f"{fs_pct:.1f}%", f"{vis_forks:,} forks · high utility"),
            ("Traffic ledger", f"{traffic['views']:,}", f"{traffic['unique_views']:,} uniq · {traffic['clones']:,} clones"),
            ("max c(t)  impulse", f"{peak_c} / day", f"{peak_dt[5:]} · {streak}d max streak"),
        ]
    else:
        ledger_rows = [
            ("⟨dS/dt⟩  Visualize", f"{vis_vel:.1f} ★/day", f"{vis_stars:,} ★ in {vis_age}d"),
            ("F / S  conversion", f"{fs_pct:.1f}%", f"{vis_forks:,} forks · high utility"),
            ("90d concentration", f"{q4_pct}%", f"{last90:,} of {total:,} commits"),
            ("max c(t)  impulse", f"{peak_c} / day", f"{peak_dt[5:]} · {streak}d streak · {active}d active"),
        ]

    top_langs = langs[:4] if langs else [["Python", 15], ["TypeScript", 6], ["HTML", 3], ["JavaScript", 3]]
    lang_sum = sum(v for _, v in langs) or 1
    lang_lbls = [f"{k} {int(round(v * 100 / lang_sum))}%" for k, v in top_langs]

    month_names = [MONTHS.get(m.split("-")[1], m) for m, _ in monthly]
    milestones = ["RemiVoice arXiv", "Cal Hacks 1st", "Visualize 2k+ ★"]
    axis_vals = ["0", "350", "700", "200", "400", "600", "800"]

    font_css = tc.font_face_css({
        "ballet": ballet_hdr,
        "serif": [*(r[2] for r in ledger_rows)],
        "serif-italic": milestones,
        "mono": [eq_right, *month_names, *axis_vals, *(r[0] for r in ledger_rows), *lang_lbls, "STACK DISTRIBUTION"],
        "mono-medium": [*(r[1] for r in ledger_rows)],
    })

    extra_defs = (
        '<linearGradient id="intGrad" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0%" stop-color="#eab963" stop-opacity="0.22"/>'
        '<stop offset="100%" stop-color="#eab963" stop-opacity="0.0"/>'
        '</linearGradient>'
    )
    extra_css = (
        f".eq {{ font-family: {th.FONT_MONO}; font-size: 9.5px; letter-spacing: 0.7px; fill: var(--muted); }}"
        f".ax {{ font-family: {th.FONT_MONO}; font-size: 8.8px; fill: var(--muted); }}"
        f".pin {{ font-family: {th.FONT_SERIF}; font-style: italic; font-size: 10.5px; fill: var(--ink); }}"
        f".rk {{ font-family: {th.FONT_MONO}; font-size: 9px; letter-spacing: 0.8px; fill: var(--muted); }}"
        f".rv {{ font-family: {th.FONT_MONO}; font-weight: 500; font-size: 13px; fill: var(--ink); }}"
        f".rs {{ font-family: {th.FONT_SERIF}; font-size: 10.5px; fill: var(--ink2); }}"
    )

    parts = th.open_svg(W, H, font_css, extra_css=extra_css, extra_defs=extra_defs, theme=theme)

    # Top open editorial rule + Ballet title + mathematical equation subtitle
    parts += [
        '<line x1="0" y1="1" x2="840" y2="1" stroke="var(--rule)" stroke-width="1"/>',
        '<line x1="0" y1="1" x2="48" y2="1" stroke="var(--crimson)" stroke-width="1.5"/>',
        f'<text x="0" y="60" class="ballet" font-size="44">{escape(ballet_hdr)}</text>',
        f'<text x="840" y="46" text-anchor="end" class="eq">{escape(eq_right)}</text>',
    ]

    # LEFT: Continuous signal spline c(t) (x = 34 .. 518, y = 102 .. 252)
    cx0, cy0, cw, ch = 34.0, 108.0, 480.0, 146.0
    max_v = max((c for _, c in monthly), default=700)
    ceil_v = max(100, ((max_v + 99) // 100) * 100)

    for frac in (0.0, 0.5, 1.0):
        gy = cy0 + ch * (1.0 - frac)
        dash = ' stroke-dasharray="2 5"' if frac > 0 else ""
        parts.append(
            f'<line x1="{cx0}" y1="{gy:.1f}" x2="{cx0 + cw}" y2="{gy:.1f}" '
            f'stroke="var(--rule)" stroke-width="0.9"{dash}/>'
            f'<text x="{cx0 - 8}" y="{gy + 3:.1f}" text-anchor="end" class="ax">{int(ceil_v * frac)}</text>'
        )

    pts: list[tuple[float, float]] = []
    m_pt: dict[str, tuple[float, float]] = {}
    step_x = cw / max(1, len(monthly) - 1)
    for i, (ym, cnt) in enumerate(monthly):
        px = cx0 + i * step_x
        py = cy0 + ch - (cnt / ceil_v) * ch
        pts.append((px, py))
        m_pt[ym] = (px, py)
        m_lbl = MONTHS.get(ym.split("-")[1], ym[-2:])
        parts.append(f'<text x="{px:.1f}" y="{cy0 + ch + 20:.1f}" text-anchor="middle" class="ax">{m_lbl}</text>')

    if pts:
        sp = _spline(pts)
        area = f"{sp} L {pts[-1][0]:.1f} {cy0 + ch:.1f} L {pts[0][0]:.1f} {cy0 + ch:.1f} Z"
        parts.append(f'<path d="{area}" fill="url(#intGrad)"/>')
        parts.append(f'<path d="{sp}" fill="none" stroke="var(--gold)" stroke-width="2" stroke-linecap="round"/>')
        for ym, cnt in monthly:
            px, py = m_pt[ym]
            is_peak_m = ym == peak_dt[:7]
            col = "var(--crimson)" if is_peak_m else ("var(--gold)" if cnt >= 500 else "var(--ink2)")
            r = 3.8 if is_peak_m else (2.8 if cnt >= 500 else 2.0)
            parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{col}"/>')

    # Clean milestone annotations with vertical hairlines
    for ym, label, dx, dy, anchor in [
        ("2026-08", "RemiVoice arXiv", -6, -64, "end"),
        ("2026-10", "Cal Hacks 1st", -16, -14, "end"),
        ("2026-11", "Visualize 2k+ ★", 24, -22, "end"),
    ]:
        if ym not in m_pt:
            continue
        px, py = m_pt[ym]
        ty = max(78.0, py + dy)
        tx = min(cx0 + cw + 12, max(cx0 + 70, px + dx))
        parts.append(
            f'<line x1="{px:.1f}" y1="{py - 5:.1f}" x2="{px:.1f}" y2="{ty + 4:.1f}" '
            f'stroke="var(--gold-dim)" stroke-width="0.9" stroke-dasharray="2 2"/>'
            f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" class="pin">{escape(label)}</text>'
        )

    # Subtle stack distribution bar cleanly beneath chart x-axis (y = 290..308)
    bar_x, bar_y, bar_w = cx0, 286.0, cw
    cols_bar = ["var(--gold)", "var(--crimson)", "var(--ink2)", "var(--muted)"]
    shown_sum = sum(v for _, v in top_langs) or 1
    cur = bar_x
    for i, (lname, cnt) in enumerate(top_langs):
        seg_w = max(12.0, (cnt / shown_sum) * (bar_w - (len(top_langs) - 1) * 4))
        parts.append(f'<rect x="{cur:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="3.5" rx="1.5" fill="{cols_bar[i % len(cols_bar)]}"/>')
        cur += seg_w + 4
    lx = bar_x
    for i, lbl in enumerate(lang_lbls):
        parts.append(
            f'<circle cx="{lx + 3:.1f}" cy="303" r="2.2" fill="{cols_bar[i % len(cols_bar)]}"/>'
            f'<text x="{lx + 10:.1f}" y="306" class="ax">{escape(lbl)}</text>'
        )
        lx += tc.measure_text("mono", lbl, 8.8) + 26

    # Quiet single vertical hairline divider between signal plot and right ledger
    parts.append('<line x1="550" y1="86" x2="550" y2="306" stroke="var(--rule)" stroke-width="1"/>')

    # RIGHT: Unboxed Typographic Signal Ledger (x = 574 .. 840)
    for i, (k, v, sub) in enumerate(ledger_rows):
        ry = 104 + i * 54
        if i > 0:
            parts.append(f'<line x1="574" y1="{ry - 18}" x2="840" y2="{ry - 18}" stroke="var(--rule-soft)" stroke-width="1"/>')
        v_col = "var(--gold)" if i == 0 else ("var(--crimson)" if i == 3 else "var(--ink)")
        parts.append(f'<text x="574" y="{ry}" class="rk">{escape(k)}</text>')
        parts.append(f'<text x="840" y="{ry + 2}" text-anchor="end" class="rv" style="fill:{v_col}">{escape(v)}</text>')
        parts.append(f'<text x="574" y="{ry + 18}" class="rs">{escape(sub)}</text>')

    parts.append("</svg>\n")
    return th.check_budget("dynamics.svg", "\n".join(parts))


def alt_text(ledger: dict) -> str:
    vis = ledger.get("visualize", {})
    contrib = ledger.get("contributions", {})
    return (
        f"Dynamics: {contrib.get('total', 2420):,} contributions over 12 months "
        f"(peak {contrib.get('peak_count', 116)}/day), Visualize growing at "
        f"{vis.get('stars_per_day', 61.0)} stars/day ({vis.get('stars', 2012):,} stars, {vis.get('forks', 228):,} forks)."
    )
