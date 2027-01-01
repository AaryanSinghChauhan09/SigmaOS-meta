#!/usr/bin/env python3
"""enrich_local_wikis.py — ensure every local SigmaOS-* checkout has a rich
wiki/Home.md, wiki/_Sidebar.md, and wiki/_Footer.md.

Replaces missing, stub, or generic boilerplate Home.md pages using the
repo's COMPONENT.toml, STATUS.md, src/ modules, and README.md. Preserves
custom, hand-written Home.md pages.

Usage: enrich_local_wikis.py [--force] [--fleet-dir DIR]
"""
import re
import sys
import tomllib
from pathlib import Path

FLEET = Path(__file__).resolve().parent.parent.parent
FORCE = "--force" in sys.argv
for i, a in enumerate(sys.argv):
    if a == "--fleet-dir" and i + 1 < len(sys.argv):
        FLEET = Path(sys.argv[i + 1])

OWNER = "AaryanSinghChauhan09"
STUB_MARKER = "See the repository README for details"
BOILERPLATE_A = "follows the fleet-wide"
BOILERPLATE_B = "engineering principles: single responsibility"


def is_stub_or_boilerplate(text: str) -> bool:
    if not text.strip():
        return True
    if STUB_MARKER in text:
        return True
    if BOILERPLATE_A in text and BOILERPLATE_B in text:
        return True
    non_empty = [ln for ln in text.splitlines() if ln.strip()]
    if len(non_empty) <= 3 and len(text.strip()) < 220:
        return True
    return False


def extract_readme_body(readme: str, max_chars: int = 3500) -> str:
    lines = readme.splitlines()
    out: list[str] = []
    started = False
    for ln in lines:
        s = ln.strip()
        if not started:
            if (
                not s
                or s.startswith("# ")
                or s.startswith("[![")
                or s.startswith(("<p", "<div", "<a ", "<img"))
            ):
                continue
            started = True
        out.append(ln)
    body = "\n".join(out).strip()
    if not body:
        return ""
    if len(body) > max_chars:
        cut = body[:max_chars].rsplit("\n\n", 1)[0].rstrip() or body[:max_chars].rstrip()
        if cut.count("```") % 2 == 1:
            cut += "\n```"
        body = cut + "\n\n*See `../README.md` for full documentation.*"
    return body


def build_home(repo_dir: Path) -> str:
    name = repo_dir.name
    meta = {}
    ct = repo_dir / "COMPONENT.toml"
    if ct.is_file():
        try:
            meta = tomllib.loads(ct.read_text(errors="replace"))
        except Exception:
            pass

    comp = meta.get("component", {})
    contract = meta.get("contract", {})
    maturity = meta.get("maturity", {})

    desc = comp.get("description") or f"{name} — SigmaOS component"
    lines = [f"# {name}", "", desc, ""]

    badges = []
    if maturity.get("status"):
        badges.append(f"**Status:** {maturity['status']}")
    elif maturity.get("level"):
        badges.append(f"**Status:** {maturity['level']}")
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
        lines += ["## Component Contract", ""]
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
    mods = (
        sorted(p.stem for p in src.glob("*.rs") if p.stem not in ("lib", "main"))
        if src.is_dir()
        else []
    )
    if mods:
        lines += ["## Modules", ""]
        lines += [f"- `{m}`" for m in mods]
        lines.append("")

    readme_file = next(
        (repo_dir / r for r in ("README.md", "readme.md", "README.rst", "README.txt") if (repo_dir / r).is_file()),
        None,
    )
    has_see_also = False
    if readme_file:
        body = extract_readme_body(readme_file.read_text(errors="replace"))
        if body:
            if not body.lstrip().startswith("## "):
                lines += ["## Overview", ""]
            lines += [body, ""]
            has_see_also = "## See Also" in body

    heading = "## Links" if has_see_also else "## See Also"
    lines += [
        heading,
        "",
        f"- [Repository](https://github.com/{OWNER}/{name})",
        "- [README](../README.md) · [AGENTS](../AGENTS.md) · [COMPONENT.toml](../COMPONENT.toml)",
        f"- [SigmaOS Fleet Registry](https://github.com/{OWNER}/SigmaOS)",
        f"- [SigmaOS Documentation](https://github.com/{OWNER}/SigmaOS/wiki)",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    enriched = skipped = created_dir = 0
    for repo_dir in sorted(FLEET.glob("SigmaOS-*/")):
        if not repo_dir.is_dir() or repo_dir.name == "SigmaOS-ISO.out.bak":
            continue
        wiki_dir = repo_dir / "wiki"
        if not wiki_dir.is_dir():
            wiki_dir.mkdir(parents=True, exist_ok=True)
            created_dir += 1
        home = wiki_dir / "Home.md"
        if home.exists() and not FORCE and not is_stub_or_boilerplate(home.read_text(errors="replace")):
            skipped += 1
            continue
        content = build_home(repo_dir)
        if home.exists() and home.read_text(errors="replace") == content:
            skipped += 1
            continue
        home.write_text(content)
        enriched += 1
    print(f"enrich_local_wikis: {enriched} enriched, {skipped} skipped (custom/current), {created_dir} wiki/ dirs created")
    return 0


if __name__ == "__main__":
    sys.exit(main())
