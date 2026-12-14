"""Font subsetting, WOFF2 base64 embedding, and real-metric text measurement.

GitHub renders README SVGs inside <img> tags, blocking external @import / Google
Fonts URLs. Embedding a minimal WOFF2 subset as a data URI per SVG guarantees
that Ballet, IBM Plex Serif, and JetBrains Mono render identically for every
visitor on every browser, while keeping each plate compact (< 150 KB).
"""

from __future__ import annotations

import base64
import io
from functools import lru_cache
from pathlib import Path
from typing import Iterable

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS_DIR = ROOT / "fonts"

# Logical font key -> (CSS family, CSS weight, CSS style, filename)
FONT_SPECS: dict[str, tuple[str, int, str, str]] = {
    "ballet": ("Ballet", 400, "normal", "Ballet-400-normal.ttf"),
    "serif": ("IBM Plex Serif", 400, "normal", "IBMPlexSerif-400-normal.ttf"),
    "serif-italic": ("IBM Plex Serif", 400, "italic", "IBMPlexSerif-400-italic.ttf"),
    "serif-medium": ("IBM Plex Serif", 500, "normal", "IBMPlexSerif-500-normal.ttf"),
    "serif-semibold": ("IBM Plex Serif", 600, "normal", "IBMPlexSerif-600-normal.ttf"),
    "mono": ("JetBrains Mono", 400, "normal", "JetBrainsMono-400-normal.ttf"),
    "mono-medium": ("JetBrains Mono", 500, "normal", "JetBrainsMono-500-normal.ttf"),
    "sans": ("Figtree", 400, "normal", "Figtree-400-normal.ttf"),
    "sans-medium": ("Figtree", 500, "normal", "Figtree-500-normal.ttf"),
    "sans-semibold": ("Figtree", 600, "normal", "Figtree-600-normal.ttf"),
    "deva": ("Tiro Devanagari Sanskrit", 400, "normal", "TiroDevanagariSanskrit-400-normal.ttf"),
}


@lru_cache(maxsize=None)
def _load_metrics(font_key: str) -> tuple[int, dict[int, str], dict[str, tuple[int, int]]]:
    """Return (units_per_em, cmap, hmtx) for exact text-width computation."""
    _, _, _, fname = FONT_SPECS[font_key]
    path = FONTS_DIR / fname
    font = TTFont(str(path))
    upm = font["head"].unitsPerEm
    cmap = font.getBestCmap() or {}
    hmtx = dict(font["hmtx"].metrics)
    font.close()
    return upm, cmap, hmtx


def measure_text(font_key: str, text: str, size_px: float, letter_spacing: float = 0.0) -> float:
    """Return exact rendered pixel width using the font's real hmtx advance widths."""
    if not text:
        return 0.0
    upm, cmap, hmtx = _load_metrics(font_key)
    scale = size_px / upm
    total = 0.0
    for ch in text:
        gname = cmap.get(ord(ch))
        if gname and gname in hmtx:
            total += hmtx[gname][0] * scale
        else:
            total += size_px * 0.55
    if letter_spacing and len(text) > 1:
        total += letter_spacing * (len(text) - 1)
    return total


def wrap_text(font_key: str, text: str, size_px: float, max_width: float,
              max_lines: int = 4) -> list[str]:
    """Word-wrap text using true font advance widths."""
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    cur = words[0]
    for word in words[1:]:
        cand = f"{cur} {word}"
        if measure_text(font_key, cand, size_px) <= max_width:
            cur = cand
        else:
            lines.append(cur)
            cur = word
            if len(lines) >= max_lines - 1:
                break
    remaining_idx = sum(len(l.split()) for l in lines)
    tail = " ".join(words[remaining_idx:])
    if tail:
        while measure_text(font_key, tail, size_px) > max_width and len(tail) > 4:
            tail = tail[:-2].rstrip() + "…"
        lines.append(tail)
    return lines[:max_lines]


def subset_woff2_b64(font_key: str, text: str) -> str:
    """Subset a font to the exact characters used and return base64 WOFF2."""
    _, _, _, fname = FONT_SPECS[font_key]
    path = FONTS_DIR / fname
    # Always include basic ASCII space so empty/minimal subsets remain valid.
    chars = "".join(sorted(set(text + " ")))
    options = subset.Options()
    options.flavor = "woff2"
    # Devanagari conjuncts (ञ्च, ज्ञ, त्र) need every shaping feature; Latin needs only a few.
    options.layout_features = ["*"] if font_key == "deva" else ["kern", "liga", "ccmp", "mark", "mkmk"]
    options.desubroutinize = True
    options.hinting = False
    options.drop_tables += ["DSIG", "GDEF"] if font_key.startswith("mono") else ["DSIG"]

    font = subset.load_font(str(path), options)
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(text=chars)
    subsetter.subset(font)

    buf = io.BytesIO()
    font.save(buf)
    font.close()
    return base64.b64encode(buf.getvalue()).decode("ascii")


def font_face_css(usage: dict[str, str | Iterable[str]]) -> str:
    """Generate minimal embedded @font-face rules for the exact glyphs used per font.

    usage: mapping of font_key -> text (or iterable of strings) rendered in that font.
    """
    rules: list[str] = []
    for key, raw in usage.items():
        text = raw if isinstance(raw, str) else "".join(raw)
        if not text.strip():
            continue
        family, weight, style, _ = FONT_SPECS[key]
        b64 = subset_woff2_b64(key, text)
        rules.append(
            f"@font-face{{font-family:'{family}';font-weight:{weight};"
            f"font-style:{style};src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
        )
    return "\n".join(rules)
