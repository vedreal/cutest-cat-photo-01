#!/usr/bin/env python3
"""Cutest Cat Photo Contest entry.

Pure standard library: draws an adorable sitting ginger kitten and writes
it as a PNG to /output/entry.png (or $OUTPUT_DIR/entry.png).

No third-party imports at all: PNG encoding is done by hand with zlib.
"""

import math
import os
import struct
import zlib

W, H = 800, 800

# ---------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def hline(self, x0, x1, y, c):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        for x in range(x0, x1 + 1):
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def ellipse(self, cx, cy, rx, ry, c):
        """Filled ellipse."""
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            if t < 0:
                continue
            dx = int(rx * math.sqrt(t))
            self.hline(cx - dx, cx + dx, cy + dy, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def ring(self, cx, cy, r0, r1, c):
        for dy in range(-r1, r1 + 1):
            for dx in range(-r1, r1 + 1):
                d = math.hypot(dx, dy)
                if r0 <= d <= r1:
                    self.set(cx + dx, cy + dy, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(steps + 1):
            t = i / steps
            x = int(round(x0 + (x1 - x0) * t))
            y = int(round(y0 + (y1 - y0) * t))
            for ox in range(-thick // 2, thick // 2 + 1):
                for oy in range(-thick // 2, thick // 2 + 1):
                    self.set(x + ox, y + oy, c)

    def poly(self, pts, c):
        """Filled polygon (scanline)."""
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(xs[k]), int(xs[k + 1]), y, c)

    def vgrad(self, top, bottom):
        for y in range(self.h):
            t = y / (self.h - 1)
            c = bytes(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            row = y * self.w * 3
            self.px[row:row + self.w * 3] = c * self.w


# ------------------------------------------------------------------ palette --
CREAM = bytes((255, 243, 224))
PEACH = bytes((255, 214, 165))
GINGER = bytes((245, 166, 38))
GINGER_D = bytes((224, 133, 24))
GINGER_L = bytes((252, 196, 110))
CREAM_FUR = bytes((255, 236, 205))
PINK = bytes((255, 170, 190))
PINK_D = bytes((240, 120, 150))
WHITE = bytes((255, 255, 255))
DARK = bytes((60, 42, 32))
GREEN = bytes((139, 195, 110))
GREEN_D = bytes((110, 170, 88))
SUN = bytes((255, 224, 130))
SKY_TOP = bytes((255, 248, 235))
SKY_BOT = bytes((255, 226, 178))
HEART = bytes((255, 120, 140))


def heart(cv, cx, cy, s, c):
    """Little heart from two circles + triangle."""
    cv.circle(cx - s // 2, cy - s // 4, s // 2, c)
    cv.circle(cx + s // 2, cy - s // 4, s // 2, c)
    cv.poly([(cx - s, cy - s // 4), (cx + s, cy - s // 4),
             (cx, cy + s)], c)


# 5x7 pixel font for the caption (only letters we need).
FONT = {
    'H': ["X...X", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"],
    'I': ["XXXXX", "..X..", "..X..", "..X..", "..X..", "..X..", "XXXXX"],
    'M': ["X...X", "XX.XX", "X.X.X", "X.X.X", "X...X", "X...X", "X...X"],
    'L': ["X....", "X....", "X....", "X....", "X....", "X....", "XXXXX"],
    'O': [".XXX.", "X...X", "X...X", "X...X", "X...X", "X...X", ".XXX."],
    '!': ["..X..", "..X..", "..X..", "..X..", "..X..", ".....", "..X.."],
    "'": ["..X..", "..X..", ".....", ".....", ".....", ".....", "....."],
    ' ': [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def draw_text(cv, text, x0, y0, scale, c):
    x = x0
    for ch in text:
        g = FONT.get(ch.upper(), FONT[' '])
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == 'X':
                    for dy in range(scale):
                        for dx in range(scale):
                            cv.set(x + col * scale + dx,
                                   y0 + r * scale + dy, c)
        x += 6 * scale


# ------------------------------------------------------------------- scene --
def draw():
    cv = Canvas(W, H, CREAM)
    cv.vgrad(SKY_TOP, SKY_BOT)

    # sun with soft glow
    cv.circle(660, 110, 78, bytes((255, 238, 180)))
    cv.circle(660, 110, 58, SUN)

    # floating hearts
    heart(cv, 120, 130, 22, HEART)
    heart(cv, 700, 260, 16, HEART)
    heart(cv, 90, 330, 14, HEART)
    heart(cv, 720, 470, 20, HEART)

    # grassy ground
    cv.ellipse(400, 900, 560, 210, GREEN)
    cv.ellipse(400, 930, 620, 180, GREEN_D)

    # ---- tail: curled on the grass to the cat's left, tip up ----
    # quadratic bezier from behind the body, sweeping out and curling up
    bx0, by0, bx1, by1, bx2, by2 = 320, 720, 165, 745, 155, 600
    for i in range(61):
        t = i / 60.0
        x = int((1 - t) ** 2 * bx0 + 2 * (1 - t) * t * bx1 + t * t * bx2)
        y = int((1 - t) ** 2 * by0 + 2 * (1 - t) * t * by1 + t * t * by2)
        r = int(26 - 10 * t)
        cv.circle(x, y, r, GINGER)
    # cream tail tip
    cv.circle(bx2, by2, 15, CREAM_FUR)
    cv.circle(bx2, by2, 9, PINK)

    # ---- body (sitting kitten) ----
    cv.ellipse(400, 590, 150, 165, GINGER)
    cv.ellipse(400, 640, 105, 105, CREAM_FUR)          # cream belly
    # back stripes: short vertical bars on the shoulders, not dots
    for sx in (315, 400, 485):
        cv.poly([(sx - 11, 468), (sx + 11, 468),
                 (sx + 8, 520), (sx - 8, 520)], GINGER_D)

    # ---- front paws ----
    cv.ellipse(345, 735, 48, 32, GINGER_L)
    cv.ellipse(455, 735, 48, 32, GINGER_L)
    cv.ellipse(345, 738, 34, 20, CREAM_FUR)
    cv.ellipse(455, 738, 34, 20, CREAM_FUR)

    # ---- head ----
    cv.circle(400, 330, 150, GINGER)
    # ears
    cv.poly([(285, 240), (255, 110), (385, 190)], GINGER)
    cv.poly([(515, 240), (545, 110), (415, 190)], GINGER)
    cv.poly([(300, 215), (285, 140), (360, 185)], PINK)
    cv.poly([(500, 215), (515, 140), (440, 185)], PINK)
    # forehead stripes
    for dx in (-45, 0, 45):
        cv.poly([(400 + dx - 12, 195), (400 + dx + 12, 195),
                 (400 + dx + 6, 245), (400 + dx - 6, 245)], GINGER_D)

    # little pink bow on the right ear
    cv.poly([(500, 165), (545, 140), (545, 190)], PINK_D)
    cv.poly([(500, 165), (455, 140), (455, 190)], PINK_D)
    cv.circle(500, 165, 12, PINK)

    # ---- eyes: huge, round, sparkling ----
    for ex in (315, 485):
        cv.circle(ex, 320, 46, WHITE)
        cv.circle(ex, 322, 30, DARK)
        cv.circle(ex - 10, 310, 11, WHITE)   # sparkle
        cv.circle(ex + 8, 334, 5, WHITE)
    # eyelashes
    for ex in (315, 485):
        cv.line(ex - 30, 282, ex - 44, 262, DARK, 3)
        cv.line(ex, 276, ex, 254, DARK, 3)
        cv.line(ex + 30, 282, ex + 44, 262, DARK, 3)

    # blush
    cv.circle(268, 400, 26, PINK)
    cv.circle(532, 400, 26, PINK)

    # nose + mouth
    cv.poly([(388, 372), (412, 372), (400, 388)], PINK_D)
    cv.line(400, 388, 400, 402, DARK, 3)
    cv.line(400, 402, 378, 414, DARK, 3)
    cv.line(400, 402, 422, 414, DARK, 3)

    # whiskers
    for wy, tilt in [(385, -14), (400, 0), (415, 14)]:
        cv.line(300, wy, 200, wy + tilt, DARK, 2)
        cv.line(500, wy, 600, wy + tilt, DARK, 2)

    # caption
    draw_text(cv, "HI! I'M MILO", 235, 762, 4, DARK)
    return cv


# --------------------------------------------------------------------- png ---
def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = os.path.join(os.environ.get("OUTPUT_DIR", "/output"), "entry.png")
    size = write_png(draw(), out)
    print("wrote", out, size, "bytes")


if __name__ == "__main__":
    main()
