# BloodZip

A ZIP library and CLI written in [Blood](https://blood-lang.org). Creates,
extracts, lists and verifies standard ZIP archives with DEFLATE (levels 0–9),
stored members, and block-parallel compression.

**Measured on Apple M2, 30 MB corpora:** level 6 runs at **555 MB/s text /
468 MB/s binary** on 8 workers (20.4% / 34.9% ratio) — 2.2–2.8× faster than
libdeflate's 8-core DEFLATE and 35–46× faster than 7-Zip's ZIP. Level 1 reaches
**857 / 652 MB/s** ([full numbers](benchmarks/RESULTS.md)).

## Status

BloodZip 0.2.0 lives in [`lib/`](lib/) — a real Blood package (compiler 0.0.30)
with tests and a CLI.

| Piece | State |
|---|---|
| ZIP writer / reader (local headers, central directory, EOCD) | done |
| CRC-32 (IEEE, slicing-by-8, `crc32_combine`) | done |
| DEFLATE via `std.compress.deflate` (levels 0–9), stored fallback | done |
| Block-parallel DEFLATE: 2 MiB chunks, BFINAL flip + sync-flush stitching | done |
| CLI: `zip` (parallel by default, `-s` single), `unzip`, `list`, `test`, `bench` | done |
| Path-traversal-safe extraction | done |
| ZIP64 (>4 GiB / >65,535 entries), encryption, repair | not yet |
| zstd / LZMA2 formats, parallel decode, streaming I/O | not yet |
| Desktop app (Tauri + React), context menus, scheduler | planned |

## Quick start

Requires Blood 0.0.30 on `PATH` (`export PATH="$HOME/.blood/bin:$PATH"`):

```sh
cd lib
blood check
blood test        # 13 tests
blood lint
blood build --release bloodzip.main -o bloodzip
```

Use it:

```sh
./bloodzip zip archive.zip file.txt dir/   # parallel (8 workers) by default; -l 1..9, -s = single
./bloodzip list archive.zip
./bloodzip test archive.zip
./bloodzip unzip archive.zip out/
./bloodzip bench -l 6 some-file            # single-thread + parallel timings
```

Archives written by BloodZip pass system `unzip -t`; archives written by system
`zip` are listed, tested and extracted by BloodZip. Parallel streams are
ordinary DEFLATE — one member, one stream — so every inflater reads them.

### CI and releases

- [`ci.yml`](.github/workflows/ci.yml): on pushes to `main` and PRs, runs
  `blood check`, `blood test`, `blood lint`, a release build and the ZIP-interop
  smoke test (`scripts/smoke.sh`) on Ubuntu and macOS.
- [`release.yml`](.github/workflows/release.yml): on a `v*` tag (or manual
  dispatch for build-only), builds `${asset}` binaries for
  `linux-x86_64`, `linux-arm64` and `macos-arm64`, verifies them with the smoke
  test, and attaches `.tar.gz` + `.sha256` to the GitHub Release. Cut a release:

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
AES-256 encryption, archive repair, incremental and scheduled backups, a Tauri
desktop app, context-menu integration on macOS, Windows and Linux, streaming
I/O and ZIP64.

## License

Commercial license — see [LICENSE.md](LICENSE.md).
