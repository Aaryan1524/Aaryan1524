#!/usr/bin/env python3
"""Check Atelier HUD profile artifacts for regressions, oversized SVGs, or broken blocks."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

import render_row

ROOT = Path(__file__).resolve().parent.parent
SVG_LIMIT = 220 * 1024
ROW_LIMIT = 60 * 1024


def fail(message: str) -> None:
    raise SystemExit(f"profile check failed: {message}")


def main() -> int:
    config = yaml.safe_load((ROOT / "projects.yml").read_text())
    readme = (ROOT / "README.md").read_text()

    required_plates = [
        ROOT / "assets" / "hero-atelier.svg",
        ROOT / "assets" / "telemetry.svg",
        ROOT / "assets" / "spotlight-visualize.svg",
        ROOT / "assets" / "craft-curiosity.svg",
        ROOT / "assets" / "journey.svg",
        ROOT / "assets" / "divider-building.svg",
        ROOT / "assets" / "divider-work.svg",
        *(ROOT / "assets" / f"flagship-{f['key']}.svg" for f in config["flagships"]),
    ]
    for path in required_plates:
        if not path.exists():
            fail(f"missing SVG plate: {path.relative_to(ROOT)}")
        if path.stat().st_size >= SVG_LIMIT:
            fail(f"oversized SVG ({path.stat().st_size // 1024} KB): {path.relative_to(ROOT)}")
        text = path.read_text()
        if "data:font/woff2;base64," not in text:
            fail(f"embedded WOFF2 font missing in {path.relative_to(ROOT)}")

    for marker in ("HERO", "TELEMETRY", "SPOTLIGHT", "FLAGSHIPS", "CRAFT", "REPOS", "MATRIX", "FOOTER"):
        if f"<!-- {marker}:START -->" not in readme or f"<!-- {marker}:END -->" not in readme:
            fail(f"README missing marker block: {marker}")

    if "<details>" not in readme:
        fail("README missing collapsed code-evidence <details> section")

    repos_markup = re.search(r"<!-- REPOS:START -->(.*?)<!-- REPOS:END -->", readme, re.S)
    if not repos_markup:
        fail("REPOS block missing")
    for group in config["groups"]:
        for repo in group["repos"]:
            slug = render_row.slug(repo["title"])
            row = ROOT / "assets" / "rows" / f"{slug}.svg"
            if not row.exists():
                fail(f"missing catalog row SVG: {row.relative_to(ROOT)}")
            if row.stat().st_size >= ROW_LIMIT:
                fail(f"oversized catalog row: {row.relative_to(ROOT)}")
            if f"assets/rows/{slug}.svg" not in repos_markup.group(1):
                fail(f"catalog row not linked in README: {slug}")

    print("Atelier HUD profile artifact checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
