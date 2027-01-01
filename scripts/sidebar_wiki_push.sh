#!/usr/bin/env bash
# sidebar_wiki_push.sh — push each repo's staging wiki/_Sidebar.md into its
# GitHub wiki (<repo>.wiki.git). Faster than a full wiki_sync.sh sweep when
# only the sidebar changed. Skips repos without a staging sidebar or a
# materialised wiki. Idempotent: no commit when the page is unchanged.
#
# Usage: scripts/sidebar_wiki_push.sh [repo ...]
set -uo pipefail

OWNER="AaryanSinghChauhan09"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FLEET="$(dirname "$ROOT")"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

REPOS=("$@")
if [ "${#REPOS[@]}" -eq 0 ]; then
    mapfile -t REPOS < <(cd "$FLEET" && ls -d SigmaOS-*/ | sed 's:/$::')
fi

ok=0; skip=0; fail=0
for r in "${REPOS[@]}"; do
    src="$FLEET/$r/wiki/_Sidebar.md"
    [ -f "$src" ] || { skip=$((skip+1)); continue; }
    clone="$TMP/$r.wiki"
    if ! git clone -q --depth 1 "https://github.com/$OWNER/$r.wiki.git" "$clone" 2>/dev/null; then
        skip=$((skip+1)); continue
    fi
    if [ -f "$clone/_Sidebar.md" ] && cmp -s "$src" "$clone/_Sidebar.md"; then
        skip=$((skip+1)); continue
    fi
    cp "$src" "$clone/_Sidebar.md"
    cd "$clone"
    git add _Sidebar.md
    if git diff --cached --quiet; then
        skip=$((skip+1)); cd "$ROOT"; continue
    fi
    git -c user.name="SigmaOS" -c user.email="sigmaos@noreply.github.com" \
        commit -qm "wiki: add _Sidebar.md navigation"
    if git push -q origin HEAD 2>/dev/null; then
        ok=$((ok+1))
    else
        fail=$((fail+1)); echo "PUSH-FAIL $r"
    fi
    cd "$ROOT"
done
echo "sidebar_wiki_push: $ok pushed, $skip skipped, $fail failed"
