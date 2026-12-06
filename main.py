#!/usr/bin/env python3
"""Draw the Cutest Puppy entry.

Draws an adorable golden puppy portrait (1024x1024 PNG) with pure Python
stdlib only -- no network, no assets, no third-party libraries, so the
program runs identically in the grading sandbox. Floppy brown ears, one
eye patch, huge dark eyes, a little pink tongue, a red polka-dot bandana,
sitting on green grass under a soft blue sky. Deterministic output.

Usage: python3 main.py [output_path]   (default: /output/entry.png)
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def blend(self, x, y, color, cov):
        if cov <= 0.0:
            return
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        if cov >= 1.0:
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]
        else:
            a = cov
            self.px[i] = int(color[0] * a + self.px[i] * (1.0 - a) + 0.5)
            self.px[i + 1] = int(color[1] * a + self.px[i + 1] * (1.0 - a) + 0.5)
            self.px[i + 2] = int(color[2] * a + self.px[i + 2] * (1.0 - a) + 0.5)


def circle(cv, cx, cy, r, color, alpha=1.0):
    x0 = max(0, int(cx - r - 2))
    x1 = min(cv.w - 1, int(cx + r + 2))
    y0 = max(0, int(cy - r - 2))
    y1 = min(cv.h - 1, int(cy + r + 2))
    r_in = r - 0.5
    r_out = r + 0.5
    r_in2 = r_in * r_in
    r_out2 = r_out * r_out
    for y in range(y0, y1 + 1):
        dy = y - cy
        for x in range(x0, x1 + 1):
            dx = x - cx
            d2 = dx * dx + dy * dy
            if d2 <= r_in2:
                cv.blend(x, y, color, alpha)
            elif d2 < r_out2:
                d = math.sqrt(d2) - r
                cv.blend(x, y, color, clamp(0.5 - d) * alpha)


def ellipse(cv, cx, cy, rx, ry, color, alpha=1.0):
    x0 = max(0, int(cx - rx - 2))
    x1 = min(cv.w - 1, int(cx + rx + 2))
    y0 = max(0, int(cy - ry - 2))
    y1 = min(cv.h - 1, int(cy + ry + 2))
    m = min(rx, ry)
    for y in range(y0, y1 + 1):
        ny = (y - cy) / ry
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            q = math.sqrt(nx * nx + ny * ny)
            d = (q - 1.0) * m
            cov = clamp(0.5 - d) * alpha
            if cov > 0.0:
                cv.blend(x, y, color, cov)


def triangle(cv, p1, p2, p3, color, alpha=1.0):
    x0 = max(0, int(min(p1[0], p2[0], p3[0]) - 2))
    x1 = min(cv.w - 1, int(max(p1[0], p2[0], p3[0]) + 2))
    y0 = max(0, int(min(p1[1], p2[1], p3[1]) - 2))
    y1 = min(cv.h - 1, int(max(p1[1], p2[1], p3[1]) + 2))
    # signed area; inside points have crosses of the same sign as area2,
    # so the inside distance is -cross when area2 > 0.
    area2 = (p2[0] - p1[0]) * (p3[1] - p1[1]) - (p2[1] - p1[1]) * (p3[0] - p1[0])
    sign = -1.0 if area2 > 0 else 1.0
    edges = ((p1, p2), (p2, p3), (p3, p1))
    lens = []
    for a, b in edges:
        lens.append(math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = -1e9
            for (a, b), ln in zip(edges, lens):
                s = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / ln
                s *= sign
                if s > d:
                    d = s
            cov = clamp(0.5 - d) * alpha
            if cov > 0.0:
                cv.blend(x, y, color, cov)


def seg(cv, x1, y1, x2, y2, w, color, alpha=1.0):
    """Thick line segment with round caps."""
    r = w / 2.0
    x0 = max(0, int(min(x1, x2) - r - 2))
    x1i = min(cv.w - 1, int(max(x1, x2) + r + 2))
    y0 = max(0, int(min(y1, y2) - r - 2))
    y1i = min(cv.h - 1, int(max(y1, y2) + r + 2))
    dx = x2 - x1
    dy = y2 - y1
    L2 = dx * dx + dy * dy or 1.0
    for y in range(y0, y1i + 1):
        for x in range(x0, x1i + 1):
            t = ((x - x1) * dx + (y - y1) * dy) / L2
            t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
            px = x1 + t * dx
            py = y1 + t * dy
            d = math.hypot(x - px, y - py) - r
            cov = clamp(0.5 - d) * alpha
            if cov > 0.0:
                cv.blend(x, y, color, cov)


def polyline(cv, pts, w, color, alpha=1.0):
    for a, b in zip(pts, pts[1:]):
        seg(cv, a[0], a[1], b[0], b[1], w, color, alpha)


# ---- palette -------------------------------------------------------------
GOLD = (239, 191, 114)
GOLD_DARK = (222, 168, 84)
BROWN_EAR = (176, 122, 62)
BROWN_EAR_IN = (196, 146, 86)
CREAM = (255, 243, 220)
WHITE = (255, 252, 246)
NOSE = (60, 35, 25)
EYE = (58, 36, 21)
TONGUE = (245, 168, 184)
BANDANA = (217, 79, 79)
BLUSH = (255, 150, 150)
GRASS = (168, 217, 138)
GRASS_DARK = (140, 196, 110)


def draw():
    cv = Canvas(W, H)
    # Soft blue sky gradient.
    top = (178, 222, 245)
    bot = (232, 246, 253)
    for y in range(H):
        t = y / (H - 1)
        r = int(top[0] + (bot[0] - top[0]) * t + 0.5)
        g = int(top[1] + (bot[1] - top[1]) * t + 0.5)
        b = int(top[2] + (bot[2] - top[2]) * t + 0.5)
        base = y * W * 3
        for x in range(W):
            i = base + x * 3
            cv.px[i] = r
            cv.px[i + 1] = g
            cv.px[i + 2] = b
    # Sun + clouds.
    circle(cv, 878, 128, 110, (255, 244, 190), 0.5)
    circle(cv, 878, 128, 62, (255, 240, 170), 0.9)
    for (x, y, rx, ry) in [(200, 150, 90, 34), (250, 168, 70, 28),
                           (700, 120, 80, 30), (120, 320, 70, 26)]:
        ellipse(cv, x, y, rx, ry, WHITE, 0.85)
    # Grass hill.
    ellipse(cv, 512, 1160, 760, 240, GRASS)
    ellipse(cv, 512, 1160, 760, 240, GRASS)
    # Ground shadow under the puppy.
    ellipse(cv, 512, 918, 330, 48, (90, 120, 60), 0.18)

    # Body.
    ellipse(cv, 512, 800, 242, 185, GOLD)
    # Cream chest.
    ellipse(cv, 512, 835, 142, 118, CREAM)

    # Floppy ears, drooping beside the head.
    ellipse(cv, 318, 400, 78, 138, BROWN_EAR)
    ellipse(cv, 706, 400, 78, 138, BROWN_EAR)
    ellipse(cv, 330, 415, 48, 95, BROWN_EAR_IN)
    ellipse(cv, 694, 415, 48, 95, BROWN_EAR_IN)

    # Head.
    circle(cv, 512, 440, 220, GOLD)
    # Forehead blaze.
    ellipse(cv, 512, 335, 56, 92, CREAM)
    # Brown patch over the right eye.
    ellipse(cv, 606, 408, 88, 96, BROWN_EAR)

    # Eyes: huge dark eyes with bright highlights.
    for ex in (425, 599):
        circle(cv, ex, 430, 56, EYE)
        circle(cv, ex, 430, 27, (20, 12, 8))
        circle(cv, ex - 17, 411, 16, WHITE)
        circle(cv, ex + 14, 447, 7, WHITE, 0.9)

    # Muzzle.
    ellipse(cv, 512, 548, 116, 72, CREAM)
    # Blush.
    ellipse(cv, 366, 525, 36, 21, BLUSH, 0.45)
    ellipse(cv, 658, 525, 36, 21, BLUSH, 0.45)

    # Big dark nose.
    ellipse(cv, 512, 508, 44, 30, NOSE)
    circle(cv, 498, 498, 10, (255, 255, 255), 0.35)
    # Smile + little pink tongue sticking out.
    polyline(cv, [(512, 540), (490, 558), (468, 545)], 7, (120, 80, 55), 0.9)
    polyline(cv, [(512, 540), (534, 558), (556, 545)], 7, (120, 80, 55), 0.9)
    ellipse(cv, 512, 578, 26, 30, TONGUE)
    seg(cv, 512, 560, 512, 596, 4, (210, 120, 140), 0.8)

    # Red polka-dot bandana at the neck.
    triangle(cv, (408, 648), (616, 648), (512, 748), BANDANA)
    for (x, y) in [(470, 672), (540, 672), (512, 700), (488, 712), (536, 712)]:
        circle(cv, x, y, 9, WHITE, 0.9)

    # Oversized front paws.
    ellipse(cv, 428, 942, 80, 54, CREAM)
    ellipse(cv, 596, 942, 80, 54, CREAM)
    for px in (406, 448, 574, 616):
        seg(cv, px, 916, px, 952, 5, (215, 175, 135), 0.8)

    # Butterfly near the right ear.
    ellipse(cv, 758, 260, 30, 38, (255, 190, 210), 0.9)
    ellipse(cv, 812, 260, 30, 38, (255, 190, 210), 0.9)
    ellipse(cv, 762, 296, 20, 24, (255, 150, 180), 0.9)
    ellipse(cv, 808, 296, 20, 24, (255, 150, 180), 0.9)
    seg(cv, 785, 248, 785, 314, 7, (90, 60, 50), 0.9)

    # Grass blades + tiny flowers.
    for (x, y, h) in [(180, 990, 42), (240, 1000, 34), (830, 985, 40),
                      (880, 1000, 32), (120, 950, 30), (930, 940, 30)]:
        triangle(cv, (x - 12, y), (x + 12, y), (x, y - h), GRASS_DARK)
    for (x, y, c) in [(300, 985, (255, 150, 170)), (720, 990, (255, 220, 120)),
                      (180, 930, (200, 170, 255))]:
        for (dx, dy) in [(0, -12), (11, -4), (7, 10), (-7, 10), (-11, -4)]:
            circle(cv, x + dx, y + dy, 8, c)
        circle(cv, x, y, 7, (255, 230, 90))

    return cv


def write_png(path, w, h, px):
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    cv = draw()
    size = write_png(out, W, H, cv.px)
    print(f"wrote {out} ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
