#!/usr/bin/env bash
# wiki_push.sh — push a Home wiki page to every SigmaOS-* component repo.
#
# GitHub materialises <repo>.wiki.git lazily; repos whose wiki was never
# created return "Repository not found" on push. This script
# enables the wiki, flips private repos public when needed, clones the wiki
# repo (skipping unmaterialised ones with a clear note), writes Home.md from
# COMPONENT.toml metadata + src modules, and pushes to master.
# Unmaterialised wikis can be created headlessly via the /wiki/_new form
# POST with a Firefox user_session cookie — see the sigmaos-github-sync skill.
#
# Usage: scripts/wiki_push.sh [repo ...]   (default: all siblings)
set -u
OWNER="AaryanSinghChauhan09"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FLEET="$(dirname "$ROOT")"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

if [ "$#" -gt 0 ]; then REPOS="$*"; else
  REPOS=$(cd "$FLEET" && ls -d SigmaOS-*/ | sed 's#/##')
fi

ok=0; skip=0; fail=0
for r in $REPOS; do
  [ -d "$FLEET/$r" ] || continue
  vis=$(gh api "repos/$OWNER/$r" -q '.visibility' 2>/dev/null) || continue
  wiki=$(gh api "repos/$OWNER/$r" -q '.has_wiki' 2>/dev/null)
  if [ "$wiki" = "false" ]; then
    gh repo edit "$OWNER/$r" --enable-wiki >/dev/null 2>&1
    wiki=$(gh api "repos/$OWNER/$r" -q '.has_wiki' 2>/dev/null)
  fi
  [ "$wiki" != "true" ] && { echo "SKIP $r (wiki unavailable)"; skip=$((skip+1)); continue; }

  w="$TMP/$r"; mkdir -p "$w"; cd "$w" || continue
  if ! git clone -q "https://github.com/$OWNER/$r.wiki.git" . 2>/dev/null; then
    echo "SKIP $r (wiki repo not materialised — open the wiki tab once in the web UI)"
    skip=$((skip+1)); continue
  fi
  git checkout -q -B master 2>/dev/null || git checkout -q -B main 2>/dev/null

  python3 - "$FLEET/$r" "$r" > Home.md <<'PY'
import sys, tomllib
from pathlib import Path

repo_dir, name = Path(sys.argv[1]), sys.argv[2]
try:
    meta = tomllib.loads((repo_dir / "COMPONENT.toml").read_text())
except Exception:
    meta = {}
comp = meta.get("component", {})
contract = meta.get("contract", {})
maturity = meta.get("maturity", {})

desc = comp.get("description") or f"{name} — SigmaOS component"
lines = [f"# {name}", "", desc, ""]

badges = []
if maturity.get("status"):
    badges.append(f"**Status:** {maturity['status']}")
if comp.get("stability"):
    badges.append(f"stability `{comp['stability']}`")
if comp.get("language"):
    badges.append(f"{comp['language']}")
if comp.get("license"):
    badges.append(f"{comp['license']}")
if badges:
    lines += [" · ".join(badges), ""]

provides = contract.get("provides") or []
depends = contract.get("depends_on") or []
if provides or depends or maturity:
    lines += ["## Contract", ""]
    if provides:
        lines.append("- **Provides:** " + ", ".join(f"`{p}`" for p in provides))
    if depends:
        lines.append("- **Depends on:** " + ", ".join(f"`{d}`" for d in depends))
    else:
        lines.append("- **Depends on:** none declared")
    if maturity.get("test_evidence"):
        lines.append(f"- **Test evidence:** `{maturity['test_evidence']}`")
    if maturity.get("next_milestone"):
        lines.append(f"- **Next milestone:** {maturity['next_milestone']}")
    lines.append("")

src = repo_dir / "src"
mods = sorted(
    p.stem for p in src.glob("*.rs")
    if p.stem not in ("lib", "main")
) if src.is_dir() else []
if mods:
    lines += ["## Modules", ""]
    lines += [f"- `{m}`" for m in mods]
    lines.append("")

if (repo_dir / "Cargo.toml").is_file():
    lines += [
        "## Development",
        "",
        "- Build: `cargo build --release`",
        "- Test: `cargo test` · lint: `cargo clippy -- -D warnings` · fmt: `cargo fmt`",
        "- Interconnect: `tools-sigmaos.sh`",
        "- Registry metadata: `COMPONENT.toml` (`provides`/`depends_on`/maturity)",
        "",
    ]
else:
    lines += [
        "## Development",
        "",
        "- See `README.md` and `AGENTS.md` for build/test instructions.",
        "- Interconnect: `tools-sigmaos.sh`",
        "- Registry metadata: `COMPONENT.toml` (`provides`/`depends_on`/maturity)",
        "",
    ]
print("\n".join(lines), end="")
PY
  git add -A >/dev/null 2>&1
  git -c user.name="$OWNER" -c user.email="aaryansinghchauhan090305@gmail.com" \
      commit -qm "Wiki: Home" >/dev/null 2>&1
  if git push -q origin HEAD:master 2>/dev/null || git push -q origin HEAD:main 2>/dev/null; then
    ok=$((ok+1))
  else
    echo "FAIL $r"; fail=$((fail+1))
  fi
done
echo "wiki_push: $ok pushed, $skip skipped, $fail failed"
