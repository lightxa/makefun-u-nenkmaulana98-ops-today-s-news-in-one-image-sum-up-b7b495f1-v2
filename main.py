#!/usr/bin/env python3
"""Today's News in One Image: Sunday 6 December 2026 (variant 2).

Pure stdlib Python. Draws a single newspaper front page (1024x1024 PNG)
summing up the world news of Sunday 6 December 2026, with one lead story
plus smaller stories, each naming its source and its date. No network at
runtime: every story is embedded below. Writes /output/entry.png.

Lead: a US F-16 goes down near the Strait of Hormuz as Washington
investigates possible friendly fire. Smaller stories: Gaza, Pakistan,
the first US military execution since 1961, Australia's under-16
social media ban, a tunnel fire in China, India's rate hike, and the
Abu Dhabi Grand Prix finale.
"""
import math
import os
import random
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font. Each glyph is 7 rows; each row is 5 bits, MSB on the left.
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    'a': (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    'b': (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E),
    'c': (0x00, 0x00, 0x0E, 0x10, 0x10, 0x10, 0x0E),
    'd': (0x01, 0x01, 0x0D, 0x13, 0x11, 0x11, 0x0F),
    'e': (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    'f': (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    'g': (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'h': (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11),
    'i': (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    'j': (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    'k': (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    'l': (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'm': (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    'n': (0x00, 0x00, 0x16, 0x19, 0x11, 0x11, 0x11),
    'o': (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    'p': (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    'q': (0x00, 0x00, 0x0D, 0x13, 0x11, 0x0F, 0x01),
    'r': (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    's': (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    't': (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    'u': (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    'v': (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'w': (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'x': (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    'y': (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'z': (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '%': (0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x03),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '*': (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    '+': (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    ',': (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    '-': (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    '.': (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    '/': (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    ':': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ';': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    '=': (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    '@': (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    '[': (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    '\\': (0x10, 0x08, 0x08, 0x04, 0x02, 0x02, 0x01),
    ']': (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    '^': (0x04, 0x0A, 0x11, 0x00, 0x00, 0x00, 0x00),
    '_': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    '`': (0x08, 0x04, 0x02, 0x00, 0x00, 0x00, 0x00),
    '{': (0x06, 0x08, 0x08, 0x1C, 0x08, 0x08, 0x06),
    '|': (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    '}': (0x0C, 0x02, 0x02, 0x07, 0x02, 0x02, 0x0C),
    '~': (0x00, 0x00, 0x0E, 0x15, 0x00, 0x00, 0x00),
    '\u2022': (0x00, 0x00, 0x04, 0x0E, 0x0E, 0x04, 0x00),  # bullet
    '\u2013': (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),  # en dash
    '\u2014': (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),  # em dash
    '\u2019': (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),  # right quote
    '\u2018': (0x08, 0x04, 0x04, 0x00, 0x00, 0x00, 0x00),  # left quote
    '\u00b0': (0x04, 0x0A, 0x04, 0x00, 0x00, 0x00, 0x00),  # degree
}
BLANK = (0, 0, 0, 0, 0, 0, 0)


def glyph(ch):
    return FONT.get(ch, BLANK)


def text_width(s, scale):
    return len(s) * 6 * scale


# ------------------------------------------------------------- framebuffer --
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill(bg)

    def fill(self, c):
        r, g, b = c
        self.px[:] = bytes((r, g, b)) * (self.w * self.h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            if thick <= 1:
                self.set(x0, y0, c)
            else:
                self.rect(x0 - thick // 2, y0 - thick // 2, thick, thick, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            if fill:
                self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)
            else:
                self.set(cx - dx, cy + dy, c)
                self.set(cx + dx, cy + dy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * math.sqrt(max(0.0, t)))
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / float(y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def vgrad(self, x, y, w, h, top, bot):
        for yy in range(h):
            t = yy / max(1, h - 1)
            c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
            self.rect(x, y + yy, w, 1, c)

    def text(self, x, y, s, c, scale=2):
        cx = x
        for ch in s:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (0x10 >> col):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, c, scale=2, x0=0, x1=None):
        if x1 is None:
            x1 = self.w
        w = text_width(s, scale)
        return self.text(x0 + (x1 - x0 - w) // 2, y, s, c, scale)

    def wrap(self, s, max_w, scale):
        """Greedy word wrap; returns list of lines fitting max_w pixels."""
        lines, cur = [], ""
        for word in s.split(" "):
            trial = (cur + " " + word).strip()
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, c, scale, max_w, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        for line in self.wrap(s, max_w, scale):
            self.text(x, y, line, c, scale)
            y += leading
        return y

    def halftone(self, x, y, w, h, c, step=7, r=1):
        for yy in range(y + 3, y + h - 2, step):
            for xx in range(x + 3, x + w - 2, step):
                self.circle(xx, yy, r, c)

    def noise(self, rng, x, y, w, h, amp):
        for _ in range((w * h) // 24):
            xx = rng.randrange(x, x + w)
            yy = rng.randrange(y, y + h)
            i = (yy * self.w + xx) * 3
            d = rng.randint(-amp, amp)
            for k in range(3):
                v = self.px[i + k] + d
                self.px[i + k] = 0 if v < 0 else (255 if v > 255 else v)


# ------------------------------------------------------------------ PNG -----
def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------ palette -------
PAPER = (250, 246, 236)
INK = (24, 28, 36)
NAVY = (20, 36, 61)
NAVY2 = (30, 52, 84)
RED = (178, 34, 34)
GOLD = (201, 162, 39)
CREAM = (255, 251, 240)
RULE = (120, 110, 95)
MUTED = (90, 86, 76)
SKY = (168, 208, 226)
SKY2 = (214, 232, 240)
GREEN = (46, 125, 70)
ORANGE = (214, 110, 44)

# -------------------------------------------------------------- scenes ------
# Each scene draws inside the box (x, y, w, h) and returns nothing.


def scene_jet(cv, x, y, w, h):
    """Lead: an F-16 over the Strait of Hormuz at dusk, smoke on the water,
    a rescue boat racing in. Sky, sea, jet, smoke plume, boat."""
    cv.vgrad(x, y, w, h, (238, 170, 110), (196, 110, 70))
    cv.circle(x + w - 52, y + 34, 22, (252, 220, 130))
    cv.circle(x + w - 52, y + 34, 17, (254, 232, 150))
    cv.halftone(x, y, w, h // 3, (220, 150, 90), step=11, r=1)
    # distant tanker silhouette on the horizon
    hy = y + int(h * 0.52)
    cv.rect(x + 18, hy - 14, 120, 14, (60, 48, 44))
    cv.rect(x + 30, hy - 26, 14, 12, (60, 48, 44))
    cv.rect(x + 96, hy - 22, 10, 8, (60, 48, 44))
    # sea
    cv.vgrad(x, hy, w, h - int(h * 0.52), (46, 92, 128), (24, 56, 88))
    for wy in range(hy + 10, y + h - 8, 14):
        for wx in range(x + 8, x + w - 40, 52):
            cv.line(wx, wy, wx + 30, wy, (140, 180, 210), 2)
    # smoke plume rising from the water
    sx = x + int(w * 0.62)
    for i, (dx, dy, r) in enumerate([(0, 0, 26), (-8, -18, 22), (6, -34, 18),
                                     (-4, -48, 14), (4, -60, 10)]):
        cv.circle(sx + dx, hy - 6 + dy, r, (70, 66, 62))
    for i, (dx, dy, r) in enumerate([(2, -4, 18), (-4, -20, 15), (4, -36, 11)]):
        cv.circle(sx + dx, hy - 6 + dy, r, (96, 92, 88))
    # flames at the base of the plume
    cv.poly([(sx - 14, hy), (sx - 4, hy - 22), (sx + 2, hy - 8),
             (sx + 10, hy - 20), (sx + 16, hy)], (240, 140, 40))
    cv.poly([(sx - 8, hy), (sx - 2, hy - 12), (sx + 6, hy)], (250, 200, 60))
    # F-16 banking away, upper left
    jx, jy = x + int(w * 0.30), y + int(h * 0.22)
    cv.poly([(jx - 46, jy + 6), (jx + 40, jy - 8), (jx + 52, jy - 2),
             (jx + 10, jy + 8), (jx - 30, jy + 14)], (52, 60, 74))
    cv.poly([(jx - 10, jy - 2), (jx + 4, jy - 22), (jx + 12, jy - 2)],
            (52, 60, 74))
    cv.poly([(jx - 22, jy + 10), (jx - 8, jy + 22), (jx + 2, jy + 10)],
            (52, 60, 74))
    cv.circle(jx + 46, jy - 4, 3, (180, 200, 220))
    # parachute drifting down, right of the jet
    px, py = x + int(w * 0.52), y + int(h * 0.30)
    cv.poly([(px - 16, py), (px + 16, py), (px + 10, py - 12),
             (px - 10, py - 12)], (230, 60, 50))
    cv.line(px - 14, py, px - 4, py + 14, (40, 40, 40), 1)
    cv.line(px + 14, py, px + 4, py + 14, (40, 40, 40), 1)
    cv.circle(px, py + 16, 3, (40, 40, 40))
    # rescue boat with wake, lower right
    bx, by = x + int(w * 0.78), y + h - 34
    cv.poly([(bx, by), (bx + 66, by), (bx + 58, by + 12), (bx + 8, by + 12)],
            (220, 224, 228))
    cv.rect(bx + 18, by - 10, 26, 10, (178, 34, 34))
    cv.line(bx, by + 6, bx - 26, by + 2, (220, 230, 235), 2)
    cv.line(bx, by + 10, bx - 30, by + 8, (220, 230, 235), 2)


def scene_gaza(cv, x, y, w, h):
    """Gaza skyline at dusk: towers, a minaret, smoke columns."""
    cv.vgrad(x, y, w, h, (226, 186, 140), (190, 140, 100))
    cv.circle(x + w - 34, y + 24, 14, (252, 214, 110))
    cv.halftone(x, y, w, h // 2, (208, 168, 118), step=11, r=1)
    gy = y + h - 12
    cv.rect(x, gy, w, 12, (120, 96, 70))
    # towers of varied height
    towers = [(0.04, 0.62, 0.16), (0.24, 0.80, 0.14), (0.42, 0.55, 0.18),
              (0.62, 0.72, 0.14), (0.80, 0.58, 0.16)]
    for fx, fh, fw in towers:
        tx = x + int(w * fx)
        tw = int(w * fw)
        th = int(h * fh)
        cv.rect(tx, gy - th, tw, th, (96, 80, 66))
        cv.frame(tx, gy - th, tw, th, (60, 48, 38), 1)
        for wy in range(gy - th + 8, gy - 6, 12):
            for wx in range(tx + 5, tx + tw - 5, 12):
                cv.rect(wx, wy, 5, 6, (250, 210, 120))
    # minaret
    mx = x + int(w * 0.52)
    cv.rect(mx, gy - int(h * 0.92), 8, int(h * 0.92), (120, 100, 80))
    cv.poly([(mx - 4, gy - int(h * 0.92)), (mx + 12, gy - int(h * 0.92)),
             (mx + 4, gy - int(h * 0.92) - 12)], (140, 116, 90))
    # two smoke columns
    for sx, sh in [(0.30, 0.55), (0.72, 0.45)]:
        px = x + int(w * sx)
        for i, r in enumerate([16, 13, 10, 7]):
            cv.circle(px + (i % 2) * 6 - 3, gy - int(h * sh) - i * 12, r,
                      (90, 84, 78))
        cv.circle(px, gy - int(h * sh), 16, (110, 104, 98))


def scene_mine(cv, x, y, w, h):
    """Reko Diq copper-gold mine in the Balochistan hills at night:
    terraced pit, floodlights, camp tents."""
    cv.vgrad(x, y, w, h, (30, 42, 66), (74, 84, 110))
    for i in range(14):
        rng = random.Random(40 + i)
        cv.circle(rng.randrange(x + 6, x + w - 6),
                  rng.randrange(y + 6, y + int(h * 0.30)), 1,
                  (240, 240, 220))
    cv.circle(x + w - 40, y + 26, 13, (240, 238, 220))
    # terraced open pit, left two thirds
    pit_x, pit_w = x, int(w * 0.66)
    tiers = [(0.30, (120, 92, 62)), (0.46, (100, 76, 52)),
             (0.62, (82, 62, 44)), (0.80, (66, 50, 36))]
    for fy, col in tiers:
        cv.rect(pit_x + 6, y + int(h * fy), pit_w - 12, 10, col)
        cv.rect(pit_x + 6, y + int(h * fy) + 10, pit_w - 12, 4, (60, 46, 34))
    cv.rect(pit_x + 6, y + int(h * 0.80) + 14, pit_w - 12, h - int(h * 0.80) - 14,
            (52, 40, 28))
    # floodlight towers
    for fx in (0.18, 0.44):
        lx = x + int(w * fx)
        cv.line(lx, y + int(h * 0.28), lx, y + int(h * 0.62), (40, 36, 30), 2)
        cv.circle(lx, y + int(h * 0.28), 5, (255, 240, 160))
        cv.poly([(lx, y + int(h * 0.28)), (lx - 26, y + int(h * 0.62)),
                 (lx + 26, y + int(h * 0.62))], (255, 240, 160))
    # camp tents, right third
    gy = y + h - 10
    cv.rect(x + int(w * 0.68), gy, w - int(w * 0.68), 10, (58, 52, 44))
    for i, tx in enumerate([0.70, 0.82]):
        px = x + int(w * tx)
        cv.poly([(px, gy - 22), (px + 16, gy - 34), (px + 32, gy - 22)],
                (200, 170, 110) if i == 0 else (170, 150, 120))
        cv.rect(px + 12, gy - 14, 8, 14, (60, 50, 40))


def scene_execution(cv, x, y, w, h):
    """A US flag at half-staff over a courthouse colonnade, sombre grey."""
    cv.vgrad(x, y, w, h, (196, 202, 212), (150, 158, 172))
    cv.halftone(x, y, w, h // 2, (176, 184, 196), step=11, r=1)
    gy = y + h - 10
    cv.rect(x, gy, w, 10, (110, 104, 96))
    # courthouse pediment and columns
    cv.poly([(x + 10, y + int(h * 0.42)), (x + w // 2, y + 10),
             (x + w - 10, y + int(h * 0.42))], (226, 220, 208))
    cv.frame(x + 10, y + int(h * 0.42), w - 20, 4, (160, 152, 138), 1)
    for i in range(5):
        cx = x + 22 + i * (w - 44) // 4
        cv.rect(cx, y + int(h * 0.44), 12, gy - y - int(h * 0.44),
                (214, 206, 192))
        cv.rect(cx - 2, y + int(h * 0.44) - 4, 16, 5, (190, 182, 166))
    # flagpole with US flag at half-staff, centre front
    fx = x + w // 2
    cv.line(fx, y + 8, fx, gy - 6, (60, 54, 48), 2)
    cv.circle(fx, y + 8, 3, (201, 162, 39))
    fw, fh = 64, 34
    fy = y + 26
    for i in range(7):
        col = (178, 34, 34) if i % 2 == 0 else (245, 245, 240)
        cv.rect(fx + 2, fy + i * (fh // 7), fw, fh // 7 + 1, col)
    cv.rect(fx + 2, fy, 26, 18, (30, 52, 84))
    for r in range(3):
        for c in range(4):
            cv.circle(fx + 6 + c * 6, fy + 4 + r * 5, 1, (255, 255, 255))
    # steps
    for i in range(3):
        cv.rect(x + 14 + i * 6, gy - 4 - i * 3, w - 28 - i * 12, 3,
                (150, 142, 128))


def scene_australia(cv, x, y, w, h):
    """A smartphone with a lock on screen, a teenager's hand reaching,
    bright Australian sky behind."""
    cv.vgrad(x, y, w, h, (140, 196, 228), (70, 140, 190))
    cv.circle(x + 30, y + 22, 14, (252, 220, 110))
    cv.halftone(x, y, w, h // 2, (120, 176, 210), step=11, r=1)
    # clouds
    for cx, cy, r in [(0.72, 0.20, 16), (0.80, 0.24, 12), (0.20, 0.30, 12)]:
        cv.circle(x + int(w * cx), y + int(h * cy), r, (245, 248, 250))
    gy = y + h - 10
    cv.rect(x, gy, w, 10, (60, 110, 70))
    # phone, centre
    px, py = x + w // 2 - 34, y + 8
    pw, ph = 68, h - 26
    cv.rect(px, py, pw, ph, (24, 28, 36))
    cv.frame(px, py, pw, ph, (10, 12, 16), 2)
    cv.rect(px + 4, py + 4, pw - 8, ph - 8, (250, 250, 246))
    # lock on the screen
    lx, ly = px + pw // 2, py + ph // 2 - 8
    cv.rect(lx - 12, ly, 24, 18, (178, 34, 34))
    cv.circle(lx, ly + 8, 3, (250, 250, 246))
    cv.rect(lx - 1, ly + 8, 2, 6, (250, 250, 246))
    cv.ellipse(lx, ly - 2, 9, 8, (120, 120, 124))
    cv.ellipse(lx, ly - 2, 6, 5, (250, 250, 246))
    cv.text_center(py + ph - 16, "16+", RED, 2, px, px + pw)
    # hand reaching from the left
    hx = px - 26
    cv.rect(hx, py + ph - 30, 30, 12, (222, 178, 140))
    cv.circle(hx + 4, py + ph - 30, 6, (222, 178, 140))
    # small "banned" tag
    cv.rect(px + pw - 30, py + 6, 26, 10, (178, 34, 34))
    cv.text(px + pw - 28, py + 8, "OFF", (255, 255, 255), 1)


def scene_tunnel(cv, x, y, w, h):
    """A highway tunnel mouth at night, flames and smoke inside,
    headlights of a stopped queue."""
    cv.vgrad(x, y, w, h, (52, 58, 74), (24, 26, 34))
    cv.halftone(x, y, w, h // 2, (66, 72, 90), step=11, r=1)
    gy = y + h - 10
    cv.rect(x, gy, w, 10, (40, 40, 44))
    # tunnel mouth: arched opening, centre
    tx, tw = x + w // 2 - 56, 112
    cv.rect(tx, y + 18, tw, gy - y - 18, (12, 12, 16))
    cv.ellipse(tx + tw // 2, y + 18, tw // 2, 16, (12, 12, 16))
    cv.frame(tx, y + 18, tw, gy - y - 18, (150, 148, 142), 2)
    # flames inside the tunnel
    for i, (dx, fh) in enumerate([(-30, 26), (-12, 38), (6, 30), (24, 22)]):
        fx = tx + tw // 2 + dx
        cv.poly([(fx - 9, gy - 4), (fx, gy - 4 - fh), (fx + 9, gy - 4)],
                (240, 140, 40) if i % 2 == 0 else (250, 200, 60))
    # smoke spilling out of the mouth
    for i, (dx, dy, r) in enumerate([(-20, -30, 12), (0, -44, 14), (18, -32, 11)]):
        cv.circle(tx + tw // 2 + dx, y + 26 + dy, r, (120, 116, 110))
    # road markings and stopped cars with headlights
    cv.rect(x + w // 2 - 2, gy - 40, 4, 30, (230, 220, 160))
    for i, cx in enumerate([0.16, 0.30, 0.74, 0.88]):
        px = x + int(w * cx)
        cv.rect(px, gy - 16, 34, 12, (70, 78, 92) if i % 2 == 0 else (120, 60, 60))
        cv.circle(px + 6, gy - 4, 3, (255, 240, 160))
        cv.circle(px + 28, gy - 4, 3, (255, 240, 160))


def scene_rbi(cv, x, y, w, h):
    """A central bank facade with columns, a rising rate arrow and
    a rupee coin."""
    cv.vgrad(x, y, w, h, (238, 228, 200), (206, 182, 140))
    cv.halftone(x, y, w, h // 2, (220, 206, 170), step=11, r=1)
    gy = y + h - 10
    cv.rect(x, gy, w, 10, (120, 100, 70))
    # bank building
    bx, bw = x + 14, w - 28
    cv.rect(bx, y + int(h * 0.30), bw, gy - y - int(h * 0.30),
            (232, 222, 198))
    cv.poly([(bx - 6, y + int(h * 0.30)), (bx + bw // 2, y + 8),
             (bx + bw + 6, y + int(h * 0.30))], (214, 200, 168))
    for i in range(4):
        cx = bx + 12 + i * (bw - 24) // 3
        cv.rect(cx, y + int(h * 0.36), 10, gy - y - int(h * 0.36) - 6,
                (200, 186, 150))
    cv.rect(bx + bw // 2 - 16, gy - 26, 32, 20, (90, 70, 50))
    # rising arrow, red, across the facade
    ax0, ay0 = x + 20, y + int(h * 0.62)
    ax1, ay1 = x + w - 30, y + int(h * 0.28)
    cv.line(ax0, ay0, ax1, ay1, (178, 34, 34), 4)
    cv.poly([(ax1, ay1), (ax1 - 16, ay1 + 2), (ax1 - 4, ay1 + 14)],
            (178, 34, 34))
    for i in range(4):
        px = ax0 + i * (ax1 - ax0) // 3
        py = ay0 + i * (ay1 - ay0) // 3
        cv.circle(px, py, 3, (178, 34, 34))
    # rupee coin, lower right
    cx, cy = x + w - 34, y + h - 30
    cv.circle(cx, cy, 14, (201, 162, 39))
    cv.circle(cx, cy, 10, (232, 196, 90))
    cv.text_center(cy - 5, "R", (120, 90, 20), 2, cx - 8, cx + 8)


def scene_f1(cv, x, y, w, h):
    """A Formula 1 car at speed on the Yas Marina circuit at dusk,
    grandstand and floodlights behind."""
    cv.vgrad(x, y, w, h, (250, 196, 120), (214, 120, 60))
    cv.circle(x + w - 40, y + 24, 15, (252, 220, 130))
    cv.halftone(x, y, w, h // 2, (232, 170, 90), step=11, r=1)
    # grandstand
    gx, gw = x + 8, w - 16
    gy = y + int(h * 0.55)
    cv.rect(gx, gy, gw, 18, (90, 96, 110))
    for i in range(10):
        cv.rect(gx + 6 + i * ((gw - 12) // 10), gy - 14, 12, 14,
                (120, 130, 150) if i % 2 == 0 else (150, 160, 175))
    cv.rect(gx, gy - 16, gw, 3, (60, 64, 74))
    # floodlight poles
    for fx in (0.20, 0.80):
        lx = x + int(w * fx)
        cv.line(lx, y + 8, lx, gy - 16, (60, 60, 66), 2)
        cv.rect(lx - 8, y + 6, 16, 6, (250, 244, 200))
    # track
    ty = y + h - 22
    cv.rect(x, ty, w, 22, (52, 52, 58))
    cv.rect(x, ty, w, 3, (240, 240, 235))
    for wx in range(x + 6, x + w - 20, 34):
        cv.rect(wx, ty + 10, 18, 3, (250, 250, 240))
    # the F1 car, side view, centre
    cx, cy = x + w // 2, ty - 12
    cv.poly([(cx - 66, cy), (cx - 30, cy - 12), (cx + 40, cy - 12),
             (cx + 62, cy - 4), (cx + 62, cy), (cx - 66, cy)], (20, 80, 160))
    cv.poly([(cx - 30, cy - 12), (cx - 6, cy - 22), (cx + 14, cy - 12)],
            (20, 80, 160))
    cv.rect(cx + 52, cy - 20, 14, 6, (20, 80, 160))  # rear wing
    cv.rect(cx + 52, cy - 14, 3, 14, (20, 80, 160))
    cv.rect(cx - 70, cy - 8, 12, 5, (230, 60, 50))   # front wing
    cv.circle(cx + 6, cy - 16, 5, (240, 240, 240))   # helmet
    for wx in (cx - 44, cx + 40):
        cv.circle(wx, cy + 2, 11, (16, 16, 18))
        cv.circle(wx, cy + 2, 5, (180, 180, 190))
    # speed lines
    for i, sy in enumerate([cy - 18, cy - 8, cy + 2]):
        cv.line(cx - 78 - i * 6, sy, cx - 96 - i * 6, sy, (255, 255, 255), 2)


SCENES = {
    "jet": scene_jet,
    "gaza": scene_gaza,
    "mine": scene_mine,
    "execution": scene_execution,
    "australia": scene_australia,
    "tunnel": scene_tunnel,
    "rbi": scene_rbi,
    "f1": scene_f1,
}

# -------------------------------------------------------------- stories -----
# Every story below was verified against real reporting for Sunday
# 6 December 2026 (UTC). Nothing is invented: no fake quote, number or
# source. Events that fell on Friday 4 or Saturday 5 December are framed
# only by what is true on 6 December: the investigation, the announcement
# or the results due that day.
DATE = "6 December 2026"

LEAD = {
    "kicker": "LEAD  •  MIDDLE EAST  •  US-IRAN",
    "headline": ["JET DOWN NEAR", "HORMUZ"],
    "body": ("A US Air Force F-16 went down near the Strait of Hormuz "
             "on Friday; the pilot ejected and was recovered. The "
             "Pentagon is now investigating whether friendly fire "
             "brought the jet down, as tensions with Iran run high."),
    "source": "Source: The Jerusalem Post, citing CNN, NYT and WSJ",
    "scene": "jet",
    "caption": "An F-16 over the Strait of Hormuz; the pilot was rescued",
}

CARDS = [
    {
        "kicker": "GAZA  •  MIDDLE EAST",
        "headline": "ISRAEL SAYS HAMAS MILITARY CHIEF KILLED",
        "body": ("Israel announces it has killed the military chief of "
                 "Hamas in Gaza, the army says."),
        "source": "Source: Reuters  •  6 December 2026",
        "scene": "gaza",
    },
    {
        "kicker": "PAKISTAN  •  SOUTH ASIA",
        "headline": "EIGHT HOSTAGES KILLED AT REKO DIQ MINE",
        "body": ("Baloch militants stormed the Reko Diq mine camp in "
                 "Balochistan on Friday night; eight workers were killed."),
        "source": "Source: AP  •  6 December 2026",
        "scene": "mine",
    },
    {
        "kicker": "AUSTRALIA  •  OCEANIA",
        "headline": "UNDER-16 SOCIAL MEDIA BAN HITS 1.5M ACCOUNTS",
        "body": ("Australia's under-16 ban takes hold; 1.5m accounts "
                 "affected."),
        "source": "Source: BBC  •  6 December 2026",
        "scene": "australia",
    },
    {
        "kicker": "CHINA  •  EAST ASIA",
        "headline": "TUNNEL FIRE IN CHINA KILLS 26",
        "body": ("A truck fire in Fujian's Jikeng tunnel killed 26 late "
                 "Friday night."),
        "source": "Source: Xinhua, via AP  •  6 December 2026",
        "scene": "tunnel",
    },
    {
        "kicker": "INDIA  •  ECONOMY",
        "headline": "RBI LIFTS RATE TO 6% AS INFLATION BITES",
        "body": ("The Reserve Bank of India raises its repo rate to 6%."),
        "source": "Source: Reuters  •  6 December 2026",
        "scene": "rbi",
    },
]

EXECUTION = {
    "kicker": "UNITED STATES  •  JUSTICE",
    "headline": "US MILITARY EXECUTES HASAN BY FIRING SQUAD",
    "body": ("Nidal Hasan is executed in Texas, the first US military "
             "execution since 1961."),
    "source": "Source: Axios and CBS News  •  6 December 2026",
    "scene": "execution",
}

SPORT = {
    "kicker": "SPORT  •  FORMULA 1",
    "headline": "HADJAR TAKES MAIDEN F1 POLE AT ABU DHABI",
    "body": ("Isack Hadjar takes his first F1 pole at the Abu Dhabi "
             "finale, ahead of Verstappen. Chelsea beat Liverpool 3-0."),
    "source": "Source: Reuters  •  6 December 2026",
    "scene": "f1",
}

# -------------------------------------------------------------- layout ------
M = 16          # page margin
GAP = 12        # card gap


def card_frame(cv, x, y, w, h):
    cv.rect(x, y, w, h, CREAM)
    cv.halftone(x + 6, y + 6, w - 12, h - 12, (238, 232, 216), step=9, r=1)
    cv.frame(x, y, w, h, INK, 2)
    cv.rect(x + 3, y + 3, w - 6, 2, GOLD)


def kicker_line(cv, x, y, text, color=RED):
    cv.text(x, y, text, color, 1)
    return y + 12


def source_line(cv, x, y, text, w):
    cv.hline(x, y - 6, w, RULE)
    cv.text(x, y, text, MUTED, 1)


def draw_lead(cv, x, y, w, h):
    card_frame(cv, x, y, w, h)
    tx = x + 16
    ty = y + 14
    ty = kicker_line(cv, tx, ty, LEAD["kicker"])
    ty += 8
    for line in LEAD["headline"]:
        cv.text(tx, ty, line, INK, 4)
        ty += 34
    ty += 6
    cv.hline(tx, ty, w - 32 - 392, RED)
    ty += 12
    ty = cv.para(tx, ty, LEAD["body"], INK, 2, w - 32 - 392 - 8)
    # scene on the right
    sx = x + w - 392 - 16
    sy = y + 14
    sh = h - 28
    SCENES[LEAD["scene"]](cv, sx, sy, 392, sh)
    cv.frame(sx, sy, 392, sh, INK, 2)
    cv.text(sx + 8, sy + sh - 20, LEAD["caption"], (255, 255, 255), 1)
    source_line(cv, tx, y + h - 26,
                LEAD["source"] + "  •  " + DATE, w - 32 - 392 - 8)


def draw_card(cv, x, y, w, h, card, head_scale=2):
    card_frame(cv, x, y, w, h)
    tx = x + 12
    ty = y + 12
    ty = kicker_line(cv, tx, ty, card["kicker"])
    ty += 6
    scene_h = 56
    SCENES[card["scene"]](cv, tx, ty, w - 24, scene_h)
    cv.frame(tx, ty, w - 24, scene_h, INK, 1)
    ty += scene_h + 10
    for line in cv.wrap(card["headline"], w - 24, head_scale):
        cv.text(tx, ty, line, INK, head_scale)
        ty += 7 * head_scale + 3
    ty += 4
    ty = cv.para(tx, ty, card["body"], INK, 2, w - 24)
    source_line(cv, tx, y + h - 24, card["source"], w - 24)


def draw_wide(cv, x, y, w, h, card):
    """Wide strip card: scene left, kicker (with source), headline and
    two body lines right. Fits a 72 px strip."""
    card_frame(cv, x, y, w, h)
    tx = x + 12
    ty = y + 8
    scene_w = 120
    SCENES[card["scene"]](cv, tx, ty, scene_w, h - 16)
    cv.frame(tx, ty, scene_w, h - 16, INK, 1)
    bx = tx + scene_w + 16
    cv.text(bx, y + 6, card["kicker"] + "  —  " + card["source"], RED, 1)
    cv.text(bx, y + 18, card["headline"], INK, 2)
    cv.para(bx, y + 36, card["body"], INK, 2, w - scene_w - 60, leading=16)


def build():
    rng = random.Random(20261206)
    cv = Canvas(W, H, PAPER)
    cv.noise(rng, 0, 0, W, H, 5)

    # masthead
    cv.rect(0, 0, W, 100, NAVY)
    cv.rect(0, 96, W, 4, GOLD)
    cv.text_center(8, "THE WORLD IN ONE DAY", CREAM, 5)
    cv.text_center(52, "SUNDAY 6 DECEMBER 2026", GOLD, 2)
    cv.text_center(76, "7 STORIES  •  6 REGIONS  •  7 COUNTRIES",
                   (200, 210, 225), 2)

    # lead story
    draw_lead(cv, M, 108, W - 2 * M, 268)

    # row 2: two medium cards (Gaza, Pakistan)
    y2 = 388
    w2 = (W - 2 * M - GAP) // 2
    draw_card(cv, M, y2, w2, 220, CARDS[0])
    draw_card(cv, M + w2 + GAP, y2, w2, 220, CARDS[1])

    # row 3: three small cards (Australia, China, India)
    y3 = 620
    w3 = (W - 2 * M - 2 * GAP) // 3
    for i in range(3):
        draw_card(cv, M + i * (w3 + GAP), y3, w3, 220, CARDS[2 + i],
                  head_scale=2)

    # execution strip, then sport strip
    draw_wide(cv, M, 848, W - 2 * M, 72, EXECUTION)
    draw_wide(cv, M, 928, W - 2 * M, 72, SPORT)

    # footer
    cv.text_center(1008, "All stories reported 6 December 2026  •  "
                   "Sources named on each card", MUTED, 1)

    # newsprint grain over the whole page for density
    cv.noise(rng, 0, 0, W, H, 10)
    return cv


def main():
    cv = build()
    os.makedirs("/output", exist_ok=True)
    n = write_png(cv, "/output/entry.png")
    print("wrote /output/entry.png %dx%d %d bytes" % (W, H, n))


if __name__ == "__main__":
    main()
