# SigmaOS

Sovereign, modular operating system — two base tracks:

- **Arch-derived** — stock Arch kernel/userspace, `pacman`/`libalpm`
  package authority, Hyprland live ISO.
- **Debian-derived** — Debian trixie base via live-build, d-i preseed
  installer, and `trixie-sigmaos` apt overlay (`apt`/`dpkg` authority).

SigmaOS adds a curated desktop, installer, recovery utilities, and overlay
repositories on both tracks. Registry membership is an inventory claim; it
does not establish that a component is implemented, published, or included in
an ISO. Binary overlay packages use `sigmaos-*` names so they do not collide
with packages from the base distribution.

## Try it

**Arch track (live ISO):**

```sh
git clone https://github.com/AaryanSinghChauhan09/SigmaOS-ISO.git
cd SigmaOS-ISO
scripts/build_archiso.sh --validate-only   # check the profile
scripts/build_archiso.sh --docker           # build on any Linux host
# or download the rolling ISO from SigmaOS-ISO releases
```

**Debian track (live + install):**

```sh
# download sigmaos-debian-rolling release assets (ISO .part files + sha256)
cat sigmaos-debian-amd64.hybrid.iso.*.part > sigmaos-debian-amd64.hybrid.iso
sha256sum -c sigmaos-debian-amd64.hybrid.iso.sha256
# boot in QEMU/firmware, or install unattended — the ISO ships a
# credential-free d-i preseed (guided LVM, trixie mirror, xfce-desktop)
```

Once installed, SigmaOS packages come from the live `trixie-sigmaos` apt
overlay — the expanded 101-package archive is published with a verified
signature (see "Debian track evidence and open work").

## Repository map

| Repository | Responsibility |
|---|---|
| [SigmaOS](https://github.com/AaryanSinghChauhan09/SigmaOS) | Fleet connector: component registry, templates, hub |
| [SigmaOS-meta](https://github.com/AaryanSinghChauhan09/SigmaOS-meta) | Control plane: `COMPONENTS.toml` registry source of truth, `make verify` |
| [SigmaOS-ISO](https://github.com/AaryanSinghChauhan09/SigmaOS-ISO) | Archiso + Debian live-build profiles, installer payload/preseed, QEMU e2e, rolling releases |
| [SigmaOS-repo](https://github.com/AaryanSinghChauhan09/SigmaOS-repo) | Signed `repo.sigmaos` pacman overlay (Arch track) |
| [SigmaOS-pkgs-deb](https://github.com/AaryanSinghChauhan09/SigmaOS-pkgs-deb) | `trixie-sigmaos` reprepro overlay, metapackages, archive publication |
| `SigmaOS-*` components | 4,428 distinct component names in this registry; publication and implementation status are tracked separately |

## Debian track evidence and open work

- **Installer:** `SigmaOS-ISO` QEMU run
  [`52775096006`](https://github.com/AaryanSinghChauhan09/SigmaOS-ISO/actions/runs/52775096006)
  passed unattended install, installed-system boot, first-boot package smoke,
  and `apt dist-upgrade` on BIOS and UEFI (2026-12-30).
- **Signed overlay (expanded set verified):** `SigmaOS-pkgs-deb` publish
  run [`53015641196`](https://github.com/AaryanSinghChauhan09/SigmaOS-pkgs-deb/actions/runs/53015641196)
  (2026-12-31) deployed 101 binary package outputs to `trixie-sigmaos` on
  Pages; follow-up run
  [`53030437441`](https://github.com/AaryanSinghChauhan09/SigmaOS-pkgs-deb/actions/runs/53030437441)
  cross-built every component for arm64, so the archive now serves the full
  101-package set on both amd64 and arm64 (`sigmaos-base` install verified
  on an arm64 trixie container). The served `InRelease` and
  `Release.gpg` verified locally with `gpg --verify` against the
  `sigmaos-archive-keyring` deb shipped inside the same archive (signing
  key fingerprint `5D84 C58B A312 2A43 7E37 D03A 88FE 92B1 F887 1302`),
  and the all-package apt install passed before deployment. This confirms
  signature validity under that keyring; because the keyring package came
  from the same archive, this check alone does not independently establish
  trust in the signing key. Verify the fingerprint through a separately
  authenticated channel; offline primary-key custody remains a separate
  audit item.
  Earlier signed publishes: `52115057146` (2026-12-27, `signed-by` apt
  consumption verified) and `52801989403` (55 packages, 2026-12-30).
  See the [package overlay guide](https://github.com/AaryanSinghChauhan09/SigmaOS-pkgs-deb/blob/main/wiki/Home.md).
- **Expanded package checks:** the overlay repository lists 98 component
  builders and defines lintian, payload-smoke, full-set apt co-install, and
  weekly snapshot-install gates. See its
  [regression matrix](https://github.com/AaryanSinghChauhan09/SigmaOS-pkgs-deb/blob/main/wiki/Regression-matrix.md)
  for each gate and its limits.
- **Still open:** arm64 installer and first-boot coverage, physical-hardware
  install/update/recovery validation, platform coverage beyond the verified
  QEMU targets, and offline signing-key custody audit. The pinned-snapshot
  co-install of all 101 published packages passed on snapshot
  `20261220T000000Z` (2026-12-31). A registry entry alone is not release
  evidence.

Component roles: `SigmaOS-ISO` (live-build, d-i preseed, e2e) ·
`SigmaOS-pkgs-deb` (reprepro overlay + metapackages) ·
`SigmaOS-changelog` (`debian/changelog` emission) ·
`SigmaOS-reprepro` (archive manager) · `SigmaOS-dpkg-*`/`SigmaOS-apt-*`
(Debian tool parity, all `.deb`-packaged).

## For AI agents

- **Registry is truth:** `COMPONENTS.toml` in SigmaOS-meta declares every
  component's contract (`provides`/`depends_on`/maturity). Update it in
  place; never cross-copy registry files between repos.
- **Per-repo rules:** each `SigmaOS-*` repo has `AGENTS.md` (build/test
  gates, no-unsafe, GPL-3.0, SigmaOS identity) and a maintenance skill
  under `.agents/skills/`.
- **Status:** each repo's `STATUS.md` records working status and — for
  packaged components — the "Debian-track readiness" gates still open.
  Keep it truthful as gates flip.
- **Verification:** `make verify` in SigmaOS-meta must stay green; Rust
  components gate on `cargo fmt`/`clippy -D warnings`/`test`;
  shell components on `bash -n` + their `tests/` suites.
- **Conventions:** single `main` branch per repo, no stubs/demo code,
  secrets via env/CI secrets only, docs staged here in `wiki/` for the
  GitHub Wiki.

## See Also

- [SigmaOS-meta component wiki](meta_Wiki.md)
- [SigmaOS connector](https://github.com/AaryanSinghChauhan09/SigmaOS)
- [SigmaOS-ISO releases](https://github.com/AaryanSinghChauhan09/SigmaOS-ISO/releases)
