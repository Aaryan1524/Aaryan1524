"""Write the Atelier profile README from projects.yml and live data.

Only GitHub-safe HTML is used: images floated with align, fixed plate heights,
<sub> for every description (GitHub's one smaller size), and named anchors for
the in-page section links. Every section carries the same oil-painted language.
"""

from __future__ import annotations

from datetime import datetime, timezone
from html import escape

ART = "assets/art"
SECTION_ORDER = ["pancaratna", "abhyasa", "tapas", "jijnasa"]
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
    links = " · ".join(_a(label, url) for label, url in card.get("stack") or [])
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


def abhyasa(cfg: dict, scanned: dict, now: datetime) -> str:
    rows = []
    for group in cfg["groups"]:
        for entry in group["repos"]:
            meta = scanned.get(entry["repo"])
            if not meta or meta.get("missing"):
                continue
            rows.append((entry, meta))
    rows.sort(key=lambda r: r[1].get("pushed_at") or now, reverse=True)
    out = [title(cfg, "abhyasa")]
    for entry, meta in rows:
        lang = meta.get("language") or ""
        dab = DABS.get(lang, "other")
        stars = int(meta.get("stars") or 0)
        bits = [f"★ {stars:,}" if stars >= 2 else "", lang, relative(meta.get("pushed_at"), now)]  # a lone star is usually my own
        meta_line = " · ".join(b for b in bits if b)
        name = escape(entry["title"]) if meta.get("private") else _a(entry["title"], meta["html_url"])
        desc = escape(entry.get("line") or meta.get("description") or "")
        out.append(
            f'<p><img src="{ART}/dab-{dab}.webp" height="12" alt="{escape(lang or "code")}">&nbsp; '
            f'<b>{name}</b> &nbsp;<sub>{meta_line}</sub><br><sub>{desc}</sub></p>'
        )
    return "\n\n".join(out)


def tapas(cfg: dict, alt: str) -> str:
    return title(cfg, "tapas") + f'\n\n<p align="center"><img src="assets/tapas.svg" width="100%" alt="{escape(alt, quote=True)}"></p>'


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


def readme(cfg: dict, scanned: dict, now: datetime, stat_alts: dict[str, str], tapas_alt: str) -> str:
    blocks = [
        _block("HERO", hero(cfg)),
        _block("STATS", stats(cfg, stat_alts)),
        _block("PANCARATNA", pancaratna(cfg)),
        _block("ABHYASA", abhyasa(cfg, scanned, now)),
        _block("TAPAS", tapas(cfg, tapas_alt)),
        _block("JIJNASA", jijnasa(cfg)),
        _block("FOOTER", footer(cfg)),
    ]
    return "\n\n".join(blocks) + "\n"
