#!/usr/bin/env python3
"""Rebuild Aaryan1524's Atelier HUD GitHub profile from projects.yml and live data.

  python scripts/build.py             full live build (GitHub API + SVG plates + README)
  python scripts/build.py --offline   rebuild SVG plates & README from data/analytics.json
  python scripts/build.py --check     fail if a rebuild would change anything
"""

from __future__ import annotations

import html
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

import analytics
import render_craft
import render_divider
import render_flagship
import render_hero
import render_journey
import render_readme
import render_row
import render_telemetry
import render_visualize
import scan

ROOT = Path(__file__).resolve().parent.parent
BORN = 2004
REPO_CACHE_PATH = ROOT / "data" / "repos_cache.json"


def load(name: str) -> dict:
    with (ROOT / name).open() as handle:
        return yaml.safe_load(handle)


def version_string(entries: list[dict], scanned: dict, ledger: dict,
                   now: datetime) -> str:
    major = now.year - BORN
    recent = now - timedelta(days=30)
    minor = sum(
        1 for entry in entries
        if (meta := scanned.get(entry["repo"]))
        and not meta.get("missing")
        and meta.get("pushed_at")
        and meta["pushed_at"] > recent
    )
    patch = int((ledger.get("contributions") or {}).get("total", 0))
    return f"v{major}.{minor}.{patch}"


def scan_report(entries: list[dict], scanned: dict, conflicts: list[str],
                now: datetime) -> str:
    """Hygiene notes for Aaryan. Never rendered on the page."""
    lines = [
        "# Scan report",
        "",
        f"Generated {now.strftime('%Y-%m-%d')} by `scripts/build.py`.",
        "This file is for me, not for visitors. Nothing here is published.",
        "",
        "## Listed repos needing attention",
        "",
    ]
    flagged = 0
    for entry in entries:
        meta = scanned.get(entry["repo"])
        notes = []
        if not meta or meta.get("missing"):
            notes.append("not found through the API (renamed, deleted, or token cannot see it)")
        else:
            if meta.get("has_readme") is False:
                notes.append("no README")
            if not meta.get("description"):
                notes.append("no repo description")
            if not meta.get("topics"):
                notes.append("no topics")
            if meta.get("archived"):
                notes.append("archived on GitHub")
            if not entry.get("line"):
                notes.append("no blurb in projects.yml")
        if notes:
            flagged += 1
            lines.append(f"- **{entry['repo']}** — " + "; ".join(notes))
    if not flagged:
        lines.append("- Nothing flagged.")

    lines += ["", "## Detection conflicts", ""]
    lines += [f"- {c}" for c in conflicts] or ["- None."]
    return "\n".join(lines) + "\n"


def _serialize_meta(meta: dict) -> dict:
    out = dict(meta)
    for k in ("pushed_at", "created_at"):
        if isinstance(out.get(k), datetime):
            out[k] = out[k].isoformat()
    return out


def _deserialize_meta(meta: dict) -> dict:
    out = dict(meta)
    for k in ("pushed_at", "created_at"):
        if isinstance(out.get(k), str):
            out[k] = datetime.fromisoformat(out[k].replace("Z", "+00:00"))
    return out


def write(path: Path, text: str, changed: list[str]) -> None:
    current = path.read_text() if path.exists() else None
    if current != text:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        changed.append(str(path.relative_to(ROOT)))


def main() -> int:
    check_only = "--check" in sys.argv
    offline = "--offline" in sys.argv
    config = load("projects.yml")
    rules = load("detect_rules.yml")
    now = render_readme.now_utc()

    owner = config["owner"]
    settings = config.get("settings", {})
    declared_mode = settings.get("table_mode") == "declared"

    ledger = analytics.collect(
        owner, now, traffic_repos=config.get("traffic_repos") or [], offline=offline
    )

    entries = [e for group in config["groups"] for e in group["repos"]]
    all_flags = config.get("flagships", [])
    flag_entries = [
        {"repo": f["repo"], "title": f["title"], "line": "", "in_matrix": True}
        for f in all_flags if f.get("repo")
    ]

    scanned: dict[str, dict] = {}
    conflicts: list[str] = []

    if offline and REPO_CACHE_PATH.exists():
        raw_cache = json.loads(REPO_CACHE_PATH.read_text())
        for k, v in raw_cache.items():
            scanned[k] = _deserialize_meta(v)
    else:
        for entry in flag_entries + entries:
            if entry["repo"] in scanned:
                continue
            meta = scan.scan_repo(entry, rules, want_matrix=True)
            if not meta.get("missing"):
                for layer, value in (entry.get("declared") or {}).items():
                    found = meta["detected"].get(layer)
                    if found and found["label"] != value:
                        conflicts.append(
                            f"{entry['repo']} · {layer}: declared `{value}`, "
                            f"scan found `{found['label']}` in `{found['evidence']}`"
                        )
                    meta["detected"][layer] = {"label": value, "evidence": None}
                if declared_mode:
                    for layer in scan.LAYERS:
                        if layer not in (entry.get("declared") or {}):
                            meta["detected"][layer] = None
            scanned[entry["repo"]] = meta

    version = version_string(entries, scanned, ledger, now)
    changed: list[str] = []

    # Persist analytics ledger & repo cache
    if not offline:
        write(analytics.LEDGER_PATH, analytics.save_ledger(ledger), changed)
        cache_dump = json.dumps(
            {k: _serialize_meta(v) for k, v in scanned.items() if not v.get("missing")},
            indent=2, sort_keys=True,
        ) + "\n"
        write(REPO_CACHE_PATH, cache_dump, changed)

    # Render Atelier HUD Plates
    hero_svg = render_hero.render(ledger, version)
    telemetry_svg = render_telemetry.render(ledger)
    visualize_svg = render_visualize.render(ledger)
    craft_svg = render_craft.render(config.get("craft") or {})
    journey_svg = render_journey.render(config.get("journey") or [])
    div_building = render_divider.render(
        "building", "03B // ACTIVE BUILDS", "Currently Building", "PRODUCTS · RESEARCH · WINS"
    )
    div_work = render_divider.render(
        "work", "06 // VERIFIED SHIP LOG", "Open-Source Index", "LIVE FROM GITHUB API"
    )

    write(ROOT / "assets" / "hero-atelier.svg", hero_svg, changed)
    write(ROOT / "assets" / "telemetry.svg", telemetry_svg, changed)
    write(ROOT / "assets" / "spotlight-visualize.svg", visualize_svg, changed)
    write(ROOT / "assets" / "craft-curiosity.svg", craft_svg, changed)
    write(ROOT / "assets" / "journey.svg", journey_svg, changed)
    write(ROOT / "assets" / "divider-building.svg", div_building, changed)
    write(ROOT / "assets" / "divider-work.svg", div_work, changed)

    for number, flag in enumerate(all_flags, start=1):
        write(
            ROOT / "assets" / f"flagship-{flag['key']}.svg",
            render_flagship.render(flag, number),
            changed,
        )

    # Build verified source-evidence matrix
    seen_matrix: set[str] = set()
    matrix_rows: list[tuple[dict, dict]] = []
    for entry in flag_entries + entries:
        repo = entry["repo"]
        if repo in seen_matrix:
            continue
        seen_matrix.add(repo)
        meta = scanned.get(repo)
        if entry.get("in_matrix") and meta and not meta.get("missing"):
            if sum(bool((meta.get("detected") or {}).get(layer)) for layer in scan.LAYERS) >= 3:
                matrix_rows.append((entry, meta))
    matrix_rows.sort(key=lambda row: row[1].get("pushed_at") or now, reverse=True)

    # Render open-source catalog rows
    for entry in entries:
        meta = scanned.get(entry["repo"])
        if not meta or meta.get("missing"):
            continue
        pushed = meta.get("pushed_at")
        meta["age_days"] = (now - pushed).days if pushed else None
        slug = render_row.slug(entry["title"])
        row_svg = render_row.render(
            entry["title"],
            entry.get("line") or "",
            meta,
            set((entry.get("declared") or {}).keys()),
        )
        write(ROOT / "assets" / "rows" / f"{slug}.svg", row_svg, changed)

    # Splice README.md marker blocks
    readme = (ROOT / "README.md").read_text()
    readme = render_readme.splice(
        readme, "HERO",
        render_readme.hero_block(html.escape(render_hero.alt_text(ledger), quote=True)),
    )
    readme = render_readme.splice(
        readme, "TELEMETRY",
        render_readme.telemetry_block(html.escape(render_telemetry.alt_text(ledger), quote=True), owner),
    )
    readme = render_readme.splice(
        readme, "SPOTLIGHT",
        render_readme.spotlight_block(html.escape(render_visualize.alt_text(ledger), quote=True)),
    )
    readme = render_readme.splice(
        readme, "FLAGSHIPS",
        render_readme.flagships_block(all_flags),
    )
    readme = render_readme.splice(
        readme, "CRAFT",
        render_readme.craft_block(
            html.escape(render_craft.alt_text(config.get("craft") or {}), quote=True),
            html.escape(render_journey.alt_text(config.get("journey") or []), quote=True),
        ),
    )
    readme = render_readme.splice(
        readme, "REPOS",
        render_readme.repos_block(config["groups"], scanned, now),
    )
    readme = render_readme.splice(
        readme, "MATRIX",
        render_readme.matrix_block(matrix_rows, now),
    )
    readme = render_readme.splice(
        readme, "FOOTER",
        render_readme.footer_block(config.get("stack_line", ""), config.get("links", {})),
    )
    write(ROOT / "README.md", readme, changed)
    write(ROOT / "scan-report.md", scan_report(entries, scanned, conflicts, now), changed)

    if check_only and changed:
        print("Rebuild would change: " + ", ".join(changed))
        return 1
    print(
        f"{version} · hero {len(hero_svg.encode()) // 1024} KB · "
        f"telemetry {len(telemetry_svg.encode()) // 1024} KB · "
        f"visualize {len(visualize_svg.encode()) // 1024} KB · "
        f"craft {len(craft_svg.encode()) // 1024} KB · "
        f"journey {len(journey_svg.encode()) // 1024} KB · "
        f"{len(matrix_rows)} matrix rows"
    )
    print("changed: " + (", ".join(changed) if changed else "nothing"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
