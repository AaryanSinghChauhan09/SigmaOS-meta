#!/usr/bin/env python3
"""Replace 'Not recorded in COMPONENT.toml' stubs in fleet STATUS.md files.

Reads real repo state — never invents content:
  Test Evidence  <- [maturity].test_evidence, else observable test layout
  Next Milestone <- [maturity].next_milestone, else pointer to ## What's next

Idempotent: lines already carrying real values are untouched.

Usage: fix_status_stubs.py [--fleet-root DIR] [--dry-run] [--only repo ...]
"""
import argparse
import os
import re
import sys
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_readme import NON_ACTIONABLE_MILESTONES  # noqa: E402

FLEET_DEFAULT = os.path.expanduser("~/sigmaos-work")
STUB = "Not recorded in COMPONENT.toml"


def read_toml(path):
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except Exception:
        return {}


def observable_test_evidence(repo):
    """Factual fallback derived from the repo layout, not COMPONENT.toml."""
    tests_dir = os.path.join(repo, "tests")
    n_test_files = 0
    if os.path.isdir(tests_dir):
        n_test_files = sum(
            1 for _, _, fs in os.walk(tests_dir) for f in fs if f.endswith((".rs", ".py", ".sh"))
        )
    if n_test_files:
        return f"{n_test_files} dedicated test file(s) under tests/"
    src = os.path.join(repo, "src")
    if os.path.isdir(src):
        for dirpath, _, fs in os.walk(src):
            for f in fs:
                if f.endswith(".rs"):
                    try:
                        with open(os.path.join(dirpath, f), errors="ignore") as fh:
                            content = fh.read()
                            if "#[test]" in content or "#[cfg(test)]" in content:
                                return "Inline unit tests in src/"
                    except OSError:
                        pass
    sh_tests = []
    for base in (repo, os.path.join(repo, "scripts")):
        if os.path.isdir(base):
            sh_tests = [f for f in os.listdir(base) if f.endswith(".sh") and "test" in f.lower()]
            if sh_tests:
                return f"Shell test script(s): {', '.join(sorted(sh_tests)[:3])}"
    return "No dedicated test suite detected"


def fix_repo(repo):
    status_path = os.path.join(repo, "STATUS.md")
    if not os.path.isfile(status_path):
        return None
    with open(status_path, encoding="utf-8", errors="ignore") as f:
        text = f.read()
    if STUB not in text:
        return None

    meta = read_toml(os.path.join(repo, "COMPONENT.toml"))
    maturity = meta.get("maturity")
    if not isinstance(maturity, dict):
        maturity = {}

    test_ev = (maturity.get("test_evidence") or "").strip()
    if not test_ev:
        test_ev = observable_test_evidence(repo)

    milestone = (maturity.get("next_milestone") or "").strip()
    if not milestone or milestone.lower() in NON_ACTIONABLE_MILESTONES:
        milestone = "Tracked under `## What's next` below"

    new = text
    new = re.sub(
        r"(- \*\*Test Evidence:\*\*) " + re.escape(STUB),
        lambda m: m.group(1) + " " + test_ev,
        new,
    )
    new = re.sub(
        r"(- \*\*Next Milestone:\*\*) " + re.escape(STUB),
        lambda m: m.group(1) + " " + milestone,
        new,
    )
    return new if new != text else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fleet-root", default=FLEET_DEFAULT)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args()

    root = args.fleet_root
    dirs = sorted(
        d
        for d in os.listdir(root)
        if d.startswith("SigmaOS-")
        and os.path.isdir(os.path.join(root, d))
        and os.path.exists(os.path.join(root, d, ".git"))
    )
    if args.only:
        want = set(args.only)
        dirs = [d for d in dirs if d in want]

    changed = 0
    for name in dirs:
        repo = os.path.join(root, name)
        new = fix_repo(repo)
        if new is None:
            continue
        changed += 1
        if args.dry_run:
            print(f"would update: {name}")
        else:
            with open(os.path.join(repo, "STATUS.md"), "w", encoding="utf-8") as f:
                f.write(new)
    print(f"{'would change' if args.dry_run else 'changed'}: {changed} repos")


if __name__ == "__main__":
    sys.exit(main())
