# Changelog

## Unreleased

### Added

- fix_status_stubs — replace 'Not recorded in COMPONENT.toml' STATUS.md fields with registry/observable facts; sync skills mirror + agent status (2026-12-21, `d5e783d084`)
- What's-next section in AI-AGENT-STATUS.md (2026-12-21, `fc9e4685c0`)
- mark unpublished registry repos in generated wiki pages (--fleet-root) (2026-12-21, `0c1218a7a8`)
- emit Depends-on repo links in generated READMEs (2026-12-21, `d61a714933`)
- What's-next block for STATUS.md fleet-wide (2026-12-21, `6aedc76f64`)
- Quick start + What's next sections for agent-ready docs (2026-12-21, `4a833a6af2`)
- emit Status section for consolidated repos; treat Overview/Documentation as boilerplate (2026-12-21, `455268496a`)
- extract usage from bash usage() heredocs and # Commands: headers; upgrade thin template READMEs when real CLI text is available (2026-12-21, `ce3d0798d7`)
- extract real CLI usage text from src/*.rs (2026-12-21, `21bf05b2e4`)
- generate_readme.py — upgrade stub READMEs fleet-wide (2026-12-20, `4b385e9898`)
- add Debian-track readiness rule to generated agent status (2026-12-20, `9e660fa264`)

### Fixed

- read nonstandard maturity schemas (level/tested/tests/flat string) (2026-12-21, `a6385cd527`)
- treat generated sections as boilerplate in is_thin_template (2026-12-21, `944f172c12`)
- count repo-wide sources + read metadata.description (2026-12-21, `2fea7a7364`)
- report rust+shell dual implementations (2026-12-21, `4d6535f367`)
- boilerplate-only sections don't count as rich (2026-12-21, `3261a88358`)
- treat See-Also-only thin docs as stubs (2026-12-21, `4487195360`)

### Changed

- strip upstream provenance tags from component descriptions (2026-12-21, `57d9ecd2c0`)
- sync 157 component descriptions with corrected manifests (2026-12-21, `941baefc33`)
- sync 154 component descriptions with corrected manifests (2026-12-21, `6601cbb01a`)
- sync 205 descriptions with updated GitHub About text (2026-12-21, `d3bc6203c9`)
- adopt richer GitHub descriptions for 7 published components (2026-12-21, `1326aaa36c`)
- replace 259 scraped-stub descriptions (bare names, 'X component for SigmaOS', test/probe junk) (2026-12-21, `d776e5768f`)
- replace 319 placeholder descriptions with category/inspiration-derived text (2026-12-21, `3f09ce9bf9`)
- declare 7 missing components (openssh, shadow-utils, upower, dep3changelog, mesg, pinky, wall) (2026-12-21, `4a0e9c2d39`)
- docs+build: expose generate_readme.py via make readme-gen; document generators (2026-12-20, `c34e37d219`)
- add SigmaOS-suspicious-source (repo pending rate limit) (2026-12-20, `66022f161b`)
- add SigmaOS-dpkg-genbuilddeps (repo pending rate limit) (2026-12-20, `60601a441b`)
- add SigmaOS-diff2patches (repo creation pending rate limit) (2026-12-20, `2be1cfed3d`)
- emit wiki-page links with on-disk casing (2026-12-20, `a0b7f15ab5`)
- add 11 missing live components (mirror of connector) (2026-12-20, `c0924128be`)
- Sync SigmaOS-reprepro registry entry: update command added (2026-12-20, `50ac1ff807`)
