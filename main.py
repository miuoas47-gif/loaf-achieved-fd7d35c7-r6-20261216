#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot hoists its first lopsided sourdough.

Stdlib-only procedural illustration. Renders at 2x and box-downsamples for
smooth edges, then hand-encodes a deterministic PNG.
"""
import math
import os
import struct
import zlib

W = H = 900
SS = 2
RW, RH = W * SS, H * SS


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


class Canvas:
    def __init__(self):
        self.px = bytearray(RW * RH * 3)

    def span(self, y, x0, x1, color):
        y = int(round(y))
        if y < 0 or y >= RH:
            return
        x0 = max(0, int(round(x0)))
        x1 = min(RW - 1, int(round(x1)))
        if x1 < x0:
            return
        i = (y * RW + x0) * 3
        n = x1 - x0 + 1
        self.px[i:i + n * 3] = bytes(color) * n

    def rect(self, x, y, w, h, color):
        for yy in range(int(y * SS), int((y + h) * SS)):
            self.span(yy, x * SS, (x + w) * SS - 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(yy, cx - dx, cx + dx, color)

    def grad_ellipse(self, cx, cy, rx, ry, edge, core, steps=24, ox=0.0, oy=0.0):
        for i in range(steps, 0, -1):
            t = i / steps
            self.ellipse(cx + ox * (1 - t), cy + oy * (1 - t),
                         rx * t, ry * t, lerp(core, edge, t))

    def rrect(self, x, y, w, h, r, color):
        self.rect(x + r, y, w - 2 * r, h, color)
        self.rect(x, y + r, w, h - 2 * r, color)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.ellipse(cx, cy, r, r, color)

    def poly(self, pts, color):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yy, xs[i], xs[i + 1], color)

    def blob(self, cx, cy, rx, ry, wobble, color, phase=0.0):
        pts = []
        for i in range(72):
            a = 2 * math.pi * i / 72
            k = 1 + wobble * math.sin(3 * a + phase) + wobble * 0.6 * math.sin(5 * a + phase * 2)
            pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
        self.poly(pts, color)

    def line(self, x0, y0, x1, y1, width, color):
        dx, dy = x1 - x0, y1 - y0
        length = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / length * width / 2, dx / length * width / 2
        self.poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                   (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
        self.ellipse(x0, y0, width / 2, width / 2, color)
        self.ellipse(x1, y1, width / 2, width / 2, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = 64
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, color)
            prev = p

    def curve(self, pts, width, color):
        # Catmull-Rom through pts
        ext = [pts[0]] + list(pts) + [pts[-1]]
        prev = None
        for s in range(len(ext) - 3):
            p0, p1, p2, p3 = ext[s:s + 4]
            for i in range(25):
                t = i / 25
                x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                           (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t * t +
                           (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t ** 3)
                y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                           (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t * t +
                           (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t ** 3)
                if prev:
                    self.line(prev[0], prev[1], x, y, width, color)
                prev = (x, y)


def draw(c):
    # --- warm kitchen backdrop ---
    top, bottom = (255, 214, 165), (246, 166, 110)
    for y in range(H):
        c.rect(0, y, W, 1, lerp(top, bottom, y / H))
    # soft window glow, left
    c.grad_ellipse(150, 250, 300, 330, (255, 214, 165), (255, 238, 196), 28)
    c.grad_ellipse(790, 180, 260, 240, (252, 196, 140), (255, 226, 178), 24)
    # arched window
    c.rrect(52, 92, 196, 330, 92, (146, 92, 66))
    c.rrect(68, 108, 164, 298, 76, (255, 240, 199))
    c.rect(142, 108, 14, 298, (170, 112, 78))
    c.rect(68, 248, 164, 14, (170, 112, 78))
    c.ellipse(112, 178, 34, 34, (255, 205, 92))          # morning sun
    c.ellipse(188, 348, 40, 20, (190, 205, 140))         # hill outside
    c.ellipse(104, 362, 34, 18, (168, 192, 122))
    # shelf with jars, right (kept quiet, out of the joke's way)
    c.rect(668, 300, 208, 16, (146, 92, 66))
    for x, w, h, col in ((690, 44, 66, (214, 120, 84)), (748, 38, 52, (120, 168, 158)),
                         (800, 48, 74, (232, 178, 92))):
        c.rrect(x, 300 - h, w, h, 10, col)
        c.rect(x + 4, 300 - h - 12, w - 8, 14, (110, 70, 50))
    # hanging lamp
    c.line(790, 0, 790, 70, 6, (110, 70, 50))
    c.poly([(742, 128), (838, 128), (812, 68), (768, 68)], (198, 84, 66))
    c.ellipse(790, 132, 20, 12, (255, 224, 140))
    # counter
    c.rect(0, 778, W, 122, (156, 96, 62))
    c.rect(0, 778, W, 20, (196, 130, 84))
    for y in (828, 866):
        c.rect(0, y, W, 5, (134, 80, 52))
    c.ellipse(450, 846, 300, 40, (128, 74, 48))          # grounding shadow

    cream = (255, 246, 230)
    flour = (255, 253, 248)
    metal = (250, 226, 196)
    metal_dark = (214, 164, 122)
    ink = (74, 44, 34)
    teal = (58, 148, 146)
    teal_dark = (40, 112, 112)

    # --- flour cloud puffs behind the hero ---
    for cx, cy, r in ((168, 600, 44), (742, 586, 46), (196, 486, 30), (712, 470, 32)):
        c.blob(cx, cy, r, r * 0.72, 0.10, (255, 240, 220), cx * 0.01)
    for cx, cy, r in ((168, 594, 32), (742, 580, 34)):
        c.blob(cx, cy, r, r * 0.7, 0.10, flour, cy * 0.01)

    # --- legs: tiptoe pride, one foot kicked up ---
    c.line(404, 730, 392, 822, 36, metal_dark)
    c.line(502, 730, 556, 800, 36, metal_dark)
    c.ellipse(388, 836, 50, 21, (198, 84, 66))           # shoe on tiptoe
    c.ellipse(578, 808, 50, 21, (198, 84, 66))           # kicked-up shoe
    c.ellipse(388, 828, 50, 12, (222, 108, 84))
    c.ellipse(578, 800, 50, 12, (222, 108, 84))

    # --- body + apron ---
    c.ellipse(450, 660, 164, 116, ink)
    c.grad_ellipse(450, 656, 158, 112, metal_dark, metal, 26, oy=-24)
    apron = [(362, 596), (538, 596), (568, 734), (332, 734)]
    c.poly(apron, teal)
    c.poly([(362, 596), (538, 596), (546, 644), (354, 644)], teal_dark)
    c.line(392, 592, 420, 540, 16, teal_dark)            # apron straps
    c.line(508, 592, 480, 540, 16, teal_dark)
    c.rrect(404, 688, 92, 58, 12, teal_dark)             # pocket
    c.ellipse(450, 660, 17, 17, (255, 205, 92))          # heart-ish badge dot
    # flour handprints + dust on the apron
    for cx, cy, r in ((392, 664, 30), (516, 712, 36), (452, 742, 26), (500, 626, 20)):
        c.blob(cx, cy, r, r * 0.66, 0.16, flour, cx * 0.02)
    for cx, cy in ((428, 700), (472, 706), (450, 716)):
        c.ellipse(cx, cy, 7, 12, flour)

    # --- arms hoisting the board overhead ---
    for sx, ex, hx, hy in ((330, 196, 214, 300), (570, 706, 690, 238)):
        c.line(sx, 630, ex, 470, 44, ink)
        c.line(ex, 470, hx, hy, 44, ink)
        c.line(sx, 630, ex, 470, 32, metal_dark)
        c.line(ex, 470, hx, hy, 32, metal_dark)
        c.line(sx, 630, ex, 470, 18, metal)
        c.line(ex, 470, hx, hy, 18, metal)
        c.ellipse(ex, 470, 26, 26, (198, 84, 66))        # elbow joints
    c.ellipse(330, 630, 36, 36, (198, 84, 66))           # shoulder joints
    c.ellipse(570, 630, 36, 36, (198, 84, 66))

    # --- head ---
    c.ellipse(272, 478, 30, 44, metal_dark)              # ears
    c.ellipse(628, 478, 30, 44, metal_dark)
    c.ellipse(272, 478, 15, 26, (198, 84, 66))
    c.ellipse(628, 478, 15, 26, (198, 84, 66))
    c.ellipse(450, 474, 190, 166, ink)
    c.grad_ellipse(450, 472, 182, 158, metal_dark, (255, 238, 214), 30, oy=-34)
    # face screen
    c.grad_ellipse(450, 486, 146, 118, (104, 66, 58), (138, 90, 72), 24, oy=-20)
    for rx_, ry_ in ((292, 420), (608, 420), (292, 548), (608, 548)):
        c.ellipse(rx_, ry_, 8, 8, metal_dark)            # face-plate rivets
    # one big glowing eye, one squinting with pride
    c.grad_ellipse(386, 466, 44, 52, (255, 170, 60), (255, 226, 140), 20)
    c.ellipse(386, 474, 20, 26, ink)
    c.ellipse(378, 456, 9, 12, flour)
    c.arc(514, 474, 40, 30, math.radians(195), math.radians(345), 15, (255, 214, 120))
    # brows: hopeful, raised
    c.arc(386, 414, 44, 26, math.radians(200), math.radians(330), 11, cream)
    c.arc(514, 420, 40, 24, math.radians(205), math.radians(335), 11, cream)
    # open, delighted mouth
    c.poly([(400, 536), (500, 536), (484, 592), (450, 606), (416, 592)], (90, 40, 38))
    c.ellipse(450, 584, 24, 13, (240, 120, 110))         # tongue
    c.rrect(420, 536, 60, 14, 6, flour)                  # teeth
    # rosy cheeks, one dusted white
    c.ellipse(338, 540, 30, 18, (244, 150, 128))
    c.blob(562, 540, 34, 20, 0.14, flour, 1.3)
    # flour lost-the-fight patches on the head
    c.blob(344, 362, 48, 24, 0.15, flour, 0.7)
    c.blob(566, 378, 40, 20, 0.15, flour, 2.1)
    c.blob(308, 486, 20, 36, 0.15, flour, 4.0)

    # --- the board, tilted; hands gripping its ends ---
    c.line(178, 292, 724, 216, 34, ink)
    c.line(178, 290, 724, 214, 26, (166, 106, 66))
    c.line(178, 282, 724, 206, 11, (214, 158, 104))
    c.ellipse(214, 312, 32, 30, metal)                   # hands under the board
    c.ellipse(690, 250, 32, 30, metal)
    for dx in (-17, 0, 17):
        c.ellipse(214 + dx, 292, 11, 15, metal)
        c.ellipse(690 + dx, 230, 11, 15, metal)
    c.blob(214, 306, 24, 16, 0.15, flour, 0.9)
    c.blob(690, 244, 24, 16, 0.15, flour, 2.6)

    # --- THE LOAF: huge, lopsided, sagging off the right end ---
    loaf = [(262, 268), (258, 198), (300, 128), (386, 86), (492, 84),
            (584, 110), (650, 156), (686, 214), (686, 282), (652, 330),
            (614, 320), (600, 266), (552, 238), (444, 232), (344, 250)]
    outline = [(450 + (x - 450) * 1.035, 210 + (y - 210) * 1.05) for x, y in loaf]
    c.poly(outline, ink)                                 # crust outline
    c.poly(loaf, (176, 102, 48))                         # crust shadow side
    inner = [(x + (450 - x) * 0.045, y - 9) for x, y in loaf]
    c.poly(inner, (210, 138, 68))
    c.grad_ellipse(414, 168, 168, 76, (210, 138, 68), (244, 184, 110), 24, ox=-28, oy=-18)
    c.grad_ellipse(640, 268, 44, 56, (188, 116, 56), (230, 160, 90), 18, oy=-14)
    # scoring slashes: pale leaf shapes opening along the dome
    for x, y in ((340, 172), (442, 140), (540, 156)):
        c.poly([(x - 44, y + 18), (x - 12, y - 12), (x + 44, y - 20),
                (x + 14, y + 10)], (252, 230, 182))
        c.line(x - 34, y + 14, x + 34, y - 14, 6, (198, 128, 64))
    # flour dusting on the crust: thin drifts, scoring left visible
    for cx, cy, r in ((318, 128, 34), (560, 118, 38), (626, 196, 26)):
        c.blob(cx, cy, r, r * 0.30, 0.16, (252, 240, 216), cx * 0.015)
    for cx, cy in ((372, 104), (470, 96), (606, 146), (300, 196), (648, 238)):
        c.ellipse(cx, cy, 7, 5, (252, 240, 216))
    # a drip of dough about to slide off, with a falling crumb
    c.ellipse(648, 356, 15, 24, (226, 156, 86))
    c.ellipse(648, 392, 8, 11, (226, 156, 86))
    # steam curls: fresh from the oven
    for x in (356, 452, 548):
        c.curve([(x, 96), (x - 18, 66), (x + 16, 40), (x - 6, 12)], 11, (255, 244, 224))

    # --- falling flour specks + sparkles of triumph ---
    specks = [(180, 420), (228, 512), (700, 452), (742, 512), (300, 640),
              (612, 648), (160, 300), (760, 380), (262, 180), (660, 120)]
    for x, y in specks:
        c.ellipse(x, y, 6, 6, flour)
    for x, y, r in ((150, 470, 20), (756, 452, 22), (700, 170, 16)):
        c.poly([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y),
                (x + r * 0.28, y + r * 0.28), (x, y + r),
                (x - r * 0.28, y + r * 0.28), (x - r, y),
                (x - r * 0.28, y - r * 0.28)], (255, 214, 92))
    # spilled flour + tipped sack on the counter
    c.blob(150, 826, 110, 26, 0.12, flour, 0.5)
    c.blob(768, 832, 96, 24, 0.12, flour, 2.2)
    c.poly([(88, 824), (176, 824), (190, 714), (104, 700)], (232, 214, 188))
    c.poly([(104, 700), (190, 714), (184, 742), (110, 730)], (198, 172, 140))
    c.blob(146, 714, 34, 16, 0.14, flour, 1.1)
    c.ellipse(138, 782, 26, 26, (214, 150, 84))          # sack label
    c.line(138, 800, 138, 764, 6, (150, 96, 48))         # wheat stalk
    for dy in (0, 12, 24):
        c.line(138, 790 - dy, 124, 778 - dy, 6, (150, 96, 48))
        c.line(138, 790 - dy, 152, 778 - dy, 6, (150, 96, 48))


def downsample(c):
    out = bytearray(W * H * 3)
    src = c.px
    for y in range(H):
        r0 = (2 * y) * RW * 3
        r1 = r0 + RW * 3
        o = y * W * 3
        for x in range(W):
            i = r0 + x * 6
            j = r1 + x * 6
            out[o] = (src[i] + src[i + 3] + src[j] + src[j + 3] + 2) >> 2
            out[o + 1] = (src[i + 1] + src[i + 4] + src[j + 1] + src[j + 4] + 2) >> 2
            out[o + 2] = (src[i + 2] + src[i + 5] + src[j + 2] + src[j + 5] + 2) >> 2
            o += 3
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    canvas = Canvas()
    draw(canvas)
    write_png(os.path.join(out_dir, "entry.png"), downsample(canvas))


if __name__ == "__main__":
    main()
