"""Fetch and parse PR diffs. Standard engineering - move briskly."""
import re
from dataclasses import dataclass, field

import httpx


@dataclass
class DiffHunk:
    file_path: str
    start_line: int
    added_lines: list[str] = field(default_factory=list)
    removed_lines: list[str] = field(default_factory=list)


def fetch_pr_files(repo: str, pr_number: int, token: str) -> list[dict]:
    url = f"https://api.github.com/repos/{repo}/pulls/{pr_number}/files"
    headers = {"Authorization": f"Bearer {token}",
               "Accept": "application/vnd.github.v3+json"}
    files, page = [], 1
    while True:
        resp = httpx.get(url, headers=headers, params={"page": page, "per_page": 100})
        resp.raise_for_status()
        batch = resp.json()
        if not batch:
            return files
        files.extend(batch)
        page += 1


HUNK_HEADER = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")


def parse_diff_hunks(files: list[dict]) -> list[DiffHunk]:
    hunks: list[DiffHunk] = []
    for f in files:
        patch = f.get("patch")
        if not patch:
            continue
        current: DiffHunk | None = None
        for line in patch.splitlines():
            m = HUNK_HEADER.match(line)
            if m:
                current = DiffHunk(file_path=f["filename"], start_line=int(m.group(1)))
                hunks.append(current)
            elif current is not None:
                if line.startswith("+"):
                    current.added_lines.append(line[1:])
                elif line.startswith("-"):
                    current.removed_lines.append(line[1:])
    return hunks


def fetch_pr_diff(repo: str, pr_number: int, token: str) -> list[DiffHunk]:
    return parse_diff_hunks(fetch_pr_files(repo, pr_number, token))
