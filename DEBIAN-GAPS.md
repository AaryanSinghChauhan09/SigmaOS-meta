# SigmaOS-meta — Gaps to Become a Complete Debian Linux Distribution Component

> **Component:** `SigmaOS-meta` · **Language:** `rust` · **Declared Status:** `Implemented`
> **Description:** Central sovereign operating system umbrella repository linking all ecosystem components

## Current Debian-Track Readiness Snapshot

- **Tests (`tests/` or inline):** Missing
- **CI Workflows (`.github/workflows/`):** Present
- **Wiki Staging (`wiki/Home.md`):** Present
- **Contract Provides:** `component_registry`, `fleet_hub`
- **Next Declared Milestone:** Component fleet completion and bootable image verification

## Gaps to Fill for Full Debian Distribution Parity

- [ ] **Add automated test suite (`tests/`):** Add `bash -n`/smoke/integration tests covering CLI flags, exit codes, and error paths.
- [ ] **Clean-room `piuparts` & `autopkgtest` (DEP-8):** Verify install -> upgrade -> purge lifecycle in a clean `debian:trixie` chroot (`piuparts`) and add `debian/tests/control` smoke tests.
- [ ] **Reproducible build & multiarch parity:** Verify deterministic output with pinned `SOURCE_DATE_EPOCH` and cross-build parity for both `amd64` and `arm64`.
- [ ] **Fleet consolidation & checkout parity:** Consolidate or check out remaining registry-only `SigmaOS-*` entries so `audit_debian_derivative_parity.py` reaches 100%.
- [ ] **Init-freedom CI matrix:** Test `policy-rc.d` / `deb-systemd-helper` and OpenRC/runit/s6 unit adapters end-to-end.

## References

- [SigmaOS Debian Edition & Packaging Guide](https://github.com/AaryanSinghChauhan09/SigmaOS/wiki/Debian-Edition-And-Packaging-Guide)
- [SigmaOS Debian & Derivatives Gap Analysis](https://github.com/AaryanSinghChauhan09/SigmaOS/wiki/Debian-And-Derivatives-Gap-Analysis)
- [SigmaOS-pkgs-deb Overlay](https://github.com/AaryanSinghChauhan09/SigmaOS-pkgs-deb)
- [SigmaOS-ISO Live & Installer](https://github.com/AaryanSinghChauhan09/SigmaOS-ISO)
