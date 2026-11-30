"""Render the Development log's public activity figures and calendar."""
from datetime import date, timedelta
from html import escape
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
    body = ['  <rect x="32" y="108" width="836" height="21" fill="#363936"/>']
    cursor = 32
    for index, ((key, label), color) in enumerate(zip(TYPES.items(), MIX_COLORS)):
        x = 32 + index * 213
        count = shares[key]
        body.append(f'  <text x="{x}" y="39" font-family="Arial,sans-serif" font-size="29" fill="{PAPER}">{label}</text>')
        body.append(f'  <text x="{x}" y="88" font-family="Arial,sans-serif" font-size="46" font-weight="700" fill="{color if count else PAPER}">{count}%</text>')
        if count:
            width = 836 * count / 100
            body.append(f'  <rect x="{cursor:.3f}" y="108" width="{width:.3f}" height="21" fill="{color}"/>')
            cursor += width
    return figure("Public contribution mix", mix_text(shares), 151, body)


def activity_notes(activity: dict) -> str:
    start, end = (date.fromisoformat(activity[key]) for key in ("from", "to"))
    shares = activity["mix"]
    lines = [
        f"**Public contribution mix** · {format_date(start)} – {format_date(end)}",
        "",
        mix_text(shares),
        "",
        "![Percentage split between commits, pull requests, issues and code reviews.](cards/activity-mix.svg)",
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
