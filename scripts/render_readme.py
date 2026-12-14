"""Render minimal, unboxed GitHub README marker blocks.

Uses transparent adaptive SVGs for editorial visuals and native GitHub Markdown
for the clickable open-source index and source-verified stack evidence table.
"""

from __future__ import annotations

import re
import urllib.parse
from datetime import datetime, timezone
from html import escape

from scan import LAYERS

MARKERS = ["HERO", "DYNAMICS", "SYSTEMS", "EXPLORING", "REPOS", "MATRIX", "FOOTER"]


def relative(when: datetime | None, now: datetime) -> str:
    if not when:
        return "—"
    days = (now - when).days
    if days <= 0:
        return "today"
    if days == 1:
        return "1d ago"
    if days < 30:
        return f"{days}d ago"
    months = days // 30
    return f"{months}mo ago"


def hero_block(hero_alt: str) -> str:
    """Transparent stepped Ballet typography alongside the Alla Prima oil-painted Iron Man."""
    return (
        '<p align="center">\n'
        f'  <a href="https://aaryangajula.com">'
        f'<img src="assets/hero-text.svg" width="56%" alt="{hero_alt}"></a>'
        '&nbsp;\n'
        '  <a href="https://aaryangajula.com">\n'
        '    <picture>\n'
        '      <source media="(prefers-color-scheme: dark)" srcset="assets/ironman-oil-dark.webp">\n'
        '      <source media="(prefers-color-scheme: light)" srcset="assets/ironman-oil-light.webp">\n'
        '      <img src="assets/ironman-oil-dark.webp" width="40%" alt="Alla Prima impasto oil painting of Iron Man with subtle magnetic dipole field lines">\n'
        '    </picture>\n'
        '  </a>\n'
        '</p>'
    )


def dynamics_block(dyn_alt: str, owner: str) -> str:
    views_badge = (
        f"https://komarev.com/ghpvc/?username={owner}"
        "&label=VIEWS&color=eab963&labelColor=0d1117&style=flat-square"
    )
    return (
        '<p align="center">\n'
        f'  <img src="assets/dynamics.svg" width="100%" alt="{dyn_alt}">\n'
        '</p>\n\n'
        '<p align="center">\n'
        f'  <img src="{views_badge}" alt="Live GitHub profile views">&nbsp;&nbsp;·&nbsp;&nbsp;'
        '<a href="https://aaryangajula.com"><strong>aaryangajula.com ↗</strong></a>'
        '&nbsp;&nbsp;·&nbsp;&nbsp;'
        '<a href="https://github.com/Aaryan1524/Visualize"><strong>Visualize ↗</strong></a>'
        '&nbsp;&nbsp;·&nbsp;&nbsp;'
        '<a href="https://www.tevarta.com"><strong>Te Vārtā ↗</strong></a>'
        '&nbsp;&nbsp;·&nbsp;&nbsp;'
        '<a href="https://arxiv.org/abs/2608.15273"><strong>arXiv:2608.15273 ↗</strong></a>\n'
        '</p>'
    )


def systems_block(sys_alt: str) -> str:
    return (
        '<p align="center">\n'
        f'  <a href="https://github.com/Aaryan1524/Visualize">'
        f'<img src="assets/systems.svg" width="100%" alt="{sys_alt}"></a>\n'
        '</p>'
    )


def exploring_block(exp_alt: str) -> str:
    return (
        '<p align="center">\n'
        f'  <img src="assets/exploring.svg" width="100%" alt="{exp_alt}">\n'
        '</p>'
    )


def repos_block(groups: list[dict], scanned: dict, now: datetime) -> str:
    """Clean, scannable native Markdown repository index."""
    lines = [
        "### Open-source index",
        "",
        "| Repository | What it does | Stack | Activity |",
        "|---|---|---|---|",
    ]
    for group in groups:
        for entry in group["repos"]:
            meta = scanned.get(entry["repo"])
            if not meta or meta.get("missing"):
                continue
            title = entry["title"]
            name = title if meta.get("private") else f"[**{title}**]({meta['html_url']})"
            stars = int(meta.get("stars") or 0)
            if stars >= 2:
                name += f" &nbsp;`★ {stars:,}`"
            desc = entry.get("line") or meta.get("description") or "—"
            lang = meta.get("language") or "—"
            act = relative(meta.get("pushed_at"), now)
            lines.append(f"| {name} | {desc} | `{lang}` | {act} |")
    return "\n".join(lines)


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
        f"<p><sub><strong>Stack:</strong> {stack}</sub></p>\n\n"
        f"<p>" + " · ".join(parts) + "</p>\n\n"
        "<p><sub><em>Hero painted via structure-tensor impasto over <code>ironman.glb</code> + dipole field <code>r = L sin²θ</code>. "
        "Typography set in Ballet, IBM Plex Serif &amp; JetBrains Mono; telemetry rebuilt nightly by GitHub Actions.</em></sub></p>"
    )


def splice(readme: str, name: str, body: str) -> str:
    pattern = re.compile(rf"(<!-- {name}:START -->)(.*?)(<!-- {name}:END -->)", re.S)
    if not pattern.search(readme):
        raise SystemExit(f"README.md is missing the {name} markers.")
    return pattern.sub(lambda m: f"{m.group(1)}\n\n{body}\n\n{m.group(3)}", readme)


def now_utc() -> datetime:
    return datetime.now(timezone.utc)
