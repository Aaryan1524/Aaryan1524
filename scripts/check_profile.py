#!/usr/bin/env python3
"""Verify minimal profile SVGs, embedded WOFF2 fonts, oil portraits, and README markers."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_LIMIT = 180 * 1024


def fail(message: str) -> None:
    raise SystemExit(f"profile check failed: {message}")


def main() -> int:
    readme = (ROOT / "README.md").read_text()

    for name in ("hero-text.svg", "dynamics.svg", "systems.svg", "exploring.svg"):
        path = ROOT / "assets" / name
        if not path.exists():
            fail(f"missing SVG: assets/{name}")
        if path.stat().st_size >= SVG_LIMIT:
            fail(f"oversized SVG ({path.stat().st_size // 1024} KB): assets/{name}")
        if "data:font/woff2;base64," not in path.read_text():
            fail(f"missing embedded WOFF2 font in assets/{name}")

    for name in ("ironman-oil-dark.webp", "ironman-oil-light.webp"):
        path = ROOT / "assets" / name
        if not path.exists():
            fail(f"missing oil portrait: assets/{name}")

    for marker in ("HERO", "DYNAMICS", "SYSTEMS", "EXPLORING", "REPOS", "MATRIX", "FOOTER"):
        if f"<!-- {marker}:START -->" not in readme or f"<!-- {marker}:END -->" not in readme:
            fail(f"README missing marker block: {marker}")

    if "<details>" not in readme:
        fail("README missing collapsed evidence <details> section")

    print("Profile artifact checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
