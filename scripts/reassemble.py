#!/usr/bin/env python3
"""Reassemble split release archives, verify hashes, and emit output files."""
import hashlib
import json
import os
import sys

MANIFEST = os.path.join(os.path.dirname(__file__), "..", "chunks", "manifest.json")
OUT_DIR = "/tmp"


def main() -> int:
    with open(MANIFEST, "r", encoding="utf-8") as fh:
        manifest = json.load(fh)

    for name, info in manifest.items():
        parts = info["parts"]
        out_path = os.path.join(OUT_DIR, name)
        digest = hashlib.sha256()
        written = 0
        with open(out_path, "wb") as out:
            for part in parts:
                with open(part, "rb") as src:
                    while True:
                        buf = src.read(1024 * 1024)
                        if not buf:
                            break
                        out.write(buf)
                        digest.update(buf)
                        written += len(buf)
        got = digest.hexdigest()
        want = info["sha256"]
        if got != want or written != info["size"]:
            print(f"FAILED {name}: size={written} sha256={got}", file=sys.stderr)
            return 1
        print(f"OK {name}: {written} bytes sha256={got}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
