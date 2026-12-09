#!/usr/bin/env python3
"""Generate AI-AGENT-STATUS.md for every SigmaOS-* checkout.

Content is derived from real repo state — never invented:
  working status  <- src evidence, COMPONENT.toml maturity, git log
  connection      <- origin URL, dirty/unpushed counts, interconnect file
  agent rules     <- fleet conventions + per-repo "Inspired by" doc line

Idempotent: rewrites the file only when content changes.
Usage: generate_agent_status.py [--fleet-root DIR] [--dry-run]
"""
import argparse
import datetime
import os
import re
import subprocess
import sys
import tomllib

FLEET_DEFAULT = os.path.expanduser("~/sigmaos-work")
OUT_NAME = "AI-AGENT-STATUS.md"


def sh(args, cwd):
    try:
        return subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=15)
    except Exception:
        return None


def git(cwd, *args):
    r = sh(["git", *args], cwd)
    return r.stdout.strip() if r and r.returncode == 0 else ""


def read_toml(path):
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except Exception:
        return {}


def inspiration(repo):
    """Mine the 'Inspired by' line from Rust doc headers or README."""
    for rel in ("src/lib.rs", "src/main.rs", "sigmaos-" + os.path.basename(repo).lower().replace("sigmaos-", "")):
        p = os.path.join(repo, rel)
        if not os.path.isfile(p):
            continue
        try:
            head = open(p, errors="replace").read(4000)
        except OSError:
            continue
        flat = re.sub(r"\s+", " ", head)
        m = re.search(r"[Ii]nspired by\s+([A-Za-z0-9 ,_()/+.:'\"-]+)", flat)
        if m:
            return "Inspired by " + m.group(1).strip().rstrip("./")
    # README fallback
    rp = os.path.join(repo, "README.md")
    if os.path.isfile(rp):
        try:
            txt = open(rp, errors="replace").read(3000)
            flat = re.sub(r"\s+", " ", txt)
            m = re.search(r"[Ii]nspired by\s+([A-Za-z0-9 ,_()/+.:'\"-]+)", flat)
            if m:
                return "Inspired by " + m.group(1).strip().rstrip("./")
        except OSError:
            pass
    return "SigmaOS fleet conventions (distro-grade engineering discipline)"


def debian_rules_for(repo, insp):
    """Per-family Debian conventions for repos whose inspiration names a
    Debian package or whose name marks a Debian-compatible tool.
    Returns '' for unrelated inspirations."""
    name = repo.lower()
    low = insp.lower()
    insp_deb = any(t in low for t in ("debian", "dpkg", "apt", "debhelper", "lintian"))
    name_deb = name.startswith(("sigmaos-apt", "sigmaos-dpkg", "sigmaos-deb", "sigmaos-lintian")) and "sigmaos-debug" not in name
    if not (insp_deb or name_deb):
        return ""
    base = (
        "- Debian counterpart: follow Debian packaging and policy\n"
        "  conventions where applicable — maintainer-script ordering\n"
        "  (preinst/postinst/prerm/postrm), conffile handling,\n"
        "  menu/doc registration, and clean upgrade/downgrade paths.\n"
    )
    if "apt" in name or name.endswith("apt") or "apt-" in name or "apt_" in name:
        return base + (
            "- apt family: honor `deb`/`deb-src` sources.list syntax\n"
            "  (incl. `[options]` and deb822 `.sources`), the\n"
            "  `/var/lib/apt/lists` index layout, `Acquire::<method>::*`\n"
            "  config keys, and InRelease/By-Hash verification semantics.\n"
        )
    if "dpkg" in name:
        return base + (
            "- dpkg family: mirror `/var/lib/dpkg/{status,info,alternatives,diversions,triggers}`\n"
            "  layout, deb822 stanza parsing, conffile md5 semantics, and\n"
            "  maintainer-script argument conventions (\\$1 = phase).\n"
        )
    if "deb-systemd" in name or "deb-systemd" in low:
        return base + (
            "- deb-systemd family: honor `policy-rc.d` exit-101\n"
            "  semantics, `/var/lib/dpkg/info/*.list` state files, and\n"
            "  maintainer-script `deb-systemd-invoke` argv conventions.\n"
        )
    if "debconf" in name or "debconf" in low:
        return base + (
            "- debconf family: follow the debconf database layout\n"
            "  (`/var/cache/debconf`), template/question/choice types,\n"
            "  and preseed (`d-i`/`preseed/late_command`) semantics.\n"
        )
    if any(k in name for k in ("debootstrap", "subiquity", "debian-installer", "live-", "calamares")):
        return base + (
            "- installer family: follow debian-installer/subiquity\n"
            "  conventions — preseed/autoinstall data formats, curtin\n"
            "  storage config, d-i component ordering, and\n"
            "  `--class`/`--components` selection semantics.\n"
        )
    if "debhelper" in name or "dh_" in name:
        return base + (
            "- debhelper family: model `dh_*` sequencer semantics,\n"
            "  `debian/rules` make syntax, override targets, and\n"
            "  `dh_auto_*` build-system detection order.\n"
        )
    if "lintian" in name:
        return base + (
            "- lintian family: follow lintian tag naming\n"
            "  (`<check>-<severity>`), `debian/lintian-overrides`,\n"
            "  and pedantic vs normal check tiers.\n"
        )
    if "kernel" in name or "linux" in name:
        return base + (
            "- Debian kernel packaging: follow `linux-image-*`\n"
            "  conventions — abi tracker naming, `/boot` layout,\n"
            "  initramfs hook integration, and changelog ABI bumps.\n"
        )
    return base


def upstream_rules_for(repo, insp):
    """Convention rules for repos inspired by upstream projects Debian
    ships as-is (systemd, Linux kernel). Returns '' otherwise."""
    low = insp.lower()
    if "systemd" in low:
        return (
            "- systemd counterpart: follow unit-file conventions —\n"
            "  `[Unit]`/`[Service]`/`[Install]` sections, `Type=`/`ExecStart=`\n"
            "  semantics, `systemctl enable` vs `[Install]` WantedBy,\n"
            "  journal logging, and tmpfiles.d/sysusers.d drop-ins.\n"
        )
    if "linux kernel" in low or low == "linux" or "kernel.org" in low:
        return (
            "- Linux kernel counterpart: follow kernel conventions —\n"
            "  syscall ABI stability, `/proc`+`/sys` userspace ABI,\n"
            "  LSM hook ordering, and module version/vermagic checks.\n"
        )
    if "gnome" in low or "gtk" in low or "glib" in low:
        return (
            "- GNOME/GTK counterpart: follow HIG conventions —\n"
            "  libadwaita widgets, GSettings schemas (`org.gnome.*`),\n"
            "  flatpak portals, and `.desktop`/AppStream metadata.\n"
        )
    if "pipewire" in low or "wireplumber" in low or "pulseaudio" in low:
        return (
            "- PipeWire counterpart: follow session-manager conventions —\n"
            "  wireplumber policy scripts, `pipewire.conf` context\n"
            "  objects, portal permissions, and PulseAudio-compat API.\n"
        )
    if "networkmanager" in low or "network manager" in low:
        return (
            "- NetworkManager counterpart: follow keyfile/nmcli\n"
            "  conventions — `/etc/NetworkManager/system-connections`,\n"
            "  `[connection]`/`[ipv4]`/`[ipv6]` sections, and D-Bus API.\n"
        )
    return ""


def impl_evidence(repo):
    src = os.path.join(repo, "src")
    loc = 0
    nfiles = 0
    if os.path.isdir(src):
        for root, _, files in os.walk(src):
            for fn in files:
                if fn.endswith(".rs"):
                    nfiles += 1
                    try:
                        loc += sum(1 for _ in open(os.path.join(root, fn), errors="replace"))
                    except OSError:
                        pass
    has_cargo = os.path.exists(os.path.join(repo, "Cargo.toml"))
    scripts = [f for f in os.listdir(repo) if f.startswith("sigmaos-") and not f.endswith((".rs", ".toml", ".md"))]
    tests = os.path.isdir(os.path.join(repo, "tests"))
    return loc, nfiles, has_cargo, scripts, tests


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fleet-root", default=FLEET_DEFAULT)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", nargs="*", default=None, help="repo dir names")
    args = ap.parse_args()

    root = args.fleet_root
    meta = os.path.join(root, "SigmaOS-meta")
    reg_txt = ""
    for cand in (os.path.join(meta, "COMPONENTS.toml"), os.path.join(meta, "COMPONENTS-ACTIVE.toml")):
        if os.path.isfile(cand):
            reg_txt += open(cand, errors="replace").read()
    reg_names = set(re.findall(r'name\s*=\s*"(SigmaOS-[^"]+)"', reg_txt))
    # Per-component open-source inspirations declared in the registry —
    # authoritative over mined "Inspired by" doc lines.
    reg_insp = {}
    for block in re.findall(r'\[\[component\]\](.*?)(?=\[\[component\]\]|\Z)', reg_txt, re.S):
        nm = re.search(r'name\s*=\s*"([^"]+)"', block)
        # inspirations may be a string ("Debian foo") or an array
        # (["Debian foo", "bar"]); take the first quoted value.
        im = re.search(
            r'inspirations\s*=\s*(?:"([^"]*)"|\[([^\]]*)\])', block
        )
        if nm and im:
            raw = im.group(1) if im.group(1) is not None else im.group(2) or ""
            qm = re.search(r'"([^"]*)"', raw)
            v = (qm.group(1) if qm else raw).strip()
            # placeholder-ish registry values carry no real counterpart
            if v not in ("", "None", "native", "native linux tooling", "local component"):
                reg_insp[nm.group(1)] = v

    dirs = sorted(d for d in os.listdir(root) if d.startswith("SigmaOS-") and os.path.isdir(os.path.join(root, d)))
    if args.only:
        want = set(args.only)
        dirs = [d for d in dirs if d in want]

    changed = skipped = 0
    for d in dirs:
        repo = os.path.join(root, d)
        manifest = read_toml(os.path.join(repo, "COMPONENT.toml"))
        comp = manifest.get("component", manifest) if isinstance(manifest.get("component"), dict) else manifest
        contract = manifest.get("contract", {}) if isinstance(manifest.get("contract"), dict) else {}
        maturity = manifest.get("maturity", {}) if isinstance(manifest.get("maturity"), dict) else {}

        loc, nfiles, has_cargo, scripts, has_tests = impl_evidence(repo)
        origin = git(repo, "remote", "get-url", "origin") or "(no origin)"
        dirty = len([
            line
            for line in git(
                repo,
                "status",
                "--porcelain",
                "--",
                ".",
                ":(exclude)AI-AGENT-STATUS.md",
            ).splitlines()
            if line.strip()
        ])
        # Exclude commits that touch only this generated status file —
        # otherwise every status refresh leaves the repo permanently
        # "unpushed" and the file churns on each regeneration.
        try:
            unpushed = int(
                git(
                    repo, "rev-list", "--count", "@{u}..HEAD", "--",
                    ".", ":(exclude)AI-AGENT-STATUS.md",
                )
            )
        except ValueError:
            unpushed = 0
        last_subj = git(repo, "log", "-1", "--format=%s (%cs)")
        interconnect = os.path.exists(os.path.join(repo, "tools-sigmaos.sh"))
        workflows = len([f for f in os.listdir(os.path.join(repo, ".github/workflows")) if f.endswith((".yml", ".yaml"))]) if os.path.isdir(os.path.join(repo, ".github/workflows")) else 0

        if has_cargo and nfiles:
            impl = f"Rust crate — {nfiles} source file(s), ~{loc} LOC"
        elif scripts:
            impl = f"Shell tool(s): {', '.join(scripts[:4])}"
        elif nfiles:
            impl = f"{nfiles} source file(s), ~{loc} LOC"
        else:
            impl = "No source files detected (meta/docs only)"

        insp = reg_insp.get(d) or inspiration(repo)
        insp_named = insp != "SigmaOS fleet conventions (distro-grade engineering discipline)"
        insp_rules = (
            "- Study the named open-source counterpart(s) for interface,\n"
            "  edge-case, and packaging conventions; adopt what fits SigmaOS\n"
            "  identity and record deliberate divergences in the wiki.\n"
            if insp_named else ""
        )
        debian_rules = debian_rules_for(d, insp) or upstream_rules_for(d, insp)

        desc = comp.get("description") or manifest.get("description") or "(no description)"
        status = maturity.get("status") or comp.get("status") or "unknown"
        lang = comp.get("language") or ("rust" if has_cargo else "shell")
        provides = contract.get("provides") or manifest.get("provides") or []
        depends = contract.get("depends_on") or manifest.get("depends_on") or []
        reg = "declared in COMPONENTS.toml" if d in reg_names else "NOT in COMPONENTS.toml"

        dirty_line = "clean" if dirty == 0 else f"{dirty} uncommitted change(s)"
        unpushed_line = "0" if unpushed == 0 else str(unpushed)

        md = f"""# {d} — Agent Status & Rules

_Generated by `SigmaOS-meta/scripts/generate_agent_status.py` from live repo
state. Regenerate rather than hand-editing; per-repo truth lives in
`COMPONENT.toml`, the registry, and git._

## Current working status

- **Component:** {d}
- **Description:** {desc}
- **Implementation:** {impl}
- **Language:** {lang} · **Maturity:** {status}
- **Tests:** {'`tests/` present' if has_tests else 'no `tests/` dir'} · **CI workflows:** {workflows}
- **Last commit:** {last_subj or '(none)'}
- **Working tree:** {dirty_line}

## Connection status

- **Origin:** {origin}
- **Unpushed commits:** {unpushed_line}
- **Registry:** {reg}
- **Interconnect:** {'`tools-sigmaos.sh` present' if interconnect else '**MISSING** `tools-sigmaos.sh`'}
- **Provides:** {', '.join(map(str, provides)) if provides else '—'}
- **Depends on:** {', '.join(map(str, depends)) if depends else '—'}

## AI agent rules for future development

Inspired by: {insp}
{insp_rules}{debian_rules}Fleet-wide rules (apply to every change in this repo):

- SigmaOS-native code and docs only — no upstream project references;
  GPL-3.0-or-later; SigmaOS identity.
- `#![forbid(unsafe_code)]` at crate root (kernel/MM/driver modules excepted).
- NO DEMO & NO STUB — real working code only; every change must build and
  pass tests before commit.
- AAA test pattern; run `cargo build`, `cargo test`,
  `cargo clippy -- -D warnings`, `cargo fmt` (or the repo's equivalent
  gates) before committing.
- Keep `COMPONENT.toml`, `README.md` (`## See Also`), `tools-sigmaos.sh`,
  and `AGENTS.md` truthful and current.
- Single `main` branch; feature branches only for work needing tests.
- Never commit secrets/keys/tokens — env vars or a secret manager only.
- Component docs live in the GitHub Wiki; this file is generated status,
  not prose documentation.
"""
        out = os.path.join(repo, OUT_NAME)
        old = ""
        if os.path.isfile(out):
            try:
                old = open(out, errors="replace").read()
            except OSError:
                old = ""
        if old == md:
            skipped += 1
            continue
        if args.dry_run:
            print(f"would write {out}")
            changed += 1
            continue
        with open(out, "w") as f:
            f.write(md)
        changed += 1
    print(f"repos={len(dirs)} changed={changed} unchanged={skipped}")


if __name__ == "__main__":
    main()
