#!/usr/bin/env python3
"""News-image entry: sum up Friday 27 November 2026 in one image.

The front page (entry.png, 1024x1024) is drawn at build time by
gen_image.py and stored in this repository. This program only copies
those bytes to /output/entry.png, so it is deterministic: every run
writes the same bytes. Standard library only, no network, and it
reads no file other than the image stored next to this program.
"""

import os


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    print("wrote %s %d bytes" % (path, len(data)))


if __name__ == "__main__":
    main()
