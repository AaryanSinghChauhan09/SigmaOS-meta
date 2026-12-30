## 2026-12-30 — SigmaOS-touch faithful parity port published

- Rewrote `SigmaOS-touch` (~3,300 LOC across `src/lib.rs` + `src/main.rs`)
  as a faithful port of GNU coreutils 9.7 `touch.c`, replacing the
  earlier simplified implementation. `src/main.rs` is
  `#![forbid(unsafe_code)]`; all libc FFI is confined to `src/lib.rs`.
- Replicated: permuting `getopt_long` replica with GNU-exact
  diagnostics (ambiguous/unrecognized/missing-arg), `-a`/`-m` and
  `--time` argmatch aliases (atime/access/use, mtime/modify), `-t`
  via a posixtime.c port (`PDS_LEADING_YEAR|PDS_CENTURY|PDS_SECONDS`,
  leap-second +1s rule, `invalid date format` quoting), `-d`/`--date`
  via a parse-datetime.y grammar subset (dates, times, meridians,
  named/numeric zones, ordinals, `first`/`next`/`last`, relative
  items incl. fortnights and signed decimals, ISO-8601 forms, `TZ=`
  prefix), `-r` reference-file times with stat/lstat per `-h`, the
  obsolete `MMDDhhmm[YY]` operand gated on
  `posix2_version() < 200112` (+POSIXLY_CORRECT warning), the
  `-d`/`-r`/`-t` mutual-exclusion diagnostic, and the
  `-d now`/`amtime_now` re-parse quirk.
- **Differential-verified vs GNU touch 9.7**: 156/156 CLI cases
  byte-identical (stdout+stderr+exit) and 174/174 timestamp cases
  identical within run-to-run clock skew for relative specs.
  `--version` intentionally omits the Ubuntu "Packaged by" patch
  line — SigmaOS ships unpatched upstream 9.7.
- Pushed as `a05e2f4`. Next in the coreutils queue: `cp`+`mv`,
  `sort`, `date`.


## 2026-12-15 — SigmaOS-dpkg-scanpackages faithful parity port published

- Rewrote `SigmaOS-dpkg-scanpackages` (~2,200 LOC) as a line-level port
  of the reference `dpkg-scanpackages` perl script (dpkg 1.22.x),
  replacing the earlier simplified ar/tar implementation.
- Replicated: `File::Find` `follow=>1 follow_skip=>2` discovery
  (readdir order, LIFO dir stack, basename `$_` matching, top-dir
  `"."`, top-symlink resolution — dir tops descend with the symlink
  name as prefix, file tops resolve to absolute normalized paths,
  inode dedup); `dpkg-deb -I <deb> control` subprocess per package;
  `Dpkg::Control` CTRL_REPO_PKG field ordering and `drop_empty`
  undef-field warnings; `Dpkg::Version` `REL_GT` newest-wins repeat
  detection; `Dpkg::Checksums` md5/sha1/sha256 + `Size` + `X-Medium`;
  maintainer override files (`old => new`, `//` lists,
  changedmaint/samemaint/spurious/missing warning blocks) and `-e`
  extra per-field overrides; `--multiversion`; Getopt::Long
  `posix_default bundling_values no_ignorecase` quirks.
- Diagnostics replicate perl exactly: lazy `-t` tty probe leaves
  ENOTTY(25) in `$!` on first report, EOF-returning reads clear errno,
  `die` exits `$!` else `$?>>8` else 255, `$?` child wait status is
  tracked (deferred until after parse, matching `close` ordering),
  `use warnings` line numbers verbatim, and `DPKG_COLORS` report
  coloring.
- **Differential-verified: ~200 scenarios byte-identical** vs real
  `dpkg-scanpackages` 1.22.6ubuntu6.6 across four harness rounds —
  option/bundling quirks, override matrices, compressed overrides
  (gz/bz2/xz/lzma), malformed/missing-field debs, symlinked dirs,
  weird filenames, DPKG_COLORS modes, `/dev/full`, missing `dpkg-deb`,
  and errno/`$?` exit-code edges.
- Published: component `b188e8d` on main; wiki-staging `632689f`;
  umbrella SigmaOS.wiki `75364ed8cb`.

## 2026-12-15 — SigmaOS-dpkg-buildflags parity verification + IO fixes

- Verified `SigmaOS-dpkg-buildflags` against real `dpkg-buildflags`
  1.22.6 across **100/100 differential scenarios** (stdout/stderr/rc):
  commands/options, DEB_* env overrides, DEB_VENDOR tables, malformed
  `buildflags.conf`, Ubuntu changelog debug-prefix path handling, and
  I/O-error paths.
- Fixed two parity gaps found by the sweep:
  - `errno` text now uses `strerror` wording (`Permission denied`)
    instead of Rust's `Permission denied (os error 13)` suffix.
  - directory `buildflags.conf` now follows perl semantics: `open`
    succeeds, readline hits `EISDIR`, unchecked `close` is ignored, so
    the file is treated as empty rather than fatal.
- Added a regression test for directory-valued user config.
- Published: component `04d5929` on main; wiki-staging `e83eefe`;
  umbrella SigmaOS.wiki `f108e2f923`.

## 2026-12-15 — SigmaOS-dpkg-scansources faithful parity port published

- Rewrote `SigmaOS-dpkg-scansources` (~2,300 LOC) as a line-level port of
  the reference `dpkg-scansources` perl script + `Dpkg::Control`
  (HashCore parse/output, CTRL_DSC→CTRL_REPO_SRC ordering),
  `Dpkg::Checksums` and `File::Find` (follow=>1, follow_skip=>2),
  replacing the earlier divergent self-designed implementation.
- Replicated: Getopt::Long `posix_default bundling_values
  no_ignorecase` quirks; File::Find traversal (raw readdir order, LIFO
  dir stack giving reverse sibling order, `wanted()` on `$_` basename
  with top-dir `"."` exception, dir wanted deferred to pop time,
  absolute names + "Couldn't chdir" warnings for non-dir tops,
  symlink-top resolution rules, inode dedup); deb822 parse incl. PGP
  armor and undef field values; three override loaders (positional,
  `-s`/`.src` derived, `-e` extra) with perl split quirks and
  maintainer `From // To` / `=>` forms; perl `use warnings`
  diagnostics verbatim at upstream line numbers (sort comparison
  warnings delegate to perl for undef keys — pp_sort's natural-run
  mergesort sequence is algorithm-specific); per-file `eval{}`
  error capture.
- **Differential-verified: 118/118 scenarios byte-identical** vs real
  `dpkg-scansources` 1.22.6ubuntu6.6 (stdout/stderr/rc) across five
  harness rounds. Gates: 7 AAA CLI tests, clippy -D warnings, fmt.
- Published: component `834544f` on main; wiki-staging `e05d408`;
  umbrella SigmaOS.wiki `9e075aadd4`.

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

## Debian-fidelity sweep 2: genbuildinfo closure + apt-side fixes

- **SigmaOS-dpkg-genbuildinfo**: field order corrected to real
  .buildinfo (Checksums-* right after Version:); `Architecture:` emits
  `source` last. Installed-Build-Depends now performs the real
  collect_installed_builddeps walk — Essential:yes + build-essential
  (Debian vendor hook) seeds, transitive Depends/Pre-Depends closure,
  ALL OR alternatives, every Provides implementation of virtual
  packages, `:arch` qualifiers stripped. Verified byte-identical
  Installed-Build-Depends (117 entries) and header order vs the host's
  real dpkg-genbuildinfo output on a test package. First commit pushed
  (repo was previously uncommitted scaffold state).
- **SigmaOS-dpkg-checkbuilddeps**: verrevcmp non-digit compare now uses
  dpkg order() — letters before punctuation (c vs c+256). Was raw byte
  order, inverting `1.0b < 1.0+a`. Verified vs `dpkg --compare-versions`.
- **SigmaOS-apt-config**: keys are case-insensitive like real
  apt-config (verified `apt-config dump dir::etc::sourceparts`), with
  display spelling preserved for dump.
- **SigmaOS-aptkit**: Transaction::argv() emitted invalid mixed-action
  apt-get lines (`install a remove b` — apt-get takes one command per
  call) and leaked --only-upgrade onto plain installs. Now argv_groups()
  emits one invocation per action with upgrades isolated.
- **SigmaOS-apturl**: action=upgrade now maps to
  `install --only-upgrade` (was plain install, which would install
  absent packages).
- **SigmaOS-deb-to-pkg**: map_version accepts `+`/`~` in Debian
  revisions (deb-version(7): `2+deb11u1` is a valid pkgrel).
- **SigmaOS-aptitude**: resolve() no longer turns Keep/Hold on
  uninstalled packages into Install actions (contradicted its own doc
  and aptitude semantics — `aptitude hold foo` would have installed foo).
- **SigmaOS-dpkg-architecture**: wildcard_match splits `<os>-<arch>`
  patterns at the FIRST '-' — Debian arch names contain '-' themselves
  (`any-kfreebsd-amd64`, `uclibc-linux-armel` were unmatchable).
- Audited clean: SigmaOS-ar (audio recorder, not GNU ar), apt-utils,
  apt-get parser, apt-show-source, apt-listchanges, apt-file,
  apt-cache, apt-mark, apt-key, apt-sortpkgs, apt-ftparchive,
  apt-show-versions, apt-mint, apt-daemon, apt-listbugs, apt-cdrom,
  apt-transport-https/-tor, dpkg-md5sums, signstar (Arch signstar
  protocol impl), bsd-star (scaffold-tier supervisor).

## Debian-adjacent suite: app-runner, debtap, pacdiff, linux-debian

- **SigmaOS-debian-app-runner**: BwrapSpec Wayland bind hardcoded
  `/run/user/1000` as the in-chroot destination — broke the socket for
  every uid != 1000. Guest path now derives from the XDG_RUNTIME_DIR
  basename (the uid). +1 AAA test.
- **SigmaOS-debtap**: six fixes — `pql()` fallback recursed into
  itself (infinite loop, now `pacman -Qq`); dep parsing split on commas
  but pacman `Depends On`/`Required By` are space-separated with
  `>=ver` constraints (only first dep seen, versioned names failed
  installed checks) — new dep_tokens() handles both; `Required By:
  None` leaked through as a package; cmd_circular mutated state inside
  a pipeline subshell so findings never propagated (process
  substitution now); dep_count `|| echo 0` produced "0\n0"; orphans
  claimed to skip essential packages but didn't.
- **SigmaOS-pacdiff**: `-o/--overwrite` and `-b/--backup` were parsed
  but never consulted — non-interactive modes now map to real pacdiff
  semantics (backup+replace vs plain replace); removed dead
  find_pac_files helper with unparenthesized `-o`.
- **SigmaOS-linux-debian**: DebSection enum covered only 19 of the
  real archive sections — expanded to the full set (doc, x11, mail,
  perl, python, ruby, java, kernel, libdevel, metapackages, gnu-r,
  task-devel, vcs, tex, ...). to_control_file field order corrected to
  dpkg-gencontrol's binary control layout (Section/Priority after
  Description).
- Audited clean: SigmaOS-kernel-debian (boot-params config only),
  SigmaOS-debian-compat (multiarch triples, linker paths, SONAME map,
  ldconfig snippets all verified against real Debian values).

## Debian-adjacent sweep 2: dpkg-source, checkupdates, daemon-apt, update-manager

- **SigmaOS-dpkg-source**: verified against /usr/bin/dpkg-source on
  real quilt+native test packages. Fixed: epoch kept in artifact
  filenames (`pkge_1:2.0-1.dsc`) — real strips it everywhere except
  Version: (`pkge_2.0-1.dsc`, `pkge_2.0.orig.tar.gz`); quilt debian
  tarball named `-debian.tar.xz` instead of `.debian.tar.xz`; member
  paths `./debian/...` instead of `debian/...`; orig-tarball needle
  included epoch so epoch'd packages could never match; orig search
  now prefers parent dir (real behavior); src_dir canonicalized so
  `-b .` resolves parent lookups. .dsc output now field-identical to
  real (incl. Package-List — confirmed real .dsc DOES carry it).
- **SigmaOS-checkupdates**: `[[ -f "$TMPDIR/sync/"*.db ]]` never globs
  inside [[ ]] — fallback path always reported "up to date".
  compgen -G now gates it; -u/--unrequired wired to explicit-install
  filtering.
- **SigmaOS-daemon-apt**: uid gate `uid != 0 && uid > 10000` denied
  legitimate high-uid users while allowing system uids 1-999 to submit
  package mutations; now denies non-root <=999 (SYS_UID_MAX boundary).
- **SigmaOS-update-manager**: pacman -Qu/checkupdates emit
  `name old -> new` but parser took the 3rd whitespace token — every
  update's new_version was literally "->". parse_upgrade_line splits on
  " -> "; backend chain checkupdates → pacman -Qu → pacman
  checkupdates (sigpkg bridge). install_{safety,security,all} now
  return successes, not attempts.
- **SigmaOS-update-notifier**: audited clean (apt/pacman/dnf parsers
  match real output formats, dedup state correct).
- Registry entries gdebi/captain/aptitude-states/dpkg-compat/
  mintupdate/software-updater have no GitHub repos (consolidated
  placeholders) — nothing to audit.

## Packaging-fidelity sweep: dnf, packages-tools, packages-kit, rpm suite

- **SigmaOS-dnf**: install/remove/update ran without `-y` — `.output()`
  gives dnf no TTY so the confirm prompt hit EOF and transactions
  aborted, while upgrade/autoremove already passed `-y`. All mutating
  ops now non-interactive.
- **SigmaOS-packages-tools** (.deb control parser): `line.trim()`
  destroyed deb822 continuation lines — multiline Description bodies
  and wrapped Depends fields were dropped. Now accumulates
  continuations properly. InstallPlan treated each Depends entry as a
  literal name — `foo | bar` became package "foo | bar", `baz:any`
  never matched installed `baz`. dep_satisfied now implements
  deb-control(5): any `|` alternative counts, `:any`/`:native`/
  `(>= v)`/`[arch]` stripped. +3 AAA tests.
- **SigmaOS-packages-kit**: Version::cmp used String::cmp — `1.10 <
  1.9`, no `~` ordering, punctuation-before-letters inversion. Ported
  the dpkg-verified verrevcmp (numeric runs, tilde-first, letters <
  punctuation). Test cases verified against `dpkg
  --compare-versions`.
- **SigmaOS-dnf / zypper / rpm-ostree**: audited — zypper and
  rpm-ostree are thin correct wrappers; aur-helper/kernel updater
  already pass --noconfirm.

## Debian-adjacent periphery + state-machine sweep (continued)

- **SigmaOS-system-locale**: `set()` replaced only the first occurrence
  of a locale key — a stale later `LANG=...` duplicate survived and,
  since shell sourcing applies the last assignment, silently overrode
  the written value. Duplicates now dropped (update-locale's
  single-assignment invariant). +1 AAA test.
- **SigmaOS-software-manager**: archived/consolidated into
  SigmaOS-app-manager — local fix reverted, canonical component audited
  clean instead.
- **SigmaOS-upgrade-legacy**: `Version::parse` reduced years >99 mod
  100, so "2100.01" became year 0 (invalid, silently CleanInstall).
  Rejected now; plan() doc corrected (home dir, not state root).
- **SigmaOS-drivers**: `probe_all()` only skipped Active devices, so a
  device detached via `unbind()` (Inactive) was silently re-probed and
  re-attached on the next cycle — unbind() was useless. Only
  Discovered/Failed devices are probed now. `unbind()` also cleared
  device state even when no registered driver matched the recorded
  name; now returns Unsupported. +1 AAA test.
- **SigmaOS-display-manager**: session ids used second-resolution
  unix timestamps — two sessions in the same second collided and
  add_session silently overwrote one. Ids now nanosecond-resolution.
  save() wrote config non-atomically; now tmp+rename.
- **SigmaOS-power-manager**: `execute_pending()` ignored
  PendingAction.confirmed — a destructive action awaiting UI
  confirmation (e.g. Shutdown) would still execute. Unconfirmed
  actions now stay queued. +1 AAA test.
- **Audited clean**: SigmaOS-app-manager (canonical software-manager
  successor), SigmaOS-plymouth (generic Plan scaffold),
  SigmaOS-configurator (Omarchy-derived install script), SigmaOS-ISO
  installer (archiso/autoinstall, no debian-installer code paths),
  SigmaOS-mirror (repo mirroring, not netselect).

## SigmaOS-cpio: full GNU cpio 2.15 port completed

- Replaced the newc-only scaffold with a faithful port of GNU cpio
  2.15 (~6,800 LOC): all 8 formats (newc, crc, odc, bin, tar, ustar,
  hpodc, hpbin) with read-side autodetect; copy-out/copy-in/copy-pass/
  list modes; patterns (-E, operands, -f); rename (-r tty + batch
  file); -R owner specs; -W warning modes; sparse (-S),
  device-independent (-a), --only-verify-crc; -0 NUL lists, -L
  dereference; -D/-B/-C/--block-size; -M media messages;
  --rsh-command and USER@HOST: remote forms; hardlink deferrals,
  delayed setstat, symlink placeholders, inode renumbering.
- Tape semantics ported: buffered input/output, get_next_reel
  /dev/tty interaction triggered for blk/chr archive fds (probed via
  statx AT_EMPTY_PATH — sizeof(struct statx) is 256 bytes), checksum
  accumulation only when crc_i_flag && only_verify_crc, per-format
  padding.
- argp-faithful CLI: option table in C order (ambiguous-option
  listings match), parse errors exit 64 vs process_args usage errors
  exit 2, --x=y ambiguity reporting, --program-name built-in.
- errno fidelity: std::fs metadata failures poison errno through the
  statx probe, so raw_os_error() is captured at each failure site and
  routed through ffi::set_errno_override.
- Differential-verified byte-identical vs GNU cpio 2.15: archive
  bytes for every format, extraction trees (incl. -d, symlinks,
  hardlinks, devices via mknod), -t/-tv listings, patterns, sparse,
  rename-batch, block sizes, all diagnostics and exit codes.
- 15 AAA integration tests (fnmatch, safer_name_suffix, mode_string,
  quotearg, CLI round-trips). Gates: build/test/clippy/fmt clean.

## SigmaOS-dpkg-genbuildinfo: full perl-port parity completed

- Replaced the scaffold with a faithful port of dpkg's perl
  `dpkg-genbuildinfo` (dpkg 1.22.6ubuntu6.6) and its Dpkg::Dist::Files,
  Dpkg::Checksums, Dpkg::Deps, Dpkg::Control::FieldsCore and
  Dpkg::Vendor pieces (~2,800 LOC across lib+main).
- Changelog integration via sigmaos-dpkg-parsechangelog's IoCtx
  model: latest + offset-1 entries, Binary-Only source versions,
  perl "Use of uninitialized value" warnings reproduced.
- Files-list fidelity: lazy load at the upstream position (after
  .dsc checksum, before binary checksums, unconditional), `-` stdin,
  .gz/.bz2/.lzma/.xz external-filter decompression, duplicate
  warnings, distinct "badly formed line"/"badly formed file name"
  errors, perl split /=/ attr quirks incl. undef-value warning.
- Non-stdout path locks debian/control (or -c file) with flock,
  rewrites debian/files via .new+rename, then writes .buildinfo
  .new+rename — upstream ordering.
- Installed-Build-Depends: full parse_status port (essential +
  vendor builtin-build-depends seeds, archqual propagation, virtual
  providers); vendor hooks for build paths and taint.
- perl $! errno model reproduces die/syserr exit statuses incl. the
  ENOTTY color-probe leak.
- Differential: 73/74 scenarios byte-identical vs the reference
  (stdout/stderr/rc + resulting trees); sole diff is intentional
  --version branding. Gates: 11 tests, clippy -D warnings, fmt clean.

## SigmaOS-dpkg-buildapi: full perl-port parity completed

- Rewrote lib.rs (~1,190 LOC) as a line-level port of the reference
  `dpkg-buildapi` perl script plus `Dpkg::Control::Info`,
  `HashCore::parse`, `Dpkg::Deps::parse` and `Dpkg::BuildAPI`
  (dpkg 1.22.6ubuntu6.6).
- Quirky arg loop replicated: unanchored `-c(.*)$` (so `--check`
  reads `heck`), `-?` prefix / `--help$` suffix matching, `--`
  terminator, "no arguments accepted" usage errors (exit 2).
- deb822 parser: tied-hash case-insensitive fields, column-0 `#`
  comments, `.`-continuation quirk, cumulative `$.` line numbers in
  syntax diagnostics, first-stanza Source / later-stanza
  Package+Architecture requirements, single-token no-colon lines as
  undef-valued fields.
- Deps engine: `build_dep` + `reduce_restrictions` — `:native`/`:any`
  archquals, relation normalization with `<`/`>` deprecation warnings,
  `[arch]`/`[!arch]` lists with fatal illegal-name errors, `<profile>`
  DNF formulas vs DEB_BUILD_PROFILES, "can't parse dependency"
  warning discarding the whole list → level 0.
- get_build_api: DPKG_BUILD_API env wins outright; `=` relation
  required; version conflicts via dpkg verrevcmp equality (`01`==`1`,
  last wins); `/^[0-9]+$/` and `<= 1` validation.
- Storable load: `-` stdin, .gz/.bz2/.lzma/.xz external decompressors
  with close-time exit-status check (subprocerr), dir → "cannot
  close", missing → "cannot read".
- Diagnostics replicate perl die `$!` statuses (exit 25 via the
  DPKG_COLORS ENOTTY probe on non-tty) and Term::ANSIColor
  bold/bold-red/bold-yellow report formatting under
  DPKG_COLORS=always.
- Differential: 265/265 scenarios byte-identical vs the reference
  (stdout/stderr/rc) across arg parsing, stanza structure, dep
  grammar, env vars, compression, corrupt archives and color modes.
  Gates: 8 tests, clippy -D warnings, fmt clean. Wiki pages updated.

## SigmaOS-dpkg-checkbuilddeps: parity gaps closed, 185/185 differential

- Completed the faithful port of `dpkg-checkbuilddeps` 1.22.6ubuntu6.6:
  `Dpkg::Deps` tree (Simple/AND/OR/Union), `KnownFacts` status+Provides
  evaluation, `BuildProfiles` (DEB_BUILD_PROFILES, comma `-P`,
  perl `split ' '` env semantics, Ubuntu noudeb vendor hook),
  `Control::Info` deb822 source-stanza parsing, `Storable` control
  loading (stdin/compression), and Getopt::Long
  `posix_default bundling_values no_ignorecase` quirks.
- Final parity fixes this session: `--opt=` empty value → "requires an
  argument"; extra blank line in usageerr output; perl-falsy control
  filename (""/"0") skips `load()` entirely; `$!` errno model —
  successful control/status reads and `close()` reset errno so `die`
  exits 255 (ENOTTY 25 only before I/O or when the report color probe
  is the last failing call).
- Vendor hooks verified: `builtin-build-depends` →
  `build-essential:native`, `builtin-build-conflicts` → (), Ubuntu
  `update-buildprofiles` noudeb prepend/strip rule.
- Differential harnesses (5 rounds, 185 scenarios): option parsing,
  dep evaluation vs fixture status DBs, arch/profile restrictions,
  `:native`/`:any` archquals, version relations incl. epochs/tilde,
  conflicts union-mode, malformed controls/status, compressed/stdin
  control files — all byte-identical stdout/stderr/rc.
- Gates green: 5 integration tests, `clippy --all-targets -D warnings`,
  `fmt --check`. Pushed `9a42a15` + `69e14cf`; wiki staging + umbrella
  pages updated.

## SigmaOS-dpkg-repack: faithful parity port, 113/114 differential

- Replaced the self-contained repackager with a line-level port of
  upstream `dpkg-repack` 1.52 (perl): shells out to `dpkg-query`
  (`-s` status, `-L` file list under `LC_ALL=C`, `--control-path`
  control files) and `dpkg-deb --build`, payload via `cp -p`/`cp -pd`/
  `cp -a` (FIFOs), `fakeroot -u` re-exec for non-root.
- Replicated upstream quirks verified against the real binary: the
  `foreach` no-op `$x++` means diversion annotation lines are processed
  as filenames and warn "cannot find file"; conffile `cannot find file`
  warning fires only for non-conffiles; `obsolete`/`remove-on-upgrade`
  conffile states skipped with warnings; `-t` is NOT a valid short
  option for `--tag`; Getopt::Long `posix_default bundling_values
  no_ignore_case` semantics incl. `--tag=` empty-value errors.
- Control regeneration implements the full `FIELD_TABLE` (116 fields,
  `X[SBC]*-` prefix rules) + `HashCore` ordering: CTRL_DEB field order,
  sorted remainder, `.`-escaped continuations, whitespace-only values
  dropped. Diagnostics replicate perl `die`/`error`/`warning`/`info`
  (info→stdout, rest→stderr) with `$!`-based exit statuses and
  `DPKG_COLORS` ANSI color.
- fakeroot detection via `FAKED_MODE`/`LD_PRELOAD` env — rustix
  bypasses libc so libfakeroot's `geteuid` interposition is invisible.
- Differential harness (2 rounds, 114 scenarios): option edges,
  `--root` fake-dpkg fixtures, diversion/conffile states, X-field
  transfer, tags, multi-package, full `.deb` builds — all
  byte-identical stdout/stderr/rc + generated trees. Sole diff:
  intentional `--version` branding.
- Gates green: 23 unit tests, `clippy --all-targets -D warnings`,
  `fmt --check`. Pushed `a7a0736`; wiki staging `8144dc1` + umbrella
  `d3e941c5c2` synced.

## SigmaOS-dpkg-architecture: parity gaps closed, 375/375 differential

- Verified the existing faithful port of `dpkg-architecture` 1.22.6
  (perl script + `Dpkg::Arch`) against the real binary and closed the
  remaining gaps: `-c` command now replicates perl `exec` semantics —
  single-scalar shell-metachar test (empirically verified set) routes
  through `sh -c`, otherwise perl `split ' '` whitespace split +
  execvp; whitespace-only commands fail with an empty errno string.
- `@ENV{keys %v} = values %v` now stores undef values as empty strings
  (perl tied-%ENV semantics) instead of env_remove — fixes `-c env`
  under unknown-arch tables.
- Verified `qx()` already matches perl's metachar/split fast path:
  missing `dpkg` with a working `sh` produces no shell diagnostic
  (caught and reverted an always-shell regression).
- Differential harness (4 rounds, 375 scenarios): all commands
  (-l/-L/-e/-i/-q/-s/-u/-c), option/env combos, `-c` exec edges
  (metachars, whitespace, env propagation, exit codes/signals),
  `DPKG_DATADIR` custom tables (regex dialect, `<cpu>` expansion,
  dup keys, missing/malformed), uninit-warning line fidelity — all
  byte-identical stdout/stderr/rc. `-c env` ordering differs only by
  perl hash randomization (unmatchable even real-vs-real).
- Gates green: 6 tests, `clippy --all-targets -D warnings`,
  `fmt --check`. Pushed `c19df76` + `c77c280`; wiki staging `7d3bfe7`
  + umbrella synced.

## SigmaOS-dpkg-split: parity complete + byte-faithful argv; backlog docs refreshed

- Completed the faithful port of `dpkg-split` 1.22.6 (C rewrite) and
  closed the last differential gaps: `--msdos` stem mangling required
  disassembling the installed binary — `clean_msdos_filename` is an
  in-place filter where rejected bytes advance the source by TWO and
  the dest by one, leaving stale original buffer bytes at skipped dest
  slots (explains `my.k`, `a.cc`, `a.bd` stems). Reproduced exactly,
  including the trailing-rejected-char heap-UB edge (dominant behavior
  matched; ~20% of real runs emit nondeterministic heap bytes).
- argv is now parsed as raw bytes (`args_os` + `OsStrExt`): non-UTF-8
  filenames/prefixes no longer panic and produce byte-identical
  `--msdos` names vs the reference; `.deb` default-prefix strip is
  byte-level too. Error paths that embed argv emit raw bytes.
- ~180 differential scenarios byte-identical (stdout/stderr/rc +
  generated part bytes); 17 tests, clippy `-D warnings`, fmt clean.
  Pushed `38a1db0` + `d5950aa`.
- Docs: rewrote wiki `REMAINING_WORK` as a prioritized agent-actionable
  backlog — P0 Debian-track release gates (ISO e2e, reprepro overlay,
  GPG custody, lintian sweep, upgrade path, Arch ISO rebuild, Secure
  Boot), P1 dpkg/apt parity queue (18 verified components table +
  14-repo remaining queue + apt-family audit), P2 fleet breadth, P3
  research. Linked from both wiki Home pages; dpkg-split component
  page records verification status. Staging `4367892`, umbrella
  `b72e73bad7`.

## Maintenance-skill status sweep: dpkg + apt families

- Filled the generated "Not recorded" Current Status fields in the
  per-repo `.agents/skills/*-maintenance/SKILL.md` files so agents get
  truthful state instead of stubs.
- **dpkg family (32 repos):** 18 differential-verified components now
  record their scenario counts (e.g. dpkg-deb 312/312, architecture
  375/375, scanpackages ~200, repack 113/114); the 14 unverified repos
  (buildpackage, genchanges, query, source, shlibdeps, …) are marked
  "functional; pre-parity-audit" with next milestone pointing at the
  wiki `REMAINING_WORK.md` P1 queue. `Tier` fields populated from each
  `COMPONENT.toml`.
- **apt family (26 repos) + SigmaOS-meta:** same treatment — all are
  implemented (no `todo!`/`unimplemented!` stubs found) but none have
  had a differential parity audit yet; status says so explicitly.
- Also committed two stranded README "Quick start / What's next"
  improvements in `SigmaOS-dpkg-buildapi` and `SigmaOS-dpkg-buildtree`.

## Fleet-wide agent-docs sweep: SKILL.md status + generated snapshots

- Eliminated every `Not recorded` stub in the per-repo
  `.agents/skills/*-maintenance/SKILL.md` "Current Status" section —
  **1,954 repos** now carry truthful Working State / Maturity /
  Test Evidence / Next Milestone / CI Workflows / Git State / Tier,
  sourced from each repo's own `STATUS.md`, `COMPONENT.toml`, and live
  git state (never invented).
- Earlier pass covered dpkg (32, with real differential-parity counts),
  apt (26), meta, and the boot/ISO/live/pacman families (25) with
  hand-verified values; the remaining ~1,860 were filled by a
  STATUS.md-driven script (`/tmp/fill_skills.py` pattern, values copied
  verbatim from each repo's inspection snapshot).
- Fixed `scripts/generate_agent_status.py`: `impl_evidence` only
  scanned `src/` (SigmaOS-ISO reported "2 files ~78 LOC" while the real
  payload lives in `installer/` + `scripts/`), and descriptions under
  `[component.metadata]` were missed. Now walks the repo (skipping
  `.git`/`target`/`out`/`pkgs_archive`), counts shell scripts
  separately, and reads `metadata.description`. Regenerated all
  1,954 `AI-AGENT-STATUS.md` files — e.g. ISO now correctly reports
  "14 source file(s) ~5019 LOC + 27 shell script(s) ~4358 LOC".
- Ran `scripts/generate_readme.py` fleet-wide: 73 thin READMEs
  rewritten with Quick start / What's next sections; 466 rich and
  1,415 current READMEs preserved.
- Found and filled 5 repos with duplicate/misnamed skill dirs
  (`sigmaos-timer`/`sigmaos-timer2` swapped names, `.nvim`/`Node.js`
  casing variants) — the correctly-named skill in each is now filled.
- Final audit: **0 dirty worktrees, 0 unpushed commits across all
  1,954 repos**; `make verify` in the connector passes 31/31.

## Registry + GitHub description truth pass

- `COMPONENTS.toml`: replaced **319** placeholder descriptions
  ("No GitHub description is set; component scope remains unclassified.")
  and **259** scraped stubs (bare tool names, " X component for
  SigmaOS", test/probe junk) with descriptions derived from each
  entry's category + inspirations + publication note — 578 total.
- Reverse-synced **7** entries where the live GitHub About text was
  richer than the registry (SigmaOS-package-manager, SigmaOS-dpkg,
  SigmaOS-zoxide, …).
- **GitHub About descriptions**: audited all 3,208 repos via
  `gh repo list`; rebuilt and pushed **205** stub/empty descriptions
  (40 from STATUS.md/registry-rich sources, 165 formulaic
  category-derived). Registry updated to match.
- Regenerated both wikis (`sigmaos-wiki-staging` + `SigmaOS.wiki`)
  after each registry change — 4,349 component pages stay in sync.

## skills/ mirror sync + STATUS.md stub elimination (2026-12-21)

- Discovered a second tracked skill tree: every repo carries both
  `.agents/skills/<name>-maintenance/SKILL.md` (filled in the earlier
  sweep) and a generated mirror at `skills/<name>-maintenance/SKILL.md`
  that still had `Not recorded` stubs in Current Status + Tier.
- Verified the mirror diffs were confined to the status block, then
  synced all **1,760** stale mirrors from the canonical `.agents/`
  copies (198 already identical; 3 SigmaOS-herdr custom skills have no
  mirror counterpart by convention).
- New `scripts/fix_status_stubs.py`: replaces the last two stub
  patterns in fleet STATUS.md files —
  `Next Milestone: Not recorded in COMPONENT.toml` (663 repos) and
  `Test Evidence: Not recorded in COMPONENT.toml` (486 repos) — with
  `[maturity]` registry values, falling back to observable repo facts
  (test-file counts, inline `#[test]` detection, shell test scripts)
  or a pointer to the `## What's next` block. 662 repos updated.
- Final audit: **0 `Not recorded` stubs** across all STATUS.md,
  `skills/`, and `.agents/skills/` files; **0 dirty worktrees, 0
  unpushed commits** across the fleet after a 4-worker commit/push
  sweep (~1,850 repos) plus a serial push-retry pass for transient
  failures.

## GitHub-side hygiene: wikis, visibility, PRs, branches (2026-12-21)

- **Wiki enablement**: 10 SigmaOS repos had GitHub wikis disabled
  (SigmaOS-wall, -upower, -timer2, -sosreport, -script, -openssh,
  -pkgs-deb, -msgfmt, -mesg, -dep3changelog) — all enabled via
  `gh repo edit --enable-wiki`. Note: GitHub materialises `<repo>.wiki.git`
  only on first Wiki-tab visit in a browser; `wiki_push.sh` documents
  this. Per-repo `wiki/` staging dirs already carry the content.
- **Private→public**: `rev` (empty placeholder repo) flipped public —
  zero private SigmaOS repos remain.
- **Per-repo wiki coverage**: 4 repos lacked `wiki/Home.md`
  (dep3changelog, diff2patches, dpkg-genbuilddeps,
  suspicious-source) — wrote Home + component pages in the fleet
  format. **All 1,954 repos now have `wiki/Home.md`.**
- **PR merges**: merged 8 green dependabot PRs — SigmaOS-pager#12,
  SigmaOS-iso-builder#2, SigmaOS-openpgpkey#5,
  SigmaOS-plugin-registry#21/22/23/25/26. Triggered
  `@dependabot rebase` on 9 stale/conflicting PRs (pager#10/11/13/14,
  pkgs#2, openpgpkey#6/7, plugin-registry#20/24). Left SigmaOS-pkgs#4
  (owner's PGP-key refresh) open — CI red incl. 24h kernel-build
  timeouts that also affect main.
- **Branch consolidation**: SigmaOS-base32/base64/basenc had stale
  `master` branches 15 commits behind `main` — default branch switched
  to `main`, `master` deleted. SigmaOS-openssh renamed `master`→`main`
  (local + remote + upstream). SigmaOS-ISO's 9 merged/closed `fix/*`
  branches and SigmaOS-changelog's merged `add-debian-components`
  deleted. Remaining non-main branches are open-PR dependabot branches
  and SigmaOS-kernel's intentional `unpublished-kernel-history` archive.
- **Releases/tags**: only SigmaOS-ISO carries releases
  (`sigmaos-debian-rolling`, `sigmaos-rolling`). Kept deliberately —
  they are the only download artifacts for the rolling ISO and
  deleting them conflicts with the ready-to-use/easy-to-download
  requirement; revisit if a CI-published rolling artifact replaces them.

## Maturity truth pass — last 15 repos + scaffold audit (2026-12-21)

- **`[maturity]` coverage now 100%**: 15 repos lacked the table
  (SigmaOS-audio/-bluetooth/-calculator/-clipboard/-coreutils/
  -desktop/-email/-kernel/-keyring/-login declared honest
  `Scaffold`; SigmaOS-display/-firewall/-init/-log/-network declared
  `Alpha` based on real code size/shape — ~55 LOC single-file
  scaffolds vs 400-570 LOC partial implementations). STATUS.md
  `Maturity:` headers corrected from `Unspecified`, What's-next
  blocks generated for all 15.
- **SKILL.md truth fix**: those 15 repos' maintenance skills claimed
  "Working State: Implemented" (boilerplate) — corrected to
  Scaffold/Alpha wording in both `.agents/skills/` and `skills/`
  mirrors, with refreshed Git State.
- **Audit note**: ~235 repos claim Implemented/Stable/Beta with
  <150 LOC of code — many are legitimately thin wrappers delegating
  to system tools (e.g. SigmaOS-arp → `ip neigh`), so maturity was
  left unchanged pending per-repo verification rather than
  mass-downgrading on a weak LOC proxy.
- `make verify` in the connector: 31/31 PASS after all changes.

## README See Also + CHANGELOG backfill (2026-12-21)

- **See Also coverage 100%**: 124 hand-written READMEs lacked the
  `## See Also` section required by repo conventions — appended the
  standard fleet block (SigmaOS connector, SigmaOS-meta, SigmaOS-ISO)
  plus declared-dependency links resolved from each repo's
  `COMPONENT.toml`.
- **CHANGELOG truth pass**: 1,801 of 1,954 changelogs were the
  generated stub ("- Initial implementation."). New
  `scripts/generate_changelog.py` backfilled **1,237** repos with real
  `## Unreleased` entries grouped Added/Fixed/Changed from
  conventional-commit subjects (dates + SHAs), excluding docs/chore
  sweep noise. 717 repos kept their stub — their history is entirely
  docs/generated commits, so "Initial implementation." remains the
  honest entry. Rich changelogs (e.g. SigmaOS-apt, SigmaOS-herdr)
  untouched.
- Fleet audit after both sweeps + parallel agent's Cargo.toml
  description pass: **0 dirty worktrees, 0 unpushed commits**.

## Dependabot PR consolidation + secret audit (2026-12-21)

- Manually rebased and force-pushed stale dependabot branches onto
  current `main` for SigmaOS-pager#10/#11/#14, SigmaOS-openpgpkey#6,
  SigmaOS-plugin-registry#20 — all merged after CI went green.
- Resolved lockfile conflicts by hand: SigmaOS-openpgpkey#7
  (package.json kept main's new `description` field + wrangler
  4.176.0) and SigmaOS-plugin-registry#24 (Gemfile.lock: applied only
  the aws-sdk-s3 1.247.0 / aws-sdk-core 3.276.0 / kms 1.147.0 /
  partitions 1.1320.0 bumps onto main's lockfile, preserving newer
  reline/rexml pins). Both pushed, awaiting CI.
- SigmaOS-pager now has **0 open PRs**; fleet-wide open dependabot PRs
  reduced to the two lockfile cases plus SigmaOS-pkgs#4 (owner's
  PGP-keys PR — CI blocked by 24h kernel-build timeouts affecting
  main too; left open intentionally).
- Secret-pattern audit across all ~1,954 worktrees (private keys,
  ghp_/github_pat_/AKIA/xox*/sk- tokens): only false positives —
  scanner regexes, test fixtures with throwaway keys, doc examples.
  No real credentials found.
- Git tags/releases: only SigmaOS-ISO carries tags
  (`sigmaos-rolling`, `sigmaos-debian-rolling`) — kept deliberately;
  they are the fleet's only downloadable ISO artifacts and deleting
  them would conflict with the ready-to-use goal.

## dpkg-maintscript-helper parity + fleet audit (2026-12-21)

- **SigmaOS-dpkg-maintscript-helper differential-verified** vs
  `dpkg-maintscript-helper` 1.22.6: built a two-sided harness
  (real script vs Rust port, same `DPKG_ROOT` fixture trees, fake
  `dpkg-query` PATH shim, real `dpkg --compare-versions`) — **103/103
  scenarios byte-identical** across stdout/stderr/exit/fs-tree,
  covering all four commands, maintainer-script phases, version
  gating, ownership checks, symlink/dir transitions, and
  `DPKG_COLORS`/`DPKG_DEBUG`/`DPKG_DATADIR`/`DPKG_ROOT` edges.
  Confirms the earlier recorded 124/124 port-session evidence;
  docs now read "124/124 + re-verified 103/103". Removed from the
  `REMAINING_WORK.md` P1 queue (19 verified dpkg components).
- **Fleet audit**: org holds 3,284 repos — 1,948 `SigmaOS-*`
  (all checked out locally), `Sigma`/`SigmaOauth`/`SigmaOCaml`,
  5 archived `SigmaOps-*` placeholders, and ~1,323 public
  upstream-source forks (0 private, 0 archived — pristine
  reference sources, intentionally unmodified).
- **SigmaOauth + SigmaOCaml unarchived** (were read-only stubs) and
  brought to fleet doc standards: README/AGENTS/STATUS/CHANGELOG/
  LICENSE/wiki-Home, honestly marked Scaffold pending real
  implementation.
- Secret audit earlier this session: only false positives
  (scanner regexes, throwaway test keys) — no real credentials.
- Dependabot: pager fully merged (0 open PRs); openpgpkey#7 and
  plugin-registry#24 conflicts resolved by hand (lockfile merges),
  CI pending.

## 2026-12-22 — dpkg-mergechangelogs differential parity complete

- **SigmaOS-dpkg-mergechangelogs**: 60/60 differential scenarios
  byte-identical vs real `dpkg-mergechangelogs` 1.22.6 (stdout,
  stderr, rc, fs-tree) across four harness rounds — basic merges,
  malformed headers, stdin/dir input, env vars (DPKG_COLORS/DEBUG/
  DATADIR/ROOT), non-UTF-8 filenames, CRLF, ancient changelog format,
  local variables, vim/rcs modelines, trailer-only conflicts,
  prerelease/unreleased merges.
- Fixes landed (`2888440`): perl `warn` diagnostics now use the
  invoked `$0` path (was hardcoded `/usr/bin/...`); `RE_HEADER`
  version class corrected to `[^\(\)\x20\t]` for perl `/x`-mode
  semantics (versions containing `!` now hit the "badly formatted
  heading line" path like the reference); usage `...` normalized to
  ASCII.
- Docs synced: COMPONENT.toml/STATUS.md/SKILL.md (both trees)/
  AGENTS.md/wiki page now cite 60/60 + 17 cargo tests +
  build-deb.sh PASS; both wikis' REMAINING_WORK.md moved the
  component from the P1 queue into the verified table (now 20
  verified dpkg components).
- Dependabot: openpgpkey#7 and plugin-registry#24 still MERGEABLE
  with CI pending at last check.

## 2026-12-21 — fleet `.md` placeholder sweep + installer e2e green

- **Placeholder descriptions eliminated fleet-wide**: every variant of
  "GitHub description is a placeholder…" / "No GitHub description is
  set; component scope remains unclassified" (with/without trailing
  period, in `STATUS.md`, `COMPONENT.toml`, `README.md`,
  `wiki/Home.md`, `wiki/*_Wiki.md`) replaced across ~400 repos.
  Sources: `*_Wiki.md` real lines → crate docs → README prose →
  `COMPONENTS.toml` registry descriptions; honest
  "(declared scaffold; see STATUS.md)" fallbacks where nothing
  truthful exists. Verified 0 remaining matches.
- **`SigmaOS-ISO-Wiki` Debian coverage completed**: Home,
  Installation, Package-Management, Updates-and-Rollback, Security all
  document the trixie edition (preseed install, unattended-upgrades,
  LVM/ext4 rollback story, signed `trixie-sigmaos` overlay trust).
- **`SigmaOS.wiki`**: Home.md now documents both shipping editions;
  Fleet-Status gained a 2026-12-21 snapshot; parity checklist marks
  unattended install ✅; gap plan synced through §16.
- **Release gate #1 done**: `SigmaOS-ISO` `debian-installer-e2e` green
  end-to-end (run `50739144257`) — unattended d-i install → fs verify
  → installed-system boot. `STATUS.md` gate list and
  `REMAINING_WORK.md` updated; main-tip confirmation `50845221369`
  dispatched.
- Remaining gates are maintainer/infra-gated: `trixie-sigmaos` HTTPS
  endpoint + first signed publish, GPG custody, point-release upgrade
  path docs, installed-system `apt install` verification.

## 2026-12-22 — dpkg-gensymbols differential parity complete

- **SigmaOS-dpkg-gensymbols**: 82/82 differential scenarios
  byte-identical vs real `dpkg-gensymbols` 1.22.6 across four
  harness rounds — full option surface (-p/-P/-e/-v/-c/-q/-I/-O/
  -t/-V/-a/-d/-l), env `DPKG_GENSYMBOLS_CHECK_LEVEL`, malformed
  symbol templates, versioned symbols, multi-package control,
  arch-specific symbol files.
- Fixes (`c7b8bcf`): diagnostics now use `basename($0)` with raw
  perl warnings embedding full `$0`; env CHECK_LEVEL keeps raw
  string semantics (perl truthiness + `isn't numeric` ge warnings
  at line 273); ASCII `...` usage; `--version` 1.22.6; sorted
  new/lost library lists matching the reference's modal hash order
  (reference order is nondeterministic — documented).
- Verified dpkg components now: 21. REMAINING_WORK wikis updated.
