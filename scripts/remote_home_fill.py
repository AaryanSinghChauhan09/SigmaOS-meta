#!/usr/bin/env python3
"""remote_home_fill.py — replace stub Home.md pages in SigmaOS-* GitHub
wikis with real content generated from the repo's COMPONENT.toml (fetched
via raw.githubusercontent.com) plus repo metadata.

Only overwrites Home.md when it is the materialisation stub
("See the repository README for details") — real content is preserved.
Repos without a materialised wiki or without COMPONENT.toml get a
description-only Home when a description is available.

Usage: remote_home_fill.py REPO [REPO ...]
Env: GH_META_TSV (default /tmp/gh-repo-meta.tsv), GH_OWNER.
"""
import os, subprocess, sys, tempfile, tomllib, urllib.request
from pathlib import Path

OWNER = os.environ.get("GH_OWNER", "AaryanSinghChauhan09")
META_TSV = os.environ.get("GH_META_TSV", "/tmp/gh-repo-meta.tsv")
STUB_MARKER = "See the repository README for details"
UA = {"User-Agent": "sigmaos-wiki-fill/1.0"}

meta = {}
try:
    for line in open(META_TSV, encoding="utf-8", errors="replace"):
        parts = line.rstrip("\n").split("\t")
        if len(parts) >= 3:
            meta[parts[0]] = (parts[1], parts[2])
except OSError:
    pass


def fetch(url: str) -> str | None:
    try:
        req = urllib.request.Request(url, headers=UA)
        return urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace")
    except Exception:
        return None


def gen_home(repo: str, desc_fallback: str, branch: str) -> str:
    toml_text = None
    for b in (branch, "main", "master"):
        if not b:
            continue
        toml_text = fetch(f"https://raw.githubusercontent.com/{OWNER}/{repo}/{b}/COMPONENT.toml")
        if toml_text:
            break
    comp, contract, maturity = {}, {}, {}
    if toml_text:
        try:
            m = tomllib.loads(toml_text)
            comp = m.get("component", {})
            contract = m.get("contract", {})
            maturity = m.get("maturity", {})
        except Exception:
            pass

    desc = comp.get("description") or desc_fallback or f"{repo} — SigmaOS component"
    lines = [f"# {repo}", "", desc, ""]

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

    lines += [
        "## See Also",
        "",
        f"- [Repository](https://github.com/{OWNER}/{repo})",
        f"- [Fleet registry](https://github.com/{OWNER}/SigmaOS)",
        "",
    ]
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
        if home.exists() and STUB_MARKER not in home.read_text(errors="replace"):
            return "has-content"
        home.write_text(gen_home(repo, desc_fallback, branch))
        subprocess.run(["git", "-C", str(clone), "add", "Home.md"], check=True)
        subprocess.run(
            ["git", "-C", str(clone), "-c", "user.name=SigmaOS",
             "-c", "user.email=sigmaos@noreply.github.com",
             "commit", "-qm", "wiki: replace stub Home.md with component metadata"],
            check=True)
        p = subprocess.run(["git", "-C", str(clone), "push", "-q", "origin", "HEAD"],
                           capture_output=True)
        return "pushed" if p.returncode == 0 else "push-fail"


def main() -> int:
    counts = {}
    for repo in sys.argv[1:]:
        try:
            res = process(repo)
        except Exception as e:
            res = f"error:{e}"
        counts[res] = counts.get(res, 0) + 1
        if res not in ("pushed", "has-content", "no-wiki"):
            print(f"{res} {repo}", flush=True)
    print("remote_home_fill:", counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
