#!/usr/bin/env python3
"""Backfill stub CHANGELOG.md files from real git history.

Only touches changelogs that are still the generated stub
("# Changelog / ## Unreleased / - Initial implementation.").
Entries are derived from conventional-commit subjects, excluding
docs/chore/ci noise sweeps. Rolling release: everything lands under
## Unreleased — no invented version sections.

Usage: generate_changelog.py [--fleet-root DIR] [--dry-run] [--only repo ...]
"""
import argparse
import os
import re
import subprocess
import sys

FLEET_DEFAULT = os.path.expanduser("~/sigmaos-work")
STUB_RE = re.compile(
    r"^#\s*Changelog\s*\n+##\s*Unreleased\s*\n+[-*]\s*Initial implementation\.?\s*$",
    re.IGNORECASE,
)
BULLET_RE = re.compile(r"^\s*[-*]\s+.*$", re.M)
INITIAL_RE = re.compile(r"(?i)\binitial\b")
PROVENANCE_RE = re.compile(r"(?i)\b(omarchy|omacom|omarchy\.org|dhh)\b")
NOISE = re.compile(
    r"^(docs|chore|style|ci|build|test|refactor|merge|release|bump)(\(|:|\s)",
    re.IGNORECASE,
)
GROUPS = {
    "Added": re.compile(r"^(feat|add|implement|new)\b", re.I),
    "Fixed": re.compile(r"^(fix|bugfix|hotfix|repair)\b", re.I),
    "Changed": re.compile(r"^(change|update|improve|refactor|perf|optimize|enhance)\b", re.I),
}
MAX_ENTRIES = 15


def is_stub(text):
    """A changelog is a stub when it has bullet entries and every one of
    them is an 'initial …' placeholder — regardless of section format
    (## Unreleased, ## [0.1.0], Keep-a-Changelog preamble, etc.)."""
    if STUB_RE.match(text.strip() + "\n"):
        return True
    bullets = BULLET_RE.findall(text)
    return bool(bullets) and all(INITIAL_RE.search(b) for b in bullets)


def git_log(repo):
    try:
        out = subprocess.run(
            ["git", "-C", repo, "log", "--format=%ad|%h|%s", "--date=short", "-n", "400"],
            capture_output=True, text=True, timeout=30,
        )
        return out.stdout.splitlines() if out.returncode == 0 else []
    except Exception:
        return []


def changelog_for(repo):
    entries = {"Added": [], "Fixed": [], "Changed": []}
    order = ["Added", "Fixed", "Changed"]
    for line in git_log(repo):
        parts = line.split("|", 2)
        if len(parts) < 3:
            continue
        date, sha, subj = parts
        subj = subj.strip()
        if not subj or NOISE.match(subj) or PROVENANCE_RE.search(subj):
            continue
        # strip conventional prefix for readability
        clean = re.sub(r"^[a-z]+(\([^)]*\))?!?:\s*", "", subj, flags=re.I).strip()
        if not clean or clean.lower() in ("initial implementation", "initial commit", "initial"):
            continue
        group = "Changed"
        for g, rx in GROUPS.items():
            if rx.match(subj):
                group = g
                break
        item = f"- {clean} ({date}, `{sha}`)"
        if item not in entries[group] and sum(len(v) for v in entries.values()) < MAX_ENTRIES * 3:
            entries[group].append(item)
    # cap per group
    for g in order:
        entries[g] = entries[g][:MAX_ENTRIES]
    if not any(entries.values()):
        return None
    lines = ["# Changelog", "", "## Unreleased", ""]
    for g in order:
        if entries[g]:
            lines += [f"### {g}", ""] + entries[g] + [""]
    return "\n".join(lines).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fleet-root", default=FLEET_DEFAULT)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()

    root = args.fleet_root
    dirs = sorted(
        d for d in os.listdir(root)
        if d.startswith("SigmaOS-")
        and os.path.isdir(os.path.join(root, d))
        and os.path.exists(os.path.join(root, d, ".git"))
    )
    if args.only:
        want = set(args.only)
        dirs = [d for d in dirs if d in want]

    changed = kept = 0
    for name in dirs:
        repo = os.path.join(root, name)
        path = os.path.join(repo, "CHANGELOG.md")
        if not os.path.isfile(path):
            continue
        try:
            text = open(path, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        if not is_stub(text):
            kept += 1
            continue
        new = changelog_for(repo)
        if new is None:
            kept += 1
            continue
        changed += 1
        if args.dry_run:
            print(f"would update: {name}")
        else:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new)
    print(f"{'would change' if args.dry_run else 'changed'}: {changed}, kept: {kept}")


if __name__ == "__main__":
    sys.exit(main())
