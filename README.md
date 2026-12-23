# SigmaOS — Sovereign Operating System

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

The current shipping target is x86_64 with BIOS and UEFI boot paths tested in
QEMU by `SigmaOS-ISO` CI. Secure Boot has a signed ISO variant and enrolment
certificate, but enforcement on physical hardware remains experimental.
Installer end-to-end installation, snapshot rollback, and NVIDIA support are
also experimental until their CI/hardware evidence is published.

## License

GPL-3.0-or-later. See the repository `LICENSE` file and each component's
`COMPONENT.toml` for component-level metadata.

## What's next

- Declared next milestone: Component fleet completion and bootable image verification
- Harden edge cases, extend differential tests against the reference behavior, and wire the component into the ISO image / dependent suites.
- Agent entry points: `AGENTS.md` (rules), `STATUS.md` (current state + fleet connections), `COMPONENT.toml` (contract), `wiki/` (full docs).

## See Also

- [SigmaOS](https://github.com/AaryanSinghChauhan09/SigmaOS) — fleet connector & registry
- [SigmaOS-meta](https://github.com/AaryanSinghChauhan09/SigmaOS-meta) — fleet status & agent guide
- [SigmaOS-ISO](https://github.com/AaryanSinghChauhan09/SigmaOS-ISO) — bootable images + installers
