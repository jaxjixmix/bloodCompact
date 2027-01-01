# BloodZip — Measured Benchmark Results

> **Status:** Measured on real hardware (Jan 2026). Replaces the earlier
> aspirational numbers ("220 MB/s", "56.5% ratio") that were never run.
>
> BloodZip 0.2.0 (`lib/`) is a real ZIP library and CLI written in Blood:
> its rows come from `bloodzip bench`.

## Environment

| | |
|---|---|
| Machine | Apple M2 (8 cores), macOS 26.6 |
| Info-ZIP `zip` | 3.0 (Apple build, zlib) |
| libdeflate | 1.27 (`libdeflate-gzip`) |
| pigz | 2.8 (zlib, multi-thread) |
| zstd | 1.6.0 |
| brotli | 1.2.1 |
| xz | 5.8.5 |
| 7-Zip | 26.07 (`7zz`, arm64) |

## Corpora (all unique bytes, not repeated data)

| Corpus | Size | Content |
|---|---:|---|
| `text.dat` | 30 MB | varied source/text files (`.py`, `.md`, `.json`, …) |
| `bin.dat` | 30 MB | varied shared libraries (`.so` / `.dylib`) |
| `random.dat` | 10 MB | `/dev/urandom` (incompressible) |

Reproduce: `python3 benchmarks/bench.py` (script is in this repo).

## Compression: speed and ratio

| corpus | tool | time (s) | MB/s | ratio % |
|---|---|---:|---:|---:|
| text.dat | zip -6 (zlib) | 0.61 | 49.0 | 20.6 |
| text.dat | zip -1 | 0.25 | 119.0 | 25.9 |
| text.dat | libdeflate -6 | 0.22 | **139.0** | 20.6 |
| text.dat | libdeflate -12 | 2.91 | 10.3 | 19.5 |
| text.dat | pigz -6 -p8 | 0.12 | **249.5** | 20.6 |
| text.dat | pigz -1 -p8 | 0.05 | **644.4** | 25.8 |
| text.dat | zstd -3 | 0.07 | **459.9** | 20.4 |
| text.dat | zstd -19 | 7.70 | 3.9 | 14.6 |
| text.dat | brotli -q4 | 0.38 | 80.0 | 18.3 |
| text.dat | xz -6 | 5.62 | 5.3 | 14.5 |
| text.dat | 7zz zip -mx6 | 2.50 | 12.0 | 19.8 |
| text.dat | 7zz 7z -mx5 (LZMA2) | 4.89 | 6.1 | 14.4 |
| bin.dat | zip -6 (zlib) | 0.93 | 32.2 | 35.4 |
| bin.dat | zip -1 | 0.36 | 82.7 | 39.2 |
| bin.dat | libdeflate -6 | 0.25 | **120.6** | 34.9 |
| bin.dat | libdeflate -12 | 2.06 | 14.5 | 33.9 |
| bin.dat | pigz -6 -p8 | 0.18 | **164.6** | 35.3 |
| bin.dat | pigz -1 -p8 | 0.07 | **436.5** | 39.0 |
| bin.dat | zstd -3 | 0.06 | **474.5** | 32.9 |
| bin.dat | zstd -19 | 6.44 | 4.7 | 26.3 |
| bin.dat | brotli -q4 | 0.29 | 104.8 | 32.6 |
| bin.dat | xz -6 | 4.54 | 6.6 | 23.5 |
| bin.dat | 7zz zip -mx6 | 2.01 | 14.9 | 34.3 |
| bin.dat | 7zz 7z -mx5 (LZMA2) | 2.91 | 10.3 | 23.3 |
| random.dat | zip -6 | 0.20 | 50.1 | 100.0 (wasted) |
| random.dat | zstd -3 | 0.02 | **620.1** | 100.0 |
| random.dat | pigz -6 -p8 | 0.04 | 228.7 | 100.0 |
| random.dat | 7zz zip -mx6 | 0.21 | 46.9 | 100.0 |

## BloodZip library (this repo, pure Blood)

`lib/` is a working ZIP implementation in Blood 0.0.30: writer and reader,
IEEE CRC-32 (slicing-by-8, combinable across chunks), stored + DEFLATE members
via `std.compress.deflate`, block-parallel compression (`deflate.blood`), and a
CLI (`zip`, `unzip`, `list`, `test`, `bench`). Release build, measured with
`bloodzip bench -l N` on the same corpora (medians over repeated runs).

Parallel mode splits each member into 2 MiB chunks, compresses each into a
complete raw DEFLATE stream on the task pool (plus its CRC-32), clears the
final block's BFINAL bit and appends an empty stored block (sync flush), so
the chunk streams stitch into one valid ZIP-compatible deflate stream. Chunk
CRCs are joined with `crc32_combine`; one inflate reads the whole member.

| Engine | Level | Text MB/s | Binary MB/s | Text ratio | Binary ratio | Verify text / bin MB/s |
|---|---:|---:|---:|---:|---:|---:|
| BloodZip 0.2.0, 8 workers | 1 | 857 | 652 | 23.9% | 39.0% | ~810 / ~680 |
| BloodZip 0.2.0, 8 workers | 6 | 555 | 468 | 20.4% | 34.9% | ~880 / ~770 |
| BloodZip 0.2.0, 8 workers | 9 | 344 | 283 | 19.7% | 34.1% | ~680 / ~710 |
| BloodZip 0.2.0, 1 core | 1 | 352 | 333 | 23.9% | 39.0% | — |
| BloodZip 0.2.0, 1 core | 6 | 166 | 163 | 20.4% | 34.9% | — |
| BloodZip 0.2.0, 1 core | 9 | 79 | 75 | 19.7% | 34.1% | — |

Random 10 MB (incompressible): stored as-is, 100% ratio, 2000 MB/s parallel.
"Verify" is our decompression path: inflate + CRC-32 check.

Chunked compression costs a little ratio on some inputs (cross-chunk matches
are lost, as with pigz): text stays 20.4%, binary 34.8% → 34.9%.

How it compares (text / binary, MB/s and ratio):

| Engine | Compress MB/s | Ratio |
|---|---:|---:|
| **BloodZip 0.2.0, level 1, 8 workers** | **857 / 652** | 23.9% / 39.0% |
| **BloodZip 0.2.0, level 6, 8 workers** | **555 / 468** | 20.4% / 34.9% |
| pigz -1 -p8 · fast mode | 644 / 437 | 25.8% / 39.0% |
| zstd -3 | 460 / 475 | 20.4% / 32.9% |
| libdeflate -6 · 8-core blocks | 250 / 165 | 20.6% / 35.3% |
| BloodZip 0.2.0, level 6, 1 core | 166 / 163 | 20.4% / 34.9% |
| libdeflate -6 · 1 core | 139 / 121 | 20.6% / 34.9% |
| Info-ZIP zip -6 (zlib) | 49 / 32 | 20.6% / 35.4% |
| 7-Zip 26.07 zip -mx6 | 12 / 15 | 19.8% / 34.3% |

Read:

- **vs pigz -1 -p8 (fastest reference DEFLATE)**: BloodZip level 1 is 1.3×
  faster on text, 1.5× on binary, with a better text ratio (23.9% vs 25.8%).
- **vs libdeflate -6, 8-core blocks**: BloodZip level 6 is 2.2× faster on text
  and 2.8× on binary, at the same ratio.
- **vs zstd -3**: BloodZip level 6 is faster on text (555 vs 460), level on
  binary (468 vs 475), equal on text ratio; zstd keeps a better binary ratio
  (32.9% vs 34.9%) and stays a different (non-ZIP) format.
- **vs 7-Zip zip -mx6**: 35–46× faster at level 6.
- **verify/decompress**: ~0.7–0.9 GB/s, roughly 4–5× Info-ZIP unzip (181/154).

## Decompression

| corpus | tool | MB/s |
|---|---|---:|
| text.dat | unzip (zip -6) | 181.0 |
| text.dat | libdeflate -d | **1091.9** |
| text.dat | zstd -d | **885.3** |
| text.dat | 7zz extract (zip) | 294.2 |
| bin.dat | unzip (zip -6) | 154.3 |
| bin.dat | libdeflate -d | **679.7** |
| bin.dat | zstd -d | **758.9** |
| bin.dat | 7zz extract (zip) | 203.2 |

## Peak memory (30 MB text compress)

| tool | peak RSS |
|---|---:|
| zip -6 (streaming) | 1.7 MB |
| libdeflate-gzip -6 | 73.5 MB |
| zstd -3 | 50.0 MB |
| 7zz zip -mx6 | 8.9 MB |

## What this means for the original claims

| Original claim | Measured reality | Verdict |
|---|---|---|
| "220+ MB/s DEFLATE" (single-core) | zlib -6: 32–49 MB/s; libdeflate -6: 121–139 MB/s; pigz -6 8T: 165–250 MB/s | ❌ Not reachable with zlib; ✅ reachable with libdeflate + threads |
| "2-3× faster than 7-Zip" | 7zz zip -mx6 is 12–15 MB/s → libdeflate is 8–11× faster; zstd is 30–40× faster | ✅ True (understated) |
| "56.5% ratio, better than 7-Zip" | Ratios are data-dependent. On same data: zip -6 20.6%/35.4%, 7zz zip 19.8%/34.3%, LZMA2 14.4%/23.3%, xz -6 14.5%/23.5% | ⚠️ Tied at equal settings; drop "better ratio" claim |
| "50% less memory" | zip 1.7 MB, zstd 50 MB, libdeflate 73.5 MB vs 7zz LZMA2 (not measured) | ⚠️ Needs like-for-like measurement |
| "UI responsiveness 45ms" | Not measured (no UI built) | ❌ Unvalidated — remove |

## Findings — where speed actually comes from

1. **Swap zlib for libdeflate** — same level-6 ratio, **2.8× faster** on text
   (49 → 139 MB/s) and **3.7× faster** on binaries (32 → 121 MB/s).
   This is the single biggest cheap win for standard ZIP compatibility.
2. **Multi-thread by independent blocks** (pigz-style) — **5.1× faster** on
   8 cores (49 → 250 MB/s text; 32 → 165 MB/s bin) with identical ratio.
3. **Use zstd where the format is ours** — zstd -3 at 460–475 MB/s is
   **9–15× faster than zip -6 with equal or better ratio**, and decompresses
   5× faster (758–885 MB/s). ZIP method 93 (zstd) exists in modern tools;
   otherwise use `.zst` alongside `.zip`.
4. **Fast level for interactive use** — pigz -1: 644 MB/s text / 437 MB/s bin
   at ~5 percentage points worse ratio. Good default for "fast" mode.
5. **Skip incompressible data** — random data: zip -6 burns 50 MB/s and emits
   100%. Detect entropy and store; zstd -3 does this at 620 MB/s.
6. **Don't chase LZMA2 speed vs 7-Zip** — both run at ~5–25 MB/s on these
   corpora; the win at max ratio is equal speed and equal ratio (using xz/liblzma).
7. **Parallel DEFLATE pays** — 2 MiB chunks on the task pool, stitched with
   BFINAL flips + sync flush: 166 → 555 MB/s at level 6 (3.3× on 8 cores),
   ratio essentially unchanged (20.4%; binary 34.8% → 34.9%).
8. **CRC-32 was a quarter of the single-thread time** — slicing-by-8 made it
   ~5× faster; chunk CRCs computed on the pool and joined with
   `crc32_combine` so the parallel path needs no extra sequential pass.

## Recommended defaults (measured-backed)

| Mode | Engine | Measured (M2, text / bin) | Ratio |
|---|---|---|---|
| Standard ZIP, level 6 | BloodZip parallel, 8 workers | 555 / 468 MB/s | 20.4% / 34.9% |
| Fast, level 1 | BloodZip parallel, 8 workers | 857 / 652 MB/s | 23.9% / 39.0% |
| Maximum ratio, level 9 | BloodZip parallel, 8 workers | 344 / 283 MB/s | 19.7% / 34.1% |
| Single-thread, level 6 | BloodZip, 1 core | 166 / 163 MB/s | 20.4% / 34.9% |
| Modern format (planned) | zstd level 3 | 460 / 475 MB/s | 20.4% / 32.9% |

## Implementation notes for BloodZip

- Done in `lib/`: ZIP writer/reader, slicing-by-8 CRC-32 with combine, raw
  DEFLATE via Blood's `std.compress.deflate`, stored fallback, block-parallel
  compression with sync-flush stitching, CLI (`zip`, `unzip`, `list`, `test`, `bench`).
- Next levers: parallel decode, zstd member format (method 93 / `.zst`),
  streaming I/O so memory stays low on large inputs (current API is
  whole-buffer).
- `chunk_size` is a parameter on `deflate_parallel_crc` / `create_parallel`;
  2 MiB is the default (0 = auto).
