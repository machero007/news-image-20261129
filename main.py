#!/usr/bin/env python3
"""Copy the bundled entry image to the output directory.

Standard library only. No network. Deterministic: the output bytes are
always identical to the bundled entry.png.
"""
import hashlib
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DST = os.path.join(OUT_DIR, "entry.png")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    if os.path.abspath(SRC) == os.path.abspath(DST):
        return  # already in place; copying a file onto itself would fail
    shutil.copyfile(SRC, DST)
    assert sha256(SRC) == sha256(DST), "copied entry.png differs from bundled entry.png"


if __name__ == "__main__":
    main()
