"""Miso on the Till: Paw on the Scanner at 3 A.M.

One square picture for the make.fun bounty "One Image: A Cat Working
the Night Shift at a Convenience Store". The picture itself ships in
this repository as entry.png (1024x1024): a small orange tabby in a
tiny teal uniform vest with a MISO name tag, sitting on a stool at
the checkout counter, one paw pressed on the barcode scanner, the
till beside it, snack shelves behind, and a wall clock at 3 a.m.
next to a dark blue night window.

This program copies that fixed picture to /output/entry.png.
Standard library only, no network, no randomness: the output is
byte-identical on every run because it is a plain copy of a fixed
file, and the copy is verified against the gate (whole PNG,
1024x1024, at most 1 MiB) before the program exits.
"""
import hashlib
import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")
MAX_BYTES = 1_048_576  # 1 MiB gate cap
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
# The exact picture this entry ships; any drift fails loudly instead
# of silently submitting a different image than the one audited.
EXPECTED_SHA256 = "27596fafbe5b9bc676df3c05b58332f06c0f791883d863ce23d1274310954265"


def check_png(path: str) -> tuple[int, int, int]:
    """Return (width, height, byte size); raise if the gate would fail."""
    with open(path, "rb") as handle:
        head = handle.read(24)
    if len(head) < 24 or head[:8] != PNG_MAGIC:
        raise SystemExit("entry.png is not a whole PNG")
    width, height = struct.unpack(">II", head[16:24])
    size = os.path.getsize(path)
    if (width, height) != (1024, 1024):
        raise SystemExit(f"entry.png is {width}x{height}, gate wants 1024x1024")
    if size > MAX_BYTES:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB gate cap")
    with open(path, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit("entry.png digest drifted from the audited picture")
    return width, height, size


def main() -> None:
    width, height, size = check_png(SOURCE)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    out_width, out_height, out_size = check_png(OUTPUT)
    assert (out_width, out_height, out_size) == (width, height, size)
    print(f"entry.png: {width}x{height}, {size} bytes, within the 1 MiB cap")


if __name__ == "__main__":
    main()
