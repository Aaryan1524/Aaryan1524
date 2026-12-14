#!/usr/bin/env python3
"""Rebuild Aaryan1524's minimal GitHub profile from projects.yml and live GitHub data.

  python scripts/build.py             full live build (GitHub API + SVGs + README)
  python scripts/build.py --offline   rebuild SVGs & README from data/analytics.json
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
import render_dynamics
import render_hero
import render_readme
import render_systems
import scan

ROOT = Path(__file__).resolve().parent.parent
BORN = 2004
REPO_CACHE_PATH = ROOT / "data" / "repos_cache.json"


def load(name: str) -> dict:
    with (ROOT / name).open() as handle:
        return yaml.safe_load(handle)


def version_string(entries: list[dict], scanned: dict, ledger: dict, now: datetime) -> str:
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


def scan_report(entries: list[dict], scanned: dict, conflicts: list[str], now: datetime) -> str:
    lines = [
        "# Scan report",
        "",
        f"Generated {now.strftime('%Y-%m-%d')} by `scripts/build.py`.",
        "Internal hygiene notes. Nothing here is published.",
        "",
        "## Listed repos needing attention",
        "",
    ]
    flagged = 0
    for entry in entries:
        meta = scanned.get(entry["repo"])
        notes = []
        if not meta or meta.get("missing"):
            notes.append("not found via API")
        else:
            if meta.get("has_readme") is False:
                notes.append("no README")
            if not meta.get("description"):
                notes.append("no description")
            if not meta.get("topics"):
                notes.append("no topics")
            if meta.get("archived"):
                notes.append("archived")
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
    declared_mode = config.get("settings", {}).get("table_mode") == "declared"

    ledger = analytics.collect(
        owner, now, traffic_repos=config.get("traffic_repos") or [], offline=offline
    )

    entries = [e for group in config["groups"] for e in group["repos"]]
    sys_entries = [
        {"repo": s["repo"], "title": s["title"], "line": "", "in_matrix": True}
        for s in (config.get("systems") or []) if s.get("repo")
    ]

    scanned: dict[str, dict] = {}
    conflicts: list[str] = []

    if offline and REPO_CACHE_PATH.exists():
        raw_cache = json.loads(REPO_CACHE_PATH.read_text())
        for k, v in raw_cache.items():
            scanned[k] = _deserialize_meta(v)
    else:
        for entry in sys_entries + entries:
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

    if not offline:
        write(analytics.LEDGER_PATH, analytics.save_ledger(ledger), changed)
        cache_dump = json.dumps(
            {k: _serialize_meta(v) for k, v in scanned.items() if not v.get("missing")},
            indent=2, sort_keys=True,
        ) + "\n"
        write(REPO_CACHE_PATH, cache_dump, changed)

    # Render clean, unboxed transparent SVGs
    hero_svg = render_hero.render(ledger, version)
    dynamics_svg = render_dynamics.render(ledger)
    systems_svg = render_systems.render(config.get("systems") or [], ledger)
    exploring_svg = render_craft.render(config.get("exploring") or [], config.get("journey") or [])

    write(ROOT / "assets" / "hero-text.svg", hero_svg, changed)
    write(ROOT / "assets" / "dynamics.svg", dynamics_svg, changed)
    write(ROOT / "assets" / "systems.svg", systems_svg, changed)
    write(ROOT / "assets" / "exploring.svg", exploring_svg, changed)

    # Build source-verified stack matrix
    seen: set[str] = set()
    matrix_rows: list[tuple[dict, dict]] = []
    for entry in sys_entries + entries:
        repo = entry["repo"]
        if repo in seen:
            continue
        seen.add(repo)
        meta = scanned.get(repo)
        if entry.get("in_matrix") and meta and not meta.get("missing"):
            if sum(bool((meta.get("detected") or {}).get(layer)) for layer in scan.LAYERS) >= 3:
                matrix_rows.append((entry, meta))
    matrix_rows.sort(key=lambda row: row[1].get("pushed_at") or now, reverse=True)

    # Splice README.md marker blocks
    readme = (ROOT / "README.md").read_text()
    readme = render_readme.splice(
        readme, "HERO",
        render_readme.hero_block(html.escape(render_hero.alt_text(ledger), quote=True)),
    )
    readme = render_readme.splice(
        readme, "DYNAMICS",
        render_readme.dynamics_block(html.escape(render_dynamics.alt_text(ledger), quote=True), owner),
    )
    readme = render_readme.splice(
        readme, "SYSTEMS",
        render_readme.systems_block(html.escape(render_systems.alt_text(config.get("systems") or []), quote=True)),
    )
    readme = render_readme.splice(
        readme, "EXPLORING",
        render_readme.exploring_block(
            html.escape(render_craft.alt_text(config.get("exploring") or [], config.get("journey") or []), quote=True)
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
        f"dynamics {len(dynamics_svg.encode()) // 1024} KB · "
        f"systems {len(systems_svg.encode()) // 1024} KB · "
        f"exploring {len(exploring_svg.encode()) // 1024} KB · "
        f"{len(matrix_rows)} matrix rows"
    )
    print("changed: " + (", ".join(changed) if changed else "nothing"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
