# BloodZip

A ZIP library, CLI and native macOS app written in [Blood](https://blood-lang.org).
Creates, extracts, lists and verifies standard ZIP archives with DEFLATE
(levels 0–9), stored members, and block-parallel compression.

![BloodZip macOS app — Create archive tab](docs/gui-create.png)

**Measured on Apple M2, 30 MB corpora:** level 6 runs at **555 MB/s text /
468 MB/s binary** on 8 workers (20.4% / 34.9% ratio) — 2.2–2.8× faster than
libdeflate's 8-core DEFLATE and 35–46× faster than 7-Zip's ZIP. Level 1 reaches
**857 / 652 MB/s** ([full numbers](benchmarks/RESULTS.md)).

## Status

BloodZip 0.2.0 is a three-package Blood workspace (compiler 0.0.30):
[`lib/`](lib/) the library, [`cli/`](cli/) the command line, [`gui/`](gui/) the
native macOS app (Blood `ui` + `ui.desktop`, dark oxblood theme).

| Piece | State |
|---|---|
| ZIP writer / reader (local headers, central directory, EOCD) | done |
| CRC-32 (IEEE, slicing-by-8, `crc32_combine`) | done |
| DEFLATE via `std.compress.deflate` (levels 0–9), stored fallback | done |
| Block-parallel DEFLATE: 2 MiB chunks, BFINAL flip + sync-flush stitching | done |
| CLI: `zip` (parallel by default, `-s` single), `unzip`, `list`, `test`, `bench` | done |
| Path-traversal-safe extraction | done |
| Native macOS GUI: Create / Extract tabs, system file pickers, parallel compress, safe extract | done |
| Finder Quick Actions: right-click → *Compress with BloodZip* / *Extract with BloodZip*, installed on first launch | done |
| ZIP64 (>4 GiB / >65,535 entries), encryption, repair | not yet |
| zstd / LZMA2 formats, parallel decode, streaming I/O | not yet |
| Finder services, scheduler, Windows / Linux GUI | planned |

## Quick start

The repo is a Blood workspace (`workspace.blood`): `lib/` library, `cli/` CLI,
`gui/` macOS app. Requires Blood 0.0.30 on `PATH` (`export PATH="$HOME/.blood/bin:$PATH"`).

```sh
blood check
blood test        # 17 tests: 13 library + 4 GUI
blood lint
```

Build the CLI:

```sh
cd cli
blood build --release bloodzip.cli.main -o bloodzip
```

```sh
./bloodzip zip archive.zip file.txt dir/   # parallel (8 workers) by default; -l 1..9, -s = single
./bloodzip list archive.zip
./bloodzip test archive.zip
./bloodzip unzip archive.zip out/
./bloodzip extract archive.zip member.txt [out]
./bloodzip bench -l 6 some-file            # single-thread + parallel timings
```

Build and run the macOS app (pulls the pinned `ui`, `ui.app`, `ui.tokens`,
`ui.desktop` packages from `package.lock`):

```sh
cd gui
blood build --release bloodzip.gui.main -o bloodzip-gui
./bloodzip-gui
```

The app has **Create archive** (add files/folders via the system picker,
choose the `.zip`, level 1/6/9, compress on 8 workers) and **Extract** (pick a
`.zip`, pick a folder, CRC-checked safe extraction) tabs. See
[docs/gui-extract.png](docs/gui-extract.png) for the Extract tab.

### Finder Quick Actions

`BloodZip.app` bundles the CLI (`Contents/MacOS/bloodzip-cli`) and on launch
installs two Finder Quick Actions into `~/Library/Services`:

- **Compress with BloodZip** — right-click selected files/folders → Quick
  Actions. One item becomes `<name>.zip`, several become `Archive.zip`, next to
  the first item; Finder reveals it (parallel level 6).
- **Extract with BloodZip** — each selected `.zip` extracts into a folder named
  after the archive, next to it.

The header's **Finder actions** button re-installs them (with the app's current
location, if you moved it). From the CLI:

```sh
./bloodzip finder install    # install / refresh both Quick Actions
./bloodzip finder status     # installed?
./bloodzip finder remove     # remove them
```

Archives written by BloodZip pass system `unzip -t`; archives written by system
`zip` are listed, tested and extracted by BloodZip. Parallel streams are
ordinary DEFLATE — one member, one stream — so every inflater reads them.

### CI and releases

- [`ci.yml`](.github/workflows/ci.yml): on pushes to `main` and PRs, runs
  `blood check`, `blood test`, `blood lint`, a CLI release build, the ZIP-interop
  smoke test (`scripts/smoke.sh`) on Ubuntu and macOS, and a release build of
  the macOS GUI.
- [`release.yml`](.github/workflows/release.yml): on a `v*` tag (or manual
  dispatch for build-only), builds the CLI for `linux-x86_64`, `linux-arm64`
  and `macos-arm64`, builds the macOS app bundle (`BloodZip.app`, ad-hoc
  signed, zipped), verifies with the smoke test, and attaches `.tar.gz`/`.zip`
  + `.sha256` to the GitHub Release. Cut a release:

  ```sh
  git tag v0.2.0 && git push <remote> v0.2.0
  ```

## Measured performance

Apple M2, 8 cores, 30 MB text + 30 MB binary corpora. Full tables, method and
caveats: [`benchmarks/RESULTS.md`](benchmarks/RESULTS.md); reproduce with
`python3 benchmarks/bench.py` and `./bloodzip bench`.

| Engine | Compress text / bin | Ratio text / bin | Decompress text / bin |
|---|---:|---:|---:|
| **BloodZip 0.2.0, level 1, 8 workers** | **857 / 652 MB/s** | 23.9% / 39.0% | ~810 / ~680 MB/s |
| **BloodZip 0.2.0, level 6, 8 workers** | **555 / 468 MB/s** | 20.4% / 34.9% | ~880 / ~770 MB/s |
| BloodZip 0.2.0, level 9, 8 workers | 344 / 283 MB/s | 19.7% / 34.1% | ~680 / ~710 MB/s |
| BloodZip 0.2.0, level 1, 1 core | 352 / 333 MB/s | 23.9% / 39.0% | — |
| BloodZip 0.2.0, level 6, 1 core | 166 / 163 MB/s | 20.4% / 34.9% | — |
| pigz -1 -p8 (fast mode) | 644 / 437 MB/s | 25.8% / 39.0% | — |
| zstd -3 | 460 / 475 MB/s | 20.4% / 32.9% | 885 / 759 MB/s |
| libdeflate -6, 8-core blocks | 250 / 165 MB/s | 20.6% / 35.3% | — |
| libdeflate -6, 1 core | 139 / 121 MB/s | 20.6% / 34.9% | 1092 / 680 MB/s |
| Info-ZIP zip -6 (zlib) | 49 / 32 MB/s | 20.6% / 35.4% | 181 / 154 MB/s |
| 7-Zip 26.07 zip -mx6 | 12 / 15 MB/s | 19.8% / 34.3% | 294 / 203 MB/s |

Random 10 MB (incompressible) is stored as-is at ~2000 MB/s parallel. WinZip
and RAR were not installed on the test machine, so they are not quoted. zstd
keeps a better binary ratio (32.9% vs 34.9%) and is a different (non-ZIP)
format; chunked DEFLATE loses cross-chunk matches, as pigz does.

How the parallel path works (`lib/deflate.blood`): each 2 MiB chunk becomes an
independent raw DEFLATE stream plus its CRC-32; the final block's BFINAL bit is
cleared and an empty stored block appended (a sync flush), so the chunk streams
concatenate into one valid stream. A Huffman block walker finds that bit;
chunk CRCs are joined with `crc32_combine` (GF(2) matrices).

## What is still designed, not built

The rest of the repository is the plan for the full application:

- [`ARCHITECTURE.md`](ARCHITECTURE.md), [`IMPLEMENTATION.md`](IMPLEMENTATION.md),
  [`CROSSPLATFORM.md`](CROSSPLATFORM.md), [`TAURI_SETUP.md`](TAURI_SETUP.md)
- [`QUICK_START.md`](QUICK_START.md) — roadmap
- [`docs/`](docs/) — the GitHub Pages site: https://jaxjixmix.github.io/bloodCompact/
- the original `.blood` design sketches at the repo root

Planned beyond the current library: parallel decode, zstd and LZMA2 members,
AES-256 encryption, archive repair, incremental and scheduled backups, Finder
context-menu integration, Windows and Linux front ends, streaming I/O and ZIP64.
The earlier `.blood` design sketches now live in `design/`.

## License

Commercial license — see [LICENSE.md](LICENSE.md).
