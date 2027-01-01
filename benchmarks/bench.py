#!/usr/bin/env python3
"""BloodZip compression benchmark harness.

Measures real compress/decompress throughput and ratio for the tools
installed on this machine. Run on any macOS/Linux box:

    python3 benchmarks/bench.py            # default corpora
    python3 benchmarks/bench.py --keep     # keep /tmp/bzbench data

Compares standard zip (zlib), libdeflate, pigz, zstd, brotli, xz, 7-Zip.
Outputs Markdown-style table you can paste into RESULTS.md.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import time

WORK = "/tmp/bzbench/bench"


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)


def have(binary):
    return shutil.which(binary) is not None


def make_corpora(text_mb=30, bin_mb=30, random_mb=10):
    """Build realistic corpora: varied text, varied binaries, random noise."""
    os.makedirs(WORK, exist_ok=True)
    data = os.path.join(WORK, "data")
    os.makedirs(data, exist_ok=True)

    text_path = os.path.join(data, "text.dat")
    if not os.path.exists(text_path):
        chunks, total = [], 0
        # varied text from installed python sources (macOS/Linux friendly)
        roots = glob.glob("/opt/homebrew/lib/python3.*") + ["/usr/lib/python3", "/usr/lib/python3/dist-packages"]
        exts = (".py", ".txt", ".md", ".json", ".rst", ".html", ".cfg", ".ini")
        limit = text_mb * 1024 * 1024
        for root in roots:
            for dp, _, fns in os.walk(root):
                for f in sorted(fns):
                    if f.endswith(exts):
                        p = os.path.join(dp, f)
                        try:
                            b = open(p, "rb").read(limit - total)
                        except OSError:
                            continue
                        chunks.append(b)
                        total += len(b)
                        if total >= limit:
                            break
                if total >= limit:
                    break
            if total >= limit:
                break
        with open(text_path, "wb") as out:
            out.write(b"".join(chunks))

    bin_path = os.path.join(data, "bin.dat")
    if not os.path.exists(bin_path):
        chunks, total = [], 0
        roots = glob.glob("/opt/homebrew/lib/python3.*/site-packages") + ["/usr/lib"]
        limit = bin_mb * 1024 * 1024
        for root in roots:
            for dp, _, fns in os.walk(root):
                for f in sorted(fns):
                    if f.endswith((".so", ".dylib")) or ".so." in f:
                        p = os.path.join(dp, f)
                        try:
                            b = open(p, "rb").read(limit - total)
                        except OSError:
                            continue
                        chunks.append(b)
                        total += len(b)
                        if total >= limit:
                            break
                if total >= limit:
                    break
            if total >= limit:
                break
        if total < 1024 * 1024:
            # fallback: system binaries
            for p in glob.glob("/usr/bin/*")[:500]:
                try:
                    b = open(p, "rb").read()
                except OSError:
                    continue
                chunks.append(b)
                total += len(b)
                if total >= bin_mb * 1024 * 1024:
                    break
        with open(bin_path, "wb") as out:
            out.write(b"".join(chunks))

    rand_path = os.path.join(data, "random.dat")
    if not os.path.exists(rand_path):
        with open(rand_path, "wb") as out:
            out.write(os.urandom(random_mb * 1024 * 1024))

    return data


def measure(label, cmd, src, out):
    size = os.path.getsize(src)
    mb = size / 1048576
    t0 = time.perf_counter()
    r = sh(cmd)
    dt = time.perf_counter() - t0
    if r.returncode != 0:
        return None
    csize = os.path.getsize(out) if os.path.exists(out) else 0
    return {
        "label": label,
        "time": dt,
        "mbs": mb / dt if dt else 0,
        "ratio": csize / size * 100 if size else 0,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()

    data = make_corpora()
    outzip = os.path.join(WORK, "o.zip")
    outgz = os.path.join(WORK, "o.gz")
    outzst = os.path.join(WORK, "o.zst")
    outbr = os.path.join(WORK, "o.br")
    outxz = os.path.join(WORK, "o.xz")
    out7z = os.path.join(WORK, "o.7z")

    tools = []
    if have("zip"):
        tools += [
            ("zip -6", lambda s: f"rm -f {outzip}; zip -6 -q {outzip} {s}", outzip),
            ("zip -1", lambda s: f"rm -f {outzip}; zip -1 -q {outzip} {s}", outzip),
        ]
    if have("libdeflate-gzip"):
        tools += [
            ("libdeflate -6", lambda s: f"libdeflate-gzip -6 -c {s} > {outgz}", outgz),
            ("libdeflate -12", lambda s: f"libdeflate-gzip -12 -c {s} > {outgz}", outgz),
        ]
    if have("pigz"):
        tools += [
            ("pigz -6 -p8", lambda s: f"pigz -6 -p 8 -c {s} > {outgz}", outgz),
            ("pigz -1 -p8", lambda s: f"pigz -1 -p 8 -c {s} > {outgz}", outgz),
        ]
    if have("zstd"):
        tools += [
            ("zstd -3", lambda s: f"rm -f {outzst}; zstd -3 -q -f {s} -o {outzst}", outzst),
            ("zstd -19", lambda s: f"rm -f {outzst}; zstd -19 -q -f {s} -o {outzst}", outzst),
        ]
    if have("brotli"):
        tools += [("brotli -q4", lambda s: f"rm -f {outbr}; brotli -q 4 -f {s} -o {outbr}", outbr)]
    if have("xz"):
        tools += [("xz -6", lambda s: f"rm -f {outxz}; xz -6 -c {s} > {outxz}", outxz)]
    if have("7zz"):
        tools += [
            ("7zz zip -mx6", lambda s: f"rm -f {outzip}; 7zz a -tzip -mx=6 {outzip} {s} >/dev/null", outzip),
            ("7zz 7z -mx5", lambda s: f"rm -f {out7z}; 7zz a -t7z -mx=5 {out7z} {s} >/dev/null", out7z),
        ]

    print("| corpus | tool | time (s) | MB/s | ratio % |")
    print("|---|---|---:|---:|---:|")
    for name in ["text.dat", "bin.dat", "random.dat"]:
        src = os.path.join(data, name)
        for label, mkcmd, out in tools:
            res = measure(label, mkcmd(src), src, out)
            if res:
                print(f"| {name} | {label} | {res['time']:.2f} | {res['mbs']:.1f} | {res['ratio']:.1f} |")

    if not args.keep:
        shutil.rmtree(WORK, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
