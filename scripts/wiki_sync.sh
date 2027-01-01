#!/usr/bin/env bash
# wiki_sync.sh — mirror each SigmaOS-* repo's local wiki/ staging dir to
# its GitHub wiki (<repo>.wiki.git).
#
# The local wiki/ directory is the staging source of truth (see the
# sigmaos-docs-wiki skill). This script clones the materialised GitHub
# wiki, copies every *.md from wiki/ into it verbatim, and pushes to the
# wiki's default branch. Repos whose GitHub wiki was never materialised
# are skipped with a note — create them first via
# scripts/wiki_materialize.py (see the sigmaos-github-sync skill).
#
# Home.md: the curated local wiki/Home.md wins when present; otherwise a
# Home.md is generated from the repo's COMPONENT.toml (contract,
# maturity, src modules, dev commands).
#
# Usage: scripts/wiki_sync.sh [repo ...]   (default: all siblings)
set -u
OWNER="AaryanSinghChauhan09"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FLEET="$(dirname "$ROOT")"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

if [ "$#" -gt 0 ]; then REPOS="$*"; else
  REPOS=$(cd "$FLEET" && ls -d SigmaOS-*/ | sed 's:/$::')
fi

ok=0; skip=0; fail=0
for r in $REPOS; do
  [ -d "$FLEET/$r" ] || continue
  [ -d "$FLEET/$r/wiki" ] || { echo "SKIP $r (no local wiki/ dir)"; skip=$((skip+1)); continue; }
  wiki=$(gh api "repos/$OWNER/$r" -q '.has_wiki' 2>/dev/null)
  [ "$wiki" != "true" ] && { echo "SKIP $r (wiki unavailable)"; skip=$((skip+1)); continue; }

  w="$TMP/$r"; mkdir -p "$w"; cd "$w" || continue
  if ! git clone -q "https://github.com/$OWNER/$r.wiki.git" . 2>/dev/null; then
    echo "SKIP $r (wiki repo not materialised — run scripts/wiki_materialize.py first)"
    skip=$((skip+1)); continue
  fi
  git checkout -q -B master 2>/dev/null || git checkout -q -B main 2>/dev/null

  # Mirror the staging dir verbatim, then rebase repo-relative links:
  # `](../README.md)` is correct inside the component repo but 404s in the
  # flat wiki repo — point it at the component repo's blob view instead.
  cp "$FLEET/$r"/wiki/*.md . 2>/dev/null
  for f in *.md; do
    [ -f "$f" ] || continue
    sed -i "s|](\.\./|](https://github.com/$OWNER/$r/blob/main/|g" "$f"
  done

  # Fallback Home.md when the staging dir lacks one.
  if [ ! -f Home.md ]; then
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
  fi

  git add -A >/dev/null 2>&1
  if git diff --cached --quiet; then
    skip=$((skip+1)); continue
  fi
  git -c user.name="$OWNER" -c user.email="aaryansinghchauhan090305@gmail.com" \
      commit -qm "Wiki: sync from repo wiki/ staging dir" >/dev/null 2>&1
  if git push -q origin HEAD:master 2>/dev/null || git push -q origin HEAD:main 2>/dev/null; then
    ok=$((ok+1))
  else
    echo "FAIL $r"; fail=$((fail+1))
  fi
done
echo "wiki_sync: $ok pushed, $skip skipped, $fail failed"
