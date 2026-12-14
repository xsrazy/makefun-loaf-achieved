#!/usr/bin/env python3
"""Loaf Achieved.

A tiny flour-dusted kitchen robot proudly lifts its first sourdough on a
bread board that tilts a little too far, so the loaf is escaping over the
far edge.  Deterministic procedural drawing, Python standard library only.
Renders internally at 1536x1536 and box-downsamples to a 768x768 PNG.
"""

import math
import os
import struct
import zlib

OUT_W = 768
OUT_H = 768
SS = 2
W = OUT_W * SS
H = OUT_H * SS

# Palette (design specification).
CREAM = (0xF8, 0xE2, 0xBE)
HONEY = (0xEE, 0xBE, 0x91)
TEAL = (0x3F, 0x91, 0x97)
TEAL_LIGHT = (0x70, 0xBE, 0xB8)
TEAL_DEEP = (0x23, 0x5B, 0x67)
APRON = (0xE2, 0x74, 0x48)
APRON_LIGHT = (0xF8, 0x9D, 0x63)
FLOUR = (0xFF, 0xFA, 0xE7)
CRUST = (0xAE, 0x5B, 0x2B)
BREAD_GOLD = (0xDE, 0x91, 0x48)
WOOD = (0x85, 0x4C, 0x30)
COUNTER = (0x5C, 0x37, 0x2B)
INK = (0x2B, 0x2A, 0x33)
YELLOW = (0xFF, 0xC9, 0x3D)
CHEEK = (0xF2, 0x9B, 0x7A)
WHITE = (0xFF, 0xFF, 0xFF)

buf = bytearray(W * H * 3)


def clamp(v, lo=0, hi=255):
    return lo if v < lo else hi if v > hi else int(v)


def blend_at(x, y, color, alpha=1.0):
    if x < 0 or y < 0 or x >= W or y >= H:
        return
    i = (y * W + x) * 3
    if alpha >= 1.0:
        buf[i] = color[0]
        buf[i + 1] = color[1]
        buf[i + 2] = color[2]
    elif alpha > 0.0:
        a = alpha
        b = 1.0 - a
        buf[i] = clamp(buf[i] * b + color[0] * a)
        buf[i + 1] = clamp(buf[i + 1] * b + color[1] * a)
        buf[i + 2] = clamp(buf[i + 2] * b + color[2] * a)


def sx(v):
    return v * SS


def fill_rect(x0, y0, x1, y1, color, alpha=1.0):
    xa, xb = max(0, int(sx(x0))), min(W, int(sx(x1)))
    ya, yb = max(0, int(sx(y0))), min(H, int(sx(y1)))
    if alpha >= 1.0:
        row = bytes(color) * max(0, xb - xa)
        for y in range(ya, yb):
            i = (y * W + xa) * 3
            buf[i:i + len(row)] = row
    else:
        for y in range(ya, yb):
            for x in range(xa, xb):
                blend_at(x, y, color, alpha)


def rounded_rect(x0, y0, x1, y1, radius, color, alpha=1.0):
    xa, xb = int(sx(x0)), int(sx(x1))
    ya, yb = int(sx(y0)), int(sx(y1))
    r = sx(radius)
    for y in range(max(0, ya), min(H, yb)):
        cy = min(max(y, ya + r), yb - r - 1)
        for x in range(max(0, xa), min(W, xb)):
            cx = min(max(x, xa + r), xb - r - 1)
            if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r:
                blend_at(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0, angle_deg=0.0):
    cxp, cyp = sx(cx), sx(cy)
    rxp, ryp = sx(rx), sx(ry)
    reach = int(max(rxp, ryp)) + 2
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    for y in range(max(0, int(cyp) - reach), min(H, int(cyp) + reach + 1)):
        dy = y - cyp
        for x in range(max(0, int(cxp) - reach), min(W, int(cxp) + reach + 1)):
            dx = x - cxp
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / rxp) * (u / rxp) + (v / ryp) * (v / ryp) <= 1.0:
                blend_at(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(points, color, alpha=1.0):
    pts = [(sx(px), sx(py)) for px, py in points]
    xa = max(0, int(min(p[0] for p in pts)))
    xb = min(W - 1, int(max(p[0] for p in pts)) + 1)
    ya = max(0, int(min(p[1] for p in pts)))
    yb = min(H - 1, int(max(p[1] for p in pts)) + 1)
    n = len(pts)
    for y in range(ya, yb + 1):
        for x in range(xa, xb + 1):
            inside = False
            j = n - 1
            for i in range(n):
                xi, yi = pts[i]
                xj, yj = pts[j]
                if (yi > y) != (yj > y):
                    x_at = xi + (y - yi) * (xj - xi) / (yj - yi)
                    if x < x_at:
                        inside = not inside
                j = i
            if inside:
                blend_at(x, y, color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=1.0):
    ax, ay, bx, by = sx(x0), sx(y0), sx(x1), sx(y1)
    r = sx(width) / 2.0
    xa = max(0, int(min(ax, bx) - r - 1))
    xb = min(W - 1, int(max(ax, bx) + r + 1))
    ya = max(0, int(min(ay, by) - r - 1))
    yb = min(H - 1, int(max(ay, by) + r + 1))
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy or 1.0
    for y in range(ya, yb + 1):
        for x in range(xa, xb + 1):
            t = ((x - ax) * dx + (y - ay) * dy) / length2
            t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
            px, py = ax + t * dx, ay + t * dy
            if (x - px) * (x - px) + (y - py) * (y - py) <= r * r:
                blend_at(x, y, color, alpha)


def polyline(points, width, color, alpha=1.0):
    for i in range(len(points) - 1):
        thick_line(points[i][0], points[i][1],
                   points[i + 1][0], points[i + 1][1], width, color, alpha)


def arc(cx, cy, rx, ry, start_deg, end_deg, width, color, alpha=1.0, steps=40):
    pts = []
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, width, color, alpha)


def flour_blob(cx, cy, scale, alpha=0.92):
    """Irregular cluster of soft white circles: a dusting of flour."""
    blobs = [(0, 0, 16), (-15, 5, 11), (15, 4, 12), (-7, -9, 10),
             (9, -8, 9), (0, 10, 10), (-22, -2, 7), (23, -3, 7)]
    for dx, dy, r in blobs:
        circle(cx + dx * scale, cy + dy * scale, r * scale, FLOUR, alpha)


def draw_background():
    # Warm vertical gradient wall.
    for y in range(H):
        t = y / H
        color = tuple(clamp(HONEY[i] * (1 - t) + CREAM[i] * t) for i in range(3))
        fill_rect(0, y / SS, OUT_W, (y + 1) / SS, color)
    # Soft sun disc high right, behind the escaping loaf.
    circle(648, 122, 78, FLOUR, 0.22)
    # Faint wall tiles.
    for gx in range(64, OUT_W, 96):
        thick_line(gx, 0, gx, 612, 2, HONEY, 0.45)
    for gy in range(64, 612, 96):
        thick_line(0, gy, OUT_W, gy, 2, HONEY, 0.45)
    # Shelf with jars, upper left.
    rounded_rect(48, 150, 218, 166, 6, WOOD)
    rounded_rect(48, 162, 218, 170, 4, COUNTER, 0.55)
    for jx, jh, lid in ((70, 58, APRON), (118, 74, TEAL), (168, 50, BREAD_GOLD)):
        rounded_rect(jx, 150 - jh, jx + 36, 152, 8, FLOUR, 0.85)
        rounded_rect(jx - 2, 150 - jh - 12, jx + 40, 150 - jh + 4, 6, lid)
        ellipse(jx + 18, 150 - jh / 2, 10, jh / 3, HONEY, 0.55)
    # Small wall clock, far right, keeping clear of the loaf's slide path.
    circle(714, 262, 30, TEAL_DEEP, 0.8)
    circle(714, 262, 24, FLOUR, 0.95)
    thick_line(714, 262, 714, 246, 5, INK)
    thick_line(714, 262, 726, 268, 5, INK)
    # Counter: top slab and front face.
    fill_rect(0, 612, OUT_W, OUT_H, COUNTER)
    fill_rect(0, 612, OUT_W, 644, WOOD)
    fill_rect(0, 612, OUT_W, 620, BREAD_GOLD, 0.65)
    for gx in range(40, OUT_W, 128):
        thick_line(gx, 656, gx, OUT_H, 3, INK, 0.18)
    # Grounding shadow under the robot.
    ellipse(330, 652, 210, 26, INK, 0.22)
    ellipse(560, 652, 150, 20, INK, 0.14)


def draw_flour_cloud():
    # Puff of flour bursting behind the robot's head.
    puffs = [(196, 218, 52), (238, 178, 58), (300, 160, 50), (362, 182, 46),
             (398, 224, 38), (168, 272, 40), (408, 282, 30), (268, 140, 34)]
    for cx, cy, r in puffs:
        circle(cx, cy, r, FLOUR, 0.34)
    for cx, cy, r in puffs:
        circle(cx, cy, r * 0.62, FLOUR, 0.30)
    # Drifting specks.
    specks = [(150, 190, 7), (428, 168, 8), (452, 232, 6), (132, 318, 6),
              (330, 108, 7), (478, 300, 5), (118, 238, 5)]
    for cx, cy, r in specks:
        circle(cx, cy, r, FLOUR, 0.9)


def draw_robot_body():
    # Legs and feet on the counter.
    thick_line(272, 596, 266, 644, 30, TEAL_DEEP)
    thick_line(366, 596, 374, 644, 30, TEAL_DEEP)
    ellipse(258, 650, 42, 15, INK)
    ellipse(384, 650, 42, 15, INK)
    ellipse(258, 645, 38, 12, TEAL_DEEP)
    ellipse(384, 645, 38, 12, TEAL_DEEP)
    # Torso.
    rounded_rect(222, 384, 428, 622, 54, TEAL_DEEP)
    rounded_rect(230, 392, 420, 614, 48, TEAL)
    ellipse(282, 470, 34, 96, TEAL_LIGHT, 0.45)
    # Belly panel rivets.
    for ry in (428, 470, 512):
        circle(246, ry, 5, TEAL_DEEP, 0.8)
        circle(404, ry, 5, TEAL_DEEP, 0.8)
    # Apron: bib, skirt, straps, pocket.
    thick_line(268, 398, 300, 452, 16, APRON)
    thick_line(382, 398, 352, 452, 16, APRON)
    polygon([(282, 446), (370, 446), (402, 606), (250, 606)], APRON)
    polygon([(282, 446), (370, 446), (380, 520), (272, 520)], APRON_LIGHT, 0.55)
    polyline([(282, 446), (370, 446), (402, 606), (250, 606), (282, 446)],
             6, COUNTER, 0.55)
    rounded_rect(296, 528, 360, 586, 12, APRON_LIGHT)
    polyline([(296, 528), (360, 528), (360, 586), (296, 586), (296, 528)],
             5, COUNTER, 0.6)
    # Wooden spoon tucked in the pocket.
    thick_line(344, 532, 366, 478, 10, WOOD)
    ellipse(370, 468, 15, 20, BREAD_GOLD, 1.0, 24)
    # Waist tie bow at the side.
    ellipse(240, 500, 22, 13, APRON_LIGHT, 1.0, -28)
    ellipse(238, 528, 22, 13, APRON, 1.0, 28)
    circle(250, 514, 9, APRON_LIGHT)
    # Flour all over the apron.
    flour_blob(318, 486, 0.95)
    flour_blob(286, 566, 0.7, 0.85)
    flour_blob(368, 580, 0.6, 0.85)
    circle(330, 606, 12, FLOUR, 0.8)


def draw_robot_head():
    # Antenna with a proud little bulb.
    thick_line(286, 212, 286, 168, 10, TEAL_DEEP)
    circle(286, 156, 17, TEAL_DEEP)
    circle(286, 156, 12, YELLOW)
    circle(282, 151, 4, WHITE)
    # Ear dials.
    circle(202, 302, 27, TEAL_DEEP)
    circle(202, 302, 18, APRON)
    circle(202, 302, 8, YELLOW)
    circle(372, 302, 27, TEAL_DEEP)
    circle(372, 302, 18, APRON)
    circle(372, 302, 8, YELLOW)
    # Head shell and face plate.
    rounded_rect(196, 207, 375, 393, 62, TEAL_DEEP)
    rounded_rect(204, 215, 367, 385, 56, TEAL)
    rounded_rect(224, 238, 352, 368, 44, FLOUR)
    ellipse(258, 268, 30, 52, WHITE, 0.55)
    # Left eye: wide open, looking up at the loaf.
    ellipse(268, 300, 27, 32, INK)
    ellipse(268, 300, 23, 28, WHITE)
    circle(274, 292, 14, YELLOW)
    circle(276, 290, 7, INK)
    circle(280, 285, 3, WHITE)
    # Right eye: squeezed shut in a proud squint.
    arc(322, 306, 21, 15, 195, 345, 9, INK)
    # Raised proud brow over the squint, surprised brow over open eye.
    arc(322, 282, 22, 12, 200, 340, 7, TEAL_DEEP)
    arc(268, 258, 24, 12, 205, 335, 7, TEAL_DEEP)
    # Cheeks.
    ellipse(242, 336, 17, 11, CHEEK, 0.85)
    ellipse(338, 336, 17, 11, CHEEK, 0.85)
    # Big triumphant open grin: dark mouth, white teeth, pink tongue.
    ellipse(290, 342, 30, 20, INK)
    fill_rect(262, 322, 318, 342, FLOUR)
    polygon([(266, 340), (314, 340), (306, 356), (274, 356)], WHITE)
    ellipse(290, 356, 15, 7, CHEEK)
    arc(290, 338, 30, 21, 8, 172, 6, INK)
    # Neck.
    fill_rect(272, 384, 306, 404, TEAL_DEEP)
    # Flour on forehead, cheek and chin.
    flour_blob(252, 232, 0.85)
    flour_blob(342, 352, 0.55, 0.9)
    circle(232, 322, 10, FLOUR, 0.9)
    circle(312, 224, 9, FLOUR, 0.9)


def draw_arms_and_board():
    # Far arm reaching far under the board (drawn first, darker), bent
    # at the elbow so it reads as straining under the load.
    thick_line(404, 486, 478, 478, 32, TEAL_DEEP)
    thick_line(478, 478, 552, 448, 28, TEAL_DEEP)
    # Near arm, shorter and brighter.
    thick_line(396, 512, 446, 452, 36, TEAL_DEEP)
    thick_line(396, 512, 446, 452, 27, TEAL)
    thick_line(446, 452, 468, 410, 27, TEAL)

    # The tilted bread board, sloping down to the right; its tip stops
    # short of the loaf's right edge so the loaf visibly overhangs.
    board_top = [(358, 344), (662, 414), (654, 446), (350, 376)]
    polygon(board_top, WOOD)
    polygon([(350, 376), (654, 446), (654, 459), (350, 389)], COUNTER)
    polyline([(358, 344), (662, 414)], 7, BREAD_GOLD, 0.8)
    # Wood grain running along the slope.
    for off in (11, 21):
        thick_line(374, 344 + off + 4, 646, 414 + off - 2, 4, COUNTER, 0.5)
    # Handle hole near the robot end.
    ellipse(394, 364, 15, 9, COUNTER, 0.9, 13)
    ellipse(394, 364, 10, 5, HONEY, 0.9, 13)
    # Flour dusting streaked along the board surface.
    thick_line(428, 364, 556, 394, 12, FLOUR, 0.7)
    thick_line(482, 380, 612, 408, 9, FLOUR, 0.55)
    flour_blob(458, 374, 0.55, 0.75)

    # Hands gripping under the board, fingers curling over the edge.
    ellipse(472, 410, 24, 18, TEAL_DEEP)
    ellipse(472, 406, 20, 14, TEAL_LIGHT)
    for fx in (456, 472, 488):
        thick_line(fx, 406, fx + 4, 386, 11, TEAL_LIGHT)
    ellipse(558, 448, 24, 18, TEAL_DEEP)
    ellipse(558, 444, 20, 14, TEAL)
    for fx in (542, 558, 574):
        thick_line(fx, 444, fx + 4, 424, 11, TEAL)


def draw_bread():
    # Shadow the loaf casts on the board.
    ellipse(592, 430, 88, 15, INK, 0.28, 13)
    # Main loaf body: a wide oval boule tipped toward the drop, its
    # right edge hanging past the end of the board.
    ellipse(588, 364, 90, 56, CRUST, 1.0, 13)
    ellipse(588, 356, 86, 52, BREAD_GOLD, 1.0, 13)
    ellipse(570, 340, 60, 34, (0xEE, 0xB0, 0x62), 0.9, 13)
    # Darker baked underside along the lower rim.
    arc(588, 362, 84, 52, 20, 148, 12, CRUST, 0.95)
    # Scoring slashes: short pale curves kept well inside the crust.
    for cx, cy in ((540, 336), (580, 324), (618, 330)):
        arc(cx, cy, 17, 8, 205, 335, 8, FLOUR, 0.95)
        arc(cx, cy + 2, 17, 8, 205, 335, 4, CREAM, 0.9)
    # Flour dusting on the crust.
    flour_blob(552, 356, 0.6, 0.7)
    circle(632, 356, 10, FLOUR, 0.65)
    circle(598, 310, 8, FLOUR, 0.65)
    # Crumbs and flour puffs tumbling off the edge: it is escaping.
    crumbs = [(676, 442, 8), (694, 478, 7), (682, 516, 6), (706, 548, 5),
              (664, 478, 5), (718, 442, 5)]
    for cx, cy, r in crumbs:
        circle(cx, cy, r, BREAD_GOLD)
        circle(cx - 2, cy - 2, max(2, r // 2), FLOUR, 0.85)
    for cx, cy, r in ((688, 420, 15), (712, 486, 12), (672, 552, 10)):
        circle(cx, cy, r, FLOUR, 0.55)
    # Motion arcs showing the slide, hugging the loaf's right side.
    arc(600, 360, 100, 72, -34, 18, 6, COUNTER, 0.5)
    arc(600, 360, 114, 84, -26, 10, 5, COUNTER, 0.35)


def draw_foreground():
    # Flour sack slumped at the left of the counter.
    polygon([(66, 650), (78, 560), (150, 552), (164, 650)], CREAM)
    polygon([(78, 560), (150, 552), (146, 578), (82, 584)], FLOUR)
    polyline([(66, 650), (78, 560), (150, 552), (164, 650)], 6, WOOD, 0.7)
    ellipse(114, 614, 26, 20, APRON, 0.9)
    ellipse(114, 614, 16, 12, APRON_LIGHT, 0.9)
    flour_blob(116, 556, 0.8)
    # Spilled flour trail across the counter: flat soft piles.
    for cx, cy, rx in ((226, 650, 34), (508, 644, 28), (626, 636, 22)):
        ellipse(cx, cy, rx, 8, FLOUR, 0.55)
        ellipse(cx - rx // 3, cy - 4, rx // 2, 6, FLOUR, 0.55)
    # Small bowl right side.
    polygon([(648, 596), (736, 596), (718, 642), (666, 642)], TEAL)
    ellipse(692, 596, 44, 12, TEAL_LIGHT)
    ellipse(692, 594, 34, 8, FLOUR)


def downsample():
    rows = []
    for y in range(OUT_H):
        row = bytearray(OUT_W * 3)
        base0 = (2 * y) * W * 3
        base1 = (2 * y + 1) * W * 3
        for x in range(OUT_W):
            i0 = base0 + 2 * x * 3
            i1 = base1 + 2 * x * 3
            o = x * 3
            row[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3] + 2) // 4
            row[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4] + 2) // 4
            row[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5] + 2) // 4
        rows.append(b"\x00" + bytes(row))
    return b"".join(rows)


def png_bytes(raw):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", OUT_W, OUT_H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    draw_background()
    draw_flour_cloud()
    draw_robot_body()
    draw_robot_head()
    draw_arms_and_board()
    draw_bread()
    draw_foreground()
    data = png_bytes(downsample())
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.png", "wb") as fh:
            fh.write(data)
        os.chmod("/output/entry.png", 0o644)
    except OSError:
        with open("entry.png", "wb") as fh:
            fh.write(data)
        os.chmod("entry.png", 0o644)


if __name__ == "__main__":
    main()
