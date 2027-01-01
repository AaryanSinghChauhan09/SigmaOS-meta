#!/usr/bin/env python3
"""gen_sidebar.py — generate wiki/_Sidebar.md for every SigmaOS-* checkout.

GitHub wikis render `_Sidebar.md` as persistent navigation. Only 3/394
staging wikis had one; this generates a sidebar per repo listing the
pages that actually exist in that repo's wiki/ dir (Home first, then
alphabetical), followed by the standard Fleet and Debian/Mint-track
link sections used by the existing hand-written sidebars.

Link descriptions are taken from each page's first `# ` heading when
present. `Component-*.md` generated index pages and `_Footer.md` are
excluded. Existing `_Sidebar.md` files are overwritten only with
`--force`; by default repos that already have a sidebar are skipped.

Usage:
    gen_sidebar.py [--force] [--fleet-dir DIR]
"""
import re
import sys
from pathlib import Path

FLEET = Path(__file__).resolve().parent.parent.parent
FORCE = "--force" in sys.argv
for i, a in enumerate(sys.argv):
    if a == "--fleet-dir" and i + 1 < len(sys.argv):
        FLEET = Path(sys.argv[i + 1])

FLEET_SECTION = """## Fleet

- [SigmaOS connector](https://github.com/AaryanSinghChauhan09/SigmaOS) — fleet registry & hub
- [SigmaOS-meta](https://github.com/AaryanSinghChauhan09/SigmaOS-meta) — fleet status & agent guide
- [SigmaOS-ISO](https://github.com/AaryanSinghChauhan09/SigmaOS-ISO) — bootable images + installers

## Debian / Mint track

- [Debian-Edition-And-Packaging-Guide](https://github.com/AaryanSinghChauhan09/SigmaOS.wiki/wiki/Debian-Edition-And-Packaging-Guide)
- [Coming-From-Debian](https://github.com/AaryanSinghChauhan09/SigmaOS.wiki/wiki/Coming-From-Debian)"""

H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.M)


def page_description(path: Path) -> str:
    try:
        m = H1_RE.search(path.read_text(errors="replace")[:8192])
        return m.group(1).strip() if m else ""
    except OSError:
        return ""


def sidebar_for(repo: str, wiki_dir: Path) -> str:
    pages = sorted(
        p for p in wiki_dir.glob("*.md")
        if p.name != "_Sidebar.md"
        and not p.name.startswith("Component-")
        and p.name != "_Footer.md"
    )
    pages.sort(key=lambda p: (p.stem != "Home", p.stem.lower()))
    lines = [f"## {repo}", ""]
    for p in pages:
        desc = page_description(p)
        suffix = f" — {desc}" if desc and desc != repo else ""
        lines.append(f"- [{p.stem}]({p.name}){suffix}")
    lines += ["", FLEET_SECTION, ""]
    return "\n".join(lines)


def footer_for(repo: str) -> str:
    base = f"https://github.com/AaryanSinghChauhan09/{repo}"
    return (
        f"**{repo}** · "
        f"[Repository]({base}) · "
        f"[Issues]({base}/issues) · "
        "[SigmaOS Wiki](https://github.com/AaryanSinghChauhan09/SigmaOS/wiki)\n"
    )


def main() -> int:
    written = skipped = 0
    for repo_dir in sorted(FLEET.glob("SigmaOS-*/")):
        repo = repo_dir.name
        if repo == "SigmaOS-ISO.out.bak":
            continue
        wiki_dir = repo_dir / "wiki"
        if not wiki_dir.is_dir():
            continue
        out = wiki_dir / "_Sidebar.md"
        footer = wiki_dir / "_Footer.md"
        changed = False
        if not out.exists() or FORCE:
            out.write_text(sidebar_for(repo, wiki_dir))
            changed = True
        if not footer.exists() or FORCE:
            footer.write_text(footer_for(repo))
            changed = True
        if changed:
            written += 1
        else:
            skipped += 1
    print(f"gen_sidebar: {written} written, {skipped} skipped (existing)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
