#!/usr/bin/env python3
"""Render the Editorial Blue profile README and its generated SVGs.

    python scripts/render_cards.py            render from the checked-in snapshot
    STATIC=1 python scripts/render_cards.py   render without motion and preview the artwork
    SAMPLE=1 python scripts/render_cards.py   preview fixture data without publishing it
    DATA_FILE=path python scripts/render_cards.py   use an alternate GitHub snapshot

Edit scripts/profile.md for the written content, scripts/editorial-hero.svg for
the masthead, and the award and project illustrations directly in cards/.
"""
from __future__ import annotations

import base64
from collections import defaultdict
from datetime import date, timedelta
import html
import json
import os
from pathlib import Path
import random
import re
import tempfile

from fontTools import subset


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "cards"
DATA_FILE = Path(os.environ.get("DATA_FILE", ROOT / "data" / "contributions.json"))
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
GRAPHITE = "#20221F"
PAPER = "#F3F0E8"
RULE = "#6D7166"
MOTION = """
    @media (prefers-reduced-motion: no-preference) {
      .orbit-turn{animation:orbit 4.5s linear}
      .trace{animation:draw 1.2s ease-out .4s backwards}
    }
    @keyframes orbit{from{transform:rotate(-25deg)}to{transform:rotate(0deg)}}
    @keyframes draw{from{stroke-dasharray:1;stroke-dashoffset:1}
                    to{stroke-dasharray:1;stroke-dashoffset:0}}
"""


def display_font() -> str:
    """Reuse the repository's display font, embedding only the masthead glyphs."""
    path = ROOT / "fonts" / "InstrumentSerif-Regular.ttf"
    options = subset.Options()
    options.hinting = False
    options.layout_features = ["kern", "liga"]
    font = subset.load_font(path, options)
    font.recalcTimestamp = False
    font.flavor = "woff"
    sub = subset.Subsetter(options=options)
    sub.populate(text="Still building.")
    sub.subset(font)
    with tempfile.TemporaryFile() as output:
        font.save(output)
        output.seek(0)
        encoded = base64.b64encode(output.read()).decode("ascii")
    return f'@font-face{{font-family:"Instrument Serif";src:url(data:font/woff;base64,{encoded}) format("woff")}}'


def hero_cards(static: bool) -> dict[str, str]:
    template = (ROOT / "scripts" / "editorial-hero.svg").read_text(encoding="utf-8")
    template = template.replace("/* FONT */", display_font())
    marker = "    /* MOTION */\n"
    still = template.replace(marker, "")
    animated = template.replace(marker, MOTION.lstrip("\n"))
    return {"hero.svg": still if static else animated, "hero-static.svg": still}


def load_snapshot() -> tuple[str, list[tuple[date, int]]]:
    snapshot = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    login = snapshot["login"]
    if not isinstance(login, str) or not re.fullmatch(r"[A-Za-z0-9-]+", login):
        raise ValueError("invalid GitHub login")
    if not isinstance(snapshot["days"], list):
        raise ValueError("expected a list of contribution days")
    days = {}
    for row in snapshot["days"]:
        current = date.fromisoformat(row["date"])
        count = row["count"]
        if current in days or type(count) is not int or count < 0:
            raise ValueError(f"invalid contribution count or duplicate date for {current}")
        days[current] = count
    return login, sorted(days.items())


def format_date(day: date) -> str:
    return f"{MONTHS[day.month - 1]} {day.day}, {day.year}"


def render_activity(days: list[tuple[date, int]]) -> tuple[str, str]:
    if not days:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="76" viewBox="0 0 900 76" role="img" aria-labelledby="title">\n'
            f'  <title id="title">No contribution snapshot available</title>\n'
            f'  <rect width="900" height="76" fill="{GRAPHITE}"/>\n'
            f'  <text x="18" y="48" fill="{PAPER}" font-family="Arial,sans-serif" font-size="32">No contribution snapshot available</text>\n'
            f'</svg>\n',
            "",
        )

    monthly: dict[tuple[int, int], int] = defaultdict(int)
    for day, count in days:
        monthly[day.year, day.month] += count
    months = list(monthly.items())
    series = ", ".join(f"{MONTHS[month - 1]} {year}: {count}" for (year, month), count in months)
    maximum = max(1, max(monthly.values()))
    step = 828 / len(months)
    bar_width = min(34, step * .60)
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="184" viewBox="0 0 900 184" role="img" aria-labelledby="title desc">',
        '  <title id="title">Monthly GitHub contributions</title>',
        f'  <desc id="desc">{series}</desc>',
        f'  <rect x=".5" y=".5" width="899" height="183" fill="{GRAPHITE}" stroke="{RULE}"/>',
        f'  <path d="M30 48H870M30 86H870" fill="none" stroke="{RULE}" stroke-dasharray="2 3"/>',
        f'  <path d="M30 124H870" fill="none" stroke="{PAPER}" stroke-width=".9"/>',
    ]
    for index, ((year, month), count) in enumerate(months):
        center = 36 + step * (index + .5)
        month_name = MONTHS[month - 1]
        if count:
            height = max(2, (count / maximum) * 76)
            top = 124 - height
            body.append(
                f'  <rect x="{center - bar_width / 2:.2f}" y="{top:.2f}" '
                f'width="{bar_width:.2f}" height="{height:.2f}" fill="#9AAFFF">'
                f'<title>{month_name} {year}: {count}</title></rect>'
            )
            if len(months) <= 13:
                body.append(
                    f'  <text x="{center:.2f}" y="{top - 9:.2f}" text-anchor="middle" '
                    f'font-family="Arial,sans-serif" font-size="25" fill="{PAPER}">{count:,}</text>'
                )
        else:
            body.append(f'  <path d="M{center - 2:.2f} 115h4" stroke="{PAPER}" stroke-width="1.15"/>')
        if index in (0, len(months) - 1) or (index % 3 == 0 and index < len(months) - 2):
            label = f"{month_name} {str(year)[-2:]}" if len(months) <= 6 else month_name
            body.append(
                f'  <text x="{center:.2f}" y="163" text-anchor="middle" font-family="Arial,sans-serif" '
                f'font-size="32" fill="{PAPER}">{label}</text>'
            )
    body.append("</svg>")
    return "\n".join(body) + "\n", series


def readme(login: str, days: list[tuple[date, int]], monthly_counts: str) -> str:
    source = (ROOT / "scripts" / "profile.md").read_text(encoding="utf-8")
    marker = "<!-- ACTIVITY -->"
    if source.count(marker) != 1:
        raise ValueError("scripts/profile.md must contain one activity marker")
    link = f"[View GitHub activity](https://github.com/{login})"
    if days:
        total = sum(count for _, count in days)
        active = sum(count > 0 for _, count in days)
        contribution_word = "contribution" if total == 1 else "contributions"
        day_word = "day" if active == 1 else "days"
        window = f"{format_date(days[0][0])} – {format_date(days[-1][0])}"
        activity = (
            f"**{total:,} {contribution_word} across {active:,} active {day_word}** · {window}\n\n"
            f"![Monthly GitHub contribution counts. {monthly_counts}.](cards/activity.svg)\n\n"
            f"{link}"
        )
    else:
        activity = f"No contribution snapshot is available. {link}"
    return (
        "<!-- Generated by scripts/render_cards.py from scripts/profile.md and GitHub data. -->\n\n"
        + source.replace(marker, activity)
    )


def sample_days() -> list[tuple[date, int]]:
    rng = random.Random(7)
    start = date(2025, 1, 1)
    return [(start + timedelta(days=offset), rng.choice((0, 0, 0, 1, 2, 5))) for offset in range(365)]


def artwork_preview(hero: str, activity: str, sample: bool) -> None:
    label = "Artwork preview with fixture activity" if sample else "Still Building artwork preview"
    illustrations = ("orchestrate.svg", "ghostaudit.svg", "goalguard.svg", "revenue-recovery.svg")
    images = "\n".join(
        f'<figure><img src="{name}" alt="{html.escape(name.removesuffix(".svg"))}"></figure>'
        for name in illustrations
    )
    # Isolate inline SVGs so the hero and activity can reuse IDs safely.
    hero_uri = base64.b64encode(hero.encode()).decode("ascii")
    chart_uri = base64.b64encode(activity.encode()).decode("ascii")
    (OUT / "preview.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        f'<title>{label}</title>'
        '<style>body{margin:24px auto;padding:0 16px;max-width:900px;font:16px system-ui}'
        'figure{margin:24px 0}img{display:block;max-width:100%;height:auto}</style>'
        f'<h1>{label}</h1>'
        f'<figure><img src="data:image/svg+xml;base64,{hero_uri}" alt="Still Building masthead"></figure>'
        f'{images}'
        f'<figure><img src="data:image/svg+xml;base64,{chart_uri}" alt="Monthly activity graph"></figure></html>',
        encoding="utf-8",
    )


def main() -> None:
    static = os.environ.get("STATIC") == "1"
    sample = os.environ.get("SAMPLE") == "1"
    if sample:
        print("SAMPLE=1: fixture activity written only to cards/preview.html.")
        days = sample_days()
    else:
        try:
            login, days = load_snapshot()
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise SystemExit(f"Cannot use contribution snapshot {DATA_FILE}: {error}") from error

    cards = hero_cards(static)
    cards["activity.svg"], monthly_counts = render_activity(days)
    OUT.mkdir(exist_ok=True)
    if not sample:
        markdown = readme(login, days, monthly_counts)
        for name, svg in cards.items():
            (OUT / name).write_text(svg, encoding="utf-8")
            print(f"cards/{name}: {len(svg.encode()):,} bytes")
        (ROOT / "README.md").write_text(markdown, encoding="utf-8")
    if static or sample:
        artwork_preview(cards["hero.svg"], cards["activity.svg"], sample)


if __name__ == "__main__":
    main()
