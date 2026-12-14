"""Persistent analytics ledger and live GitHub metrics collector.

GitHub's traffic API only retains 14 days of views and clones, and unauthenticated
GraphQL calls aren't available locally. This module solves both:
  1. Persists daily traffic & star snapshots in data/analytics.json so every
     nightly Action run accumulates all-time views, unique visitors, clones,
     and star velocity history without ever losing older days.
  2. Fetches the 365-day contribution calendar via GraphQL when authenticated,
     and falls back cleanly to github.com/users/<owner>/contributions HTML so
     local builds always reflect real, current numbers.
"""

from __future__ import annotations

import json
import re
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import ghapi

ROOT = Path(__file__).resolve().parent.parent
LEDGER_PATH = ROOT / "data" / "analytics.json"

CONTRIB_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          firstDay
          contributionDays {
            contributionCount
            date
            weekday
          }
        }
      }
    }
  }
}
"""


def load_ledger() -> dict:
    if LEDGER_PATH.exists():
        try:
            return json.loads(LEDGER_PATH.read_text())
        except Exception:
            pass
    return {
        "updated_at": None,
        "account": {},
        "contributions": {},
        "visualize": {},
        "traffic": {},
        "daily_snapshots": {},
        "languages": [],
    }


def save_ledger(ledger: dict) -> str:
    return json.dumps(ledger, indent=2, sort_keys=True) + "\n"


def fetch_contributions_html(owner: str) -> dict | None:
    """Parse exact daily contribution counts from GitHub's public calendar page."""
    url = f"https://github.com/users/{owner}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "aaryan1524-profile-build"})
    try:
        html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
    except Exception:
        return None
    id_to_date = {
        cid: dt
        for dt, cid in re.findall(
            r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="(contribution-day-component-[^"]+)"',
            html,
        )
    }
    if not id_to_date:
        id_to_date = {
            cid: dt
            for cid, dt in re.findall(
                r'id="(contribution-day-component-[^"]+)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"',
                html,
            )
        }
    tips = dict(
        re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)</tool-tip>', html)
    )
    days: list[dict] = []
    for cid, dt in id_to_date.items():
        txt = tips.get(cid, "")
        m = re.match(r"(\d+)\s+contribution", txt)
        cnt = int(m.group(1)) if m else 0
        days.append({"date": dt, "count": cnt})
    if not days:
        return None
    days.sort(key=lambda d: d["date"])
    return _summarize_days(days)


def fetch_contributions_graphql(owner: str) -> tuple[dict | None, int | None]:
    """Fetch contribution calendar via GraphQL when a token is available."""
    if not ghapi.token(required=False):
        return None, None
    data = ghapi.graphql(CONTRIB_QUERY, {"login": owner})
    if not isinstance(data, dict):
        return None, None
    try:
        user = data["data"]["user"]
        followers = user["followers"]["totalCount"]
        cal = user["contributionsCollection"]["contributionCalendar"]
    except (KeyError, TypeError):
        return None, None
    days = []
    for week in cal.get("weeks", []):
        for day in week.get("contributionDays", []):
            days.append({"date": day["date"], "count": int(day["contributionCount"])})
    days.sort(key=lambda d: d["date"])
    return _summarize_days(days, total_override=cal.get("totalContributions")), followers


def _summarize_days(days: list[dict], total_override: int | None = None) -> dict:
    total = total_override if total_override is not None else sum(d["count"] for d in days)
    active = sum(1 for d in days if d["count"] > 0)
    peak = max(days, key=lambda d: d["count"]) if days else {"date": "", "count": 0}
    longest = cur = 0
    for d in days:
        if d["count"] > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    cur_streak = 0
    for i, d in enumerate(reversed(days)):
        if d["count"] > 0:
            cur_streak += 1
        elif i == 0:
            continue
        else:
            break
    months_map: dict[str, int] = defaultdict(int)
    for d in days:
        months_map[d["date"][:7]] += d["count"]
    monthly = sorted(months_map.items())[-12:]
    last_90 = sum(d["count"] for d in days[-90:])
    return {
        "total": total,
        "active_days": active,
        "total_days": len(days),
        "peak_count": peak["count"],
        "peak_date": peak["date"],
        "longest_streak": longest,
        "current_streak": cur_streak,
        "last_90_days": last_90,
        "monthly": [[m, c] for m, c in monthly],
        "daily": days[-366:],
    }


def fetch_public_account(owner: str) -> tuple[dict | None, list[dict]]:
    user = ghapi.get(f"/users/{owner}")
    repos: list[dict] = []
    page = 1
    while page <= 5:
        batch = ghapi.get(f"/users/{owner}/repos?per_page=100&sort=pushed&page={page}")
        if not isinstance(batch, list) or not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return (user if isinstance(user, dict) else None), repos


def merge_traffic(ledger: dict, repo_full: str) -> None:
    """Accumulate GitHub's 14-day views/clones window into persistent daily buckets."""
    if not ghapi.token(required=False):
        return
    bucket = ledger.setdefault("traffic", {}).setdefault(
        repo_full, {"views_by_day": {}, "clones_by_day": {}}
    )
    views = ghapi.get(f"/repos/{repo_full}/traffic/views")
    if isinstance(views, dict) and isinstance(views.get("views"), list):
        for item in views["views"]:
            day = str(item.get("timestamp", ""))[:10]
            if day:
                bucket["views_by_day"][day] = {
                    "count": int(item.get("count", 0)),
                    "uniques": int(item.get("uniques", 0)),
                }
    clones = ghapi.get(f"/repos/{repo_full}/traffic/clones")
    if isinstance(clones, dict) and isinstance(clones.get("clones"), list):
        for item in clones["clones"]:
            day = str(item.get("timestamp", ""))[:10]
            if day:
                bucket["clones_by_day"][day] = {
                    "count": int(item.get("count", 0)),
                    "uniques": int(item.get("uniques", 0)),
                }


def traffic_totals(ledger: dict) -> dict:
    views = unique_views = clones = unique_clones = days = 0
    for bucket in (ledger.get("traffic") or {}).values():
        v_map = bucket.get("views_by_day") or {}
        c_map = bucket.get("clones_by_day") or {}
        days = max(days, len(v_map), len(c_map))
        views += sum(v.get("count", 0) for v in v_map.values())
        unique_views += sum(v.get("uniques", 0) for v in v_map.values())
        clones += sum(c.get("count", 0) for c in c_map.values())
        unique_clones += sum(c.get("uniques", 0) for c in c_map.values())
    return {
        "views": views,
        "unique_views": unique_views,
        "clones": clones,
        "unique_clones": unique_clones,
        "tracked_days": days,
    }


def collect(owner: str, now: datetime, traffic_repos: list[str] | None = None,
            offline: bool = False) -> dict:
    """Update and return the persistent analytics ledger."""
    ledger = load_ledger()
    if offline:
        return ledger

    user, repos = fetch_public_account(owner)
    contrib, gql_followers = fetch_contributions_graphql(owner)
    if contrib is None:
        contrib = fetch_contributions_html(owner)

    if user and repos:
        non_forks = [r for r in repos if not r.get("fork")]
        total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
        total_forks = sum(int(r.get("forks_count", 0)) for r in repos)
        langs: dict[str, int] = defaultdict(int)
        for r in non_forks:
            if r.get("language"):
                langs[r["language"]] += 1
        top_langs = sorted(langs.items(), key=lambda kv: (-kv[1], kv[0]))

        ledger["account"] = {
            "login": owner,
            "public_repos": int(user.get("public_repos", len(repos))),
            "original_repos": len(non_forks),
            "followers": gql_followers if gql_followers is not None else int(user.get("followers", 0)),
            "total_stars": total_stars,
            "total_forks": total_forks,
        }
        ledger["languages"] = [[k, v] for k, v in top_langs]

        vis = next((r for r in repos if r.get("name", "").lower() == "visualize"), None)
        if vis:
            created = datetime.fromisoformat(vis["created_at"].replace("Z", "+00:00"))
            age_days = max(1, (now - created).days)
            stars = int(vis.get("stargazers_count", 0))
            forks = int(vis.get("forks_count", 0))
            ledger["visualize"] = {
                "repo": vis["full_name"],
                "stars": stars,
                "forks": forks,
                "created_at": vis["created_at"][:10],
                "pushed_at": (vis.get("pushed_at") or "")[:10],
                "age_days": age_days,
                "stars_per_day": round(stars / age_days, 1),
                "description": vis.get("description") or "",
            }

        day_key = now.strftime("%Y-%m-%d")
        ledger.setdefault("daily_snapshots", {})[day_key] = {
            "total_stars": total_stars,
            "total_forks": total_forks,
            "visualize_stars": ledger.get("visualize", {}).get("stars", 0),
            "followers": ledger["account"]["followers"],
        }

    if contrib:
        ledger["contributions"] = contrib

    for repo_full in (traffic_repos or []):
        merge_traffic(ledger, repo_full)

    ledger["updated_at"] = now.strftime("%Y-%m-%d")
    return ledger
