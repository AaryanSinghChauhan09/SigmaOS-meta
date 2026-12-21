# SigmaOS Versioning Policy

How versions, tags, and release channels work across the SigmaOS fleet.

## Release channels

SigmaOS ships two parallel base tracks, each with its own rolling channel:

| Track | ISO workflow | Release tag | Package backend |
|---|---|---|---|
| Arch-based | `SigmaOS-ISO` archiso pipeline | `sigmaos-rolling` | pacman / ALPM (`SigmaOS-pkgs-arch`) |
| Debian-based | `SigmaOS-ISO` debian-live-build pipeline | `sigmaos-debian-rolling` | apt (`SigmaOS-pkgs-deb`) |

`edge` is the default development channel; `stable` is reserved for the first
promoted point release. There are no point releases yet — both channels
currently track `main`.

## ISO images

- Rolling ISOs are tagged per successful build (`sigmaos-rolling`,
  `sigmaos-debian-rolling` on `SigmaOS-ISO`). The tag always points at the
  newest verified artifact; older builds remain reachable through the Actions
  run history and workflow artifacts.
- ISO version strings live in the ISO build config (`iso/` profile) and must
  match the release tag being produced.

## Component versions

- Every fleet component carries `version` in its `COMPONENT.toml` manifest.
  Bump it (semver) whenever the component's observable behavior changes.
- Rust crates additionally version in `Cargo.toml`; keep the two in step.
- Scaffold/template components (`kernel-*` variants, theme packs) may share
  versions; they are distribution slots, not independent releases.

## Commits and branches

- `main` is the integration branch for every repo; CI gates merges.
- Conventional-style subjects are used (`feat:`, `fix:`, `docs:`, `chore:`)
  but are not enforced.
- Fleet-wide doc/registry sync commits (`docs: sync generated status/readme`,
  `docs: fix broken See-Also links`) are produced by `SigmaOS-meta` generators
  and may land on many repos in one sweep.

## What is NOT versioned

- `COMPONENTS.toml` registry copies in `SigmaOS` and `SigmaOS-meta` are
  divergent snapshots — see "Registry copies — do not cross-copy blindly" in
  `SigmaOS-meta/AGENTS.md`.
- Per-repo GitHub Wiki pages are documentation, not releases; they sync from
  the repo's `docs/`/`wiki/` staging content.

## Agent checklist before tagging a release

1. `cargo build && cargo test` green (or the repo's real gate: `bash -n`,
   `make test`, `./test.sh` — check `AGENTS.md`).
2. `COMPONENT.toml` `version` bumped where behavior changed.
3. README/AGENTS.md/CHANGELOG reflect the change.
4. ISO builds green on `SigmaOS-ISO` for whichever track is being released.
