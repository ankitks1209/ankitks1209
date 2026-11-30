"""Render the Development log's public activity figures and calendar."""
from datetime import date, timedelta
from html import escape
from math import cos, sin, tau
import re

from activity_data import TYPES

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
GRAPHITE = "#20221F"
PAPER = "#F3F0E8"
RAMP = ("#363936", "#4A64C7", "#728CEB", "#A1B3FF", "#DFE6FF")
MIX_COLORS = ("#9AAFFF", "#E16640", "#B8C3DA", "#DED7C7")


def format_date(day: date) -> str:
    return f"{MONTHS[day.month - 1]} {day.day}, {day.year}"


def figure(title: str, description: str, height: int, body: list[str]) -> str:
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img" aria-labelledby="title desc">',
        f'  <title id="title">{escape(title)}</title>',
        f'  <desc id="desc">{escape(description)}</desc>',
        f'  <rect x=".5" y=".5" width="899" height="{height - 1}" fill="{GRAPHITE}" stroke="#6D7166"/>',
        *body,
        "</svg>",
        "",
    ])


def calendar(days: list[tuple[date, int]]) -> str:
    if not days:
        return figure("Contribution calendar", "No contribution snapshot available.", 70, [
            f'  <text x="30" y="46" font-family="Arial,sans-serif" font-size="30" fill="{PAPER}">No contribution snapshot available</text>',
        ])

    # Keep missing dates blank. Only dated zero counts get an empty-day square.
    start = days[0][0] - timedelta(days=(days[0][0].weekday() + 1) % 7)
    columns = (days[-1][0] - start).days // 7 + 1
    step = min(18, 836 / columns)
    cell = min(15, step * .83)
    body = []
    final_month = (days[-1][0].year, days[-1][0].month)
    last_month, last_label = None, -9
    for day, count in days:
        column, row = divmod((day - start).days, 7)
        x, y = 32 + step * column, 57 + 19 * row
        month = (day.year, day.month)
        label_gap = 4 if month == final_month else 6
        if month != last_month and column - last_label >= label_gap:
            body.append(f'  <text x="{x:.2f}" y="39" font-family="Arial,sans-serif" font-size="28" fill="{PAPER}">{MONTHS[day.month - 1]}</text>')
            last_label = column
        last_month = month
        level = 0 if not count else 1 if count <= 2 else 2 if count <= 4 else 3 if count <= 8 else 4
        body.append(
            f'  <rect x="{x:.2f}" y="{y}" width="{cell:.2f}" height="15" rx="1.5" fill="{RAMP[level]}">'
            f'<title>{format_date(day)}: {count}</title></rect>'
        )

    body.append(f'  <path d="M32 197H868" stroke="#6D7166"/>')
    body.append(f'  <text x="32" y="231" font-family="Arial,sans-serif" font-size="27" fill="{PAPER}">GitHub contribution calendar</text>')
    body.append(f'  <text x="721" y="230" text-anchor="end" font-family="Arial,sans-serif" font-size="24" fill="{PAPER}">Less</text>')
    for step_index, color in enumerate(RAMP):
        body.append(f'  <rect x="{735 + 15 * step_index}" y="211" width="12" height="17" rx="1.5" fill="{color}"/>')
    body.append(f'  <text x="868" y="230" text-anchor="end" font-family="Arial,sans-serif" font-size="24" fill="{PAPER}">More</text>')
    desc = f"{sum(count for _, count in days):,} contributions across {sum(count > 0 for _, count in days):,} active days. Each square is one day. Brighter squares indicate more contributions."
    return figure("GitHub contribution calendar", desc, 249, body)


def mix_text(shares: dict) -> str:
    return " · ".join(f"{shares[key]}% {label.lower()}" for key, label in TYPES.items())


def activity_mix(shares: dict) -> str:
    cx, cy, radius = 214, 141, 84

    def point(distance: float, turn: float) -> str:
        angle = turn * tau
        return f"{cx + distance * sin(angle):.3f} {cy - distance * cos(angle):.3f}"

    ticks = " ".join(
        f"M{point(104, index / 48)}L{point(117 if index % 6 == 0 else 110, index / 48)}"
        for index in range(48)
    )
    body = [
        '  <defs><pattern id="dial-grid" width="16" height="16" patternUnits="userSpaceOnUse">'
        f'<path d="M0 16V0H16" fill="none" stroke="{PAPER}" stroke-opacity=".14"/>'
        '</pattern></defs>',
        '  <path d="M1 1H426L395 281H1Z" fill="#2848CD"/>',
        '  <path d="M1 1H426L395 281H1Z" fill="url(#dial-grid)"/>',
        f'  <circle cx="{cx}" cy="{cy}" r="{radius}" fill="#223DAA" stroke="#192D81" stroke-width="17"/>',
        f'  <path d="{ticks}" fill="none" stroke="{PAPER}" stroke-opacity=".63" stroke-width="1.35"/>',
        f'  <path d="M455 83H869M455 140H869M455 197H869" stroke="{PAPER}" stroke-opacity=".23"/>',
    ]

    used = 0
    for index, ((key, label), color) in enumerate(zip(TYPES.items(), MIX_COLORS)):
        share = shares[key]
        if share == 100:
            body.append(f'  <circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{color}" stroke-width="17"/>')
        elif share:
            body.append(
                f'  <path d="M{point(radius, used / 100)}A{radius} {radius} 0 {int(share > 50)} 1 '
                f'{point(radius, (used + share) / 100)}" fill="none" stroke="{color}" stroke-width="17"/>'
            )
        used += share

        y = 53 + index * 57
        swatch = color if share else "#686B63"
        body.append(f'  <rect x="456" y="{y - 10}" width="10" height="10" fill="{swatch}"/>')
        body.append(f'  <text x="484" y="{y + 6}" font-family="Arial,sans-serif" font-size="31" fill="{PAPER}">{label}</text>')
        body.append(f'  <text x="867" y="{y + 6}" text-anchor="end" font-family="Arial,sans-serif" font-size="36" font-weight="700" fill="{color if share else PAPER}">{share}%</text>')

    leader = max(TYPES, key=shares.__getitem__)
    headline = f"{shares[leader]}%" if used else "0%"
    caption = TYPES[leader] if used else "No activity"
    body.extend([
        f'  <text x="{cx}" y="150" text-anchor="middle" font-family="Arial,sans-serif" font-size="60" font-weight="700" fill="{PAPER}">{headline}</text>',
        f'  <text x="{cx}" y="183" text-anchor="middle" font-family="Arial,sans-serif" font-size="22" fill="{PAPER}">{caption}</text>',
    ])
    return figure("Public contribution mix dial", mix_text(shares), 282, body)


def activity_notes(activity: dict) -> str:
    start, end = (date.fromisoformat(activity[key]) for key in ("from", "to"))
    shares = activity["mix"]
    lines = [
        f"**Public contribution mix** · {format_date(start)} – {format_date(end)}",
        "",
        mix_text(shares),
        "",
        "![Contribution dial showing the share of commits, pull requests, issues and code reviews.](cards/activity-mix.svg)",
        "",
        f"**Public repository activity** · {format_date(end.replace(day=1))} – {format_date(end)}",
        "",
    ]
    repositories = activity["repositories"]
    commits = sum(row.get("commits", 0) for row in repositories.values())
    pulls = sum(row.get("pullRequests", 0) for row in repositories.values())
    created = sum("created" in row for row in repositories.values())
    commit_repos = sum(bool(row.get("commits")) for row in repositories.values())
    pull_repos = sum(bool(row.get("pullRequests")) for row in repositories.values())

    def quantity(number, word):
        return f"{number:,} {word if number == 1 else word + 's'}"

    lines.append(f"{quantity(commits, 'commit')} across {quantity(commit_repos, 'repo')} · "
                 f"{quantity(pulls, 'pull request')} opened across {quantity(pull_repos, 'repo')} · "
                 f"{quantity(created, 'repo')} created")
    if repositories:
        lines += ["", "<details>", "<summary>Repository breakdown</summary>", ""]
        items = sorted(repositories.items(), key=lambda item: (
            -item[1].get("commits", 0), -item[1].get("pullRequests", 0), item[0].lower()
        ))
        for repo, row in items:
            if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repo):
                raise ValueError("invalid public repository name")
            details = []
            if count := row.get("commits"):
                details.append(quantity(count, "commit"))
            if count := row.get("pullRequests"):
                states = row.get("pullRequestStates", {})
                qualifiers = ", ".join(f"{states[key]} {key}" for key in ("open", "merged", "closed") if states.get(key))
                details.append(quantity(count, "pull request") + (f" ({qualifiers})" if qualifiers else ""))
            if "created" in row:
                details.append(f"created {format_date(date.fromisoformat(row['created']))}")
            lines.append(f"- [{repo}](https://github.com/{repo}) · " + " · ".join(details))
        lines += ["", "</details>"]
    return "\n".join(lines)
