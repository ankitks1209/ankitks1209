"""Get the public activity breakdown that complements the contribution calendar."""
from collections import Counter
from datetime import date

TYPES = {
    "commits": "Commits",
    "pullRequests": "Pull requests",
    "issues": "Issues",
    "reviews": "Code reviews",
}
QUERY = """
query($login:String!,$from:DateTime!,$to:DateTime!,$month:DateTime!) {
  user(login:$login) {
    annual: contributionsCollection(from:$from,to:$to) {
      commits: totalCommitContributions
      pullRequests: totalPullRequestContributions
      issues: totalIssueContributions
      reviews: totalPullRequestReviewContributions
    }
    recent: contributionsCollection(from:$month,to:$to) {
      commits: commitContributionsByRepository(maxRepositories:100) {
        repository { nameWithOwner visibility }
        contributions(first:31) { nodes { commitCount } }
      }
      pullRequests: pullRequestContributionsByRepository(maxRepositories:100) {
        repository { nameWithOwner visibility }
        contributions(first:100) { totalCount nodes { pullRequest { state } } }
      }
      created: repositoryContributions(first:100) {
        pageInfo { hasNextPage }
        nodes { occurredAt repository { nameWithOwner visibility } }
      }
    }
  }
}
"""


def percentages(counts):
    total = sum(counts.values())
    if not total:
        return dict.fromkeys(TYPES, 0)
    shares = {key: divmod(100 * counts[key], total) for key in TYPES}
    result = {key: base for key, (base, _) in shares.items()}
    missing = 100 - sum(result.values())
    by_remainder = sorted(TYPES, key=lambda key: -shares[key][1])
    for key in by_remainder[:missing]:
        result[key] += 1
    return result


def snapshot(user, start: date, end: date):
    recent = user["recent"]
    if len(recent["commits"]) >= 100 or len(recent["pullRequests"]) >= 100 or recent["created"]["pageInfo"]["hasNextPage"]:
        raise ValueError("recent activity exceeds the repository limit")
    rows = {}

    def public_row(repository):
        if repository["visibility"] == "PUBLIC":
            return rows.setdefault(repository["nameWithOwner"], {})
        return None

    for group in recent["commits"]:
        row = public_row(group["repository"])
        if row is not None:
            row["commits"] = sum(node["commitCount"] for node in group["contributions"]["nodes"])

    for group in recent["pullRequests"]:
        row = public_row(group["repository"])
        if row is not None:
            result = group["contributions"]
            row["pullRequests"] = result["totalCount"]
            states = Counter(node["pullRequest"]["state"].lower() for node in result["nodes"] if node)
            if sum(states.values()) == result["totalCount"]:
                row["pullRequestStates"] = dict(sorted(states.items()))

    for entry in recent["created"]["nodes"]:
        row = public_row(entry["repository"])
        if row is not None:
            row["created"] = entry["occurredAt"][:10]

    return {
        "from": start.isoformat(),
        "to": end.isoformat(),
        "mix": percentages(user["annual"]),
        "repositories": dict(sorted(rows.items(), key=lambda item: item[0].lower())),
    }
