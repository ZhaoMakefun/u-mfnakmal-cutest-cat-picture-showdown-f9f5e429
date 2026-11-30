#!/usr/bin/env python3
"""Cutest Cat Picture Showdown: draw one endearing cat picture as a PNG.

A tiny orange tabby wedged into a cardboard box that is plainly too
small for him, mid-yawn, one paw draped over the rim and a ball of yarn
beside him. Pure Python standard library, no network, no copied pixels:
every pixel is computed here and the PNG bytes are encoded by hand.
"""

import os
import struct
import zlib

WIDTH = 512
HEIGHT = 512

# Warm palette: a sunny kitchen corner in late afternoon light.
CREAM_TOP = (255, 229, 199)
CREAM_BOTTOM = (255, 203, 158)
BOX_BROWN = (198, 143, 86)
BOX_DARK = (172, 116, 62)
BOX_LIGHT = (216, 164, 106)
FUR = (244, 164, 80)
FUR_LIGHT = (255, 221, 178)
FUR_DARK = (213, 118, 38)
PINK = (242, 128, 142)
PINK_DARK = (224, 96, 116)
EYE_DARK = (58, 38, 26)
YARN = (226, 74, 96)
YARN_DARK = (190, 48, 70)
SHADOW = (232, 170, 120)


def make_canvas():
    """A vertical gradient from pale cream to warm peach."""
    pixels = []
    for y in range(HEIGHT):
        t = y / max(1, HEIGHT - 1)
        row = []
        for x in range(WIDTH):
            r = int(CREAM_TOP[0] + (CREAM_BOTTOM[0] - CREAM_TOP[0]) * t)
            g = int(CREAM_TOP[1] + (CREAM_BOTTOM[1] - CREAM_TOP[1]) * t)
            b = int(CREAM_TOP[2] + (CREAM_BOTTOM[2] - CREAM_TOP[2]) * t)
            row.append((r, g, b))
        pixels.append(row)
    return pixels


def put(pixels, x, y, color):
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        pixels[y][x] = color


def blend(color_a, color_b, amount):
    """Mix two colors; amount 0 keeps a, 1 keeps b."""
    return tuple(
        int(a + (b - a) * amount) for a, b in zip(color_a, color_b)
    )


def fill_ellipse(pixels, cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(pixels, x, y, color)


def fill_circle(pixels, cx, cy, radius, color):
    fill_ellipse(pixels, cx, cy, radius, radius, color)


def fill_rect(pixels, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(HEIGHT, y1)):
        for x in range(max(0, x0), min(WIDTH, x1)):
            pixels[y][x] = color


def fill_triangle(pixels, a, b, c, color):
    """Scanline fill of a triangle given as three (x, y) points."""
    xs = [a[0], b[0], c[0]]
    ys = [a[1], b[1], c[1]]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        edges = [(a, b), (b, c), (c, a)]
        for p, q in edges:
            if (p[1] <= y < q[1]) or (q[1] <= y < p[1]):
                t = (y - p[1]) / (q[1] - p[1])
                nodes.append(p[0] + t * (q[0] - p[0]))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                put(pixels, x, y, color)


def draw_line(pixels, x0, y0, x1, y1, color, width=1):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        x = int(x0 + (x1 - x0) * t)
        y = int(y0 + (y1 - y0) * t)
        for dy in range(-(width // 2), width // 2 + 1):
            for dx in range(-(width // 2), width // 2 + 1):
                put(pixels, x + dx, y + dy, color)


def draw_cat(pixels):
    """The tabby: ears, head, stripes, sleepy eyes, nose, paws on the rim."""
    cx, cy = 256, 268  # head centre

    # Soft blobs of afternoon light floating in the background.
    for (lx, ly, lr) in [(72, 96, 14), (448, 78, 11), (428, 168, 8)]:
        fill_circle(pixels, lx, ly, lr, blend(CREAM_TOP, (255, 255, 255), 0.55))

    # Soft floor shadow under the box.
    fill_ellipse(pixels, 256, 468, 168, 22, SHADOW)

    # Cardboard box the cat has claimed (far too small for him).
    fill_rect(pixels, 108, 330, 404, 460, BOX_BROWN)
    fill_rect(pixels, 108, 330, 404, 344, BOX_LIGHT)
    fill_rect(pixels, 108, 330, 122, 460, BOX_DARK)
    fill_rect(pixels, 390, 330, 404, 460, BOX_DARK)
    # Box flaps folded outward.
    fill_triangle(pixels, (108, 330), (66, 306), (108, 356), BOX_LIGHT)
    fill_triangle(pixels, (404, 330), (446, 306), (404, 356), BOX_LIGHT)
    # Tape strip down the front.
    fill_rect(pixels, 248, 344, 264, 460, BOX_LIGHT)

    # Ears, sticking up above the head.
    fill_triangle(pixels, (178, 218), (150, 138), (222, 178), FUR)
    fill_triangle(pixels, (334, 218), (362, 138), (290, 178), FUR)
    fill_triangle(pixels, (182, 200), (166, 156), (208, 182), PINK)
    fill_triangle(pixels, (330, 200), (346, 156), (304, 182), PINK)

    # Head: a big round face squished happily into the box.
    fill_circle(pixels, cx, cy, 96, FUR)
    fill_ellipse(pixels, cx, cy + 42, 58, 38, FUR_LIGHT)

    # Tabby stripes on the forehead.
    for dx in (-34, 0, 34):
        fill_rect(pixels, cx + dx - 5, cy - 88, cx + dx + 5, cy - 58, FUR_DARK)
    fill_rect(pixels, cx - 58, cy - 70, cx - 44, cy - 44, FUR_DARK)
    fill_rect(pixels, cx + 44, cy - 70, cx + 58, cy - 44, FUR_DARK)

    # Sleepy half-closed eyes: dark arcs with a bright sparkle.
    fill_ellipse(pixels, cx - 42, cy - 18, 20, 13, (255, 250, 240))
    fill_ellipse(pixels, cx + 42, cy - 18, 20, 13, (255, 250, 240))
    fill_circle(pixels, cx - 42, cy - 14, 9, EYE_DARK)
    fill_circle(pixels, cx + 42, cy - 14, 9, EYE_DARK)
    fill_circle(pixels, cx - 45, cy - 18, 3, (255, 255, 255))
    fill_circle(pixels, cx + 39, cy - 18, 3, (255, 255, 255))

    # Pink nose and a tiny open mouth, mid-yawn.
    fill_triangle(pixels, (cx - 12, cy + 22), (cx + 12, cy + 22),
                  (cx, cy + 36), PINK_DARK)
    fill_ellipse(pixels, cx, cy + 48, 10, 7, (122, 52, 52))

    # Blush spots on the cheeks.
    fill_ellipse(pixels, cx - 66, cy + 26, 14, 9, blend(FUR, PINK, 0.45))
    fill_ellipse(pixels, cx + 66, cy + 26, 14, 9, blend(FUR, PINK, 0.45))

    # Whiskers fanning out on both cheeks.
    for dy, spread in ((-6, 34), (6, 40), (18, 34)):
        draw_line(pixels, cx - 58, cy + 30 + dy, cx - 128,
                  cy + 6 + dy - spread // 2, (90, 60, 40), 1)
        draw_line(pixels, cx + 58, cy + 30 + dy, cx + 128,
                  cy + 6 + dy - spread // 2, (90, 60, 40), 1)

    # Two front paws draped over the box rim, claws tucked in.
    fill_ellipse(pixels, 196, 344, 30, 18, FUR)
    fill_ellipse(pixels, 316, 344, 30, 18, FUR)
    fill_ellipse(pixels, 196, 350, 22, 10, FUR_LIGHT)
    fill_ellipse(pixels, 316, 350, 22, 10, FUR_LIGHT)
    for dx in (-10, 0, 10):
        draw_line(pixels, 196 + dx, 344, 196 + dx, 358, FUR_DARK, 1)
        draw_line(pixels, 316 + dx, 344, 316 + dx, 358, FUR_DARK, 1)

    # Tail curling out of the box on the right, tip flicked up: a smooth
    # curve sampled in small steps so it reads as one tail, not beads.
    tail_points = []
    for i in range(25):
        t = i / 24
        tx = int(414 + 40 * t - 8 * t * t)
        ty = int(404 - 92 * t)
        tail_points.append((tx, ty))
    for i, (tx, ty) in enumerate(tail_points):
        fill_circle(pixels, tx, ty, max(9, 14 - i // 6), FUR)
    fill_circle(pixels, tail_points[-1][0], tail_points[-1][1], 9, FUR_LIGHT)

    # Ball of yarn by the box, with a loose thread trailing to a paw.
    fill_circle(pixels, 84, 430, 34, YARN)
    for k in range(-2, 3):
        draw_line(pixels, 58, 430 + k * 9, 110, 424 + k * 9, YARN_DARK, 2)
    draw_line(pixels, 110, 424, 180, 380, YARN_DARK, 2)
    fill_circle(pixels, 78, 422, 6, (255, 150, 160))


def write_png(path, pixels):
    """Encode the pixel grid as a true-colour PNG (filter 0 rows)."""
    raw = bytearray()
    for row in pixels:
        raw.append(0)
        for (r, g, b) in row:
            raw.extend((r, g, b))

    def chunk(kind, data):
        block = kind + data
        return (struct.pack(">I", len(data)) + block +
                struct.pack(">I", zlib.crc32(block) & 0xFFFFFFFF))

    png = bytearray(b"\x89PNG\r\n\x1a\n")
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(bytes(png))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    pixels = make_canvas()
    draw_cat(pixels)
    write_png(path, pixels)
    size = os.path.getsize(path)
    assert size <= 1_048_576, f"entry.png too large: {size} bytes"
    print(f"Wrote {path} ({WIDTH}x{HEIGHT}, {size} bytes)")


if __name__ == "__main__":
    main()
