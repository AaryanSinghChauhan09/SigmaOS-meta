#!/usr/bin/env bash
# subwiki_sync.sh — mirror every component repo's staging wiki/*.md into
# the central SigmaOS.wiki clone under <repo>/ subdirectories.
#
# The central wiki (SigmaOS.wiki.git) hosts per-component sub-wikis at
# <repo>/<Page>.md, mirroring each repo's local wiki/ staging dir so the
# whole fleet's documentation is browsable in one place. Generated
# Component-*.md index pages are excluded — they belong at the wiki root
# (produced by generate_component_wiki.py) and would duplicate ~4.4k
# pages per repo.
#
# Files are copied verbatim except `](../` repo-relative links, which are
# rebased to the component repo's blob view (same rule as wiki_sync.sh —
# `](../README.md)` 404s inside a wiki repo).
#
# Additive mirror: files that exist only in the sub-wiki (hand-written or
# generated pages) are left untouched. Run from anywhere; paths resolve
# relative to this script.
#
# Usage: scripts/subwiki_sync.sh [repo ...]   (default: all siblings)
#        scripts/subwiki_sync.sh --push       (commit + push SigmaOS.wiki)
set -euo pipefail

OWNER="AaryanSinghChauhan09"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FLEET="$(dirname "$ROOT")"
WIKI_DIR="$(dirname "$ROOT")/SigmaOS.wiki"

PUSH=0
REPOS=()
for arg in "$@"; do
    case "$arg" in
        --push) PUSH=1 ;;
        *) REPOS+=("$arg") ;;
    esac
done
if [ "${#REPOS[@]}" -eq 0 ]; then
    mapfile -t REPOS < <(cd "$FLEET" && ls -d SigmaOS-*/ | sed 's:/$::')
fi

[ -d "$WIKI_DIR/.git" ] || { echo "subwiki_sync: $WIKI_DIR not a git clone" >&2; exit 1; }

copied=0; skipped=0
for r in "${REPOS[@]}"; do
    [ -d "$FLEET/$r/wiki" ] || { skipped=$((skipped+1)); continue; }
    dest="$WIKI_DIR/$r"
    mkdir -p "$dest"
    shopt -s nullglob
    for src in "$FLEET/$r"/wiki/*.md; do
        base="$(basename "$src")"
        case "$base" in Component-*.md) continue ;; esac
        # Only rewrite when content differs — keeps mtime/commit noise low.
        if [ -f "$dest/$base" ] && cmp -s "$src" "$dest/$base"; then
            continue
        fi
        sed "s|](\.\./|](https://github.com/$OWNER/$r/blob/main/|g" "$src" > "$dest/$base"
        copied=$((copied+1))
    done
    shopt -u nullglob
done

echo "subwiki_sync: $copied file(s) mirrored, $skipped repo(s) without wiki/"

if [ "$PUSH" -eq 1 ]; then
    cd "$WIKI_DIR"
    git add -A
    if git diff --cached --quiet; then
        echo "subwiki_sync: nothing to commit"
    else
        git -c user.name="SigmaOS" -c user.email="sigmaos@noreply.github.com" \
            commit -qm "wiki: mirror component staging wiki/ into sub-wikis"
        git push -q origin master 2>/dev/null || git push -q origin main
        git push -q origin HEAD:main 2>/dev/null || true
        echo "subwiki_sync: pushed"
    fi
fi
