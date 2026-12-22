# SigmaOS — Current Working & Connection Status

## Component

- **Name:** SigmaOS
- **Description:** Central sovereign operating system umbrella repository linking all ecosystem components
- **Manifest:** `COMPONENT.toml`
- **Agent rules:** `AGENTS.md`

## Working status

- Implementation: Rust crate (`src/lib.rs` + `src/main.rs`), real working code — no stubs.
- Verification gates: `cargo build`, `cargo test`, `cargo clippy -- -D warnings`, `cargo fmt --check`.
- Tests: AAA-pattern integration tests under `tests/`; where the component mirrors a standard Unix tool, output is verified byte-identical against the reference implementation.

## Contract

- Provides:  `component_registry`, `fleet_hub`
- Depends on:  
- Interconnect hook: `tools-sigmaos.sh`

## Connection status

- Part of the SigmaOS multi-repository component ecosystem; single `main` branch per repository.
- Cross-component wiring is declared in `COMPONENT.toml` ([contract] provides/depends_on) and exercised through `tools-sigmaos.sh`.
- Gaps and next milestones are tracked in `COMPONENT.toml` ([maturity]) and the project wiki.

## Debian-edition readiness (agent guide)

SigmaOS ships a Debian-edition track alongside the Arch-based ISO. The
release gate, in order (Debian/Mint-style release criteria):

1. ~~**Installer e2e green**~~ — **DONE 2026-12-21**: `SigmaOS-ISO`
   `debian-installer-e2e` passed unattended install → filesystem verify →
   installed-system boot — confirmed green on main tip `b2e5f1a`
   (runs `50739144257` + `50845221369`).
2. **Overlay repo live** — `SigmaOS-pkgs-deb` publishes `trixie-sigmaos` +
   `-security` suites via reprepro with GPG-signed `InRelease`; served over
   HTTPS and referenced by `SIGMAOS_DEB_REPO_URL`.
3. **GPG custody** — release/signing keys held by maintainers, never in
   CI secrets alone; reproducible double-build SHA-256 match verified.
4. **Component `.deb` parity** — every `scripts/build-deb.sh` repo passes
   lintian clean (changelog, conffiles, stripped binaries, copyright
   `License-Reference`) — fleet sweep done 2026-12; keep it green.
5. **Upgrade path** — point-release/snapshot pinning story documented;
   `sigmaos-changelog` feeds `debian/changelog` for dpkg tooling.
6. **Docs in wiki** — per-component readiness sections live in each
   repo's `STATUS.md` ("Debian-track readiness" section, rolled out to
   all `scripts/build-deb.sh` components 2026-12-20); keep them truthful
   as gates flip.

Component roles on this path: `SigmaOS-ISO` (live-build profile, d-i
preseed, e2e), `SigmaOS-pkgs-deb` (reprepro overlay + metapackages),
`SigmaOS-changelog` (`debian/changelog` emission), `SigmaOS-live-installer`
+ `SigmaOS-installer-config` (unattended install + preseed schema),
`SigmaOS-live-*` family (live session/media/USB), `SigmaOS-doctor` +
`SigmaOS-welcome` (first-boot `.deb`s shipped in `includes.chroot`).

## AI agent rules for future development

See `AGENTS.md` — it is the authoritative rule set (build/test gates, no-unsafe, AAA tests,
GPL-3.0-or-later, SigmaOS identity, no upstream references, fail-fast, secure defaults).

Generated docs: `AI-AGENT-STATUS.md` and stub `README.md` files are
produced by `scripts/generate_agent_status.py` (`make agent-status`) and
`scripts/generate_readme.py` (`make readme-gen`, `--dry-run` first).
Regenerate rather than hand-editing generated files; keep `COMPONENT.toml`
truthful since both generators derive content from it.

<!-- sigmaos-whats-next:begin -->

## What's next

- **Declared maturity:** `Implemented`
- **Next milestone:** Component fleet completion and bootable image verification
- **Test evidence:** Registry validation and hub health checks pass
- Declared next milestone: Component fleet completion and bootable image verification
- Harden edge cases, extend differential tests against the reference behavior, and wire the component into the ISO image / dependent suites.
- Agent entry points: `AGENTS.md` (rules), `STATUS.md` (current state + fleet connections), `COMPONENT.toml` (contract), `wiki/` (full docs).

<!-- sigmaos-whats-next:end -->
