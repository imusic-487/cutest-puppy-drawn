#!/usr/bin/env python3
"""Draw the Cutest Puppy - a hand-drawn cartoon puppy, 1024x1024 PNG.

Stdlib only (struct, zlib, math, os). No network, no PIL, no randomness:
the same bytes are produced on every run. A tiny raster canvas with
antialiased ellipse fills, polygon fills and arc strokes draws one big,
centered puppy face with huge glossy eyes, floppy brown ears, blush
cheeks, tiny paws and a floating red heart, on a warm pastel background.
"""

import math
import os
import struct
import zlib

W = H = 1024


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def _blend(self, x, y, r, g, b, a):
        """Blend colour (r,g,b) over pixel (x,y) with coverage/alpha a (0..1)."""
        if a <= 0.0 or x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        if a >= 1.0:
            self.px[i] = r
            self.px[i + 1] = g
            self.px[i + 2] = b
            return
        ia = 1.0 - a
        self.px[i] = int(r * a + self.px[i] * ia + 0.5)
        self.px[i + 1] = int(g * a + self.px[i + 1] * ia + 0.5)
        self.px[i + 2] = int(b * a + self.px[i + 2] * ia + 0.5)

    def hline(self, y, x0f, x1f, color, alpha=1.0):
        """Fill a horizontal span [x0f, x1f] on row y, antialiased edges."""
        if y < 0 or y >= self.h or x1f < 0 or x0f >= self.w:
            return
        r, g, b = color
        x0f = max(x0f, 0.0)
        x1f = min(x1f, float(self.w - 1))
        if x1f < x0f:
            return
        xl = int(math.floor(x0f))
        xr = int(math.floor(x1f))
        if xl == xr:
            self._blend(xl, y, r, g, b, alpha * (x1f - x0f))
            return
        # left edge pixel: covered from x0f to xl+1
        self._blend(xl, y, r, g, b, alpha * (xl + 1 - x0f))
        # right edge pixel: covered from xr to x1f
        self._blend(xr, y, r, g, b, alpha * (x1f - xr))
        # interior: solid run
        if xr - xl > 1:
            i0 = (y * self.w + xl + 1) * 3
            i1 = (y * self.w + xr) * 3
            if alpha >= 1.0:
                row = bytes((r, g, b)) * (xr - xl - 1)
                self.px[i0:i1] = row
            else:
                for x in range(xl + 1, xr):
                    self._blend(x, y, r, g, b, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0, rot_deg=0.0):
        """Filled ellipse, optionally rotated (degrees, clockwise)."""
        th = math.radians(rot_deg)
        c, s = math.cos(th), math.sin(th)
        # Quadratic in dx for a given dy: A dx^2 + B dx + C = 0
        A = (c * c) / (rx * rx) + (s * s) / (ry * ry)
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            u = y + 0.5 - cy
            B = 2.0 * u * c * s * (1.0 / (rx * rx) - 1.0 / (ry * ry))
            C = (u * u) * ((s * s) / (rx * rx) + (c * c) / (ry * ry)) - 1.0
            disc = B * B - 4.0 * A * C
            if disc < 0.0:
                continue
            sq = math.sqrt(disc)
            dx1 = (-B - sq) / (2.0 * A)
            dx2 = (-B + sq) / (2.0 * A)
            self.hline(y, cx + dx1, cx + dx2, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def polygon(self, pts, color, alpha=1.0):
        """Filled polygon (no antialiasing; used for small details)."""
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
                self.hline(y, xs[k], xs[k + 1], color, alpha)

    def dot(self, cx, cy, r, color, alpha=1.0):
        self.circle(cx, cy, r, color, alpha)

    def arc(self, cx, cy, r, a0_deg, a1_deg, color, thick, alpha=1.0):
        """Stroke an arc by stamping small filled circles along it."""
        a0 = math.radians(a0_deg)
        a1 = math.radians(a1_deg)
        steps = max(8, int(abs(a1 - a0) * r / 3.0))
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            x = cx + r * math.cos(a)
            y = cy + r * math.sin(a)
            self.circle(x, y, thick / 2.0, color, alpha)

    def heart(self, cx, cy, size, color, alpha=1.0):
        """A simple heart: two circles + a downward triangle."""
        s = size
        self.circle(cx - 0.45 * s, cy - 0.25 * s, 0.52 * s, color, alpha)
        self.circle(cx + 0.45 * s, cy - 0.25 * s, 0.52 * s, color, alpha)
        self.polygon(
            [
                (cx - 0.95 * s, cy - 0.15 * s),
                (cx + 0.95 * s, cy - 0.15 * s),
                (cx, cy + 0.95 * s),
            ],
            color,
            alpha,
        )


# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 233, 214)      # soft peach
CREAM_BOT = (255, 247, 232)      # warm cream
DOT = (255, 214, 178)            # decorative dots
FUR = (247, 200, 115)            # golden fur
FUR_LIGHT = (255, 243, 220)      # light muzzle / belly
FUR_DARK = (224, 164, 82)        # fur shading
EAR = (166, 102, 58)             # warm brown ears
EAR_IN = (214, 158, 102)          # inner ear
BROWN = (74, 44, 26)             # nose / outlines
EYE_DARK = (43, 26, 18)          # pupils
IRIS = (122, 74, 33)             # amber iris ring
BLUSH = (255, 179, 193)          # pink cheeks
TONGUE = (255, 143, 163)         # pink tongue
HEART = (230, 57, 70)            # red heart accent
WHITE = (255, 255, 255)
SHADOW = (120, 70, 40)


# ---------------------------------------------------------------- drawing
def draw():
    cv = Canvas(W, H)

    # --- background: vertical gradient, warm peach -> cream
    for y in range(H):
        t = y / (H - 1)
        r = int(CREAM_TOP[0] + (CREAM_BOT[0] - CREAM_TOP[0]) * t + 0.5)
        g = int(CREAM_TOP[1] + (CREAM_BOT[1] - CREAM_TOP[1]) * t + 0.5)
        b = int(CREAM_TOP[2] + (CREAM_BOT[2] - CREAM_TOP[2]) * t + 0.5)
        i0 = y * W * 3
        cv.px[i0:i0 + W * 3] = bytes((r, g, b)) * W

    # soft decorative dots, low contrast
    for (x, y, r) in [
        (120, 130, 34), (905, 120, 26), (150, 850, 30), (880, 860, 36),
        (80, 480, 20), (950, 500, 22), (300, 90, 16), (700, 80, 18),
    ]:
        cv.circle(x, y, r, DOT, 0.55)

    # --- ground shadow
    cv.ellipse(512, 992, 360, 46, SHADOW, 0.12)

    # --- body (behind head)
    cv.ellipse(512, 862, 228, 128, FUR)
    cv.ellipse(512, 878, 182, 96, FUR_LIGHT)   # cream belly

    # --- floppy ears (behind head)
    cv.ellipse(300, 430, 105, 205, EAR, rot_deg=18)
    cv.ellipse(724, 430, 105, 205, EAR, rot_deg=-18)
    cv.ellipse(312, 445, 62, 150, EAR_IN, rot_deg=18)
    cv.ellipse(712, 445, 62, 150, EAR_IN, rot_deg=-18)

    # --- head
    cv.circle(512, 470, 252, FUR)
    # top tuft of hair
    cv.ellipse(470, 232, 42, 26, FUR_DARK, rot_deg=-18)
    cv.ellipse(512, 222, 42, 28, FUR_DARK)
    cv.ellipse(554, 232, 42, 26, FUR_DARK, rot_deg=18)
    # cheek fur shading at head sides
    cv.ellipse(300, 560, 60, 90, FUR_DARK, 0.35, rot_deg=15)
    cv.ellipse(724, 560, 60, 90, FUR_DARK, 0.35, rot_deg=-15)

    # --- muzzle
    cv.ellipse(462, 566, 82, 64, FUR_LIGHT)
    cv.ellipse(562, 566, 82, 64, FUR_LIGHT)

    # --- eyes: huge, glossy, amber iris + dark pupil + highlights
    for ex in (398, 626):
        cv.circle(ex, 424, 79, IRIS)
        cv.circle(ex, 424, 62, EYE_DARK)
        cv.circle(ex - 24, 396, 26, WHITE)
        cv.circle(ex + 22, 450, 12, WHITE, 0.9)
    # eyebrows
    cv.arc(398, 424, 102, 205, 335, FUR_DARK, 12)
    cv.arc(626, 424, 102, 205, 335, FUR_DARK, 12)

    # --- blush cheeks
    cv.ellipse(330, 540, 52, 30, BLUSH, 0.75, rot_deg=-12)
    cv.ellipse(694, 540, 52, 30, BLUSH, 0.75, rot_deg=12)

    # --- nose: bigger, rounded dark triangle with a shine
    cv.polygon([(512, 492), (470, 544), (554, 544)], BROWN)
    cv.circle(512, 522, 18, BROWN)
    cv.ellipse(494, 510, 13, 8, WHITE, 0.85, rot_deg=-20)

    # --- mouth: two curves down from the nose, little tongue peeking out
    cv.arc(478, 550, 34, 20, 160, BROWN, 8)
    cv.arc(546, 550, 34, 20, 160, BROWN, 8)
    cv.ellipse(512, 604, 26, 17, TONGUE)
    cv.polygon([(488, 592), (536, 592), (512, 622)], TONGUE)
    cv.arc(512, 606, 14, 60, 120, (214, 90, 110), 4, 0.7)

    # --- red collar with a gold tag, worn at the neck
    cv.ellipse(512, 714, 170, 30, HEART)
    cv.circle(512, 744, 16, (255, 213, 92))
    cv.heart(512, 744, 9, HEART)

    # --- front paws: golden ovals with cream pads, protruding below body
    for px in (445, 579):
        cv.ellipse(px, 968, 62, 40, FUR)
        cv.ellipse(px, 964, 44, 27, FUR_LIGHT)
        cv.arc(px - 20, 964, 24, 250, 290, FUR_DARK, 5, 0.8)
        cv.arc(px + 20, 964, 24, 250, 290, FUR_DARK, 5, 0.8)

    # --- floating red heart + two tiny ones (the "aww" accent)
    cv.heart(838, 238, 62, HEART)
    cv.heart(880, 150, 24, HEART, 0.9)
    cv.heart(760, 130, 16, HEART, 0.8)

    # --- tiny paw print, bottom-right corner
    cv.ellipse(918, 950, 22, 18, FUR_DARK, 0.55)
    cv.circle(896, 922, 9, FUR_DARK, 0.55)
    cv.circle(912, 912, 9, FUR_DARK, 0.55)
    cv.circle(930, 914, 9, FUR_DARK, 0.55)
    cv.circle(946, 924, 9, FUR_DARK, 0.55)

    return cv


# ---------------------------------------------------------------- PNG out
def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out_dir, "entry.png")
    cv = draw()
    write_png(cv, path)
    print("wrote", path)


if __name__ == "__main__":
    main()
