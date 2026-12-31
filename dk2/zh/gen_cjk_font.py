#!/usr/bin/env python3
"""Generates the built-in CJK glyph tables (rust/src/ui/display/cjk/*.bin) for
the D002 (STM32U5G9J-DK2) port with the eckhart layout.

All non-ASCII characters used in the Chinese translation, and in the screens
listed in SOURCES that carry their own Chinese strings, are rendered with
Noto Sans SC in three pixel sizes, 4 bits per pixel as in the firmware fonts
(see core/tools/codegen/gen_font.py), and compressed without loss. The format is
described in rust/src/ui/display/cjk.rs.

Usage: gen_cjk_font.py zh.json ../../core/embed/rust/src/ui/display/cjk
"""

import json
import os
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import Callable

from PIL import ImageFont

# NotoSansSC-Regular.otf / NotoSansSC-Medium.otf (SIL OFL), see dk2/README.md
FONT_DIR = Path(os.environ.get("NOTO_SC_DIR", Path(__file__).parent / "fonts"))

# (table name, font file, pixel size); sizes are ~0.9x the eckhart fonts they
# stand in for (22, 26/30, 38+), CJK glyphs fill the whole em square.
TABLES = [
    ("cjk_20", "NotoSansSC-Regular.otf", 20),
    ("cjk_23", "NotoSansSC-Medium.otf", 23),
    ("cjk_34", "NotoSansSC-Regular.otf", 34),
]

# Size of the buffer in cjk.rs
MAX_BITMAP = 612

# Screens with built-in Chinese strings that are not part of the translation.
APPS = Path(__file__).resolve().parents[2] / "core/src/apps"
SOURCES = [
    APPS / "homescreen/device_menu.py",
    APPS / "homescreen/optiga_check.py",
    APPS / "homescreen/wallpaper.py",
]

# Characters used by earlier builds; kept so that the tables only ever grow.
EXTRA_CHARS = "烘案捷焙便"


def collect_chars(zh_json: Path) -> list[str]:
    data = json.loads(zh_json.read_text(encoding="utf-8"))
    chars: set[str] = set(EXTRA_CHARS)

    def visit(value):
        if isinstance(value, str):
            chars.update(c for c in value if ord(c) >= 0x7F)
        elif isinstance(value, dict):
            for v in value.values():
                visit(v)

    visit(data["translations"])
    for source in SOURCES:
        visit(source.read_text(encoding="utf-8"))
    # glyphs are looked up by u16 codepoint
    return sorted(c for c in chars if ord(c) <= 0xFFFF)


# Compression, see cjk.rs: runs of pixels as Huffman codes. A token is
# (kind << 4) | value, the value of runs is their length - 1.
CODE_BITS = 10
LITERAL, BLANK, FULL, ABOVE = range(4)
MAX_RUN = 16

# width, height, advance, bearing x, bearing y, pixels (0..15), padded to an
# even width
Glyph = tuple[int, int, int, int, int, list[int]]


def render_glyph(font: ImageFont.FreeTypeFont, ch: str) -> Glyph:
    ascent, _descent = font.getmetrics()
    mask, (off_x, off_y) = font.getmask2(ch, mode="L")
    width, height = mask.size
    advance = round(font.getlength(ch))
    bearing_x = max(off_x, 0)
    bearing_y = max(ascent - off_y, 0)
    for value in (width, height, advance, bearing_x, bearing_y):
        assert 0 <= value <= 255, (ch, value)
    pixels = []
    for y in range(height):
        row = [mask[y * width + x] >> 4 for x in range(width)]
        pixels += row + [0] * (width % 2)
    return width, height, advance, bearing_x, bearing_y, pixels


def tokenize(pixels: list[int], stride: int) -> list[int]:
    def run(start: int, matches: Callable[[int], bool]) -> int:
        end = start
        while end < len(pixels) and end - start < MAX_RUN and matches(end):
            end += 1
        return end - start

    tokens = []
    i = 0
    while i < len(pixels):
        value = pixels[i]
        same = run(i, lambda j: pixels[j] == value) if value in (0, 15) else 0
        above = run(i, lambda j: pixels[j] == pixels[j - stride]) if i >= stride else 0
        if above > max(same, 1):
            tokens.append(ABOVE << 4 | above - 1)
            i += above
        elif same:
            tokens.append((FULL if value else BLANK) << 4 | same - 1)
            i += same
        else:
            tokens.append(LITERAL << 4 | value)
            i += 1
    return tokens


def code_lengths(counts: Counter) -> dict[int, int]:
    """Huffman code lengths, at most CODE_BITS (package-merge)."""
    leaves = sorted((count, (token,)) for token, count in counts.items())
    packages = leaves
    for _ in range(CODE_BITS - 1):
        pairs = zip(packages[::2], packages[1::2])
        packages = sorted(leaves + [(a[0] + b[0], a[1] + b[1]) for a, b in pairs])
    lengths: Counter = Counter()
    for _, tokens in packages[: 2 * len(leaves) - 2]:
        lengths.update(tokens)
    assert sum(2**-n for n in lengths.values()) == 1
    return dict(lengths)


def assign_codes(lengths: dict[int, int]) -> tuple[dict[int, str], list[int]]:
    """The code of each token, and the table that decodes the next CODE_BITS."""
    codes = {}
    table = []
    for token, length in sorted(lengths.items(), key=lambda item: (item[1], item[0])):
        codes[token] = f"{len(table) >> (CODE_BITS - length):0{length}b}"
        table += [length << 8 | token] * (1 << (CODE_BITS - length))
    assert len(table) == 1 << CODE_BITS
    return codes, table


def decode(data: bytes, stride: int, count: int, table: list[int]) -> list[int]:
    """The same steps as in cjk.rs, to check the result."""
    bits = "".join(f"{byte:08b}" for byte in data)
    pos = 0
    pixels: list[int] = []
    while len(pixels) < count:
        entry = table[int(bits[pos : pos + CODE_BITS].ljust(CODE_BITS, "0"), 2)]
        pos += entry >> 8
        kind, value = entry >> 4 & 0xF, entry & 0xF
        if kind == LITERAL:
            pixels.append(value)
        elif kind == ABOVE:
            for _ in range(value + 1):
                pixels.append(pixels[-stride])
        else:
            pixels += [15 if kind == FULL else 0] * (value + 1)
    assert (pos + 7) // 8 == len(data)
    return pixels


def build_table(chars: list[str], font_file: str, size: int) -> bytes:
    font = ImageFont.truetype(str(FONT_DIR / font_file), size)
    glyphs = [render_glyph(font, ch) for ch in chars]
    tokens = [tokenize(g[5], (g[0] + 1) // 2 * 2) for g in glyphs]
    counts: Counter = Counter()
    for glyph_tokens in tokens:
        counts.update(glyph_tokens)
    codes, table = assign_codes(code_lengths(counts))

    offsets, data = [0], b""
    for (*header, pixels), glyph_tokens in zip(glyphs, tokens):
        assert len(pixels) // 2 <= MAX_BITMAP
        bits = "".join(codes[token] for token in glyph_tokens)
        bits += "0" * (-len(bits) % 8)
        packed = bytes(int(bits[i : i + 8], 2) for i in range(0, len(bits), 8))
        assert decode(packed, (header[0] + 1) // 2 * 2, len(pixels), table) == pixels
        data += bytes(header) + packed
        offsets.append(len(data))

    return b"".join(
        [
            b"CJK2",
            struct.pack("<HH", len(chars), 0),
            struct.pack(f"<{len(table)}H", *table),
            struct.pack(f"<{len(chars)}H", *map(ord, chars)),
            struct.pack(f"<{len(offsets)}I", *offsets),
            data,
        ]
    )


def main() -> None:
    zh_json, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    chars = collect_chars(zh_json)
    print(f"{len(chars)} characters")
    total = 0
    for name, font_file, size in TABLES:
        table = build_table(chars, font_file, size)
        (out_dir / f"{name}.bin").write_bytes(table)
        total += len(table)
        print(f"{name}.bin: {len(table)} bytes")
    print(f"total: {total} bytes")


if __name__ == "__main__":
    main()
