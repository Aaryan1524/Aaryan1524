"""Oil paintings that are drawn from live data and repainted on every build.

  * star_curve:        Visualize's cumulative stars, from repo creation to today
  * referrer_strokes:  one brush stroke per traffic source, sized by unique visitors

Each painting is seeded, so the same data always yields the same pixels and the
nightly build only commits when the numbers actually move.
"""

from __future__ import annotations

import io
import math
from datetime import date, datetime, timedelta

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import ghapi
import oilpaint as po

GOLD = np.array([196, 146, 66], np.float32)
DEEP = np.array([122, 74, 30], np.float32)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def webp(img: Image.Image, quality: int = 88) -> bytes:
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=quality, method=6)
    return buf.getvalue()


# ── Data ────────────────────────────────────────────────────────────────────

def star_days(owner_repo: str) -> dict[str, int]:
    """Cumulative stargazer count per day, from the starred_at timestamps."""
    stamps: list[str] = []
    page = 1
    while True:
        payload, _ = ghapi._request(
            f"/repos/{owner_repo}/stargazers?per_page=100&page={page}",
            accept="application/vnd.github.star+json",
        )
        if not payload:
            break
        stamps += [s["starred_at"][:10] for s in payload if s.get("starred_at")]
        if len(payload) < 100:
            break
        page += 1
    counts: dict[str, int] = {}
    for d in sorted(stamps):
        counts[d] = counts.get(d, 0) + 1
    out, running = {}, 0
    for d in sorted(counts):
        running += counts[d]
        out[d] = running
    return out


# ── Paintings ───────────────────────────────────────────────────────────────

def star_curve(days: dict[str, int], created: str, today: date) -> Image.Image:
    start = date.fromisoformat(created)
    span = max(1, (today - start).days)
    samples = 760
    keys = sorted(days)
    cum = np.zeros(samples, np.float32)
    j, running = 0, 0
    for i in range(samples):
        t = start + timedelta(days=span * i / (samples - 1))
        while j < len(keys) and date.fromisoformat(keys[j]) <= t:
            running = days[keys[j]]
            j += 1
        cum[i] = running
    cum = cum / max(1.0, cum.max())
    W, H = samples, 340
    top = H - 18 - cum * (H - 40)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    depth = (yy - top[None]) / (H - top[None] + 1)
    inside = (yy >= top[None]) & (yy <= H - 14)
    fade = np.clip(1 - depth * 1.2, 0, 1) ** 1.5
    ridge = np.exp(-((yy - top[None]) / 4.0) ** 2)
    a = np.clip(inside * fade * 0.9 + ridge, 0, 1)
    col = GOLD * (1 - depth[..., None] * 0.7) + DEEP * (depth[..., None] * 0.7) + ridge[..., None] * np.array([60, 50, 30])
    src = Image.fromarray(np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8), "RGBA")
    return po.paint(src, 760, density=2.0, seed=31, pad=0, scale_brush=0.5, sat=1.0)


# ── Sākṣī: who comes, who runs it, and from where ───────────────────────────

def traffic_fortnight(owner_repo: str) -> dict | None:
    """GitHub's rolling 14-day traffic: unique visitors, unique cloners, top referrers."""
    views, _ = ghapi._request(f"/repos/{owner_repo}/traffic/views")
    clones, _ = ghapi._request(f"/repos/{owner_repo}/traffic/clones")
    refs, _ = ghapi._request(f"/repos/{owner_repo}/traffic/popular/referrers")
    if not isinstance(views, dict) or not isinstance(clones, dict):
        return None
    days = [v["timestamp"][:10] for v in views.get("views") or []]
    return {
        "visitors": int(views.get("uniques", 0)), "views": int(views.get("count", 0)),
        "cloners": int(clones.get("uniques", 0)), "clones": int(clones.get("count", 0)),
        "from": days[0] if days else None, "to": days[-1] if days else None,
        "referrers": [[r["referrer"], int(r["uniques"])] for r in (refs or [])],
    }


STROKE_PIGMENTS = [(52, 72, 138), (206, 72, 44), (214, 156, 60), (112, 84, 58), (160, 30, 44),
                   (50, 100, 86), (146, 74, 42), (222, 196, 128)]


def referrer_strokes(rows: list[tuple[str, int]], width: int = 1000, row_h: int = 56) -> Image.Image:
    """One loaded brush stroke per source, its length proportional to unique visitors."""
    mx = max(1, max(v for _, v in rows))
    H, W = row_h * len(rows), width
    rgba = np.zeros((H, W, 4), np.float32)
    xs = np.arange(W, dtype=np.float32)
    for i, (_, v) in enumerate(rows):
        L = max(36.0, (W - 20) * v / mx)
        t = np.clip(xs / L, 0, 1)
        half = (row_h * 0.30) * np.clip(np.sin(np.clip(t, 0, 1) * np.pi), 0, 1) ** 0.35 * (1 - 0.3 * t) * (xs < L)
        cy = i * row_h + row_h / 2 + 2.5 * np.sin(t * np.pi * 1.3)
        yy = np.arange(H, dtype=np.float32)[:, None]
        d = (yy - cy[None, :]) / np.maximum(half[None, :], 1e-3)
        a = np.clip(1 - np.abs(d) ** 6, 0, 1) * (half[None, :] > 1.0)
        shade = 0.62 + 0.38 * np.cos(np.clip(d, -1, 1) * np.pi / 2 - 0.5)
        col = np.array(STROKE_PIGMENTS[i % len(STROKE_PIGMENTS)], np.float32)
        c = col[None, None, :] * (0.55 + 0.6 * shade[..., None]) + (np.clip(shade - 0.92, 0, 1) * 500)[..., None]
        m = a > rgba[..., 3] / 255
        rgba[m, :3] = np.clip(c, 0, 255)[m]
        rgba[m, 3] = a[m] * 255
    src = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA")
    out = po.paint(src, width, density=2.2, seed=111, pad=0, scale_brush=0.42, sat=1.0)
    # keep row geometry exact: the painter crops to the painted bounds, so pad back to the full canvas
    bb = src.getbbox()
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    scaled = out.resize((bb[2] - bb[0], bb[3] - bb[1]), Image.Resampling.LANCZOS)
    canvas.alpha_composite(scaled, (bb[0], bb[1]))
    return canvas
