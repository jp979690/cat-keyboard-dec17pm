#!/usr/bin/env python3
# Revision: composition re-checked at 1024x1024; paw kept on the keys.
"""Deny Everything: a cat on a keyboard, caught in the act.

Drawn in pure Python at 1024x1024: a round grey cat sits
squarely on an oversized keyboard, one paw still planted on
the keys, wearing the widest innocent eyes it can manage,
while the glowing screen behind it fills with the gibberish
it just typed. No text anywhere; the face carries the gag.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)
INK = (38, 34, 48)
CREAM = (250, 243, 228)
WHITE = (255, 255, 255)


def setpx(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x, y, w, h, c):
    x, y, w, h = int(x), int(y), int(w), int(h)
    for yy in range(max(0, y), min(H, y + h)):
        i = (yy * W + max(0, x)) * 3
        n = min(W, x + w) - max(0, x)
        if n > 0:
            buf[i:i + n * 3] = bytes(c) * n


def ell(cx, cy, rx, ry, c):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        if 0 <= yy < H:
            t = (yy - cy) / ry
            if abs(t) <= 1:
                dx = rx * math.sqrt(1 - t * t)
                rect(cx - dx, yy, 2 * dx, 1, c)


def circ(cx, cy, r, c):
    ell(cx, cy, r, r, c)


def rrect(x, y, w, h, r, c):
    for yy in range(int(y), int(y + h)):
        for xx in range(int(x), int(x + w)):
            qx = max(x + r - xx, 0, xx - (x + w - r))
            qy = max(y + r - yy, 0, yy - (y + h - r))
            if qx * qx + qy * qy <= r * r:
                setpx(xx, yy, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], yy, xs[i + 1] - xs[i], 1, c)


def line(x1, y1, x2, y2, w, c):
    steps = max(1, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(steps + 1):
        t = i / steps
        circ(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def save(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as handle:
        handle.write(png)


# --- room: deep blue night, warm desk ---
rect(0, 0, W, H, (30, 36, 66))
for i in range(90):  # soft stars / dust in the dark
    rnd = random.Random(i)
    circ(rnd.randint(0, W), rnd.randint(0, 420), rnd.randint(1, 3),
         (90, 104, 160))
rect(0, 800, W, 224, (92, 62, 44))
rect(0, 800, W, 14, (120, 84, 56))

# --- glowing screen behind, full of gibberish squiggles ---
rrect(212, 66, 600, 430, 26, INK)
rrect(236, 90, 552, 382, 16, (168, 224, 238))
rrect(236, 90, 552, 54, 16, (120, 190, 220))
for cx in (276, 322, 368):
    circ(cx, 117, 13, (240, 120, 110) if cx == 276 else (250, 220, 150))
rnd = random.Random(42)
y = 178
while y < 448:
    x = 268
    while x < 720:
        seg = rnd.randint(26, 92)
        for xx in range(x, min(x + seg, 756), 4):
            yy = y + int(7 * math.sin((xx - x) / 9.0))
            circ(xx, yy, 4, (44, 84, 120))
        x += seg + rnd.randint(18, 40)
    y += 42
circ(700, 428, 10, (44, 84, 120))  # blinking cursor dot
rect(472, 496, 80, 64, INK)        # monitor stand
rrect(392, 556, 240, 22, 10, INK)

# --- oversized keyboard the cat is sitting on ---
poly([(70, 1024), (150, 742), (874, 742), (954, 1024)], INK)
poly([(92, 1024), (166, 762), (858, 762), (932, 1024)], (226, 222, 214))
key_rows = [(786, 44), (846, 50), (912, 56)]
for row_y, key_h in key_rows:
    x = 196
    while x < 800:
        rrect(x, row_y, 58, key_h, 9, (250, 248, 242))
        rrect(x, row_y, 58, 10, 5, (205, 200, 190))
        x += 72
rrect(372, 978, 280, 38, 12, (250, 248, 242))  # space bar

# --- the cat: round grey body planted on the keys ---
GREY = (150, 156, 172)
DARK = (104, 110, 130)
# tail curling around the side, tip flicking up
line(706, 880, 846, 902, 52, INK)
line(706, 880, 846, 902, 40, GREY)
line(846, 902, 884, 812, 48, INK)
line(846, 902, 884, 812, 36, GREY)
circ(884, 806, 30, INK)
circ(884, 806, 22, DARK)
# haunches and belly
ell(512, 768, 238, 196, INK)
ell(512, 760, 224, 184, GREY)
ell(512, 812, 132, 118, CREAM)
for sx in (356, 668):  # side stripes
    for k in range(3):
        line(sx, 716 + k * 44, sx + (34 if sx < 512 else -34),
             736 + k * 44, 13, DARK)
# hind paws splayed on the keyboard
for px in (330, 694):
    ell(px, 946, 74, 40, INK)
    ell(px, 940, 64, 33, GREY)
    for toe in (-34, 0, 34):
        line(px + toe, 922, px + toe, 946, 7, INK)
# one front paw still planted on the keys (the evidence)
line(408, 800, 356, 918, 74, INK)
line(408, 800, 356, 918, 60, GREY)
ell(350, 932, 58, 36, INK)
ell(350, 926, 49, 29, CREAM)
for toe in (-28, 0, 28):
    line(350 + toe, 908, 350 + toe, 930, 7, INK)
# other paw raised in a shrug of total innocence
line(622, 786, 724, 686, 74, INK)
line(622, 786, 724, 686, 60, GREY)
circ(734, 676, 46, INK)
circ(734, 676, 37, CREAM)
for toe in (-22, 0, 22):
    circ(734 + toe, 642, 13, INK)
    circ(734 + toe, 642, 9, CREAM)

# --- head: huge, tilted, eyes as wide as possible ---
for ex, flip in ((356, 1), (668, -1)):  # ears
    poly([(ex - 86, 470), (ex - 60, 268), (ex + 96, 402)], INK)
    poly([(ex - 62, 448), (ex - 46, 314), (ex + 70, 400)], GREY)
    poly([(ex - 44, 428), (ex - 34, 348), (ex + 44, 398)],
         (244, 168, 178))
ell(512, 512, 252, 222, INK)
ell(512, 504, 238, 210, GREY)
ell(512, 592, 150, 104, CREAM)  # muzzle patch
for k, sx in enumerate((448, 512, 576)):  # forehead stripes
    line(sx, 322, sx, 382 - (18 if k == 1 else 0), 15, DARK)
# innocent eyes: enormous, glossy, looking up at the viewer
for ex in (416, 608):
    ell(ex, 492, 62, 74, INK)
    ell(ex, 492, 54, 66, WHITE)
    ell(ex, 484, 38, 52, (52, 140, 120))
    ell(ex, 484, 24, 38, INK)
    circ(ex - 14, 456, 13, WHITE)
    circ(ex + 16, 508, 7, WHITE)
    line(ex - 58, 404, ex - 20, 388, 11, INK)  # raised brows
    line(ex + 20, 388, ex + 58, 404, 11, INK)
# tiny nose and a small o-shaped mouth of denial
poly([(488, 576), (536, 576), (512, 602)], (232, 110, 130))
ell(512, 638, 26, 32, INK)
ell(512, 638, 18, 24, (120, 52, 66))
for side in (-1, 1):  # whiskers
    for k in range(3):
        line(512 + side * 92, 588 + k * 26,
             512 + side * 268, 556 + k * 44, 6, CREAM)
for bx in (330, 694):  # blush
    ell(bx, 586, 40, 24, (244, 168, 178))

save("/output/entry.png")
