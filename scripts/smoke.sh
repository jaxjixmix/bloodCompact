#!/bin/sh
# Smoke test: BloodZip's archives are valid ZIPs (checked with system unzip /
# Python's zipfile), system zips round-trip through BloodZip, and parallel
# archives verify. Usage: sh scripts/smoke.sh path/to/bloodzip
set -eu

if [ $# -lt 1 ]; then
    echo "usage: sh scripts/smoke.sh path/to/bloodzip" >&2
    exit 2
fi
BZ="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cd "$work"

"$BZ" version
yes 'hello bloodzip' | head -2000 > hello.txt || true
head -c 200000 /dev/urandom > rand.bin

echo "--- create (parallel, level 6) ---"
"$BZ" zip -l 6 archive.zip hello.txt rand.bin
"$BZ" list archive.zip
"$BZ" test archive.zip
"$BZ" unzip archive.zip out
cmp hello.txt out/hello.txt
cmp rand.bin out/rand.bin
"$BZ" extract archive.zip hello.txt picked.txt
cmp hello.txt picked.txt

echo "--- single-threaded create ---"
"$BZ" zip -s -l 9 single.zip hello.txt rand.bin
"$BZ" test single.zip

python3 - "$BZ" <<'PY'
import subprocess, sys, zipfile

exe = sys.argv[1]

# BloodZip -> Python zipfile: CRC checks and names must be valid.
for name in ("archive.zip", "single.zip"):
    with zipfile.ZipFile(name) as z:
        bad = z.testzip()
        assert bad is None, f"{name}: bad member {bad}"
        assert sorted(z.namelist()) == ["hello.txt", "rand.bin"], z.namelist()

# Python zipfile -> BloodZip: list, test, extract.
with zipfile.ZipFile("sys.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("dir/one.txt", "one" * 1000)
    z.writestr("two.txt", "two" * 1000)
subprocess.run([exe, "test", "sys.zip"], check=True)
subprocess.run([exe, "unzip", "sys.zip", "sysout"], check=True)
assert open("sysout/dir/one.txt").read() == "one" * 1000
assert open("sysout/two.txt").read() == "two" * 1000
print("smoke: ok")
PY

echo "--- bench ---"
"$BZ" bench -l 6 hello.txt
