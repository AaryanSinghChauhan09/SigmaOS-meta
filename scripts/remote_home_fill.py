#!/usr/bin/env python3
"""remote_home_fill.py — replace stub or generic boilerplate Home.md pages
in GitHub wikis with rich content generated from COMPONENT.toml (for SigmaOS
repos), README.md, and repository metadata.

Preserves custom, hand-written Home.md pages. Overwrites only when Home.md
is missing, a materialisation stub, or a generic boilerplate page.
Handles both SigmaOS-* fleet repos and non-SigmaOS / fork repos accurately.

Usage: remote_home_fill.py REPO [REPO ...]
Env: GH_META_TSV (default /tmp/gh-repo-meta.tsv), GH_OWNER.
"""
import os
import re
import subprocess
import sys
import tempfile
import tomllib
import urllib.request
from pathlib import Path

OWNER = os.environ.get("GH_OWNER", "AaryanSinghChauhan09")
META_TSV = os.environ.get("GH_META_TSV", "/tmp/gh-repo-meta.tsv")
STUB_MARKER = "See the repository README for details"
BOILERPLATE_A = "follows the fleet-wide"
BOILERPLATE_B = "engineering principles: single responsibility"
UA = {"User-Agent": "sigmaos-wiki-fill/2.0"}

meta: dict[str, tuple[str, str]] = {}
try:
    with open(META_TSV, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 3:
                meta[parts[0]] = (parts[1], parts[2])
except OSError:
    pass


def is_sigmaos_repo(repo: str) -> bool:
    return repo == "SigmaOS" or repo.startswith(("SigmaOS-", "SigmaOps-", "SigmaOauth"))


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


def fetch(url: str) -> str | None:
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.read().decode("utf-8", "replace")
    except Exception:
        return None


def fetch_first(repo: str, branch: str, candidates: tuple[str, ...]) -> tuple[str | None, str]:
    branches = tuple(dict.fromkeys(b for b in (branch, "main", "master") if b))
    for b in branches:
        for path in candidates:
            txt = fetch(f"https://raw.githubusercontent.com/{OWNER}/{repo}/{b}/{path}")
            if txt and txt.strip():
                return txt, b
    return None, branch or "main"


def rebase_links(text: str, repo: str, branch: str) -> str:
    """Rewrite relative markdown links to GitHub blob URLs."""
    base = f"https://github.com/{OWNER}/{repo}/blob/{branch}/"

    def repl(m: re.Match) -> str:
        prefix, target = m.group(1), m.group(2).strip()
        if (
            not target
            or target.startswith(("#", "http://", "https://", "mailto:"))
            or target.startswith("//")
        ):
            return m.group(0)
        clean = target.lstrip("./")
        return f"{prefix}({base}{clean})"

    return re.sub(r"(\[[^\]]*\])\(([^)]+)\)", repl, text)


def extract_readme_body(readme: str, repo: str, branch: str, max_chars: int = 3500) -> str:
    """Extract clean overview and key sections from README.md."""
    lines = readme.splitlines()
    # Skip leading H1 title and badge/HTML-only lines
    out: list[str] = []
    started = False
    in_code = False
    for ln in lines:
        s = ln.strip()
        if s.startswith("```"):
            in_code = not in_code
        if not started:
            if not s or s.startswith("# ") or s.startswith("[![") or s.startswith("<p") or s.startswith("<div") or s.startswith("<a ") or s.startswith("<img"):
                continue
            started = True
        out.append(ln)
    body = "\n".join(out).strip()
    if not body:
        return ""
    body = rebase_links(body, repo, branch)
    if len(body) > max_chars:
        cut = body[:max_chars].rsplit("\n\n", 1)[0].rstrip()
        if not cut:
            cut = body[:max_chars].rstrip()
        # Close any unclosed code fence
        if cut.count("```") % 2 == 1:
            cut += "\n```"
        body = cut + f"\n\n*See the [repository README](https://github.com/{OWNER}/{repo}/blob/{branch}/README.md) for full documentation.*"
    return body


def gen_home(repo: str, desc_fallback: str, branch: str) -> str:
    toml_text, toml_branch = fetch_first(repo, branch, ("COMPONENT.toml",))
    readme_text, readme_branch = fetch_first(
        repo, branch, ("README.md", "readme.md", "README.rst", "README.txt", "README")
    )
    active_branch = readme_branch or toml_branch or branch or "main"

    comp, contract, maturity = {}, {}, {}
    if toml_text:
        try:
            m = tomllib.loads(toml_text)
            comp = m.get("component", {})
            contract = m.get("contract", {})
            maturity = m.get("maturity", {})
        except Exception:
            pass

    sigma = is_sigmaos_repo(repo) or bool(comp)
    desc = comp.get("description") or desc_fallback
    if not desc and sigma:
        desc = f"{repo} — SigmaOS component"

    lines = [f"# {repo}", ""]
    if desc:
        lines += [desc, ""]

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

    if sigma and (contract or maturity):
        provides = contract.get("provides") or []
        depends = contract.get("depends_on") or []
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

    has_see_also = False
    if readme_text:
        body = extract_readme_body(readme_text, repo, active_branch)
        if body:
            if not body.lstrip().startswith("## "):
                lines += ["## Overview", ""]
            lines += [body, ""]
            has_see_also = "## See Also" in body

    heading = "## Links" if has_see_also else "## See Also"
    lines += [
        heading,
        "",
        f"- [Repository](https://github.com/{OWNER}/{repo})",
        f"- [Issues](https://github.com/{OWNER}/{repo}/issues)",
    ]
    if sigma:
        lines.append(f"- [SigmaOS Fleet Registry](https://github.com/{OWNER}/SigmaOS)")
        lines.append(f"- [SigmaOS Documentation](https://github.com/{OWNER}/SigmaOS/wiki)")
    lines.append("")
    return "\n".join(lines)


def process(repo: str) -> str:
    d = meta.get(repo, ("", "main"))
    desc_fallback, branch = d[0], d[1]
    with tempfile.TemporaryDirectory() as td:
        clone = Path(td) / "w"
        r = subprocess.run(
            ["git", "clone", "-q", "--depth", "1",
             f"https://github.com/{OWNER}/{repo}.wiki.git", str(clone)],
            capture_output=True)
        if r.returncode != 0:
            return "no-wiki"
        home = clone / "Home.md"
        if home.exists() and not is_stub_or_boilerplate(home.read_text(errors="replace")):
            return "has-content"
        new_content = gen_home(repo, desc_fallback, branch)
        if home.exists() and home.read_text(errors="replace") == new_content:
            return "unchanged"
        home.write_text(new_content)
        subprocess.run(["git", "-C", str(clone), "add", "Home.md"], check=True)
        if subprocess.run(["git", "-C", str(clone), "diff", "--cached", "--quiet"]).returncode == 0:
            return "unchanged"
        subprocess.run(
            ["git", "-C", str(clone), "-c", "user.name=SigmaOS",
             "-c", "user.email=sigmaos@noreply.github.com",
             "commit", "-qm", "wiki: enrich Home.md from repository metadata and README"],
            check=True)
        p = subprocess.run(["git", "-C", str(clone), "push", "-q", "origin", "HEAD"],
                           capture_output=True)
        return "pushed" if p.returncode == 0 else "push-fail"


def main() -> int:
    counts: dict[str, int] = {}
    for repo in sys.argv[1:]:
        try:
            res = process(repo)
        except Exception as e:
            res = f"error:{e}"
        counts[res] = counts.get(res, 0) + 1
        if res not in ("pushed", "has-content", "no-wiki", "unchanged"):
            print(f"{res} {repo}", flush=True)
    print("remote_home_fill:", counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
