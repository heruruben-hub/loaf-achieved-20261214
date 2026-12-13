#!/usr/bin/env python3
"""Loaf Achieved — a flour-dusted kitchen robot hoisting its first sourdough.

Procedural picture drawn with the Python standard library only.
Writes a 1024x1024 PNG to /output/entry.png (fallback: ./entry.png).
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def clamp(v, lo=0, hi=255):
    return lo if v < lo else hi if v > hi else int(v)


def blend_px(x, y, color, alpha):
    if 0 <= x < W and 0 <= y < H and alpha > 0:
        i = (y * W + x) * 3
        if alpha >= 255:
            buf[i], buf[i + 1], buf[i + 2] = color
        else:
            a = alpha / 255.0
            buf[i] = clamp(buf[i] * (1 - a) + color[0] * a)
            buf[i + 1] = clamp(buf[i + 1] * (1 - a) + color[1] * a)
            buf[i + 2] = clamp(buf[i + 2] * (1 - a) + color[2] * a)


def span(y, x0, x1, color, alpha=255):
    """Fill a horizontal span (fast slice path when opaque)."""
    if y < 0 or y >= H:
        return
    x0 = max(0, int(round(x0)))
    x1 = min(W - 1, int(round(x1)))
    if x1 < x0:
        return
    if alpha >= 255:
        i = (y * W + x0) * 3
        buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)
    else:
        for x in range(x0, x1 + 1):
            blend_px(x, y, color, alpha)


def rect(x0, y0, x1, y1, color, alpha=255):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color, alpha)


def circle(cx, cy, r, color, alpha=255):
    ellipse(cx, cy, r, r, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=255):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    for y in range(int(y0), int(y1) + 1):
        if y < y0 + r:
            dy = (y0 + r) - y
            inset = r - math.sqrt(max(0.0, r * r - dy * dy))
        elif y > y1 - r:
            dy = y - (y1 - r)
            inset = r - math.sqrt(max(0.0, r * r - dy * dy))
        else:
            inset = 0
        span(y, x0 + inset, x1 - inset, color, alpha)


def polygon(points, color, alpha=255):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=255):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist / 2))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, color, alpha=255):
    """Arc in degrees; 0 = right, positive angles sweep downward (screen y)."""
    steps = max(8, int(abs(a1 - a0) * 1.2))
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], width, color, alpha)
        prev = p


def glow(cx, cy, r, color, peak=110):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            d = math.hypot(x - cx, y - cy) / r
            if d < 1:
                blend_px(x, y, color, int(peak * (1 - d) ** 2))


def rotated_rect(cx, cy, w, h, deg, color, alpha=255):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    polygon(pts, color, alpha)
    return pts


def flour_splat(cx, cy, scale, alpha=235):
    """A little cluster of white dust blobs."""
    blobs = [(0, 0, 1.0), (-0.9, 0.25, 0.55), (0.85, 0.3, 0.6),
             (-0.45, -0.55, 0.45), (0.5, -0.5, 0.4), (0.1, 0.7, 0.5),
             (-1.5, -0.2, 0.3), (1.5, -0.1, 0.32)]
    for dx, dy, s in blobs:
        circle(cx + dx * scale, cy + dy * scale, scale * s, (255, 252, 245), alpha)


# ---------------------------------------------------------------- palette
CREAM = (250, 238, 214)
CREAM_D = (232, 211, 175)
TEAL = (64, 145, 150)
TEAL_D = (42, 105, 114)
TEAL_L = (110, 190, 190)
FACE = (38, 52, 64)
AMBER = (255, 186, 73)
WOOD = (166, 106, 62)
WOOD_D = (128, 78, 44)
CRUST = (205, 138, 66)
CRUST_D = (166, 99, 44)
CRUST_L = (232, 178, 102)
WHITE = (255, 252, 245)
ROSE = (244, 150, 138)


def draw():
    # ---- warm kitchen wall (vertical gradient) ----
    top, bot = (247, 205, 155), (196, 122, 78)
    for y in range(H):
        t = y / H
        c = tuple(clamp(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        span(y, 0, W - 1, c)
    # soft light wash from the left
    glow(150, 300, 520, (255, 236, 190), peak=70)
    glow(880, 180, 380, (255, 214, 160), peak=45)

    # ---- window, upper left ----
    rrect(52, 70, 292, 372, 18, (120, 74, 46))
    rrect(68, 86, 276, 356, 12, (255, 226, 170))
    rect(68, 86, 276, 200, (255, 238, 196))
    circle(128, 150, 34, (255, 250, 220))          # sun
    glow(128, 150, 90, (255, 244, 200), peak=90)
    ellipse(205, 312, 72, 42, (240, 184, 120))     # distant hill
    ellipse(118, 336, 52, 30, (226, 160, 102))
    rect(164, 86, 180, 356, (120, 74, 46))         # mullions
    rect(68, 212, 276, 228, (120, 74, 46))
    rrect(40, 366, 304, 392, 8, WOOD)              # sill
    # little plant on the sill
    polygon([(238, 366), (282, 366), (274, 330), (246, 330)], (186, 96, 64))
    for dx, dy, r in ((0, -26, 17), (-18, -14, 13), (18, -14, 13), (-8, -36, 12), (10, -38, 12)):
        circle(260 + dx, 330 + dy, r, (96, 156, 92))

    # ---- hanging pans, upper right ----
    rect(700, 58, 990, 72, WOOD_D)
    for px, pr, col in ((748, 52, (120, 128, 138)), (862, 64, (96, 104, 116)), (962, 44, (140, 96, 66))):
        rect(px - 5, 72, px + 5, 108, (70, 60, 54))
        circle(px, 108 + pr, pr, col)
        circle(px, 108 + pr, pr - 12, tuple(clamp(c + 34) for c in col))
        circle(px, 108 + pr, 9, (70, 60, 54))
        arc(px, 108 + pr, pr - 20, pr - 20, 130, 215, 7, (255, 255, 255), alpha=70)

    # ---- shelf with jars, right ----
    rrect(742, 392, 1006, 414, 6, WOOD)
    rrect(742, 414, 1006, 424, 4, WOOD_D)
    jars = [(782, 316, 46, 76, (238, 226, 200), (196, 84, 70)),
            (852, 296, 54, 96, (250, 240, 218), (96, 156, 92)),
            (930, 326, 44, 66, (238, 214, 180), (70, 120, 160))]
    for jx, jy, jw, jh, body, lid in jars:
        rrect(jx - jw // 2, jy, jx + jw // 2, jy + jh, 10, body)
        rrect(jx - jw // 2 - 3, jy - 14, jx + jw // 2 + 3, jy + 2, 6, lid)
        ellipse(jx, jy + jh - 18, jw // 2 - 8, 14, tuple(clamp(c - 26) for c in body))


    # ---- counter ----
    rect(0, 852, W, H, WOOD)
    rect(0, 852, W, 872, (190, 128, 78))
    for i in range(6):
        rect(0, 896 + i * 22, W, 899 + i * 22, WOOD_D, alpha=90)
    ellipse(512, 918, 330, 52, (90, 52, 30), alpha=110)   # soft shadow under robot

    # flour drifts on the counter
    for cx, cy, rx in ((180, 912, 120), (830, 926, 130), (512, 956, 190), (330, 888, 62)):
        ellipse(cx, cy, rx, 15, WHITE, alpha=150)
        ellipse(cx - rx // 3, cy - 6, rx // 2, 10, WHITE, alpha=140)
        ellipse(cx + rx // 3, cy + 4, rx // 3, 8, WHITE, alpha=120)

    # ---- tipped flour sack, lower right ----
    polygon([(812, 892), (880, 848), (968, 862), (984, 952), (856, 974)], (226, 204, 168))
    polygon([(812, 892), (856, 974), (834, 896)], (204, 178, 140))
    polygon([(880, 848), (968, 862), (960, 888), (888, 876)], (240, 220, 188))
    ellipse(812, 906, 42, 30, WHITE)                       # spilling flour
    ellipse(782, 922, 56, 20, WHITE, alpha=220)
    rrect(866, 884, 944, 928, 8, (250, 240, 220))          # label
    thick_line(880, 900, 930, 894, 7, (196, 96, 70))
    thick_line(884, 914, 924, 909, 6, (150, 120, 90))

    # ---- mixing bowl + rolling pin, lower left ----
    polygon([(96, 862), (268, 862), (238, 930), (126, 930)], TEAL)
    ellipse(182, 862, 86, 18, TEAL_L)
    ellipse(182, 860, 70, 13, (250, 240, 220))             # dough in bowl
    circle(150, 852, 16, (250, 240, 220))
    circle(196, 850, 13, (250, 240, 220))
    thick_line(66, 966, 300, 946, 26, (222, 178, 128))     # rolling pin
    thick_line(40, 970, 74, 966, 13, WOOD_D)
    thick_line(294, 947, 330, 943, 13, WOOD_D)
    flour_splat(190, 958, 16, alpha=190)

    # ============================================================ ROBOT
    cx = 512
    # arms first (behind body, reaching up to the board)
    # left arm: shoulder -> elbow -> hand under board left end
    thick_line(392, 668, 300, 470, 52, TEAL_D)
    thick_line(300, 470, 268, 262, 46, TEAL)
    circle(300, 470, 34, TEAL_D)
    circle(300, 470, 16, CREAM_D)
    # right arm
    thick_line(632, 668, 724, 470, 52, TEAL_D)
    thick_line(724, 470, 752, 226, 46, TEAL)
    circle(724, 470, 34, TEAL_D)
    circle(724, 470, 16, CREAM_D)
    flour_splat(300, 462, 15, alpha=210)
    flour_splat(724, 462, 13, alpha=210)

    # body
    rrect(392, 612, 632, 908, 70, TEAL)
    rrect(392, 612, 632, 908, 70, TEAL)  # (kept simple; shading below)
    ellipse(452, 720, 44, 120, TEAL_L, alpha=90)           # sheen
    # neck
    rect(478, 584, 546, 640, TEAL_D)
    rect(478, 596, 546, 608, (30, 80, 88))

    # apron
    polygon([(448, 640), (576, 640), (612, 900), (412, 900)], CREAM)
    polygon([(448, 640), (576, 640), (586, 730), (438, 730)], (255, 246, 226))
    thick_line(452, 644, 492, 596, 16, CREAM_D)            # straps
    thick_line(572, 644, 532, 596, 16, CREAM_D)
    rrect(458, 788, 566, 882, 16, CREAM_D)                 # pocket
    rrect(466, 796, 558, 874, 12, (255, 246, 226))
    rect(466, 796, 558, 810, CREAM_D)
    # little heart stitched on the apron bib
    circle(492, 692, 17, (214, 96, 82))
    circle(524, 692, 17, (214, 96, 82))
    polygon([(476, 700), (540, 700), (508, 744)], (214, 96, 82))
    # flour handprint + dust on apron
    flour_splat(462, 756, 17)
    flour_splat(556, 842, 17)
    flour_splat(452, 858, 13, alpha=215)
    flour_splat(580, 700, 11, alpha=200)
    for hx, hy in ((446, 724), (462, 716), (478, 720)):
        thick_line(hx, hy + 16, hx, hy, 9, WHITE, alpha=225)

    # ---- head ----
    # ear caps
    circle(322, 478, 42, TEAL_D)
    circle(322, 478, 24, AMBER)
    circle(702, 478, 42, TEAL_D)
    circle(702, 478, 24, AMBER)
    # antenna with a flour puff on top
    thick_line(512, 330, 512, 268, 12, TEAL_D)
    circle(512, 262, 17, AMBER)
    glow(512, 262, 44, AMBER, peak=80)
    flour_splat(512, 250, 13)
    # head shell
    rrect(330, 318, 694, 628, 130, CREAM)
    rrect(330, 318, 694, 628, 130, CREAM)
    ellipse(420, 392, 90, 52, (255, 250, 238), alpha=150)  # sheen
    arc(512, 478, 176, 150, 20, 160, 10, CREAM_D, alpha=160)  # lower rim shade
    # face panel
    rrect(378, 376, 646, 584, 96, FACE)
    ellipse(460, 424, 96, 34, (86, 110, 126), alpha=110)   # glass sheen

    # glowing eyes: left wide & proud, right squinting with pride
    glow(452, 468, 74, AMBER, peak=120)
    glow(576, 468, 64, AMBER, peak=100)
    ellipse(452, 468, 30, 38, AMBER)                       # wide eye
    ellipse(452, 468, 17, 24, (255, 214, 130))
    circle(442, 452, 9, WHITE)
    arc(576, 486, 34, 30, 195, 345, 15, AMBER)             # squinting happy arc
    # raised proud brows
    arc(452, 430, 36, 22, 200, 330, 10, (255, 214, 150))
    arc(576, 438, 34, 20, 205, 335, 10, (255, 214, 150))
    # rosy cheeks
    ellipse(420, 526, 30, 17, ROSE, alpha=190)
    ellipse(606, 526, 30, 17, ROSE, alpha=190)
    # small determined-proud smile
    arc(512, 512, 34, 26, 25, 155, 11, (255, 214, 150))
    # flour dust all over the face + head (lost the fight with the bag)
    flour_splat(404, 408, 17)
    flour_splat(628, 548, 15)
    flour_splat(512, 566, 12, alpha=215)
    flour_splat(386, 352, 22)
    flour_splat(648, 360, 18)
    flour_splat(512, 336, 15, alpha=220)
    flour_splat(352, 520, 13, alpha=215)
    flour_splat(676, 512, 12, alpha=215)
    circle(470, 540, 6, WHITE, alpha=220)
    circle(560, 420, 5, WHITE, alpha=220)
    circle(428, 486, 5, WHITE, alpha=200)

    # ============================================================ LOAF + BOARD
    glow(512, 170, 300, (255, 220, 160), peak=40)
    # board, tilted — loaf leaning like it might slide off the low end
    rotated_rect(516, 238, 580, 34, -7, WOOD_D)
    rotated_rect(516, 230, 580, 30, -7, WOOD)
    rotated_rect(516, 222, 556, 8, -7, (196, 134, 82))
    ellipse(500, 222, 220, 20, (110, 64, 34), alpha=120)   # loaf shadow on board

    # sagging flap drooping over the board's right edge
    ellipse(738, 196, 58, 78, CRUST_D)
    ellipse(738, 202, 46, 68, CRUST)
    ellipse(726, 232, 28, 36, CRUST_L, alpha=170)
    arc(738, 196, 50, 70, 300, 430, 8, CRUST_D, alpha=140)
    # main body: tall proud dome on the left, slumping shoulder on the right
    ellipse(498, 138, 236, 102, CRUST_D)
    ellipse(490, 128, 230, 98, CRUST)
    ellipse(408, 96, 152, 72, CRUST_L)                     # high dome
    ellipse(636, 142, 112, 64, CRUST)                      # sagging shoulder
    ellipse(392, 76, 96, 38, (246, 206, 142), alpha=150)  # top highlight
    arc(490, 140, 222, 92, 18, 162, 13, CRUST_D, alpha=160)  # bottom crust shade
    # scoring slashes: short curved pale cuts
    for sx, sy in ((330, 104), (448, 78), (566, 96)):
        arc(sx + 34, sy + 26, 44, 30, 205, 320, 16, (250, 228, 186))
        arc(sx + 34, sy + 24, 40, 27, 212, 312, 7, (255, 246, 220))
    # flour dusting on the crust
    flour_splat(428, 66, 15, alpha=205)
    flour_splat(556, 58, 12, alpha=190)
    flour_splat(664, 116, 11, alpha=185)
    flour_splat(322, 132, 10, alpha=180)
    # fold crease where the loaf slumps, plus crust speckles
    arc(688, 150, 34, 74, 290, 420, 9, CRUST_D, alpha=170)
    for px, py in ((300, 170), (380, 196), (470, 204), (560, 196), (640, 186),
                   (350, 140), (520, 150), (610, 128), (440, 120)):
        circle(px, py, 5, CRUST_D, alpha=130)
    # crumbs about to fall off the drooping end
    circle(782, 300, 8, CRUST_L)
    circle(752, 332, 6, CRUST)
    circle(800, 342, 5, CRUST_L)

    # hands gripping the board ends, drawn over board and loaf edge
    for hx, hy in ((252, 258), (768, 198)):
        circle(hx, hy, 30, TEAL)
        for f in range(3):
            thick_line(hx - 16 + f * 16, hy + 8, hx - 16 + f * 16, hy - 24, 13, TEAL_L)
        flour_splat(hx, hy + 16, 10, alpha=210)

    # ---- floating flour dust puffs + sparkles of pride ----
    for px, py, pr, al in ((238, 356, 34, 90), (800, 330, 40, 80), (176, 560, 28, 70),
                           (858, 560, 32, 75), (300, 150, 24, 70), (716, 96, 26, 65)):
        for rr, aa in ((pr, al // 3), (pr * 2 // 3, al // 2), (pr // 3, al)):
            circle(px, py, rr, WHITE, alpha=aa)
            circle(px + pr // 2, py + 8, rr * 2 // 3, WHITE, alpha=aa)
    for sx, sy, s in ((250, 210, 16), (806, 150, 13), (862, 452, 15), (168, 716, 13), (700, 640, 11)):
        polygon([(sx, sy - s), (sx + s // 3, sy - s // 3), (sx + s, sy),
                 (sx + s // 3, sy + s // 3), (sx, sy + s), (sx - s // 3, sy + s // 3),
                 (sx - s, sy), (sx - s // 3, sy - s // 3)], (255, 224, 150))

    # ---- warm vignette ----
    for i in range(90):
        a = int(70 * (1 - i / 90))
        rect(0, i, W, i, (80, 40, 24), alpha=a // 2)
        rect(0, H - 1 - i, W, H - 1 - i, (80, 40, 24), alpha=a)
        rect(i, 0, i, H, (80, 40, 24), alpha=a // 2)
        rect(W - 1 - i, 0, W - 1 - i, H, (80, 40, 24), alpha=a // 2)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    try:
        os.makedirs("/output", exist_ok=True)
        size = write_png("/output/entry.png")
        print(f"wrote /output/entry.png ({size} bytes, {W}x{H})")
    except OSError:
        size = write_png("entry.png")
        print(f"wrote entry.png ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
