#!/usr/bin/env python3
"""remote_wiki_mirror.py — mirror a remote-only SigmaOS repo's wiki/ staging
dir (fetched via codeload tarball, no API cost) into its GitHub wiki repo.

Remote-only repos have no local checkout, so wiki_sync.sh cannot reach them.
This is the tarball equivalent: download the repo tarball, copy wiki/*.md
into the .wiki.git clone with the same `](../` -> blob/main/ rebase and
COMPONENT.toml-derived fallback Home.md, then push.

Idempotent: pushes only when the wiki tree actually changes, so it is safe
to run before and after wiki materialization completes.

Usage: remote_wiki_mirror.py <repo> [repo ...]
"""
import subprocess, sys, tarfile, tempfile, urllib.request, io, os, re
from pathlib import Path

OWNER = "AaryanSinghChauhan09"
UA = {"User-Agent": "sigmaos-wiki-mirror"}

def sh(args, cwd=None, check=False):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)

def fetch_tarball(repo, td):
    for br in ("main", "master"):
        url = f"https://codeload.github.com/{OWNER}/{repo}/tar.gz/refs/heads/{br}"
        try:
            req = urllib.request.Request(url, headers=UA)
            data = urllib.request.urlopen(req, timeout=60).read()
            tf = tarfile.open(fileobj=io.BytesIO(data), mode="r:gz")
            tf.extractall(td, filter="data")
            return td
        except Exception:
            continue
    return None

def home_md_from_component(repo_root, name):
    ct = repo_root / "COMPONENT.toml"
    desc = ""
    try:
        txt = ct.read_text()
        m = re.search(r'description\s*=\s*"([^"]*)"', txt)
        if m: desc = m.group(1)
    except Exception:
        pass
    lines = [f"# {name}", ""]
    if desc:
        lines += [desc, ""]
    lines += [
        "SigmaOS component repository. See the repository README for details.",
        "",
        "- See `README.md` and `AGENTS.md` for build/test instructions.",
        "- Interconnect: `tools-sigmaos.sh`",
        "- Registry metadata: `COMPONENT.toml`",
        "",
    ]
    return "\n".join(lines)

def process(repo):
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        src = fetch_tarball(repo, td / "src")
        if src is None:
            return "no-tarball"
        # tarball extracts to <repo>-<sha>/ — find it
        roots = [p for p in (td / "src").iterdir() if p.is_dir()]
        if not roots:
            return "no-tarball"
        repo_root = roots[0]
        wikisrc = repo_root / "wiki"
        pages = sorted(wikisrc.glob("*.md")) if wikisrc.is_dir() else []

        wdir = td / "w"
        r = sh(["git", "clone", "-q", "--depth", "1",
                f"https://github.com/{OWNER}/{repo}.wiki.git", str(wdir)])
        if r.returncode != 0:
            return "no-wiki"
        sh(["git", "checkout", "-q", "-B", "master"], cwd=wdir)
        sh(["git", "checkout", "-q", "-B", "main"], cwd=wdir)

        changed = False
        for p in pages:
            text = p.read_text(errors="replace")
            # rebase only repo-relative `](../` links (same as wiki_sync.sh)
            text = re.sub(r"\]\(\.\./", f"](https://github.com/{OWNER}/{repo}/blob/main/", text)
            dst = wdir / p.name
            if not dst.exists() or dst.read_text(errors="replace") != text:
                dst.write_text(text)
                changed = True

        if pages or (wdir / "Home.md").exists():
            if not (wdir / "Home.md").exists():
                (wdir / "Home.md").write_text(home_md_from_component(repo_root, repo))
                changed = True

        if not changed:
            return "unchanged"
        sh(["git", "add", "-A"], cwd=wdir)
        sh(["git", "-c", "user.name=SigmaOS",
            "-c", "user.email=sigmaos@noreply.github.com",
            "commit", "-qm", "wiki: mirror staging wiki/ from repo tarball"], cwd=wdir)
        for ref in ("master", "main"):
            p = sh(["git", "push", "-q", "origin", f"HEAD:{ref}"], cwd=wdir)
            if p.returncode == 0:
                return "pushed"
        return "push-fail"

def main():
    repos = sys.argv[1:]
    counts = {}
    for i, repo in enumerate(repos, 1):
        try:
            res = process(repo)
        except Exception as e:
            res = f"error:{e}"
        counts[res] = counts.get(res, 0) + 1
        if res not in ("unchanged", "no-wiki", "has-content"):
            print(f"[{i}/{len(repos)}] {res} {repo}", flush=True)
    print("remote_wiki_mirror:", counts, flush=True)

if __name__ == "__main__":
    main()
