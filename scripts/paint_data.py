"""Oil paintings that are drawn from live data and repainted on every build.

  * star_curve:    Visualize's cumulative stars, from repo creation to today
  * contribution_dabs: one loaded brush dab per day of the past year
  * palette:       the year as a painter's palette, one pigment per month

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
# Winter → autumn: quiet, cool pigments early in the year; cadmiums and crimson late.
PIGMENTS = {
    1: (238, 232, 218), 2: (112, 84, 58), 3: (52, 72, 138), 4: (50, 100, 86),
    5: (112, 128, 70), 6: (222, 196, 128), 7: (232, 188, 58), 8: (196, 146, 66),
    9: (226, 128, 44), 10: (206, 72, 44), 11: (160, 30, 44), 12: (146, 74, 42),
}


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


def contribution_dabs(daily: list[dict]) -> Image.Image:
    """53 weeks × 7 days, Sunday-first like GitHub, one oil dab per day."""
    d0 = date.fromisoformat(daily[0]["date"])
    off = (d0.weekday() + 1) % 7
    cell = 14
    cols = (len(daily) + off + 6) // 7
    Wb, Hb = cols * cell + 8, 7 * cell + 8
    rgb = np.zeros((Hb, Wb, 3), np.float32)
    al = np.zeros((Hb, Wb), np.float32)
    z = np.zeros((Hb, Wb), np.float32)
    rng = np.random.default_rng(3)
    counts = np.array([d["count"] for d in daily], np.float32)
    qs = np.quantile(counts[counts > 0], [0.25, 0.5, 0.75]) if (counts > 0).any() else [1, 2, 3]
    shades = [np.array(v, np.float32) for v in ((128, 112, 96), (150, 98, 46), (176, 122, 52), (198, 146, 64), (236, 196, 120))]
    opac = [0.26, 0.8, 0.88, 0.94, 0.98]
    for i, c in enumerate(counts):
        k = i + off
        cx, cy = 4 + (k // 7) * cell + cell / 2, 4 + (k % 7) * cell + cell / 2
        lvl = 0 if c == 0 else 1 + int(np.searchsorted(qs, c))
        av, rv = po._make_oil_brush(13, 10, rng)
        ang = rng.uniform(-25, 25)
        am = np.array(Image.fromarray((av * 255).astype(np.uint8)).rotate(ang, expand=True, resample=Image.BILINEAR), np.float32) / 255
        rm = np.array(Image.fromarray((rv * 255).astype(np.uint8)).rotate(ang, expand=True, resample=Image.BILINEAR), np.float32) / 255
        h, w = am.shape
        y0, x0 = int(cy - h / 2), int(cx - w / 2)
        ya, xa, yb, xb = max(0, y0), max(0, x0), min(Hb, y0 + h), min(Wb, x0 + w)
        am = am[ya - y0:yb - y0, xa - x0:xb - x0]
        rm = rm[ya - y0:yb - y0, xa - x0:xb - x0]
        op = opac[lvl] * am
        col = shades[lvl] * rng.uniform(0.93, 1.07)
        rgb[ya:yb, xa:xb] = rgb[ya:yb, xa:xb] * (1 - op[..., None]) + col * op[..., None]
        al[ya:yb, xa:xb] = np.maximum(al[ya:yb, xa:xb], op)
        z[ya:yb, xa:xb] += rm * (0.3 + 0.25 * lvl) * am
    lit = po._apply_impasto_lighting(rgb, al, z)
    img = Image.fromarray(np.clip(lit, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    img.putalpha(Image.fromarray((np.clip(al, 0, 1) * 255).astype(np.uint8)))
    return img


def palette(monthly: list[list]) -> tuple[Image.Image, list[tuple[str, float, float, float]]]:
    """Return the painted palette and each blob's (label, x, y, r) in output pixels."""
    counts = [int(c) for _, c in monthly]
    months = [int(m[5:7]) for m, _ in monthly]
    W, H = 1600, 700
    board = Image.new("L", (W, H), 0)
    bd = ImageDraw.Draw(board)
    bd.ellipse([60, 70, 1540, 650], fill=255)
    bd.ellipse([210, 300, 330, 420], fill=0)  # thumb hole
    board = board.filter(ImageFilter.GaussianBlur(2))
    B = np.array(board, np.float32) / 255
    hb = np.array(board.filter(ImageFilter.GaussianBlur(18)), np.float32) / 255
    gy, gx = np.gradient(hb)
    diff = np.clip(-gx * 14 * 0.5 - gy * 14 * 0.6 + 0.62, 0, 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    grain = 0.5 + 0.5 * np.sin(xx * 0.035 + np.sin(yy * 0.012) * 3.0)
    wood_d, wood_l = np.array([70, 44, 26]), np.array([134, 90, 52])
    wood = wood_d + (wood_l - wood_d) * (0.35 + 0.45 * diff + 0.2 * grain)[..., None]
    arr = np.dstack([wood, B * 255]).astype(np.float32)
    mx = max(1, max(counts))
    cx, cy, rx, ry = 760, 360, 600, 215
    pos = []
    for i, (m, c) in enumerate(zip(months, counts)):
        th = math.radians(212 + i * (268 / 11))
        x, y = cx + 40 + (rx - 70) * math.cos(th), cy + (ry - 30) * math.sin(th)
        r = 18 + 70 * math.sqrt(c / mx)
        pos.append((x, y, r))
        rb = np.random.default_rng(100 + i)
        ph = rb.uniform(0, 6.28, 3)
        ang = np.arctan2(yy - y, xx - x)
        rr = r * (1 + 0.13 * np.sin(3 * ang + ph[0]) + 0.07 * np.sin(5 * ang + ph[1]) + 0.04 * np.sin(8 * ang + ph[2]))
        d2 = ((xx - x) ** 2 + (yy - y) ** 2) / (rr * rr)
        inside = d2 < 1
        swirl = 0.08 * np.sin(np.sqrt(d2) * 9 + ang * 2 + ph[0])
        h = np.clip(np.clip(1 - d2, 0, 1) ** 0.45 + swirl, 0, 1.2)
        lam = np.clip(0.5 + 0.55 * h - 0.21 * (xx - x) / r - 0.245 * (yy - y) / r, 0, 1.25)
        col = np.array(PIGMENTS[m], np.float32)[None, None, :] * (0.55 + 0.6 * lam[..., None])
        col = np.clip(col + (np.clip(lam - 1.0, 0, 1) * 300)[..., None], 0, 255)
        arr[inside, :3] = col[inside]
        arr[inside, 3] = 255
    src = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    out = po.paint(src, 1400, density=1.4, seed=71, pad=10, scale_brush=0.62, sat=1.0)
    bb = src.getbbox()
    x0, y0 = bb[0] - 10, bb[1] - 10
    sc = 1400 / (bb[2] - bb[0] + 20)
    blobs = [(MONTHS[m - 1], (x - x0) * sc, (y - y0) * sc, r * sc) for m, (x, y, r) in zip(months, pos)]
    return out, blobs


# ── Tapas: the year as strata of paint, one layer per project ─────────────────

STRATA_QUERY = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){
  restrictedContributionsCount
  commitContributionsByRepository(maxRepositories:25){repository{nameWithOwner name isPrivate} contributions{totalCount}}}}}"""


def commits_by_month(owner: str, months: list[str]) -> list[dict]:
    """[{month, repos: {name: commits}, private: n}] for each YYYY-MM, via GraphQL."""
    import calendar
    out = []
    for m in months:
        y, mo = int(m[:4]), int(m[5:7])
        last = calendar.monthrange(y, mo)[1]
        res = ghapi.graphql(STRATA_QUERY, {"login": owner, "from": f"{m}-01T00:00:00Z", "to": f"{m}-{last:02d}T23:59:59Z"})
        coll = ((res or {}).get("data") or {}).get("user", {}).get("contributionsCollection") if res else None
        if not coll:
            return []
        repos = {}
        for r in coll["commitContributionsByRepository"]:
            repos[r["repository"]["name"]] = repos.get(r["repository"]["name"], 0) + r["contributions"]["totalCount"]
        out.append({"month": m, "repos": repos, "private": int(coll.get("restrictedContributionsCount") or 0)})
    return out


# Pigments for named strata, in the order they are assigned (largest project first).
STRATA_PIGMENTS = [(214, 156, 60), (160, 30, 44), (52, 72, 138), (146, 74, 42), (50, 100, 86),
                   (226, 128, 44), (222, 196, 128), (112, 128, 70)]
OTHER_PIGMENT, PRIVATE_PIGMENT = (112, 84, 58), (86, 80, 92)


def strata(monthly: list[dict], named: int = 7, aliases: dict[str, str] | None = None
           ) -> tuple[Image.Image, list[tuple[str, float, float]], dict]:
    """Paint a streamgraph of commits per project. Returns (image, labels[(name, x, y)], stats)."""
    aliases = aliases or {}
    totals: dict[str, int] = {}
    for m in monthly:
        for k, v in m["repos"].items():
            totals[k] = totals.get(k, 0) + v
    top = [k for k, _ in sorted(totals.items(), key=lambda kv: -kv[1])[:named]]
    n = len(monthly)
    series = {k: np.array([m["repos"].get(k, 0) for m in monthly], np.float32) for k in top}
    series["_other"] = np.array([sum(v for k, v in m["repos"].items() if k not in top) for m in monthly], np.float32)
    series["_private"] = np.array([m["private"] for m in monthly], np.float32)
    # Order layers inside-out by when each one peaks, so the stream reads left to right
    peak = {k: float(np.argmax(v)) if v.sum() else 99.0 for k, v in series.items()}
    order = sorted([k for k in top], key=lambda k: peak[k])
    inner, outer = order[::2], order[1::2]
    # Private work is counted in the caption, not painted: an anonymous grey band would dominate.
    layers = inner[::-1] + outer + ["_other"]
    W, H, pad = 1600, 520, 40
    xs = np.linspace(0, n - 1, W - 2 * pad)
    def smooth(v):
        fine = np.interp(xs, np.arange(n), v)
        k = np.exp(-0.5 * (np.arange(-120, 121) / 46.0) ** 2); k /= k.sum()
        taper = np.clip(np.minimum(xs, (n - 1) - xs) / 0.7, 0, 1) ** 0.6  # thins to a point at both ends
        return np.convolve(np.pad(fine * taper, 120), k, mode="same")[120:-120] * taper
    sm = {k: smooth(series[k]) for k in layers}
    stack = np.sum([sm[k] for k in layers], axis=0)
    scale = (H - 2 * pad) / max(1.0, stack.max())
    base = H / 2 - stack * scale / 2  # symmetric silhouette
    rgba = np.zeros((H, W, 4), np.float32)
    yy = np.arange(H, dtype=np.float32)[:, None]
    labels = []
    bands: dict[str, tuple[np.ndarray, np.ndarray]] = {}
    cur = base.copy()
    colours = {}
    for k in layers:
        if k == "_other":
            col = OTHER_PIGMENT
        elif k == "_private":
            col = PRIVATE_PIGMENT
        else:
            col = STRATA_PIGMENTS[top.index(k) % len(STRATA_PIGMENTS)]  # biggest project gets the gold
        colours[k] = col
        top_edge = cur + sm[k] * scale
        y0, y1 = cur[None, :], top_edge[None, :]
        inside = (yy >= y0) & (yy < y1)
        thick = np.maximum(1.0, y1 - y0)
        t = np.clip((yy - y0) / thick, 0, 1)
        shade = 0.78 + 0.34 * np.sin(t * np.pi) - 0.1 * t  # rounded, like a laid ribbon of paint
        c = np.array(col, np.float32)[None, None, :] * shade[..., None]
        region = np.zeros((H, W), bool)
        region[:, pad:W - pad] = inside
        cfull = np.zeros((H, W, 3), np.float32)
        cfull[:, pad:W - pad] = c
        rgba[region, :3] = cfull[region]
        rgba[region, 3] = 255
        if not k.startswith("_"):
            bands[k] = (cur.copy(), top_edge.copy())
        cur = top_edge
    # Place labels, largest project first, each at the thickest free spot on its own layer.
    placed: list[tuple[float, float, float, float]] = []
    char_w, line_h = 11.6, 30.0  # ~11.5px Figtree semibold, measured in this 1600px space
    for k in sorted(bands, key=lambda k: -totals[k]):
        lo, hi = bands[k]
        thick = hi - lo
        name = aliases.get(k, k)
        half = len(name) * char_w / 2 + 8
        for i in np.argsort(-thick)[: len(thick) // 2 : 6]:
            if thick[i] < 26:
                break
            x, y = pad + float(i), float((lo[i] + hi[i]) / 2)
            if x - half < 0 or x + half > W:
                continue
            if all(abs(x - px) > hw + half or abs(y - py) > line_h for px, py, hw, _ in placed):
                placed.append((x, y, half, 0))
                labels.append((name, x, y))
                break
    src = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA")
    out = po.paint(src, 1600, density=1.5, seed=91, pad=0, scale_brush=0.6, sat=1.0)
    bb = src.getbbox()
    sx = 1600 / (bb[2] - bb[0])
    labels = [(name, (x - bb[0]) * sx, (y - bb[1]) * sx) for name, x, y in labels]
    stats = {"commits": int(sum(sum(m["repos"].values()) for m in monthly)),
             "private": int(sum(m["private"] for m in monthly)),
             "projects": len(totals), "top": [(aliases.get(k, k), totals[k]) for k in top],
             "colours": {aliases.get(k, k): v for k, v in colours.items()}}
    return out, labels, stats
