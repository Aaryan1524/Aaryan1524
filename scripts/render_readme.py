"""Turn scan results and Atelier HUD plates into the marker blocks of README.md.

Only the regions between markers are rewritten, so anything hand-written
outside them survives a nightly rebuild.
"""

from __future__ import annotations

import re
import urllib.parse
from datetime import datetime, timezone
from html import escape

import render_row
from scan import LAYERS

MARKERS = [
    "HERO",
    "TELEMETRY",
    "SPOTLIGHT",
    "FLAGSHIPS",
    "CRAFT",
    "REPOS",
    "MATRIX",
    "FOOTER",
]


def hero_block(hero_alt: str) -> str:
    return (
        '<p align="center">\n'
        f'  <a href="https://aaryangajula.com"><img src="assets/hero-atelier.svg" width="100%" alt="{hero_alt}"></a>\n'
        '</p>'
    )


def telemetry_block(telemetry_alt: str, owner: str) -> str:
    # Live-incrementing profile view counter styled in exact Atelier HUD obsidian + gold
    views_badge = (
        f"https://komarev.com/ghpvc/?username={owner}"
        "&label=PROFILE+VIEWS&color=d9a05b&labelColor=0c0c0f&style=flat-square"
    )
    return (
        '<p align="center">\n'
        f'  <img src="assets/telemetry.svg" width="100%" alt="{telemetry_alt}">\n'
        '</p>\n\n'
        '<p align="center">\n'
        f'  <img src="{views_badge}" alt="Live GitHub profile views">&nbsp;&nbsp;'
        '<a href="https://aaryangajula.com"><strong>aaryangajula.com ↗</strong></a>'
        '&nbsp;&nbsp;·&nbsp;&nbsp;'
        '<a href="https://github.com/Aaryan1524/Visualize"><strong>Visualize ↗</strong></a>'
        '&nbsp;&nbsp;·&nbsp;&nbsp;'
        '<a href="https://www.tevarta.com"><strong>Te Vārtā ↗</strong></a>\n'
        '</p>'
    )


def spotlight_block(vis_alt: str) -> str:
    return (
        '<p align="center">\n'
        f'  <a href="https://github.com/Aaryan1524/Visualize">'
        f'<img src="assets/spotlight-visualize.svg" width="100%" alt="{vis_alt}"></a>\n'
        '</p>'
    )


def flagships_block(cards: list[dict]) -> str:
    """Ballet divider + 2x2 paired Atelier HUD flagship plates."""
    out = [
        '<p align="center">',
        '  <img src="assets/divider-building.svg" width="100%" alt="03B — Currently Building &amp; Research">',
        '</p>',
        '',
        '<p align="center">',
    ]
    for idx, card in enumerate(cards):
        facts = ", ".join(f"{label} {value}" for label, value in (card.get("facts") or []))
        alt = escape(f'{card["title"]}: {card["dek"]} {facts}.', quote=True)
        image = f'<img src="assets/flagship-{card["key"]}.svg" width="49%" alt="{alt}">'
        href = card.get("url") or card.get("poster")
        linked = f'<a href="{href}">{image}</a>' if href else image
        # Subtle spacing between paired cards
        suffix = "<br>" if idx % 2 == 1 and idx < len(cards) - 1 else ""
        out.append(f"  {linked}{suffix}")
    out.append("</p>")
    return "\n".join(out)


def craft_block(craft_alt: str, journey_alt: str) -> str:
    return (
        '<p align="center">\n'
        f'  <img src="assets/craft-curiosity.svg" width="100%" alt="{craft_alt}">\n'
        '</p>\n\n'
        '<p align="center">\n'
        f'  <img src="assets/journey.svg" width="100%" alt="{journey_alt}">\n'
        '</p>'
    )


def repos_block(groups: list[dict], scanned: dict, now: datetime) -> str:
    """Ballet divider + grouped Atelier HUD repository catalog rows."""
    sections = [
        '<p align="center">\n'
        '  <img src="assets/divider-work.svg" width="100%" alt="06 — Open-Source Index">\n'
        '</p>'
    ]
    for group in groups:
        rows = []
        for entry in group["repos"]:
            meta = scanned.get(entry["repo"])
            if not meta or meta.get("missing"):
                continue
            slug = render_row.slug(entry["title"])
            alt = render_row.alt_text(entry["title"], entry.get("line") or "", meta)
            if meta.get("private"):
                tag = (
                    f'<img src="assets/rows/{slug}.svg" width="100%" '
                    f'alt="{escape(alt, quote=True)}">'
                )
            else:
                tag = (
                    f'<a href="{meta["html_url"]}"><img src="assets/rows/{slug}.svg" '
                    f'width="100%" alt="{escape(alt, quote=True)}"></a>'
                )
            rows.append(tag)
        if rows:
            sections.append(f"#### {group['name']}\n\n" + "\n".join(rows))
    return "\n\n".join(sections)


def _cell(detected: dict | None, meta: dict, declared: bool) -> str:
    if not detected:
        return "—"
    label = detected["label"]
    dagger = " †" if declared else ""
    if meta["private"] or not detected.get("evidence"):
        return f"{label}{dagger}"
    safe = urllib.parse.quote(detected["evidence"])
    url = f"{meta['html_url']}/blob/{meta['default_branch']}/{safe}"
    return f"[{label}]({url}){dagger}"


def matrix_block(rows: list[tuple[dict, dict]], now: datetime) -> str:
    if not rows:
        return "*Source scan refreshes automatically on the nightly GitHub Actions run.*"
    header = "| Project | " + " | ".join(LAYERS) + " | Idea → shipped |"
    rule = "|---|" + "---|" * (len(LAYERS) + 1)
    lines = [header, rule]
    for entry, meta in rows:
        title = entry["title"]
        name = title if meta["private"] else f"[{title}]({meta['html_url']})"
        cells = []
        for layer in LAYERS:
            declared = layer in (entry.get("declared") or {})
            cells.append(_cell(meta["detected"].get(layer), meta, declared))
        days = meta.get("shipped_days")
        shipped = "—" if days is None else f"{days} day" + ("" if days == 1 else "s")
        lines.append(f"| {name} | " + " | ".join(cells) + f" | {shipped} |")
    stamp = now.strftime("%Y-%m-%d")
    lines.append("")
    note = f"*Cells detected from source on {stamp}."
    if any("†" in line for line in lines):
        note = f"*Unmarked cells detected from source on {stamp}. † declared by me."
    lines.append(note + "*")
    return "\n".join(lines)


def footer_block(stack_line: str, links: dict) -> str:
    stack = " ".join((stack_line or "").split())
    parts = []
    if links.get("portfolio"):
        parts.append(f"[{links['portfolio'].split('//')[-1]}]({links['portfolio']})")
    if links.get("site"):
        parts.append(f"[{links['site'].split('//')[-1]}]({links['site']})")
    if links.get("x"):
        parts.append(f"[X]({links['x']})")
    if links.get("linkedin"):
        parts.append(f"[LinkedIn]({links['linkedin']})")
    if links.get("email"):
        parts.append(f"[{links['email']}](mailto:{links['email']})")
    return (
        f"### Set in\n\n{stack}\n\n"
        f"### Correspondence\n\n" + " · ".join(parts) + "\n\n"
        "### Colophon\n\n"
        "*Atelier HUD plates set in Ballet, IBM Plex Serif & JetBrains Mono — "
        "subsetted to WOFF2 and rebuilt nightly by GitHub Actions.*"
    )


def splice(readme: str, name: str, body: str) -> str:
    """Replace one marker block, leaving everything around it untouched."""
    pattern = re.compile(rf"(<!-- {name}:START -->)(.*?)(<!-- {name}:END -->)", re.S)
    if not pattern.search(readme):
        raise SystemExit(f"README.md is missing the {name} markers.")
    return pattern.sub(lambda m: f"{m.group(1)}\n\n{body}\n\n{m.group(3)}", readme)


def now_utc() -> datetime:
    return datetime.now(timezone.utc)
