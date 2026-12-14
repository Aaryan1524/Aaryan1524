"""Impasto oil painter shared by every painted asset on the profile.

Distinguishes authentic oil painting from chalk pastel:
  - Wet-on-wet flat filbert hog-bristle strokes (solid buttery paint body, zero chalk dust)
  - Accumulated 3D paint-thickness heightfield (impasto_z) lit with directional
    gallery bump lighting so raised bristle ridges & thick highlight daubs gleam
  - Deep varnished crimson glazes + thick titanium-gold & arc-cyan impasto highlights
  - Expressive sweeping palette/brush edge dissolution into transparent GitHub Dark & Light
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter



def _structure_tensor(lum: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    gx = np.zeros_like(lum)
    gy = np.zeros_like(lum)
    gx[:, 1:-1] = (lum[:, 2:] - lum[:, :-2]) * 0.5
    gy[1:-1, :] = (lum[2:, :] - lum[:-2, :]) * 0.5

    def blur_f(x: np.ndarray, r: float) -> np.ndarray:
        lo, hi = float(x.min()), float(x.max())
        if hi - lo < 1e-6:
            return x
        norm = ((x - lo) / (hi - lo) * 255.0).astype(np.uint8)
        b = np.array(Image.fromarray(norm).filter(ImageFilter.GaussianBlur(r)), dtype=np.float32)
        return b / 255.0 * (hi - lo) + lo

    jxx = blur_f(gx * gx, 5.0)
    jyy = blur_f(gy * gy, 5.0)
    jxy = blur_f(gx * gy, 5.0)
    angle = 0.5 * np.arctan2(2.0 * jxy, jxx - jyy) + math.pi * 0.5
    edge = np.sqrt(gx * gx + gy * gy)
    edge = edge / (np.percentile(edge, 98) + 1e-5)
    return angle.astype(np.float32), np.clip(edge, 0.0, 1.0).astype(np.float32)


def _make_oil_brush(length: int, width: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Return (opacity_mask[h,w], impasto_ridge_height[h,w]) for a loaded hog-bristle filbert brush."""
    h = max(4, width)
    w = max(8, length)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ny = (yy - (h - 1) * 0.5) / max(1.0, h * 0.5)
    nx = (xx - (w - 1) * 0.5) / max(1.0, w * 0.5)

    # Rounded filbert brush belly (full buttery body, soft tapered lift-off at tail)
    dist_end = np.clip(1.0 - (nx ** 4) * 0.95, 0.0, 1.0)
    dist_side = np.clip(1.0 - (ny ** 4) * 0.92, 0.0, 1.0)
    body = dist_end * dist_side

    # Distinct longitudinal hog-bristle grooves running smoothly along stroke length
    # (sinusoidal bristle bundles + subtle per-bristle random pressure -> iconic oil brush ridges!)
    n_bristles = max(4, int(h * 0.65))
    phase = rng.uniform(0, 2 * math.pi)
    bristle_wave = 0.5 + 0.5 * np.sin((yy / max(1.0, h)) * n_bristles * math.pi + phase)
    bristle_rand = rng.uniform(0.72, 1.0, (h, 1)).astype(np.float32)
    bristles = 0.65 + 0.35 * bristle_wave * bristle_rand

    # Subtle lift-off bristle separation only at the very tail of the stroke (nx > 0.55)
    tail_split = np.where(nx > 0.55, np.clip(1.0 - (nx - 0.55) * 1.4 * (1.0 - bristle_wave), 0.0, 1.0), 1.0)

    alpha = np.clip(body * (0.88 + 0.12 * bristles) * tail_split, 0.0, 1.0)
    alpha = np.where(alpha > 0.08, alpha, 0.0)

    # Physical paint thickness ridge: thicker along bristle crests & slightly pooled at brush edges!
    edge_pool = np.exp(-((np.abs(ny) - 0.78) ** 2) / 0.08) * 0.35
    ridge = body * (0.45 + 0.55 * bristle_wave * bristle_rand + edge_pool) * tail_split
    return alpha.astype(np.float32), ridge.astype(np.float32)


def _paint_oil_pass(canvas_rgb: np.ndarray, canvas_a: np.ndarray, impasto_z: np.ndarray,
                    src_rgb: np.ndarray, angle_map: np.ndarray,
                    pts: np.ndarray, length: int, width: int,
                    opacity: float, impasto_weight: float,
                    color_jitter: float, angle_jitter: float,
                    wet_blend: float, rng: np.random.Generator) -> None:
    """Deposit buttery wet-on-wet oil strokes & build the 3D impasto paint heightfield."""
    H, W = canvas_a.shape
    brushes = [_make_oil_brush(length, width, rng) for _ in range(5)]
    angle_bins = 36
    cache: dict[tuple[int, int], tuple[np.ndarray, np.ndarray, int, int]] = {}
    for bi, (al, rd) in enumerate(brushes):
        pil_a = Image.fromarray((np.clip(al, 0, 1) * 255).astype(np.uint8), mode="L")
        pil_r = Image.fromarray((np.clip(rd, 0, 1) * 255).astype(np.uint8), mode="L")
        for ab in range(angle_bins):
            deg = ab * (180.0 / angle_bins)
            ra = np.array(pil_a.rotate(-deg, resample=Image.Resampling.BILINEAR, expand=True), dtype=np.float32) / 255.0
            rr = np.array(pil_r.rotate(-deg, resample=Image.Resampling.BILINEAR, expand=True), dtype=np.float32) / 255.0
            cache[(bi, ab)] = (ra, rr, ra.shape[0], ra.shape[1])

    for y, x in pts:
        iy, ix = int(y), int(x)
        col = src_rgb[iy, ix].copy()
        if color_jitter > 0:
            # Painterly warm/cool oil tube shift (Sargent temperature modulation)
            warm = float(rng.normal(0.0, color_jitter))
            col[0] = np.clip(col[0] + warm, 0, 255)
            col[1] = np.clip(col[1] + warm * 0.45, 0, 255)
            col[2] = np.clip(col[2] - warm * 0.55, 0, 255)

        # Wet-on-wet pickup: slightly mix with existing wet paint already on canvas
        if wet_blend > 0 and canvas_a[iy, ix] > 0.35:
            col = col * (1.0 - wet_blend) + canvas_rgb[iy, ix] * wet_blend

        ang = float(angle_map[iy, ix]) + float(rng.normal(0.0, angle_jitter))
        deg = (math.degrees(ang) % 180.0)
        ab = int(round(deg / (180.0 / angle_bins))) % angle_bins
        bi = int(rng.integers(0, len(brushes)))
        st_a, st_r, sh, sw = cache[(bi, ab)]

        y0, x0 = iy - sh // 2, ix - sw // 2
        y1, x1 = y0 + sh, x0 + sw
        cy0, cx0 = max(0, y0), max(0, x0)
        cy1, cx1 = min(H, y1), min(W, x1)
        if cy1 <= cy0 or cx1 <= cx0:
            continue
        sy0, sx0 = cy0 - y0, cx0 - x0
        sy1, sx1 = sy0 + (cy1 - cy0), sx0 + (cx1 - cx0)

        a_patch = st_a[sy0:sy1, sx0:sx1] * opacity
        r_patch = st_r[sy0:sy1, sx0:sx1] * impasto_weight

        dst_a = canvas_a[cy0:cy1, cx0:cx1]
        out_a = a_patch + dst_a * (1.0 - a_patch)
        safe_out = np.maximum(out_a, 1e-5)
        a3 = a_patch[:, :, None]
        da3 = dst_a[:, :, None]
        canvas_rgb[cy0:cy1, cx0:cx1] = (
            col[None, None, :] * a3 + canvas_rgb[cy0:cy1, cx0:cx1] * da3 * (1.0 - a3)
        ) / safe_out[:, :, None]
        canvas_a[cy0:cy1, cx0:cx1] = out_a

        # Overwrite/pile fresh oil paint ridges into the 3D impasto heightfield
        impasto_z[cy0:cy1, cx0:cx1] = (
            impasto_z[cy0:cy1, cx0:cx1] * (1.0 - a_patch * 0.72) + r_patch
        )


def _apply_impasto_lighting(rgb: np.ndarray, alpha: np.ndarray, impasto_z: np.ndarray) -> np.ndarray:
    """Real 3D gallery lighting over accumulated brush ridges & linen weave."""
    H, W = impasto_z.shape
    # Subtle fine linen canvas weave underneath the oil paint
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    weave = (np.sin(xx * (2 * math.pi / 4.0)) * np.sin(yy * (2 * math.pi / 4.0))) * 0.045
    z = impasto_z + weave

    dz_dx = np.zeros_like(z)
    dz_dy = np.zeros_like(z)
    dz_dx[:, 1:-1] = (z[:, 2:] - z[:, :-2]) * 1.45
    dz_dy[1:-1, :] = (z[2:, :] - z[:-2, :]) * 1.45

    # Surface normal from paint heightfield
    nx = -dz_dx
    ny = -dz_dy
    nz = np.ones_like(z)
    inv_len = 1.0 / np.sqrt(nx * nx + ny * ny + nz * nz + 1e-6)
    nx *= inv_len
    ny *= inv_len
    nz *= inv_len

    # Gallery top-left key light (matches the 3D Iron Man lighting!)
    lx, ly, lz = -0.52, -0.58, 0.63
    diff = np.clip(nx * lx + ny * ly + nz * lz, 0.0, 1.0)
    # Soft glossy oil-varnish specular sheen on raised bristle ridges!
    hx, hy, hz = -0.29, -0.32, 0.90
    spec = np.clip(nx * hx + ny * hy + nz * hz, 0.0, 1.0) ** 18

    shade = 0.86 + 0.28 * diff
    lit = rgb * shade[:, :, None] + (spec * 36.0)[:, :, None] * np.array([1.0, 0.96, 0.90], dtype=np.float32)
    return np.clip(lit, 0, 255)


def paint(src: Image.Image, target_w: int, density: float = 1.0, seed: int = 7, pad: int = 24,
          sat: float = 1.16, scale_brush: float | None = None) -> Image.Image:
    """Repaint any RGBA source (render, lettering, data shape) as layered impasto oil."""
    rng = np.random.default_rng(seed)
    im = src.convert("RGBA")
    bb = im.getbbox()
    im = im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad)))
    th = int(round(im.height * target_w / im.width))
    im = im.resize((target_w, th), Image.Resampling.LANCZOS)
    rgb = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(sat)).enhance(1.12)
    src_rgb = np.array(rgb, dtype=np.float32)
    src_a = np.array(im.getchannel("A"), dtype=np.float32) / 255.0
    H, W = src_a.shape
    lum = (0.299 * src_rgb[:, :, 0] + 0.587 * src_rgb[:, :, 1] + 0.114 * src_rgb[:, :, 2]) / 255.0
    ang, edge = _structure_tensor(lum)
    crgb = np.zeros((H, W, 3), np.float32); ca = np.zeros((H, W), np.float32); z = np.zeros((H, W), np.float32)
    ys, xs = np.where(src_a > 0.16)
    base = src_a[ys, xs]
    area = len(ys) / 180000.0 * density
    k = scale_brush or (W / 700.0)

    def pts(n, w=None):
        p = base if w is None else w
        p = p / p.sum()
        idx = rng.choice(len(ys), size=max(1, int(n)), replace=True, p=p)
        return np.stack([ys[idx], xs[idx]], 1)

    L = lambda v: max(4, int(v * k))
    _paint_oil_pass(crgb, ca, z, src_rgb, ang, pts(1500 * area), L(54), L(19), 0.88, 0.55, 9.0, 0.12, 0.10, rng)
    _paint_oil_pass(crgb, ca, z, src_rgb, ang, pts(3200 * area), L(32), L(10), 0.88, 0.72, 7.0, 0.08, 0.18, rng)
    _paint_oil_pass(crgb, ca, z, src_rgb, ang, pts(5200 * area, base * (0.28 + 2.5 * edge[ys, xs])), L(17), L(5), 0.92, 0.85, 4.5, 0.05, 0.14, rng)
    _paint_oil_pass(crgb, ca, z, src_rgb, ang, pts(1400 * area, base * np.where(lum[ys, xs] > 0.5, 4.5, 0.04)), L(13), L(4), 0.95, 1.35, 3.5, 0.04, 0.08, rng)
    # Fill any wet-blend holes with the softened source so no black flecks survive
    soft = np.array(Image.fromarray(src_rgb.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32)
    dark = crgb.sum(2) < 0.55 * soft.sum(2)
    crgb[dark & (ca > 0.05)] = soft[dark & (ca > 0.05)]
    lit = _apply_impasto_lighting(crgb, ca, z)
    # Varnish grade: lower saturation, deeper mid-tones, warmer whites
    lv = (0.299 * lit[..., 0] + 0.587 * lit[..., 1] + 0.114 * lit[..., 2])[..., None]
    lit = lv + (lit - lv) * 0.78
    lit = 255.0 * np.power(np.clip(lit / 255.0, 0, 1), 1.16) * np.array([1.0, 0.965, 0.90])
    img = Image.fromarray(np.clip(lit, 0, 255).astype(np.uint8), "RGB")
    img = img.filter(ImageFilter.UnsharpMask(radius=0.9, percent=85, threshold=2)).convert("RGBA")
    img.putalpha(Image.fromarray(np.clip(ca * 255, 0, 255).astype(np.uint8), "L"))
    return img
