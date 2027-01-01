#!/usr/bin/env bash
# remote_sidebar_push.sh — ensure every SigmaOS-* GitHub wiki has a
# _Sidebar.md, generating it from the pages inside the wiki repo itself.
# Covers remote-only repos with no local checkout (the local path is
# sidebar_wiki_push.sh / gen_sidebar.py). Idempotent: skips wikis that
# already have _Sidebar.md and wikis with no pages at all.
#
# Usage: scripts/remote_sidebar_push.sh [repo ...]
set -uo pipefail

OWNER="AaryanSinghChauhan09"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
HERE="$(cd "$(dirname "$0")" && pwd)"

REPOS=("$@")
if [ "${#REPOS[@]}" -eq 0 ]; then
    mapfile -t REPOS < <(gh repo list "$OWNER" --limit 1000 --json name --jq '.[].name' | grep '^SigmaOS-' | sort)
fi

ok=0; skip=0; empty=0; fail=0
for r in "${REPOS[@]}"; do
    clone="$TMP/$r.wiki"
    if ! git clone -q --depth 1 "https://github.com/$OWNER/$r.wiki.git" "$clone" 2>/dev/null; then
        skip=$((skip+1)); continue
    fi
    # Always regenerate: mirrored staging pages may have appeared since the
    # last pass. Commit only when the sidebar content actually changed.
    if ! python3 "$HERE/gen_remote_sidebar.py" "$clone" "$r"; then
        empty=$((empty+1)); continue
    fi
    if git -C "$clone" ls-files --error-unmatch _Sidebar.md >/dev/null 2>&1 \
        && git -C "$clone" ls-files --error-unmatch _Footer.md >/dev/null 2>&1 \
        && git -C "$clone" diff --quiet -- _Sidebar.md _Footer.md; then
        skip=$((skip+1)); continue
    fi
    git -C "$clone" add _Sidebar.md _Footer.md
    git -C "$clone" -c user.name="SigmaOS" -c user.email="sigmaos@noreply.github.com" \
        commit -qm "wiki: update _Sidebar.md and _Footer.md navigation"
    if git -C "$clone" push -q origin HEAD 2>/dev/null; then ok=$((ok+1)); else fail=$((fail+1)); echo "PUSH-FAIL $r"; fi
done
echo "remote_sidebar_push: $ok pushed, $skip skipped, $empty empty-wiki, $fail failed"
