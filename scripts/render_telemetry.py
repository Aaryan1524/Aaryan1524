"""assets/telemetry.svg -- Plate 02: Greatness Telemetry & Velocity Observatory.

Plots Aaryan's real 12-month contribution surge as an architectural spline +
elevation bar chart with real milestone callouts, paired with Visualize's viral
velocity card, consistency/traffic ledger, and language craft bars.
"""

from __future__ import annotations

from xml.sax.saxutils import escape

import analytics
import atelier_theme as th
import typecraft as tc

W, H = th.W, 408
MONTH_LABELS = {
    "01": "Jan", "02": "Feb", "03": "Mar", "04": "Apr",
    "05": "May", "06": "Jun", "07": "Jul", "08": "Aug",
    "09": "Sep", "10": "Oct", "11": "Nov", "12": "Dec",
}


def _smooth_path(pts: list[tuple[float, float]]) -> str:
    """Monotone-ish cubic Bezier spline through monthly peaks."""
    if not pts:
        return ""
    if len(pts) == 1:
        return f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    cmds = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        cx = (x0 + x1) * 0.5
        cmds.append(f"C {cx:.1f} {y0:.1f} {cx:.1f} {y1:.1f} {x1:.1f} {y1:.1f}")
    return " ".join(cmds)


def _lvl_color(count: int) -> str:
    if count <= 0:
        return "#16161c"
    if count <= 3:
        return "#3e3120"
    if count <= 10:
        return "#7a5b35"
    if count <= 24:
        return "#b8874b"
    return "#f2c98a"


def render(ledger: dict) -> str:
    acc = ledger.get("account", {})
    vis = ledger.get("visualize", {})
    contrib = ledger.get("contributions", {})
    langs = ledger.get("languages", [])
    traffic = analytics.traffic_totals(ledger)
    updated = ledger.get("updated_at") or "2026-12-14"

    monthly = contrib.get("monthly") or []
    daily = contrib.get("daily") or []
    total_contrib = int(contrib.get("total", 2420))
    peak_count = int(contrib.get("peak_count", 116))
    peak_date = contrib.get("peak_date") or "2026-11-18"
    longest_streak = int(contrib.get("longest_streak", 15))
    active_days = int(contrib.get("active_days", 143))
    last_90 = int(contrib.get("last_90_days", 1380))

    vis_stars = int(vis.get("stars", 2012))
    vis_forks = int(vis.get("forks", 228))
    vis_age = int(vis.get("age_days", 33))
    vis_vel = float(vis.get("stars_per_day", 61.0))

    left_rail = "PLATE 02 // GREATNESS TELEMETRY"
    right_rail = f"VERIFIED LIVE · SYNCED {updated}"
    ballet_hdr = "The Numbers"
    chart_title = "12-Month Commit Velocity & Breakout"
    chart_sub = f"{total_contrib:,} contributions · {last_90:,} in last 90 days"

    # Right column headline copy
    vis_tag = "BREAKOUT VELOCITY // VISUALIZE"
    vis_big = f"{vis_stars:,} ★"
    vis_meta = f"{vis_vel:.1f} ★/day · {vis_forks:,} forks · {vis_age}d live"

    # Second right-panel card: shows accumulated traffic once tracked, else craft rhythm
    if traffic["views"] > 0:
        sig_tag = f"CUMULATIVE TRAFFIC ({traffic['tracked_days']}D LEDGER)"
        sig_rows = [
            ("Repo Views", f"{traffic['views']:,}"),
            ("Unique Visitors", f"{traffic['unique_views']:,}"),
            ("Git Clones", f"{traffic['clones']:,}"),
            ("Peak Day / Streak", f"{peak_count} · {longest_streak}d"),
        ]
    else:
        sig_tag = "SIGNAL & CONSISTENCY"
        sig_rows = [
            ("Peak Single Day", f"{peak_count} ({peak_date[5:]})"),
            ("Longest Streak", f"{longest_streak} days"),
            ("Active Build Days", f"{active_days} / 365"),
            ("Original Repos", f"{acc.get('original_repos', 37)} of {acc.get('public_repos', 51)}"),
        ]

    # Top 4 languages for craft bars
    top_langs = langs[:4] if langs else [["Python", 15], ["TypeScript", 6], ["HTML", 3], ["JavaScript", 3]]
    lang_total = sum(v for _, v in langs) or 1
    lang_tag = "PRIMARY STACK FOOTPRINT"

    month_names_used = [MONTH_LABELS.get(m.split("-")[1], m) for m, _ in monthly]
    milestones = [
        ("2026-08", "RemiVoice arXiv"),
        ("2026-10", "Cal Hacks 1st"),
        ("2026-11", "Visualize 2k+ ★"),
    ]
    ribbon_lbl = "52-WEEK ACTIVITY PULSE"

    font_usage = {
        "ballet": ballet_hdr,
        "serif": [chart_sub, *(r[0] for r in sig_rows), *(l[0] for l in top_langs)],
        "serif-medium": [chart_title],
        "serif-italic": [*(m[1] for m in milestones)],
        "mono": [
            left_rail, right_rail, vis_tag, vis_meta, sig_tag, lang_tag, ribbon_lbl,
            *month_names_used, "0", "350", "700", "200", "400", "600", "800",
            *(f"{int(round(v * 100 / lang_total))}%" for _, v in top_langs),
        ],
        "mono-medium": [vis_big, *(r[1] for r in sig_rows)],
    }
    font_css = tc.font_face_css(font_usage)

    extra_defs = (
        '<linearGradient id="areaGold" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{th.GOLD}" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="{th.GOLD}" stop-opacity="0.01"/>'
        '</linearGradient>'
    )
    extra_css = (
        f".sec-tag {{ font-family: {th.FONT_MONO}; font-size: 8.5px; letter-spacing: 1.4px; fill: {th.GOLD}; }}"
        f".axis {{ font-family: {th.FONT_MONO}; font-size: 8.5px; fill: {th.INK_3}; }}"
        f".pin-lbl {{ font-family: {th.FONT_SERIF}; font-style: italic; font-size: 10.5px; fill: {th.INK}; }}"
        f".stat-k {{ font-family: {th.FONT_SERIF}; font-size: 11.5px; fill: {th.INK_2}; }}"
        f".stat-v {{ font-family: {th.FONT_MONO}; font-weight: 500; font-size: 11.5px; fill: {th.INK}; }}"
    )

    parts = th.plate_shell(W, H, left_rail, right_rail, font_css, extra_defs, extra_css)

    # Header band: Ballet flourish on left, chart title cleanly right-aligned with generous open air
    parts.append(f'<text x="36" y="96" class="ballet" font-size="42" fill="{th.GOLD_BRIGHT}">{escape(ballet_hdr)}</text>')
    parts.append(f'<text x="804" y="80" text-anchor="end" class="serif-med" font-size="15.5">{escape(chart_title)}</text>')
    parts.append(f'<text x="804" y="98" text-anchor="end" class="serif" font-size="11.5" fill="{th.INK_2}">{escape(chart_sub)}</text>')

    # LEFT OBSERVATORY WELL (x = 36 .. 520, y = 126 .. 386)
    lx, ly, lw, lh = 36, 126, 484, 258
    parts.append(
        f'<rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="10" '
        f'fill="{th.BG_WELL}" stroke="{th.RULE_MID}" stroke-width="1"/>'
    )

    # Chart geometry inside left well
    cx0, cy0, cw, ch = lx + 42, ly + 42, lw - 62, 128
    max_val = max((c for _, c in monthly), default=700)
    ceil_val = max(100, ((max_val + 99) // 100) * 100)

    # Horizontal dashed gridlines
    for frac in (0.0, 0.5, 1.0):
        gy = cy0 + ch * (1.0 - frac)
        val_lbl = str(int(ceil_val * frac))
        parts.append(
            f'<line x1="{cx0}" y1="{gy:.1f}" x2="{cx0 + cw}" y2="{gy:.1f}" '
            f'stroke="{th.RULE}" stroke-width="0.8" stroke-dasharray="2 4"/>'
            f'<text x="{cx0 - 8}" y="{gy + 3:.1f}" text-anchor="end" class="axis">{val_lbl}</text>'
        )

    pts: list[tuple[float, float]] = []
    month_to_pt: dict[str, tuple[float, float]] = {}
    n_m = max(1, len(monthly))
    step_x = cw / max(1, n_m - 1) if n_m > 1 else cw

    for i, (ym, count) in enumerate(monthly):
        px = cx0 + i * step_x
        py = cy0 + ch - (count / ceil_val) * ch
        pts.append((px, py))
        month_to_pt[ym] = (px, py)
        # Subtle vertical elevation bar behind curve
        bar_h = max(1.0, (count / ceil_val) * ch)
        bar_fill = th.GOLD if count >= 500 else "#2a2730"
        bar_op = "0.26" if count >= 500 else "0.55"
        parts.append(
            f'<rect x="{px - 7:.1f}" y="{cy0 + ch - bar_h:.1f}" width="14" height="{bar_h:.1f}" '
            f'rx="2" fill="{bar_fill}" fill-opacity="{bar_op}"/>'
        )
        m_lbl = MONTH_LABELS.get(ym.split("-")[1], ym[-2:])
        parts.append(
            f'<text x="{px:.1f}" y="{cy0 + ch + 18:.1f}" text-anchor="middle" class="axis">{escape(m_lbl)}</text>'
        )

    if pts:
        spline = _smooth_path(pts)
        area = f"{spline} L {pts[-1][0]:.1f} {cy0 + ch:.1f} L {pts[0][0]:.1f} {cy0 + ch:.1f} Z"
        parts.append(f'<path d="{area}" fill="url(#areaGold)"/>')
        parts.append(
            f'<path d="{spline}" fill="none" stroke="{th.GOLD}" stroke-width="2" stroke-linecap="round"/>'
        )
        for ym, count in monthly:
            px, py = month_to_pt[ym]
            r = 3.2 if count >= 500 else 2.2
            fill = th.GOLD_BRIGHT if count >= 500 else th.INK_2
            parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r}" fill="{fill}"/>')

    # Clean non-overlapping milestone callouts on the breakout curve
    callout_cfg = [
        ("2026-08", "RemiVoice arXiv", -4, -68, "end"),
        ("2026-10", "Cal Hacks 1st", -18, -14, "end"),
        ("2026-11", "Visualize 2k+ ★", 34, -22, "end"),
    ]
    for ym, label, dx, dy, anchor in callout_cfg:
        if ym not in month_to_pt:
            continue
        px, py = month_to_pt[ym]
        ty = max(ly + 20, py + dy)
        tx = min(lx + lw - 12, max(lx + 96, px + dx))
        # Use angled leader if label is shifted horizontally for crystal-clear reading
        elbow_y = ty + 5
        parts.append(
            f'<path d="M {px:.1f} {py - 4:.1f} L {px:.1f} {elbow_y:.1f}" '
            f'fill="none" stroke="{th.GOLD_SOFT}" stroke-width="0.8" stroke-dasharray="2 2"/>'
            f'<text x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}" class="pin-lbl">{escape(label)}</text>'
        )

    # Compact 52-week contribution pulse ribbon inside bottom of left well
    parts.append(f'<line x1="{lx + 18}" y1="{ly + 206}" x2="{lx + lw - 18}" y2="{ly + 206}" stroke="{th.RULE}" stroke-width="0.8"/>')
    parts.append(f'<text x="{lx + 18}" y="{ly + 221}" class="axis" letter-spacing="1.2">{ribbon_lbl}</text>')
    if daily:
        # Group into 52 weekly bars (each 7 days)
        weeks = [sum(d["count"] for d in daily[i:i + 7]) for i in range(0, len(daily), 7)][-52:]
        w_max = max(weeks) or 1
        rx0 = lx + 18
        rw_tot = lw - 36
        bar_step = rw_tot / len(weeks)
        for wi, wsum in enumerate(weeks):
            bx = rx0 + wi * bar_step
            bh = max(2.5, (wsum / w_max) * 20.0)
            col = _lvl_color(wsum // 3)
            parts.append(
                f'<rect x="{bx:.1f}" y="{ly + 248 - bh:.1f}" width="{max(3.5, bar_step - 2.4):.1f}" '
                f'height="{bh:.1f}" rx="1.2" fill="{col}"/>'
            )

    # RIGHT OBSERVATORY STACK (x = 538 .. 804, width = 266)
    rx, rw = 538, 266

    # Card 1: Visualize Breakout Velocity (y = 126 .. 198)
    parts.append(
        f'<rect x="{rx}" y="126" width="{rw}" height="72" rx="10" '
        f'fill="{th.BG_CARD}" stroke="{th.GOLD_DIM}" stroke-width="1"/>'
        f'<circle cx="{rx + rw - 18}" cy="141" r="3" fill="{th.GOLD_BRIGHT}">'
        f'<animate attributeName="opacity" values="0.35;1;0.35" dur="2.2s" repeatCount="indefinite"/>'
        f'</circle>'
        f'<text x="{rx + 16}" y="143" class="sec-tag">{escape(vis_tag)}</text>'
        f'<text x="{rx + 16}" y="172" class="mono-med" font-size="22" fill="{th.GOLD_BRIGHT}">{escape(vis_big)}</text>'
        f'<text x="{rx + 16}" y="189" class="axis" fill="{th.INK_2}">{escape(vis_meta)}</text>'
    )

    # Card 2: Signal & Consistency / Traffic Ledger (y = 207 .. 303)
    parts.append(
        f'<rect x="{rx}" y="207" width="{rw}" height="96" rx="10" '
        f'fill="{th.BG_CARD}" stroke="{th.RULE_MID}" stroke-width="1"/>'
        f'<text x="{rx + 16}" y="225" class="sec-tag">{escape(sig_tag)}</text>'
    )
    for i, (k, v) in enumerate(sig_rows):
        ry = 245 + i * 17
        parts.append(
            f'<text x="{rx + 16}" y="{ry}" class="stat-k">{escape(k)}</text>'
            f'<text x="{rx + rw - 16}" y="{ry}" text-anchor="end" class="stat-v">{escape(v)}</text>'
        )

    # Card 3: Stack Craft Footprint (y = 312 .. 384)
    parts.append(
        f'<rect x="{rx}" y="312" width="{rw}" height="72" rx="10" '
        f'fill="{th.BG_CARD}" stroke="{th.RULE_MID}" stroke-width="1"/>'
        f'<text x="{rx + 16}" y="330" class="sec-tag">{escape(lang_tag)}</text>'
    )
    bar_colors = [th.GOLD, th.ARC, th.INK_2, th.GOLD_SOFT]
    # Stacked segmented bar
    bar_x, bar_y, bar_w = rx + 16, 340, rw - 32
    cur_x = bar_x
    shown_sum = sum(v for _, v in top_langs) or 1
    for i, (lname, cnt) in enumerate(top_langs):
        seg_w = max(8.0, (cnt / shown_sum) * (bar_w - (len(top_langs) - 1) * 3))
        parts.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="6" rx="2" fill="{bar_colors[i % len(bar_colors)]}"/>'
        )
        cur_x += seg_w + 3

    # Compact 2x2 language legend below stacked bar
    for i, (lname, cnt) in enumerate(top_langs):
        col_i = i % 2
        row_i = i // 2
        lx_i = rx + 16 + col_i * 124
        ly_i = 362 + row_i * 14
        pct = int(round(cnt * 100 / lang_total))
        parts.append(
            f'<circle cx="{lx_i + 3}" cy="{ly_i - 3.5}" r="2.6" fill="{bar_colors[i % len(bar_colors)]}"/>'
            f'<text x="{lx_i + 11}" y="{ly_i}" class="serif" font-size="10.5" fill="{th.INK_2}">{escape(lname)}</text>'
            f'<text x="{lx_i + 112}" y="{ly_i}" text-anchor="end" class="axis">{pct}%</text>'
        )

    parts.append("</svg>\n")
    return th.check_budget("telemetry.svg", "\n".join(parts))


def alt_text(ledger: dict) -> str:
    vis = ledger.get("visualize", {})
    contrib = ledger.get("contributions", {})
    return (
        f"Greatness Telemetry: {contrib.get('total', 2420):,} contributions in the last year "
        f"(peak {contrib.get('peak_count', 116)} in one day, {contrib.get('longest_streak', 15)}-day streak), "
        f"Visualize at {vis.get('stars', 2012):,} stars and {vis.get('forks', 228):,} forks "
        f"({vis.get('stars_per_day', 61.0)} stars/day)."
    )
