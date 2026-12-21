#!/usr/bin/env python3
"""Ensure every SigmaOS-* STATUS.md surfaces the declared 'what's next'.

Reads real repo state — never invents content:
  maturity status / next_milestone / test_evidence <- COMPONENT.toml

Inserts (or refreshes) a marked `## What's next` block at the end of
STATUS.md. Idempotent: repos already carrying the marker block are
updated in place; everything else is preserved verbatim.

Usage: generate_status_next.py [--fleet-root DIR] [--dry-run] [--only repo ...]
"""
import argparse
import os
import sys
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_readme import next_steps, NON_ACTIONABLE_MILESTONES  # noqa: E402

FLEET_DEFAULT = os.path.expanduser("~/sigmaos-work")
BEGIN = "<!-- sigmaos-whats-next:begin -->"
END = "<!-- sigmaos-whats-next:end -->"


def read_toml(path):
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except Exception:
        return {}


def block(status, milestone, test_ev):
    lines = [BEGIN, "", "## What's next", ""]
    lines.append(f"- **Declared maturity:** `{status or 'unknown'}`")
    actionable = (
        milestone
        and milestone.strip()
        and milestone.strip().lower() not in NON_ACTIONABLE_MILESTONES
    )
    if actionable:
        lines.append(f"- **Next milestone:** {milestone.strip()}")
    if test_ev:
        lines.append(f"- **Test evidence:** {test_ev.strip()}")
    for step in next_steps(status, milestone):
        lines.append(f"- {step}")
    lines += ["", END]
    return "\n".join(lines) + "\n"


def upsert(text, new_block):
    if BEGIN in text:
        head = text.split(BEGIN, 1)[0].rstrip() + "\n\n"
        tail = ""
        if END in text.split(BEGIN, 1)[1]:
            tail = text.split(END, 1)[1].lstrip("\n")
        return head + new_block.rstrip() + "\n" + tail
    sep = "" if text.endswith("\n") else "\n"
    return text + sep + "\n" + new_block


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

    wrote = skipped = missing = 0
    for d in dirs:
        repo = os.path.join(root, d)
        status_path = os.path.join(repo, "STATUS.md")
        if not os.path.exists(status_path):
            missing += 1
            continue
        manifest = read_toml(os.path.join(repo, "COMPONENT.toml"))
        maturity = manifest.get("maturity")
        if isinstance(maturity, str):
            # flat-schema variant: maturity = "beta"
            maturity = {"status": maturity}
        elif not isinstance(maturity, dict):
            maturity = {}
        status = maturity.get("status") or maturity.get("level") or ""
        milestone = maturity.get("next_milestone") or ""
        test_ev = maturity.get("test_evidence") or maturity.get("tests") or ""
        if not isinstance(test_ev, str):
            test_ev = "tests declared in COMPONENT.toml" if maturity.get("tested") else ""
        status = status if isinstance(status, str) else str(status)
        milestone = milestone if isinstance(milestone, str) else str(milestone)
        if not (status or milestone or test_ev):
            missing += 1
            continue
        cur = open(status_path, errors="replace").read()
        new_block = block(status, milestone, test_ev)
        new = upsert(cur, new_block)
        if new == cur:
            skipped += 1
            continue
        if args.dry_run:
            print(f"WOULD WRITE {d}")
            wrote += 1
            continue
        with open(status_path, "w") as f:
            f.write(new)
        wrote += 1
        print(f"WROTE {d}")

    print(
        f"generate_status_next: {wrote} "
        f"{'would write' if args.dry_run else 'written'}, "
        f"{skipped} already current, {missing} no maturity data/STATUS.md"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
