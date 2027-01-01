# BloodZip

A ZIP library and CLI written in [Blood](https://blood-lang.org). Creates,
extracts, lists and verifies standard ZIP archives with DEFLATE (levels 0–9)
and stored members.

**Measured on Apple M2, 30 MB corpora, level 6:** 125 MB/s compress, ~300 MB/s
verify, 20.4% ratio on text — 8–9× faster than 7-Zip's ZIP and roughly level
with libdeflate single-core ([full numbers](benchmarks/RESULTS.md)).

## Status

BloodZip 0.1.0 lives in [`lib/`](lib/) — a real Blood package (compiler 0.0.30)
with tests and a CLI.

| Piece | State |
|---|---|
| ZIP writer / reader (local headers, central directory, EOCD) | done |
| CRC-32 (IEEE) | done |
| DEFLATE via `std.compress.deflate` (levels 0–9), stored fallback | done |
| CLI: `zip`, `unzip`, `list`, `test`, `bench` | done |
| Path-traversal-safe extraction | done |
| ZIP64 (>4 GiB / >65,535 entries), encryption, repair | not yet |
| zstd / LZMA2 formats, libdeflate backend, block-parallel | not yet |
| Desktop app (Tauri + React), context menus, scheduler | planned |

## Quick start

Requires Blood 0.0.30 on `PATH` (`export PATH="$HOME/.blood/bin:$PATH"`):

```sh
cd lib
blood check
blood test
blood lint
blood build --release bloodzip.main -o bloodzip
```

Use it:

```sh
./bloodzip zip archive.zip file.txt dir/      # or: -l 1..9 (default 6, 0 = store)
./bloodzip list archive.zip
./bloodzip test archive.zip
./bloodzip unzip archive.zip out/
./bloodzip bench -l 6 some-file               # measure the library on a file
```

Archives written by BloodZip pass system `unzip -t`; archives written by
system `zip` are listed, tested and extracted by BloodZip.

## Measured performance

Apple M2, 8 cores, 30 MB text + 30 MB binary corpora. Full tables, method and
caveats: [`benchmarks/RESULTS.md`](benchmarks/RESULTS.md); reproduce with
`python3 benchmarks/bench.py` and `./bloodzip bench`.

| Engine | Compress text / bin | Ratio text / bin | Decompress text / bin |
|---|---:|---:|---:|
| BloodZip 0.1.0, level 1 | 218 / 204 MB/s | 23.9% / 39.0% | 329 / 291 MB/s |
| **BloodZip 0.1.0, level 6** | **125 / 125 MB/s** | **20.4% / 34.8%** | **310 / 300 MB/s** |
| BloodZip 0.1.0, level 9 | 78 / 72 MB/s | 19.7% / 34.1% | 326 / 309 MB/s |
| Info-ZIP zip -6 (zlib) | 49 / 32 MB/s | 20.6% / 35.4% | 181 / 154 MB/s |
| libdeflate -6 (C, 1 core) | 139 / 121 MB/s | 20.6% / 34.9% | 1092 / 680 MB/s |
| zstd -3 | 460 / 475 MB/s | 20.4% / 32.9% | 885 / 759 MB/s |
| 7-Zip 26.07 zip -mx6 | 12 / 15 MB/s | 19.8% / 34.3% | 294 / 203 MB/s |

Random 10 MB (incompressible) is stored as-is at 370 MB/s. WinZip and RAR were
not installed on the test machine, so they are not quoted.

## What is still designed, not built

The rest of the repository is the plan for the full application:

- [`ARCHITECTURE.md`](ARCHITECTURE.md), [`IMPLEMENTATION.md`](IMPLEMENTATION.md),
  [`CROSSPLATFORM.md`](CROSSPLATFORM.md), [`TAURI_SETUP.md`](TAURI_SETUP.md)
- [`QUICK_START.md`](QUICK_START.md) — roadmap
- [`docs/`](docs/) — the GitHub Pages site: https://jaxjixmix.github.io/bloodCompact/
- the original `.blood` design sketches at the repo root

Planned beyond the current library: block-parallel DEFLATE and a libdeflate
path, zstd and LZMA2 members, AES-256 encryption, archive repair, incremental
and scheduled backups, a Tauri desktop app, and context-menu integration on
macOS, Windows and Linux.

## License

Commercial license — see [LICENSE.md](LICENSE.md).
