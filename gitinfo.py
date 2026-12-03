"""Reads the surrounding git repository and summarises it for the UI."""
import os
import subprocess
import time
from collections import Counter

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
_SEP, _REC = "\x1f", "\x1e"


def _run(args, timeout=5):
    """Run a git command, returning stdout or '' on any failure."""
    try:
        proc = subprocess.run(
            ["git"] + args, cwd=REPO_DIR, capture_output=True,
            text=True, timeout=timeout,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return proc.stdout.strip() if proc.returncode == 0 else ""


def is_repo():
    return _run(["rev-parse", "--is-inside-work-tree"]) == "true"


def _commits(limit=400):
    fmt = _SEP.join(["%H", "%an", "%at", "%s"]) + _REC
    raw = _run(["log", f"-{limit}", f"--pretty=format:{fmt}"])
    out = []
    for record in raw.split(_REC):
        record = record.strip("\n")
        if not record:
            continue
        parts = record.split(_SEP)
        if len(parts) != 4:
            continue
        sha, author, ts, subject = parts
        try:
            ts = int(ts)
        except ValueError:
            continue
        out.append({"sha": sha, "short": sha[:7], "author": author,
                    "ts": ts, "subject": subject})
    return out


def _activity(commits, days=30):
    """Commits per day for the last `days` days, oldest first."""
    today = time.strftime("%Y-%m-%d")
    today_start = time.mktime(time.strptime(today, "%Y-%m-%d"))
    buckets = []
    counts = Counter(time.strftime("%Y-%m-%d", time.localtime(c["ts"])) for c in commits)
    for i in range(days - 1, -1, -1):
        day = time.strftime("%Y-%m-%d", time.localtime(today_start - i * 86400))
        buckets.append({"day": day, "label": day[5:], "count": counts.get(day, 0)})
    return buckets


def _churn(limit=10):
    raw = _run(["log", "-200", "--name-only", "--pretty=format:"])
    files = [line.strip() for line in raw.splitlines() if line.strip()]
    return [{"path": p, "changes": n} for p, n in Counter(files).most_common(limit)]


def _message_quality(commits):
    """Share of commits following the type(scope): subject convention."""
    prefixes = ("feat", "fix", "chore", "docs", "refactor", "test", "style", "perf", "build", "ci")
    if not commits:
        return 0
    good = sum(1 for c in commits if c["subject"].split("(")[0].split(":")[0].lower() in prefixes)
    return round((good / len(commits)) * 100)


def summary():
    if not is_repo():
        return {"available": False}

    commits = _commits()
    authors = Counter(c["author"] for c in commits)
    branches = [b.strip().lstrip("* ").strip()
                for b in _run(["branch", "--format=%(refname:short)"]).splitlines() if b.strip()]
    tags = [t for t in _run(["tag", "--sort=-creatordate"]).splitlines() if t.strip()]
    dirty = _run(["status", "--porcelain"])

    recent = []
    for c in commits[:12]:
        recent.append({
            "short": c["short"], "author": c["author"], "subject": c["subject"],
            "when": time.strftime("%d %b %H:%M", time.localtime(c["ts"])),
        })

    return {
        "available": True,
        "branch": _run(["rev-parse", "--abbrev-ref", "HEAD"]) or "unknown",
        "head": _run(["rev-parse", "--short", "HEAD"]) or "unknown",
        "remote": _run(["config", "--get", "remote.origin.url"]) or "no remote",
        "total_commits": len(commits),
        "contributors": [{"name": n, "count": c} for n, c in authors.most_common(8)],
        "contributor_count": len(authors),
        "branches": branches,
        "branch_count": len(branches),
        "tags": tags[:8],
        "tag_count": len(tags),
        "dirty_files": len([l for l in dirty.splitlines() if l.strip()]),
        "activity": _activity(commits),
        "churn": _churn(),
        "convention_pct": _message_quality(commits),
        "recent": recent,
    }
