
## 2026-12-09 — SigmaOS-dpkg-genchanges published + deb-changes(5) spec fixes

- Found `SigmaOS-dpkg-genchanges` as an orphan local dir (no .git, no
  GitHub repo, absent from COMPONENTS.toml) — code never compiled:
  missing src/main.rs, empty [dependencies] despite flate2/md5/sha2/
  xz2/zstd usage. Added deps (+sha1/md-5), wrote the CLI, fixed latent
  compile errors.
- .changes format corrected to deb-changes(5): Changes: now carries the
  first changelog entry verbatim (1-space indent, blanks -> '.');
  added required Files: (md5 size section priority filename with
  unknown/optional defaults) and Checksums-Sha1:; removed invalid
  per-binary 'pkg (version):' pseudo-stanzas that broke strict
  deb822 parsers; deb822 continuations strip exactly one whitespace
  char so Description extended-text indentation survives.
- Published: git init + gh repo create + push; added fleet
  component-ci.yml, AGENTS.md, generated AI-AGENT-STATUS.md; registered
  in COMPONENTS.toml (engine=packaging, category=System,
  inspirations=dpkg-genchanges (dpkg-dev)). make verify green
  (4,135 entries, 0 fail).

## Debian-fidelity: dpkg-genchanges + dpkg-buildpackage wiring

- **SigmaOS-dpkg-genchanges**: implemented the real dpkg-genchanges(1)
  CLI surface — `--build=TYPE`, `-b/-B/-A/-S/-g/-G`, `-u/-c/-l/-f/-O`.
  `debian/files` is now the authoritative upload list (dh_builddeb/
  genbuildinfo write it): .deb entries inspected for Binary/Architecture,
  .buildinfo included on binary builds, section/priority from the list.
  Source artifacts resolved via the .dsc `Files:` field (authoritative)
  with native `<pkg>_<ver>.tar.<ext>` fallback. Binary/Description
  omitted for source-only uploads; `Architecture:` puts `source` first
  per real output. Default output filename per dpkg-genchanges(1).
- **SigmaOS-dpkg-buildpackage**: replaced the genbuildinfo stub and
  missing genchanges step with real invocations matching
  /usr/bin/dpkg-buildpackage (Perl source verified): `dpkg-source -b`
  first for full builds, rules targets, `dpkg-genbuildinfo
  --build=<type> -u<dir>`, `dpkg-genchanges --build=<type> -u<dir>
  -O<out>/<pkg>_<ver>_<arch>.changes`. Joined `-u<dir>` getopt form.
  Verified end-to-end on host: produces .dsc/.tar.xz/.buildinfo/
  .changes/.deb — the complete Debian upload set.
