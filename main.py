#!/usr/bin/env python3
"""Copy the entry image to the output directory.

Standard library only. The image (entry.png) is drawn in advance and
stored in this repository; this program copies it to /output/entry.png
so it runs with no network and no third-party packages.
"""
import os
import pathlib
import shutil

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / "entry.png"
OUT_DIR = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
DST = OUT_DIR / "entry.png"


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, DST)


if __name__ == "__main__":
    main()
