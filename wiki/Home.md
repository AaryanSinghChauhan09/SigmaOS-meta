# SigmaOS-meta

Central sovereign operating system umbrella repository linking all ecosystem components

**Status:** Implemented · stability `stable` · rust · GPL-3.0-or-later

## Component Contract

- **Provides:** `component_registry`, `fleet_hub`
- **Depends on:** none declared
- **Test evidence:** `Registry validation and hub health checks pass`
- **Next milestone:** Component fleet completion and bootable image verification

## Overview

SigmaOS is a sovereign operating system distribution shipped on two base
tracks: an **Arch-derived** track (stock Arch Linux kernel, userspace,
repositories, and `pacman`/`libalpm` package authority) and a
**Debian-derived** track (Debian trixie base via live-build, d-i preseed
installer, and a signed `trixie-sigmaos` apt overlay). SigmaOS adds a
curated desktop environment, installer, recovery utilities, and signed
overlay repositories on both tracks.

## Product contract

- **Base (Arch track):** official Arch Linux packages and repositories.
- **Base (Debian track):** Debian trixie snapshot-pinned packages via
  live-build; package authority is `apt`/`dpkg`.
- **Package authority (Arch):** `pacman`/`libalpm` for host system packages.
- **Package authority (Debian):** `apt`/`dpkg` for host system packages.
- **SigmaOS packages (Arch):** only `sigmaos-*` additions published through
  the signed `repo.sigmaos` pacman overlay; Arch package names are not
  shadowed.
- **SigmaOS packages (Debian):** `sigmaos-*` `.deb`s published through the
  signed `trixie-sigmaos` reprepro overlay (`SigmaOS-pkgs-deb`).
- **Bootable image:** produced by [`SigmaOS-ISO`](https://github.com/AaryanSinghChauhan09/SigmaOS-ISO).
- **Experimental tracks:** `sigpkg` and the custom microkernel are research
  components and are not the host package authority or the shipped kernel.

## Repository map

| Repository | Responsibility |
|---|---|
| [`SigmaOS`](https://github.com/AaryanSinghChauhan09/SigmaOS) | Component registry, fleet coordination, templates, and project documentation index. |
| [`SigmaOS-ISO`](https://github.com/AaryanSinghChauhan09/SigmaOS-ISO) | Archiso profile + Debian live-build profile (`SigmaOS-ISO/iso/debian-live/`), live ISO builds, installer payload + d-i preseed, QEMU/firmware boot tests, and rolling ISO releases. |
| [`SigmaOS-repo`](https://github.com/AaryanSinghChauhan09/SigmaOS-repo) | Signed `repo.sigmaos` pacman overlay, PKGBUILDs, repository database, and release signing pipeline. |
| [`SigmaOS-pkgs-deb`](https://github.com/AaryanSinghChauhan09/SigmaOS-pkgs-deb) | Debian-edition overlay: reprepro `trixie-sigmaos`/`-security` suites, metapackages, GPG-signed `InRelease`. |
| `SigmaOS-*` components | Modular Rust/shell components registered in `COMPONENTS.toml`. |

## Quick start

Build or validate the live ISO from the ISO repository:

```bash
git clone https://github.com/AaryanSinghChauhan09/SigmaOS-ISO.git
cd SigmaOS-ISO
scripts/build_archiso.sh --validate-only
scripts/build_archiso.sh --docker    # Docker on a Linux host
# sudo scripts/build_archiso.sh --native   # on Arch Linux
```

Download the current rolling ISO from
[`SigmaOS-ISO` releases](https://github.com/AaryanSinghChauhan09/SigmaOS-ISO/releases)
(Arch track and Debian trixie track).

For the Debian edition, the unattended install path is validated by the
`debian-installer-e2e` QEMU job in `SigmaOS-ISO`; the apt overlay is built
and tested in `SigmaOS-pkgs-deb`. See `STATUS.md` ("Debian-edition
readiness") for the current release gate.

Inspect or operate the component fleet from this repository:

```bash
git clone https://github.com/AaryanSinghChauhan09/SigmaOS.git
cd SigmaOS
./scripts/sigma_hub.sh list status
make verify
```

## Support boundary

*See `../README.md` for full documentation.*

## See Also

- [Repository](https://github.com/AaryanSinghChauhan09/SigmaOS-meta)
- [README](../README.md) · [AGENTS](../AGENTS.md) · [COMPONENT.toml](../COMPONENT.toml)
- [SigmaOS Fleet Registry](https://github.com/AaryanSinghChauhan09/SigmaOS)
- [SigmaOS Documentation](https://github.com/AaryanSinghChauhan09/SigmaOS/wiki)
