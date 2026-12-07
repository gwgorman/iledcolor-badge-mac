#!/usr/bin/env python3
"""Render the SrIT networking badge without changing the NASA keeper.

The logo is a native pixel adaptation of the SrIT roof/window/SrIT artwork,
not a new brand mark. No BLE or external image libraries are required.
"""
import argparse
import json
from pathlib import Path
import struct
import zlib
from render import blank, dot, rows, tall_text


def logo():
    f = blank()
    # Roofline and four-pane window, simplified to the physical 12-pixel height.
    for x in range(5, 43):
        y = round(abs(x - 23.5) * 3 / 18.5)
        dot(f, x, y)
    for x, y in [(23, 2), (25, 2), (23, 4), (25, 4)]:
        dot(f, x, y)
    glyphs = [
        (8, 5, ['011111', '110000', '110000', '011110', '000011', '000011', '111110']),
        (16, 7, ['11110', '00011', '11110', '11010', '11001']),
        (24, 5, ['11'] * 7),
        (29, 5, ['1111111', '0011100', '0011100', '0011100', '0011100', '0011100', '0011100']),
    ]
    for x, y, glyph in glyphs:
        for yy, row in enumerate(glyph):
            for xx, value in enumerate(row):
                if value == '1':
                    dot(f, x + xx, y + yy)
    return f


def png(path, frames, scale=12):
    """Write a dependency-free PNG contact sheet for inspection."""
    width, height = 48 * scale, len(frames) * 14 * scale
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        panel, yy = divmod(y // scale, 14)
        for x in range(width):
            on = yy < 12 and frames[panel][yy][x // scale]
            raw.extend((235, 244, 255) if on else (12, 18, 28))
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--preview', type=Path)
    a = p.parse_args()
    brand, name = logo(), tall_text('Greg', wide=True)
    frames = [rows(brand)] * 40 + [rows(name)] * 60
    assert len(frames) == 100
    assert all(len(f) == 12 and all(len(r) == 48 and set(r) <= {'0', '1'} for r in f) for f in frames)
    a.out.write_text(json.dumps(dict(width=48, height=12, frameMs=100, packing='column16', frames=frames)))
    if a.preview:
        png(a.preview, [brand, name])
    print(f'Wrote {a.out}: SrIT (4s) → Greg (6s), stationary pages; requested 10s loop.')


if __name__ == '__main__':
    main()
