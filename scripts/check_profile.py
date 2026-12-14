#!/usr/bin/env python3
"""Verify the Atelier profile: every plate exists, stays under budget, embeds its
fonts and painting, every README image resolves, and every section is present."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SVG_LIMIT = 180 * 1024
SECTIONS = ("HERO", "STATS", "PANCARATNA", "ABHYASA", "TAPAS", "JIJNASA", "FOOTER")
PLATES = [f"stat-{k}.svg" for k in ("stars", "contributions", "calhacks", "arxiv")] + \
         [f"title-{k}.svg" for k in ("pancaratna", "abhyasa", "tapas", "jijnasa")] + \
         ["tapas.svg", "signature.svg"]


def fail(message: str) -> None:
    raise SystemExit(f"profile check failed: {message}")


def main() -> int:
    readme = (ROOT / "README.md").read_text()

    for name in PLATES:
        path = ROOT / "assets" / name
        if not path.exists():
            fail(f"missing SVG: assets/{name}")
        if path.stat().st_size >= SVG_LIMIT:
            fail(f"oversized SVG ({path.stat().st_size // 1024} KB): assets/{name}")
        text = path.read_text()
        if "data:font/woff2;base64," not in text:
            fail(f"missing embedded font in assets/{name}")
        if "data:image/webp;base64," not in text:
            fail(f"missing embedded painting in assets/{name}")

    for src in re.findall(r'<img src="(assets/[^"]+)"', readme):
        if not (ROOT / src).exists():
            fail(f"README points at a missing image: {src}")

    for marker in SECTIONS:
        if f"<!-- {marker}:START -->" not in readme or f"<!-- {marker}:END -->" not in readme:
            fail(f"README missing section: {marker}")

    for anchor in ("pancaratna", "abhyasa", "tapas", "jijnasa"):
        if f'<a id="{anchor}"></a>' not in readme or f'href="#{anchor}"' not in readme:
            fail(f"section link or anchor missing: #{anchor}")

    print("Profile artifact checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
