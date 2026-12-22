#!/usr/bin/env python3
"""Hands Up, Wasn't Me.

One square picture for make.fun's "The Cat Clearly Did Not Knock Over
That Mug": an orange tabby sits bolt upright beside a tipped red mug,
both front paws raised in surrender, one paw still stained with coffee,
while a trail of coffee paw prints leads from the spill straight back
to the cat. The gag reads at a glance -- innocent face, guilty evidence.

The program validates the bundled picture against the contest gate
(a whole PNG, square, at most 1024x1024, at most 1 MiB) before writing
it to /output/entry.png, so a bad asset fails loudly instead of
silently scoring zero. Standard library only, no network.
"""

import shutil
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "cat.png"
OUTPUT = Path("/output/entry.png")

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width and height from a PNG IHDR chunk."""
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("cat.png is not a PNG file")
    if data[12:16] != b"IHDR":
        raise ValueError("cat.png has no IHDR chunk after its signature")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(data: bytes) -> tuple[int, int]:
    """Hold the picture to the gate: size cap, square, side cap."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"cat.png is {len(data)} bytes, over the 1 MiB cap")
    width, height = png_dimensions(data)
    if width != height:
        raise ValueError(f"cat.png is {width}x{height}, not square")
    if width > MAX_SIDE:
        raise ValueError(f"cat.png side {width} is over the {MAX_SIDE} cap")
    return width, height


def main() -> None:
    data = SOURCE.read_bytes()
    width, height = validate(data)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    written = OUTPUT.read_bytes()
    assert written == data, "output differs from the validated picture"
    print(f"wrote {OUTPUT}: {width}x{height} PNG, {len(written)} bytes")


if __name__ == "__main__":
    main()
