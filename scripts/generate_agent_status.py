#!/usr/bin/env python3
"""Generate AI-AGENT-STATUS.md for every SigmaOS-* checkout.

Content is derived from real repo state — never invented:
  working status  <- src evidence, COMPONENT.toml maturity, git log
  connection      <- origin URL, dirty/unpushed counts, interconnect file
  agent rules     <- SigmaOS fleet conventions

Idempotent: rewrites the file only when content changes.
Usage: generate_agent_status.py [--fleet-root DIR] [--dry-run]
"""
import argparse
import os
import re
import subprocess
import sys
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_readme import next_steps, NON_ACTIONABLE_MILESTONES  # noqa: E402

FLEET_DEFAULT = os.path.expanduser("~/sigmaos-work")
OUT_NAME = "AI-AGENT-STATUS.md"


def sh(args, cwd):
    try:
        return subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=15)
    except Exception:
        return None


def git(cwd, *args):
    r = sh(["git", *args], cwd)
    return r.stdout.strip() if r and r.returncode == 0 else ""


def read_toml(path):
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except Exception:
        return {}


def inspiration(_repo):
    """Return the SigmaOS engineering baseline for agent guidance."""
    return "SigmaOS engineering conventions"


SKIP_DIRS = {".git", "target", "node_modules", "vendor", "pkgs_archive", "out"}


def impl_evidence(repo):
    loc = 0
    nfiles = 0
    sh_loc = 0
    sh_files = 0
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            path = os.path.join(root, fn)
            if fn.endswith(".rs"):
                nfiles += 1
                try:
                    loc += sum(1 for _ in open(path, errors="replace"))
                except OSError:
                    pass
            elif fn.endswith(".sh"):
                sh_files += 1
                try:
                    sh_loc += sum(1 for _ in open(path, errors="replace"))
                except OSError:
                    pass
    has_cargo = os.path.exists(os.path.join(repo, "Cargo.toml"))
    scripts = [f for f in os.listdir(repo) if f.startswith("sigmaos-") and not f.endswith((".rs", ".toml", ".md"))]
    tests = os.path.isdir(os.path.join(repo, "tests"))
    return loc, nfiles, has_cargo, scripts, tests, sh_loc, sh_files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fleet-root", default=FLEET_DEFAULT)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", nargs="*", default=None, help="repo dir names")
    args = ap.parse_args()

    root = args.fleet_root
    meta = os.path.join(root, "SigmaOS-meta")
    reg_txt = ""
    for cand in (os.path.join(meta, "COMPONENTS.toml"), os.path.join(meta, "COMPONENTS-ACTIVE.toml")):
        if os.path.isfile(cand):
            reg_txt += open(cand, errors="replace").read()
    reg_names = set(re.findall(r'name\s*=\s*"(SigmaOS-[^"]+)"', reg_txt))
    dirs = sorted(
        d
        for d in os.listdir(root)
        if os.path.isdir(os.path.join(root, d))
        and os.path.exists(os.path.join(root, d, ".git"))
        and os.path.exists(os.path.join(root, d, "COMPONENT.toml"))
    )
    if args.only:
        want = set(args.only)
        dirs = [d for d in dirs if d in want]

    changed = skipped = 0
    for d in dirs:
        repo = os.path.join(root, d)
        manifest = read_toml(os.path.join(repo, "COMPONENT.toml"))
        comp = manifest.get("component", manifest) if isinstance(manifest.get("component"), dict) else manifest
        contract = manifest.get("contract", {}) if isinstance(manifest.get("contract"), dict) else {}
        maturity = manifest.get("maturity", {}) if isinstance(manifest.get("maturity"), dict) else {}

        loc, nfiles, has_cargo, scripts, has_tests, sh_loc, sh_files = impl_evidence(repo)
        origin = git(repo, "remote", "get-url", "origin") or "(no origin)"
        dirty = len([
            line
            for line in git(
                repo,
                "status",
                "--porcelain",
                "--",
                ".",
                ":(exclude)AI-AGENT-STATUS.md",
            ).splitlines()
            if line.strip()
        ])
        # Exclude commits that touch only this generated status file —
        # otherwise every status refresh leaves the repo permanently
        # "unpushed" and the file churns on each regeneration.
        try:
            unpushed = int(
                git(
                    repo, "rev-list", "--count", "@{u}..HEAD", "--",
                    ".", ":(exclude)AI-AGENT-STATUS.md",
                )
            )
        except ValueError:
            unpushed = 0
        last_subj = git(
            repo,
            "log",
            "-1",
            "--format=%s (%cs)",
            "--",
            ".",
            ":(exclude)AI-AGENT-STATUS.md",
        )
        interconnect = os.path.exists(os.path.join(repo, "tools-sigmaos.sh"))
        workflows = len([f for f in os.listdir(os.path.join(repo, ".github/workflows")) if f.endswith((".yml", ".yaml"))]) if os.path.isdir(os.path.join(repo, ".github/workflows")) else 0

        parts = []
        if has_cargo and nfiles:
            parts.append(f"Rust — {nfiles} source file(s), ~{loc} LOC")
        elif nfiles:
            parts.append(f"{nfiles} source file(s), ~{loc} LOC")
        if sh_files:
            parts.append(f"{sh_files} shell script(s), ~{sh_loc} LOC")
        if scripts:
            parts.append("shell tool(s): " + ", ".join(f"`{s}`" for s in scripts[:4]))
        impl = " + ".join(parts) if parts else "No source files detected (meta/docs only)"

        insp = inspiration(repo)

        meta_tbl = comp.get("metadata", {}) if isinstance(comp.get("metadata"), dict) else {}
        desc = (meta_tbl.get("description") or comp.get("description")
                or manifest.get("description") or "(no description)")
        status = maturity.get("status") or comp.get("status") or "unknown"
        next_ms = maturity.get("next_milestone") or ""
        test_ev = maturity.get("test_evidence") or ""
        lang = comp.get("language") or ("rust" if has_cargo else "shell")
        provides = contract.get("provides") or manifest.get("provides") or []
        depends = contract.get("depends_on") or manifest.get("depends_on") or []
        reg = "declared in COMPONENTS.toml" if d in reg_names else "NOT in COMPONENTS.toml"

        dirty_line = "clean" if dirty == 0 else f"{dirty} uncommitted change(s)"
        unpushed_line = "0" if unpushed == 0 else str(unpushed)

        actionable_ms = (
            next_ms.strip()
            and next_ms.strip().lower() not in NON_ACTIONABLE_MILESTONES
        )
        milestone_line = (
            f"- **Next milestone:** {next_ms.strip()}\n" if actionable_ms else ""
        )
        test_ev_line = (
            f"- **Test evidence:** {test_ev.strip()}\n" if test_ev.strip() else ""
        )
        next_bullets = "".join(
            f"- {s}\n" for s in next_steps(status, next_ms)
        )

        md = f"""# {d} — Agent Status & Rules

_Generated by `SigmaOS-meta/scripts/generate_agent_status.py` from live repo
state. Regenerate rather than hand-editing; per-repo truth lives in
`COMPONENT.toml`, the registry, and git._

## Current working status

- **Component:** {d}
- **Description:** {desc}
- **Implementation:** {impl}
- **Language:** {lang} · **Maturity:** {status}
- **Tests:** {'`tests/` present' if has_tests else 'no `tests/` dir'} · **CI workflows:** {workflows}
- **Last commit:** {last_subj or '(none)'}
- **Working tree:** {dirty_line}

## Connection status

- **Origin:** {origin}
- **Unpushed commits:** {unpushed_line}
- **Registry:** {reg}
- **Interconnect:** {'`tools-sigmaos.sh` present' if interconnect else '**MISSING** `tools-sigmaos.sh`'}
- **Provides:** {', '.join(map(str, provides)) if provides else '—'}
- **Depends on:** {', '.join(map(str, depends)) if depends else '—'}

## What's next

- **Declared maturity:** `{status}`
{milestone_line}{test_ev_line}{next_bullets}
## AI agent rules for future development

SigmaOS engineering baseline: {insp}.

Fleet-wide rules (apply to every change in this repo):

- SigmaOS-native code and docs only — no upstream project references;
  GPL-3.0-or-later; SigmaOS identity.
- `#![forbid(unsafe_code)]` at crate root (kernel/MM/driver modules excepted).
- NO DEMO & NO STUB — real working code only; every change must build and
  pass tests before commit.
- AAA test pattern; run `cargo build`, `cargo test`,
  `cargo clippy -- -D warnings`, `cargo fmt` (or the repo's equivalent
  gates) before committing.
- Keep `COMPONENT.toml`, `README.md` (`## See Also`), `tools-sigmaos.sh`,
  and `AGENTS.md` truthful and current.
- Single `main` branch; feature branches only for work needing tests.
- Never commit secrets/keys/tokens — env vars or a secret manager only.
- Component docs live in the GitHub Wiki; this file is generated status,
  not prose documentation.
- SigmaOS ships Arch-derived and Debian-derived (trixie) tracks. For
  Debian-edition work follow the readiness gates in `STATUS.md`
  (§4.1/§4.1a): d-i preseed parity, `--dry-run`-first destructive ops,
  lintian/piuparts gates, signed `InRelease`, snapshot pinning.
"""
        out = os.path.join(repo, OUT_NAME)
        old = ""
        if os.path.isfile(out):
            try:
                old = open(out, errors="replace").read()
            except OSError:
                old = ""
        if old == md:
            skipped += 1
            continue
        if args.dry_run:
            print(f"would write {out}")
            changed += 1
            continue
        with open(out, "w") as f:
            f.write(md)
        changed += 1
    print(f"repos={len(dirs)} changed={changed} unchanged={skipped}")


if __name__ == "__main__":
    main()
