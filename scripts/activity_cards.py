"""Render the Development log's public activity figures and calendar."""
from datetime import date, timedelta
from html import escape
import re

from activity_data import TYPES

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
GRAPHITE = "#20221F"
PAPER = "#F3F0E8"
RAMP = ("#363936", "#4A64C7", "#728CEB", "#A1B3FF", "#DFE6FF")
BLUE = "#2848CD"
TERRACOTTA = "#9E3D25"
MIX_COLORS = (BLUE, TERRACOTTA, "#506384", "#79664C")


def format_date(day: date) -> str:
    return f"{MONTHS[day.month - 1]} {day.day}, {day.year}"


def figure(title: str, description: str, height: int, body: list[str], background: str = GRAPHITE) -> str:
    border = "#B6B3A9" if background == PAPER else "#6D7166"
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img" aria-labelledby="title desc">',
        f'  <title id="title">{escape(title)}</title>',
        f'  <desc id="desc">{escape(description)}</desc>',
        f'  <rect x=".5" y=".5" width="899" height="{height - 1}" fill="{background}" stroke="{border}"/>',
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
    body = [
        '  <defs><pattern id="route-grid" width="14" height="14" patternUnits="userSpaceOnUse">'
        '<circle cx="2" cy="2" r=".75" fill="#B9B5AB"/></pattern></defs>',
        '  <path d="M1 1H212L182 283H1Z" fill="#2848CD"/>',
        '  <path d="M213 21H596V263H187Z" fill="url(#route-grid)"/>',
        f'  <path d="M37 33H176M37 269H149" stroke="{PAPER}" stroke-opacity=".49"/>',
        f'  <path d="M49 186V82m0 73c0-32 33-34 33-57" fill="none" stroke="{PAPER}" stroke-width="2.5"/>',
        f'  <circle cx="49" cy="82" r="5" fill="{PAPER}"/><circle cx="82" cy="98" r="5" fill="#E16640" stroke="{PAPER}"/>',
        f'  <circle cx="49" cy="186" r="5" fill="{PAPER}"/>',
        f'  <text x="35" y="220" font-family="Georgia,serif" font-size="36" fill="{PAPER}">Activity</text>',
        f'  <text x="35" y="253" font-family="Georgia,serif" font-size="36" fill="{PAPER}">mix</text>',
        '  <path d="M631 76H869M631 140H869M631 204H869" stroke="#C4C0B4"/>',
    ]
    top = 111
    for index, ((key, label), color) in enumerate(zip(TYPES.items(), MIX_COLORS)):
        share = shares[key]
        y = 46 + index * 64
        if share:
            thickness = share * .56
            upper, lower = y - thickness / 2, y + thickness / 2
            body.append(
                f'  <path d="M193 {top:.2f} C338 {top:.2f} 415 {upper:.2f} 607 {upper:.2f}'
                f'H615V{lower:.2f}H607C415 {lower:.2f} 338 {top + thickness:.2f} 193 {top + thickness:.2f}Z" fill="{color}"/>'
            )
            top += thickness
        else:
            body.append(f'  <path d="M558 {y}H607" stroke="#827F74" stroke-dasharray="2 5"/>')
            body.append(f'  <circle cx="615" cy="{y}" r="4" fill="{PAPER}" stroke="#827F74"/>')
        body.append(f'  <text x="635" y="{y + 9}" font-family="Arial,sans-serif" font-size="25" fill="{GRAPHITE}">{label}</text>')
        body.append(f'  <text x="871" y="{y + 11}" text-anchor="end" font-family="Arial,sans-serif" font-size="33" font-weight="700" fill="{color if share else GRAPHITE}">{share}%</text>')
    return figure("Public contribution branches", mix_text(shares), 284, body, background=PAPER)


def repository_rows(repositories: dict) -> list:
    return sorted(repositories.items(), key=lambda item: (
        -item[1].get("commits", 0), -item[1].get("pullRequests", 0), item[0].lower()
    ))


def pull_status(row: dict) -> str:
    states = row.get("pullRequestStates", {})
    return ", ".join(f"{states[key]} {key}" for key in ("open", "merged", "closed") if states.get(key))


def repository_ledger(activity: dict) -> str:
    rows = repository_rows(activity["repositories"])
    end = date.fromisoformat(activity["to"])
    visible = rows[:6]
    month = f"{MONTHS[end.month - 1]} {end.year}"
    body = [
        '  <defs><clipPath id="repository-name"><rect x="82" width="323" height="900"/></clipPath></defs>',
        f'  <rect x="1" y="1" width="898" height="60" fill="{BLUE}"/>',
        f'  <text x="29" y="40" font-family="Georgia,serif" font-size="35" fill="{PAPER}">Repository activity</text>',
        f'  <text x="871" y="38" text-anchor="end" font-family="Arial,sans-serif" font-size="29" fill="{PAPER}">{month}</text>',
    ]
    if not visible:
        body.append(f'  <text x="30" y="118" font-family="Arial,sans-serif" font-size="27" fill="{PAPER}">No public repository activity recorded</text>')
        return figure("Public repository activity", f"{month}: no public repository activity recorded.", 148, body)

    headings = [(76, "Repository"), (467, "Commits"), (638, "Pull requests"), (817, "Created")]
    for index, (x, label) in enumerate(headings):
        align = "start" if index == 0 else "middle"
        body.append(f'  <text x="{x}" y="98" text-anchor="{align}" font-family="Arial,sans-serif" font-size="26" fill="#D0D2C8">{label}</text>')
    body.append(f'  <path d="M31 116H869M42 127V{133 + 54 * len(visible)}" stroke="#73796D"/>')
    for index, (repository, row) in enumerate(visible):
        y = 150 + 54 * index
        short = repository.rsplit("/", 1)[-1]
        name = escape(short if len(short) <= 22 else short[:20] + "…")
        state = escape(pull_status(row))
        marker = "#9AAFFF" if row.get("commits") else "#E16640"
        created = date.fromisoformat(row["created"]) if "created" in row else None
        created_text = f"{MONTHS[created.month - 1]} {created.day}" if created else "—"
        body.extend([
            f'  <path d="M42 {y - 16}q0 16 14 16h8" fill="none" stroke="#73796D" stroke-width="1.5"/>',
            f'  <circle cx="65" cy="{y}" r="4" fill="{marker}"/>',
            f'  <text x="84" y="{y + 8}" font-family="Arial,sans-serif" font-size="28" fill="{PAPER}" clip-path="url(#repository-name)">{name}</text>',
            f'  <text x="467" y="{y + 8}" text-anchor="middle" font-family="Arial,sans-serif" font-size="28" font-weight="700" fill="{marker if row.get("commits") else PAPER}">{row.get("commits") or "—"}</text>',
            f'  <text x="638" y="{y if state else y + 8}" text-anchor="middle" font-family="Arial,sans-serif" font-size="27" font-weight="700" fill="{PAPER}">{row.get("pullRequests") or "—"}</text>',
            f'  <text x="817" y="{y + 8}" text-anchor="middle" font-family="Arial,sans-serif" font-size="26" fill="{PAPER}">{created_text}</text>',
            f'  <path d="M76 {y + 26}H869" stroke="#53574E"/>',
        ])
        if state:
            body.append(f'  <text x="638" y="{y + 19}" text-anchor="middle" font-family="Arial,sans-serif" font-size="17" fill="#D0D2C8">{state}</text>')
    height = 140 + 54 * len(visible)
    description = f"{month}. Commits, pull requests and creation dates are listed in the expandable repository breakdown."
    if len(rows) > len(visible):
        body.append(f'  <text x="84" y="{height + 9}" font-family="Arial,sans-serif" font-size="23" fill="{PAPER}">Showing {len(visible)} of {len(rows)} repositories</text>')
        height += 28
    return figure("Public repository activity", description, height, body)


def activity_notes(activity: dict) -> str:
    start, end = (date.fromisoformat(activity[key]) for key in ("from", "to"))
    shares = activity["mix"]
    lines = [
        f"**Public contribution mix** · {format_date(start)} – {format_date(end)}",
        "",
        mix_text(shares),
        "",
        "![Git-style branches sized by the share of commits, pull requests, issues and code reviews.](cards/activity-mix.svg)",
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
    lines += ["", "![Monthly repository ledger showing commits, pull requests and creation dates.](cards/repository-activity.svg)"]
    if repositories:
        lines += ["", "<details>", "<summary>Repository breakdown</summary>", ""]
        for repo, row in repository_rows(repositories):
            if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repo):
                raise ValueError("invalid public repository name")
            details = []
            if count := row.get("commits"):
                details.append(quantity(count, "commit"))
            if count := row.get("pullRequests"):
                qualifiers = pull_status(row)
                details.append(quantity(count, "pull request") + (f" ({qualifiers})" if qualifiers else ""))
            if "created" in row:
                details.append(f"created {format_date(date.fromisoformat(row['created']))}")
            lines.append(f"- [{repo}](https://github.com/{repo}) · " + " · ".join(details))
        lines += ["", "</details>"]
    return "\n".join(lines)
