"""Builds the web version: index.html, the home-screen icons and the web manifest.

Run from the repository root:  python make_web.py
"""
import json
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).parent

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="theme-color" content="#16241a">
<meta name="mobile-web-app-capable" content="yes">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-192.png">
<style>:root{padding:env(safe-area-inset-top,0px) 0 env(safe-area-inset-bottom,0px)}body{margin:0}[hidden]{display:none!important}</style>
</head>
<body>
"""

# Icon shapes on a 108-unit grid: (color, polygon points) or (color, (cx, cy, r)).
SHAPES = [
    ((0xE2, 0x70, 0x2A), [(24, 20), (48, 44), (24, 58)]),
    ((0xE2, 0x70, 0x2A), [(84, 20), (60, 44), (84, 58)]),
    ((0x3A, 0x24, 0x18), [(24, 20), (33, 29), (24, 34)]),
    ((0x3A, 0x24, 0x18), [(84, 20), (75, 29), (84, 34)]),
    ((0xE2, 0x70, 0x2A), [(54, 32), (88, 54), (54, 92), (20, 54)]),
    ((0xF6, 0xEF, 0xE2), [(20, 54), (54, 92), (42, 62)]),
    ((0xF6, 0xEF, 0xE2), [(88, 54), (54, 92), (66, 62)]),
    ((0x17, 0x11, 0x0D), (54, 87, 5)),
    ((0x17, 0x11, 0x0D), (43, 57, 3)),
    ((0x17, 0x11, 0x0D), (65, 57, 3)),
]
BG = (0x2C, 0x5A, 0x33)


def inside(shape, x, y):
    if isinstance(shape, tuple):
        cx, cy, r = shape
        return (x - cx) ** 2 + (y - cy) ** 2 <= r * r
    hit = False
    j = len(shape) - 1
    for i in range(len(shape)):
        xi, yi = shape[i]
        xj, yj = shape[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


def color_at(x, y):
    c = BG
    for col, shape in SHAPES:
        if inside(shape, x, y):
            c = col
    return c


def icon(size):
    k = 108 / size
    rows = bytearray()
    for py in range(size):
        rows.append(0)
        for px in range(size):
            r = g = b = 0
            for ox, oy in ((0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)):
                c = color_at((px + ox) * k, (py + oy) * k)
                r += c[0]; g += c[1]; b += c[2]
            rows += bytes((r // 4, g // 4, b // 4))

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9))
            + chunk(b"IEND", b""))


def main():
    game = (ROOT / "russet-hollow.html").read_text(encoding="utf-8")
    (ROOT / "index.html").write_text(HEAD + game + "\n</body>\n</html>\n", encoding="utf-8", newline="\n")
    for size in (192, 512):
        (ROOT / f"icon-{size}.png").write_bytes(icon(size))
    manifest = {
        "name": "Russet Hollow",
        "short_name": "Russet Hollow",
        "description": "A fox life simulator.",
        "start_url": "./",
        "scope": "./",
        "display": "fullscreen",
        "background_color": "#16241a",
        "theme_color": "#16241a",
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    (ROOT / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")


if __name__ == "__main__":
    main()
