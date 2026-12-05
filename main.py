#!/usr/bin/env python3
"""Draw the Cutest Puppy — a code-drawn puppy portrait.

Pure Python 3 standard library only (zlib + struct for the PNG writer).
No network, no files read, writes exactly one file: /output/entry.png.

The picture: a golden-cream puppy sitting front-on against a warm
peachy sky, huge glossy eyes with sparkles, floppy ears, a tan eye
patch, rosy cheeks, a little red collar with a gold tag, tiny paws
and a bone. Everything is drawn with code — ellipses, polygons,
gradients and soft blends.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- canvas
# Flat RGB bytearray; helpers below draw with smooth (anti-aliased) edges.


def _clip(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class Canvas:
    def __init__(self, w, h, rgb):
        self.w, self.h = w, h
        self.px = bytearray(rgb * (w * h))

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def blend(self, x, y, rgb, a):
        """Blend one pixel with coverage/alpha a in [0, 1]."""
        if a <= 0.0 or x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = self._idx(x, y)
        if a >= 1.0:
            self.px[i] = rgb[0]
            self.px[i + 1] = rgb[1]
            self.px[i + 2] = rgb[2]
            return
        b = self.px
        b[i] = int(b[i] + (rgb[0] - b[i]) * a)
        b[i + 1] = int(b[i + 1] + (rgb[1] - b[i + 1]) * a)
        b[i + 2] = int(b[i + 2] + (rgb[2] - b[i + 2]) * a)

    def hline(self, x0, x1, y, rgb):
        """Solid horizontal span, clipped."""
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(math.ceil(x0)))
        x1 = min(self.w - 1, int(math.floor(x1)))
        if x1 < x0:
            return
        base = (y * self.w + x0) * 3
        span = bytes(rgb) * (x1 - x0 + 1)
        self.px[base:base + len(span)] = span

    def ellipse(self, cx, cy, rx, ry, rgb, a=1.0):
        """Filled ellipse with smooth edges (per-row edge coverage)."""
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            t = (y - cy) / ry
            if abs(t) > 1.0:
                continue
            dx = rx * math.sqrt(max(0.0, 1.0 - t * t))
            if a < 1.0:
                # translucent: blend the whole chord pixel by pixel
                x0 = int(math.ceil(cx - dx))
                x1 = int(math.floor(cx + dx))
                for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                    self.blend(x, y, rgb, a)
                continue
            # solid: interior span plus one blended pixel at each edge
            self.hline(cx - dx + 0.6, cx + dx - 0.6, y, rgb)
            for sx, edge in ((int(math.floor(cx - dx)), cx - dx),
                             (int(math.ceil(cx + dx)), cx + dx)):
                if 0 <= sx < self.w:
                    d = abs((sx + 0.5) - edge)
                    self.blend(sx, y, rgb, _clip(1.5 - d, 0.0, 1.0))

    def circle(self, cx, cy, r, rgb, a=1.0):
        self.ellipse(cx, cy, r, r, rgb, a)

    def polygon(self, pts, rgb):
        """Scanline fill of a simple polygon (list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                    t = (yc - y1p) / (y2p - y1p)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(xs[k], xs[k + 1], y, rgb)

    def rotated_ellipse(self, cx, cy, rx, ry, deg, rgb, a=1.0):
        """Rotated ellipse via a 72-gon."""
        th = math.radians(deg)
        c, s = math.cos(th), math.sin(th)
        pts = []
        for i in range(72):
            a0 = 2.0 * math.pi * i / 72.0
            px, py = rx * math.cos(a0), ry * math.sin(a0)
            pts.append((cx + px * c - py * s, cy + px * s + py * c))
        self.polygon(pts, rgb)

    def thick_line(self, x0, y0, x1, y1, width, rgb):
        """Round-capped thick line drawn as circles along the segment."""
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist / (width * 0.35)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                        width / 2.0, rgb)

    def curve(self, pts, width, rgb):
        """Polyline through pts with round joints."""
        for a, b in zip(pts, pts[1:]):
            self.thick_line(a[0], a[1], b[0], b[1], width, rgb)

    def heart(self, cx, cy, s, rgb):
        """Small heart from two circles and a triangle."""
        self.circle(cx - s * 0.42, cy - s * 0.18, s * 0.52, rgb)
        self.circle(cx + s * 0.42, cy - s * 0.18, s * 0.52, rgb)
        self.polygon([(cx - s * 0.92, cy - s * 0.05),
                      (cx + s * 0.92, cy - s * 0.05),
                      (cx, cy + s * 0.95)], rgb)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- palette
CREAM = (255, 244, 224)      # puppy fur, light
CREAM_D = (250, 228, 196)    # fur shading
TAN = (233, 183, 128)        # eye patch tan
BROWN = (146, 94, 52)        # floppy ears
BROWN_D = (122, 76, 40)      # ear shading
DARK = (58, 38, 28)          # eyes / nose / mouth
PINK = (255, 158, 178)       # cheeks / tongue
PINK_D = (244, 120, 145)
RED = (214, 69, 65)          # collar
GOLD = (245, 190, 80)        # tag
WHITE = (255, 255, 255)

BG_TOP = (255, 226, 196)
BG_BOT = (255, 196, 168)
GLOW = (255, 240, 214)


def main():
    c = Canvas(W, H, BG_TOP)

    # ---- warm vertical gradient background
    for y in range(H):
        t = y / (H - 1)
        c.hline(0, W - 1, y, lerp(BG_TOP, BG_BOT, t))

    # ---- soft glow behind the puppy
    for i in range(7):
        r = 470 - i * 40
        a = 0.09 + i * 0.014
        c.circle(512, 470, r, GLOW, a)

    # ---- faint polka dots
    dot = (255, 214, 178)
    for (x, y, r) in [(110, 130, 26), (920, 150, 30), (90, 700, 24),
                      (940, 760, 26), (180, 900, 20), (860, 910, 22),
                      (130, 400, 16), (900, 420, 16)]:
        c.circle(x, y, r, dot, 0.55)

    # ---- ground shadow
    c.ellipse(512, 908, 340, 42, (226, 158, 120), 0.45)

    # ---- tail (wagging, right side, behind body)
    c.curve([(742, 800), (800, 760), (838, 700), (852, 640)], 46, TAN)
    c.circle(852, 640, 34, CREAM)

    # ---- body: sitting puppy, big rounded torso
    c.ellipse(512, 730, 245, 185, CREAM)
    c.ellipse(512, 760, 175, 130, (255, 250, 236))  # belly patch

    # ---- back paws peeking at the sides of the body
    c.ellipse(300, 860, 78, 46, CREAM_D)
    c.ellipse(724, 860, 78, 46, CREAM_D)

    # ---- ears: big floppy ears behind the head
    c.rotated_ellipse(298, 350, 92, 185, 24, BROWN)
    c.rotated_ellipse(726, 350, 92, 185, -24, BROWN)
    c.rotated_ellipse(318, 372, 52, 128, 24, BROWN_D)
    c.rotated_ellipse(706, 372, 52, 128, -24, BROWN_D)

    # ---- head: big round face
    c.circle(512, 420, 232, CREAM)
    # soft shading at the bottom of the face
    c.ellipse(512, 560, 190, 80, CREAM_D, 0.5)

    # ---- tan patch wrapped around the left eye (asymmetric charm)
    c.ellipse(420, 388, 102, 108, TAN, 0.92)
    # small tan spot on the forehead, right side
    c.ellipse(640, 268, 46, 30, TAN, 0.85)

    # ---- eyes: huge, round, glossy
    for ex in (420, 604):
        c.circle(ex, 392, 48, DARK)
        c.circle(ex - 16, 374, 16, WHITE)   # big sparkle
        c.circle(ex + 17, 408, 7, WHITE)    # small sparkle
        # gentle lower lid line
        c.thick_line(ex - 30, 442, ex + 30, 442, 5, (222, 190, 150))

    # ---- tiny happy eyebrows
    c.curve([(388, 322), (420, 312), (452, 322)], 6, BROWN)
    c.curve([(572, 322), (604, 312), (636, 322)], 6, BROWN)

    # ---- rosy cheeks
    c.circle(352, 500, 44, PINK, 0.55)
    c.circle(672, 500, 44, PINK, 0.55)

    # ---- muzzle
    c.ellipse(512, 508, 96, 58, (255, 250, 236))

    # ---- nose: small dark rounded triangle with shine
    c.polygon([(482, 476), (542, 476), (512, 512)], DARK)
    c.circle(512, 482, 13, DARK)
    c.circle(502, 480, 5, WHITE)

    # ---- tongue peeking out below the mouth
    c.ellipse(512, 566, 34, 30, PINK_D)
    c.ellipse(512, 558, 34, 26, PINK)
    c.thick_line(512, 548, 512, 574, 4, PINK_D)

    # ---- mouth: a soft wide "w" curve, drawn over the tongue's top
    c.curve([(512, 512), (490, 532), (466, 530), (446, 510)], 7, DARK)
    c.curve([(512, 512), (534, 532), (558, 530), (578, 510)], 7, DARK)

    # ---- whisker dots on the muzzle
    for (x, y) in [(452, 496), (466, 512), (572, 496), (558, 512)]:
        c.circle(x, y, 4, (214, 178, 140))

    # ---- collar: red band + gold tag
    c.ellipse(512, 636, 200, 34, RED)
    c.circle(512, 668, 26, GOLD)
    c.circle(512, 668, 20, (252, 205, 105))
    c.heart(512, 670, 11, RED)

    # ---- front paws, resting forward, with toe lines
    for px in (428, 596):
        c.ellipse(px, 858, 76, 48, CREAM)
        c.thick_line(px - 22, 836, px - 22, 872, 4, (222, 190, 150))
        c.thick_line(px + 22, 836, px + 22, 872, 4, (222, 190, 150))

    # ---- floating hearts around the puppy
    c.heart(168, 250, 26, PINK)
    c.heart(856, 268, 22, PINK)
    c.heart(880, 560, 16, PINK_D)
    c.heart(140, 580, 15, PINK_D)

    # ---- tiny bone beside the paws, fully visible
    c.rotated_ellipse(768, 930, 52, 15, -18, (255, 250, 236))
    for (bx, by) in [(722, 916), (722, 944), (814, 906), (814, 934)]:
        c.circle(bx, by, 13, (255, 250, 236))

    write_png(c, "/output/entry.png")


# ---------------------------------------------------------------- PNG writer
def write_png(c, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)  # filter: none
        raw += c.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
