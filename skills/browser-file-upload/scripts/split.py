"""Print a file as base64 parts to paste into a browser JavaScript tool.

Writes no files. Prints the size, the SHA-256 of the original bytes and each
part on its own line, prefixed with "PART k/N: ".
  python -I split.py <file> [--chars 40000] [--gzip]
--gzip compresses first (for CSV/text); decompress in the page with
DecompressionStream('gzip') and hash the decompressed bytes yourself.
"""
import argparse, base64, gzip, hashlib, sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--chars", type=int, default=40000, help="characters per part")
    ap.add_argument("--gzip", action="store_true")
    a = ap.parse_args()
    if a.chars < 1000:
        sys.exit("--chars must be 1000 or more")
    data = Path(a.file).read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    payload = gzip.compress(data) if a.gzip else data
    b = base64.b64encode(payload).decode()
    parts = [b[i:i + a.chars] for i in range(0, len(b), a.chars)] or [""]
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"FILE: {Path(a.file).name}  bytes={len(data)}  sha256={sha}  gzip={a.gzip}")
    print(f"BASE64: {len(b)} chars in {len(parts)} parts  (~{len(b)//4}-{len(b)*45//100} tokens, rough estimate)")
    for k, p in enumerate(parts, 1):
        print(f"PART {k}/{len(parts)}: {p}")


if __name__ == "__main__":
    main()
