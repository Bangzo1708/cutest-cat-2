"""Cutest Cat Picture Showdown — round 2 entry.

Copies the bundled cat picture (cat.png, shipped next to this file) to
/output/entry.png and validates the competition gate before finishing:

  * the file is a whole PNG (magic bytes + IHDR present),
  * at most 1 MiB (1,048,576 bytes),
  * at most 1024 by 1024 pixels.

The program is fully deterministic: it performs a plain byte copy of the
bundled image, so every run writes byte-identical output. It uses only the
Python standard library and needs no network access.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "cat.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")


def read_png_dimensions(path):
    """Return (width, height) from a PNG's IHDR chunk, stdlib only."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file: bad magic bytes")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: missing IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    if not os.path.isfile(SOURCE):
        print(f"error: bundled image not found: {SOURCE}", file=sys.stderr)
        return 1

    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        print(
            f"error: bundled image is {size} bytes, over the "
            f"{MAX_BYTES} byte limit",
            file=sys.stderr,
        )
        return 1

    width, height = read_png_dimensions(SOURCE)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(
            f"error: bundled image is {width}x{height}, over the "
            f"{MAX_DIMENSION}x{MAX_DIMENSION} limit",
            file=sys.stderr,
        )
        return 1

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    os.chmod(OUTPUT, 0o644)

    written = os.path.getsize(OUTPUT)
    if written != size:
        print(
            f"error: wrote {written} bytes, expected {size}",
            file=sys.stderr,
        )
        return 1

    # Re-validate the file that actually landed on disk, so a truncated
    # or corrupted copy can never slip past the gate silently.
    out_width, out_height = read_png_dimensions(OUTPUT)
    if (out_width, out_height) != (width, height) or written > MAX_BYTES:
        print("error: output file failed re-validation", file=sys.stderr)
        return 1

    print(f"wrote {OUTPUT}: {width}x{height}, {written} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
