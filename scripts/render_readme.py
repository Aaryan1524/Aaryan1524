"""Write the Atelier profile README from projects.yml and live data.

Only GitHub-safe HTML is used: images floated with align, fixed plate heights,
<sub> for every description (GitHub's one smaller size), and named anchors for
the in-page section links. Every section carries the same oil-painted language.
"""

from __future__ import annotations

from datetime import datetime, timezone
from html import escape

ART = "assets/art"
SECTION_ORDER = ["pancaratna", "abhyasa", "jijnasa", "saksi"]
# Only links that lead to the project itself; technologies stay plain text.
PROJECT_LINKS = {"live ↗", "site ↗", "repository"}
DABS = {"Python": "python", "JavaScript": "javascript", "Rust": "rust", "TypeScript": "typescript"}


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def relative(when: datetime | None, now: datetime) -> str:
    if not when:
        return ""
    days = (now - when).days
    if days <= 0:
        return "today"
    if days < 30:
        return "1 day" if days == 1 else f"{days} days"
    months = days // 30
    return "1 month" if months == 1 else f"{months} months"


def _a(label: str, url: str | None) -> str:
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>' if url else escape(label)


def _block(name: str, body: str) -> str:
    return f"<!-- {name}:START -->\n\n{body.strip()}\n\n<!-- {name}:END -->"


# ── Blocks ──────────────────────────────────────────────────────────────────

def hero(cfg: dict) -> str:
    h = cfg["hero"]
    credits = "".join(escape(c.get("text", "")) + (_a(c["link"]["label"], c["link"]["url"]) if c.get("link") else "")
                      for c in h["credits"])
    return (
        '<p align="center">\n'
        f'  <img src="{ART}/kotinos-left.webp" width="8%" alt="">&nbsp;&nbsp;'
        f'<img src="{ART}/name-oil.webp" width="62%" alt="Aaryan Gajula, lettered in Ballet and painted in impasto oil">&nbsp;&nbsp;'
        f'<img src="{ART}/kotinos-right.webp" width="8%" alt="">\n'
        '</p>\n\n'
        f'<p align="center"><b>{escape(h["tagline"])}</b><br><sub><i>{credits}</i></sub></p>'
    )


def stats(cfg: dict, alts: dict[str, str]) -> str:
    imgs = "\n".join(
        f'  <a href="{escape(s["url"], quote=True)}"><img src="assets/stat-{s["key"]}.svg" width="24%" alt="{escape(alts[s["key"]], quote=True)}"></a>'
        for s in cfg["stats"]
    )
    nav = " · ".join(f'<a href="#{k}">{escape(cfg["sections"][k]["word"])}</a>' for k in SECTION_ORDER)
    site = cfg["links"]["portfolio"]
    return (
        f'<p align="center">\n{imgs}\n</p>\n\n'
        f'<p align="center"><sub>{nav} &nbsp;|&nbsp; <a href="{site}">{site.split("//")[-1]} ↗</a></sub></p>'
    )


def title(cfg: dict, key: str) -> str:
    sec = cfg["sections"][key]
    alt = f'{sec["word"]} ({sec["gloss"]})'
    return f'<a id="{key}"></a>\n<p><img src="assets/title-{key}.svg" width="100%" alt="{escape(alt, quote=True)}"></p>'


def _card(card: dict, side: str, featured: bool = False) -> str:
    alt = escape(card.get("plate_alt", card["title"]), quote=True)
    size = 'width="56%"' if featured else 'height="180"'
    img = f'<img src="{ART}/{card["plate"]}" align="{side}" {size} alt="{alt}">'
    if card.get("plate_url"):
        img = f'<a href="{escape(card["plate_url"], quote=True)}">{img}</a>'
    # Technologies stay plain text; a card whose line lists projects (link_stack) keeps them linked.
    links = " · ".join(_a(label, url) if (card.get("link_stack") or label in PROJECT_LINKS) else escape(label)
                       for label, url in card.get("stack") or [])
    credit = f'<i>{escape(card["credit"])}</i>' + (f" — {links}" if links else "")
    return (
        f"{img}\n\n"
        f'<h3>{_a(card["title"], card.get("url"))}</h3>\n'
        f'<p><sub>{escape(card["desc"])}</sub><br><sub>{credit}</sub></p>\n\n'
        f'<br clear="{side}">'
    )


def pancaratna(cfg: dict) -> str:
    out = [title(cfg, "pancaratna")]
    sides = ["right", "left"]
    i = 0
    for card in cfg["flagships"]:
        if card.get("featured"):
            out.append(_card(card, "left", featured=True))
        else:
            out.append(_card(card, sides[i % 2]))
            i += 1
    return "\n\n".join(out)


def _repo_line(entry: dict, meta: dict, now: datetime) -> str:
    lang = meta.get("language") or ""
    dab = DABS.get(lang, "other")
    stars = int(meta.get("stars") or 0)
    bits = [f"★ {stars:,}" if stars >= 2 else "", lang, relative(meta.get("pushed_at"), now)]  # a lone star is usually my own
    meta_line = " · ".join(b for b in bits if b)
    name = escape(entry["title"]) if meta.get("private") else _a(entry["title"], meta["html_url"])
    desc = escape(entry.get("line") or meta.get("description") or "")
    return (f'<p><img src="{ART}/dab-{dab}.webp" height="12" alt="{escape(lang or "code")}">&nbsp; '
            f'<b>{name}</b> &nbsp;<sub>{meta_line}</sub><br><sub>{desc}</sub></p>')


def abhyasa(cfg: dict, scanned: dict, now: datetime) -> str:
    out = [title(cfg, "abhyasa")]
    for group in cfg["groups"]:
        rows = [(e, scanned[e["repo"]]) for e in group["repos"]
                if scanned.get(e["repo"]) and not scanned[e["repo"]].get("missing")]
        rows.sort(key=lambda r: r[1].get("pushed_at") or now, reverse=True)
        lines = "\n\n".join(_repo_line(e, m, now) for e, m in rows)
        if group.get("collapsed"):
            out.append(f"<details>\n<summary><sub>{escape(group['name'])} ({len(rows)})</sub></summary>\n\n{lines}\n\n</details>")
        else:
            out.append(lines)
    return "\n\n".join(out)


def saksi(cfg: dict, alt: str) -> str:
    repo = cfg["saksi"]["repo"]
    return (title(cfg, "saksi") + f'\n\n<p><a href="https://github.com/{repo}">'
            f'<img src="assets/saksi.svg" width="100%" alt="{escape(alt, quote=True)}"></a></p>')


def jijnasa(cfg: dict) -> str:
    return "\n\n".join([title(cfg, "jijnasa")] + [_card(c, "left") for c in cfg["jijnasa"]])


def footer(cfg: dict) -> str:
    links = cfg["links"]
    parts = [
        _a(links["portfolio"].split("//")[-1], links["portfolio"]),
        _a(links["site"].split("//")[-1].removeprefix("www."), links["site"]),
        _a("X", links["x"]),
        _a("LinkedIn", links["linkedin"]),
        _a("Email", f'mailto:{links["email"]}'),
    ]
    return (
        '<p align="right"><img src="assets/signature.svg" width="200" alt="इति — signed, Aaryan"></p>\n\n'
        f'<p align="center">{" · ".join(parts)}</p>'
    )


def readme(cfg: dict, scanned: dict, now: datetime, stat_alts: dict[str, str], saksi_alt: str) -> str:
    blocks = [
        _block("HERO", hero(cfg)),
        _block("STATS", stats(cfg, stat_alts)),
        _block("PANCARATNA", pancaratna(cfg)),
        _block("ABHYASA", abhyasa(cfg, scanned, now)),
        _block("JIJNASA", jijnasa(cfg)),
        _block("SAKSI", saksi(cfg, saksi_alt)),
        _block("FOOTER", footer(cfg)),
    ]
    return "\n\n".join(blocks) + "\n"
