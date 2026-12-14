#!/usr/bin/env python3
"""Rebuild Aaryan1524's Atelier profile from projects.yml and live GitHub data.

  python scripts/build.py             full live build (GitHub API, paintings, SVGs, README)
  python scripts/build.py --offline   rebuild from data/analytics.json and data/repos_cache.json
  python scripts/build.py --check     fail if a rebuild would change anything

The fixed paintings live in assets/art/. Two paintings are repainted from data
on every build (Visualize's star curve and the Sākṣī referrer strokes) and are
embedded straight into their SVGs.
"""

from __future__ import annotations

import io
import json
import sys
from datetime import date, datetime
from pathlib import Path

import yaml
from PIL import Image

import analytics
import paint_data
import render_atelier as ra
import render_readme
import scan

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "assets" / "art"
REPO_CACHE_PATH = ROOT / "data" / "repos_cache.json"


def load(name: str) -> dict:
    with (ROOT / name).open() as handle:
        return yaml.safe_load(handle)


def scan_report(entries: list[dict], scanned: dict, now: datetime) -> str:
    lines = [
        "# Scan report", "",
        f"Generated {now.strftime('%Y-%m-%d')} by `scripts/build.py`.",
        "Internal hygiene notes. Nothing here is published.", "",
        "## Listed repos needing attention", "",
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


def art(name: str, height: int | None = None) -> tuple[bytes, tuple[int, int]]:
    """A fixed painting, optionally downscaled so the SVG embeds ~3x its display size, no more."""
    data = (ART / name).read_bytes()
    img = Image.open(io.BytesIO(data))
    if height and img.height > height:
        img = img.convert("RGBA").resize((round(img.width * height / img.height), height), Image.Resampling.LANCZOS)
        return paint_data.webp(img, 88), img.size
    return data, img.size


def encoded(img: Image.Image, width: int | None = None, quality: int = 86) -> tuple[bytes, tuple[int, int]]:
    if width and img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.Resampling.LANCZOS)
    return paint_data.webp(img, quality), img.size


def main() -> int:
    check_only = "--check" in sys.argv
    offline = "--offline" in sys.argv
    cfg = load("projects.yml")
    rules = load("detect_rules.yml")
    now = render_readme.now_utc()
    owner = cfg["owner"]

    ledger = analytics.collect(owner, now, traffic_repos=cfg.get("traffic_repos") or [], offline=offline)
    contrib = ledger.get("contributions") or {}
    vis = ledger.get("visualize") or {}

    if not offline:
        if vis.get("repo"):
            days = paint_data.star_days(vis["repo"])
            if days:
                vis["star_days"] = days
        # Keep the busiest 14-day window on record, so the evidence doesn't fade as traffic cools.
        repo = (cfg.get("saksi") or {}).get("repo")
        fortnight = paint_data.traffic_fortnight(repo) if repo else None
        best = ledger.get("saksi_best") or {}
        if fortnight and fortnight["visitors"] >= int(best.get("visitors", 0)):
            ledger["saksi_best"] = fortnight
        ledger.pop("strata", None)

    entries = [e for group in cfg["groups"] for e in group["repos"]]
    scanned: dict[str, dict] = {}
    if offline and REPO_CACHE_PATH.exists():
        scanned = {k: _deserialize_meta(v) for k, v in json.loads(REPO_CACHE_PATH.read_text()).items()}
    else:
        for entry in entries:
            scanned[entry["repo"]] = scan.scan_repo(entry, rules, want_matrix=False)

    changed: list[str] = []
    if not offline:
        write(analytics.LEDGER_PATH, analytics.save_ledger(ledger), changed)
        cache = {k: _serialize_meta(v) for k, v in scanned.items() if not v.get("missing")}
        write(REPO_CACHE_PATH, json.dumps(cache, indent=2, sort_keys=True) + "\n", changed)

    # ── Paintings drawn from data ──
    stars = int(vis.get("stars", 0))
    age = int(vis.get("age_days", 0))
    star_img = paint_data.star_curve(vis.get("star_days") or {}, vis.get("created_at") or now.date().isoformat(), now.date())
    stroke, _ = art("stroke.webp")

    # ── Stats ──
    # Total Visualize page views: every day the nightly build has saved before GitHub's 14-day window drops it.
    vis_repo = (cfg.get("saksi") or {}).get("repo", "")
    by_day = ((ledger.get("traffic") or {}).get(vis_repo) or {}).get("views_by_day") or {}
    views_total = sum(int(d.get("count", 0)) for d in by_day.values())
    first_day = date.fromisoformat(min(by_day)) if by_day else now.date()
    since = f"{first_day.strftime('%b')} {first_day.day}"
    numbers = {"stars": f"{stars:,}", "views": f"{views_total:,}"}
    labels = {s["key"]: s["label"].format(age=age, views_since=since) for s in cfg["stats"]}
    nums = {s["key"]: s["number"].format(**numbers) for s in cfg["stats"]}
    pictures = {
        "stars": (*encoded(star_img, 380), 40, True),
        "views": (*art("eye.webp", 120), 40, False),
        "calhacks": (*art("laurel.webp", 120), 40, False),
        "arxiv": (*art("paper.webp", 120), 40, False),
    }
    alts = {}
    for i, s in enumerate(cfg["stats"]):
        data, size, h, star = pictures[s["key"]]
        short = s.get("short", "").format(age=age, views_since=since) or None
        svg = ra.stat(data, size, h, nums[s["key"]], labels[s["key"]], first=(i == 0), star=star, short=short)
        write(ROOT / "assets" / f"stat-{s['key']}.svg", svg, changed)
        alts[s["key"]] = f"{nums[s['key']]}{' ★' if star else ''} — {labels[s['key']]}"

    # ── Section titles ──
    for key, sec in cfg["sections"].items():
        write(ROOT / "assets" / f"title-{key}.svg", ra.title(sec["numeral"], sec["word"], sec["deva"], sec["gloss"], stroke), changed)

    # ── Sākṣī: proof of use ──
    best = ledger.get("saksi_best")
    saksi_alt = "Visualize traffic: who visits, who clones it, and where they come from."
    if best:
        names = (cfg.get("saksi") or {}).get("referrers") or {}
        merged: dict[str, int] = {}
        for ref, uniques in best.get("referrers") or []:
            if ref in names:
                merged[names[ref]] = merged.get(names[ref], 0) + int(uniques)
        rows = sorted(merged.items(), key=lambda kv: -kv[1])[:8]
        strokes = paint_data.referrer_strokes(rows, width=1000, row_h=88)
        data, size = encoded(strokes, 760, 82)
        svg = ra.saksi(best, rows, data, size, *art("plate-visualize.webp", 90))
        write(ROOT / "assets" / "saksi.svg", svg, changed)
        saksi_alt = svg.split('aria-label="', 1)[1].split('"', 1)[0]

    # ── Signature ──
    write(ROOT / "assets" / "signature.svg", ra.signature(stroke, cfg.get("signature_place", "")), changed)

    # ── README ──
    write(ROOT / "README.md", render_readme.readme(cfg, scanned, now, alts, saksi_alt), changed)
    write(ROOT / "scan-report.md", scan_report(entries, scanned, now), changed)

    if check_only and changed:
        print("Rebuild would change: " + ", ".join(changed))
        return 1
    sizes = {p.name: p.stat().st_size // 1024 for p in (ROOT / "assets").glob("*.svg")}
    print("svg KB: " + ", ".join(f"{k} {v}" for k, v in sorted(sizes.items())))
    print("changed: " + (", ".join(changed) if changed else "nothing"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
