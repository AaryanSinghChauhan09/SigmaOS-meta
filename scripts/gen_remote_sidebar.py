#!/usr/bin/env python3
"""gen_remote_sidebar.py — write _Sidebar.md inside a cloned <repo>.wiki.git.

Generates navigation from the pages present in the wiki repo itself:
Home first, then alphabetical; first `# ` heading becomes the link
description. Excludes _Sidebar/_Footer and generated Component-*.md
index pages. Appends the standard Fleet + Debian/Mint-track sections.

Usage: gen_remote_sidebar.py <wiki-clone-dir> <repo-name>
Exit 0 and write the file, or exit 1 when the wiki has no pages.
"""
import re
import sys
from pathlib import Path

FLEET_SECTION = """## Fleet

- [SigmaOS connector](https://github.com/AaryanSinghChauhan09/SigmaOS) — fleet registry & hub
- [SigmaOS-meta](https://github.com/AaryanSinghChauhan09/SigmaOS-meta) — fleet status & agent guide
- [SigmaOS-ISO](https://github.com/AaryanSinghChauhan09/SigmaOS-ISO) — bootable images + installers

## Debian / Mint track

- [Debian-Edition-And-Packaging-Guide](https://github.com/AaryanSinghChauhan09/SigmaOS.wiki/wiki/Debian-Edition-And-Packaging-Guide)
- [Coming-From-Debian](https://github.com/AaryanSinghChauhan09/SigmaOS.wiki/wiki/Coming-From-Debian)"""

H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.M)


def is_sigmaos_repo(repo: str) -> bool:
    return repo == "SigmaOS" or repo.startswith(("SigmaOS-", "SigmaOps-", "SigmaOauth"))


def description(path: Path) -> str:
    try:
        m = H1_RE.search(path.read_text(errors="replace")[:8192])
        return m.group(1).strip() if m else ""
    except OSError:
        return ""


def footer_for(repo: str) -> str:
    base = f"https://github.com/AaryanSinghChauhan09/{repo}"
    parts = [
        f"**{repo}**",
        f"[Repository]({base})",
        f"[Issues]({base}/issues)",
    ]
    if is_sigmaos_repo(repo):
        parts.append("[SigmaOS Wiki](https://github.com/AaryanSinghChauhan09/SigmaOS/wiki)")
    return " · ".join(parts) + "\n"


def main() -> int:
    clone, repo = Path(sys.argv[1]), sys.argv[2]
    pages = [
        p for p in clone.glob("*.md")
        if p.name not in ("_Sidebar.md", "_Footer.md")
        and not p.name.startswith("Component-")
    ]
    if not pages:
        return 1
    pages.sort(key=lambda p: (p.stem.lower() != "home", p.stem.lower()))
    lines = [f"## {repo}", ""]
    for p in pages:
        desc = description(p)
        suffix = f" — {desc}" if desc and desc != repo else ""
        lines.append(f"- [{p.stem}]({p.name}){suffix}")
    if is_sigmaos_repo(repo):
        lines += ["", FLEET_SECTION, ""]
    else:
        base = f"https://github.com/AaryanSinghChauhan09/{repo}"
        lines += [
            "",
            "## Repository",
            "",
            f"- [Code]({base})",
            f"- [Issues]({base}/issues)",
            f"- [Releases]({base}/releases)",
            "",
        ]
    (clone / "_Sidebar.md").write_text("\n".join(lines))
    (clone / "_Footer.md").write_text(footer_for(repo))
    return 0


if __name__ == "__main__":
    sys.exit(main())
