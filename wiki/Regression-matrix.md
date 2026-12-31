# SigmaOS-meta Regression Matrix

SigmaOS-meta is the fleet registry and Wiki-generation control plane. It does
not implement a Debian CLI, and it does not run Debian point-release
byte-for-byte differential tests. Its regression checks cover registry
references, consolidation maps, shell tooling, repository health, and
generated Wiki content.

| Gate | Command | What it checks |
|---|---|---|
| Registry and local fleet inventory | [`make registry-audit`](https://github.com/AaryanSinghChauhan09/SigmaOS-meta/blob/main/Makefile) | Reports registry entries, local sibling checkout state, remote URL matches, dirty trees, README/license presence, and CI directory presence. It does not prove a component builds. |
| Consolidation map | [`make consolidation-audit`](https://github.com/AaryanSinghChauhan09/SigmaOS-meta/blob/main/Makefile) | Reports canonical/constituent registry references and detects missing canonical names, self-references, and overlapping suite assignments. It does not prove implementations have moved. |
| Shell and repository checks | [`make verify`](https://github.com/AaryanSinghChauhan09/SigmaOS-meta/blob/main/Makefile) | Runs registry audit, consolidation audit, `bash -n` on tracked shell scripts, and the repository doctor. The fleet-wide `fleet-shellcheck` target is separate. |
| Generated component Wiki pages | [`generate_component_wiki.py --check`](https://github.com/AaryanSinghChauhan09/SigmaOS-meta/blob/main/scripts/generate_component_wiki.py) | Compares expected `Component-*.md` pages and `Components.md` against the canonical `SigmaOS-meta/COMPONENTS.toml`; reports missing, stale, and generated orphan pages without writing them. |

For a central Wiki check, pass `--wiki-dir ../SigmaOS.wiki` and a verified
`--published-list` generated from the GitHub repository inventory. Published
status comes from that list, not from which component repositories happen to
be checked out locally. `SigmaOS/COMPONENTS.toml` is a separate, intentionally
leaner registry and is not the generator's source.

## See Also

- [Home](Home.md) — component overview and current fleet evidence
- [AGENTS.md](https://github.com/AaryanSinghChauhan09/SigmaOS-meta/blob/main/AGENTS.md) — engineering rules
- [STATUS.md](https://github.com/AaryanSinghChauhan09/SigmaOS-meta/blob/main/STATUS.md) — current state dashboard
