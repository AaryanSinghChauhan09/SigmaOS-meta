#!/usr/bin/env bash
# fleet_shellcheck.sh — fleet-wide shell correctness lint (lintian-style gate).
#
# Runs `shellcheck -S error` over every shell script in local component
# checkouts under the fleet root (siblings of this repo). Error severity
# only: catches real breakage (e.g. SC2168 'local' outside a function,
# which aborts scripts under `set -e`) without style noise.
#
# Excludes: .git, wiki checkouts, archive/ trees, and this script itself.
# Read-only; exits 1 if any error-severity finding exists.
#
# Usage: scripts/fleet_shellcheck.sh [fleet-root]

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FLEET_ROOT="${1:-$(dirname "$SCRIPT_DIR")/..}"
FLEET_ROOT="$(cd "$FLEET_ROOT" && pwd)"

command -v shellcheck >/dev/null 2>&1 || {
    echo "fleet_shellcheck: shellcheck not installed; skipping" >&2
    exit 0
}

fail=0
checked=0

while IFS= read -r -d '' f; do
    # Skip non-shell files that merely live under bin/ or scripts/.
    case "$f" in
        *.sh) ;;
        *) head -1 "$f" | grep -qE '^#!.*(bash|/sh|zsh)' || continue ;;
    esac
    checked=$((checked + 1))
    # SC1072/SC1073 are ShellCheck parser limitations on valid bash quoting
    # inside heredocs/command substitutions; `bash -n` (make lint) covers
    # real syntax errors, so they are excluded here.
    # SC2148/SC1113 flag missing/malformed shebangs, which is legitimate for
    # sourced library files (helpers/, pkgbuild fragments, makepkg includes).
    out=$(shellcheck -S error --exclude=SC1072,SC1073,SC2148,SC1113 -f gcc "$f" 2>/dev/null) || {
        echo "$out"
        fail=1
    }
done < <(find "$FLEET_ROOT"/SigmaOS-* "$FLEET_ROOT"/SigmaOps-* -type f \
    ! -path '*/.git/*' \
    ! -path '*/.wiki/*' \
    ! -path '*/wiki/*' \
    ! -path '*/archive/*' \
    ! -name '*.bak' \
    ! -path '*.bak/*' \
    \( -name '*.sh' -o -name 'sigmaos-*' -o -path '*/bin/*' -o -path '*/scripts/*' \) \
    -print0 2>/dev/null)

if [ "$fail" -eq 0 ]; then
    echo "fleet_shellcheck: $checked scripts clean at error severity"
else
    echo "fleet_shellcheck: error-severity findings above" >&2
fi
exit "$fail"
