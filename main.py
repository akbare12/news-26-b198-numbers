#!/usr/bin/env python3
"""news-image-20261126 entry b198 — front page of Thursday 26 November 2026.

Copies the pre-rendered newspaper front page (entry.png, drawn at build
time by gen.py) into the grader output directory. Standard library only:
the grader runs with no third-party packages installed, so this program
imports nothing but os and shutil.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    if not os.path.isfile(SRC):
        raise SystemExit("missing entry.png next to main.py")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    os.chmod(dst, 0o644)
    print("wrote", dst, os.path.getsize(dst), "bytes")


if __name__ == "__main__":
    main()
