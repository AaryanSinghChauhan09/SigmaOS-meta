#!/usr/bin/env python3
"""Validate the SigmaOS component registry (COMPONENTS.toml).

Checks that every ``[[component]]`` entry carries the required metadata,
that repository URLs are well-formed and consistent with the component
name, and that ``depends_on`` references resolve to declared components.
Duplicate names/repos and unresolved dependencies are reported as
warnings — the registry audit notes known intentional duplicates pending
reconciliation.
"""

from pathlib import Path
import re
import sys
import tomllib

REQUIRED_FIELDS = ("name", "description", "repo")
OPTIONAL_FIELDS = ("engine", "category", "language", "inspirations", "visibility", "depends_on")

REPO_RE = re.compile(
    r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(\.git)?$"
)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    path = root / "COMPONENTS.toml"
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    components = data.get("component", [])
    if not components:
        raise SystemExit("COMPONENTS.toml has no [[component]] entries")

    errors: list[str] = []
    warnings: list[str] = []
    names: dict[str, int] = {}
    repos: dict[str, int] = {}

    for i, entry in enumerate(components):
        label = entry.get("name", f"entry[{i}]")
        for field in REQUIRED_FIELDS:
            if field not in entry:
                errors.append(f"{label}: missing required field '{field}'")
        for field in OPTIONAL_FIELDS:
            if field not in entry:
                warnings.append(f"{label}: missing optional field '{field}'")
        name = entry.get("name", "")
        repo = entry.get("repo", "")
        if name:
            names[name] = names.get(name, 0) + 1
        if repo:
            repos[repo] = repos.get(repo, 0) + 1
            if not REPO_RE.match(repo):
                errors.append(f"{label}: malformed repo URL '{repo}'")
            elif name and not repo.removesuffix(".git").rstrip("/").endswith(
                "/" + name
            ):
                errors.append(
                    f"{label}: repo URL '{repo}' does not match component name"
                )
        if entry.get("visibility") not in (None, "public", "private"):
            errors.append(f"{label}: invalid visibility '{entry.get('visibility')}'")

    declared = set(names)
    for entry in components:
        for dep in entry.get("depends_on", []) or []:
            if dep not in declared:
                warnings.append(
                    f"{entry.get('name', '?')}: depends_on undeclared '{dep}'"
                )

    for name, count in names.items():
        if count > 1:
            warnings.append(f"duplicate component name '{name}' x{count}")
    for repo, count in repos.items():
        if count > 1:
            warnings.append(f"duplicate repo URL '{repo}' x{count}")

    for w in warnings:
        print(f"warning: {w}")
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        raise SystemExit(f"{len(errors)} registry error(s), {len(warnings)} warning(s)")

    print(
        f"validated {len(components)} components "
        f"({len(names)} unique names, {len(warnings)} warnings)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
