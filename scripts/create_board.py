"""Create the Kanban tickets from docs/KANBAN.md on GitHub.

Usage (from the repo root):
  python scripts/create_board.py OWNER/REPO USER1 USER2 USER3
Run it only once: a second run creates duplicates.
"""
import json
import pathlib
import re
import subprocess
import sys


def gh(*args):
    return subprocess.run(
        ["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout.strip()


def read_tickets():
    sprint = None
    for line in pathlib.Path("docs/KANBAN.md").read_text(encoding="utf-8").splitlines():
        heading = re.match(r"## (Sprint \d)", line)
        if heading:
            sprint = heading.group(1)
        row = re.match(r"\| (\d) \| (.+?) \| (M\d|All) \|", line)
        if row:
            yield sprint, row.group(1), row.group(2), row.group(3)


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    repo, users = sys.argv[1], sys.argv[2:]
    owner = repo.split("/")[0]
    members = {f"M{i}": user for i, user in enumerate(users, 1)}
    members["All"] = ",".join(users)

    for title in ("Sprint 1", "Sprint 2"):
        gh("api", f"repos/{repo}/milestones", "-f", f"title={title}")

    project = json.loads(
        gh("project", "create", "--owner", owner, "--title", "DZ-MedQueue", "--format", "json")
    )
    number = str(project["number"])

    for sprint, week, title, who in read_tickets():
        url = gh(
            "issue", "create", "--repo", repo, "--title", title,
            "--body", f"{sprint}, week {week}",
            "--milestone", sprint, "--assignee", members[who],
        ).splitlines()[-1]
        gh("project", "item-add", number, "--owner", owner, "--url", url)
        print("added:", title)

    print("Board:", project["url"])


if __name__ == "__main__":
    main()
