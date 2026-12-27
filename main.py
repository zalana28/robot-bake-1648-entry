#!/usr/bin/env python3
"""One Image: A Friendly Robot Trying to Bake Bread.

A tiny, earnest kitchen robot -- chef hat askew, dusted head-to-toe in
flour -- proudly presents a hilariously lopsided sourdough loaf: one
side puffed up like a hill, the other slumped over the edge of its
board. Painted fresh with Pillow at 2x supersampling, deterministic,
no text anywhere in the picture.

Output path resolution: $OUTPUT_PATH if set, else $OUTPUT_DIR/entry.png,
else /output/entry.png when that directory exists, else entry.png next
to this file.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = H = 1024
CW, CH = W * S, H * S


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


# ---------------------------------------------------------------- palette
CREAM = (252, 238, 214)
PEACH = (247, 214, 178)
WALL_D = (238, 196, 155)
SAGE = (151, 178, 152)
SAGE_D = (122, 155, 128)
SAGE_L = (178, 201, 176)
TEAL = (43, 94, 96)
TEAL_D = (30, 68, 72)
MINT = (168, 216, 199)
MINT_D = (124, 186, 166)
ORANGE = (238, 127, 71)
ORANGE_D = (205, 96, 48)
CORAL = (232, 104, 92)
PINK = (250, 178, 168)
WOOD = (176, 118, 72)
WOOD_D = (140, 88, 50)
WOOD_L = (205, 152, 99)
CRUST = (196, 122, 54)
CRUST_D = (158, 88, 38)
CRUST_L = (232, 168, 94)
CRUMB = (250, 226, 178)
FLOUR = (255, 252, 244)
INK = (74, 52, 44)
SCREEN = (38, 62, 70)
YOLK = (248, 183, 64)
LEAF = (96, 150, 96)
LEAF_D = (70, 120, 74)


def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def thick_line(d, seq, color, width, joint=True):
    d.line(pts(seq), fill=color, width=int(sc(width)), joint="curve")
    if joint:
        r = width / 2
        for x, y in (seq[0], seq[-1]):
            d.ellipse(box(x - r, y - r, x + r, y + r), fill=color)


def blob(d, seq, fill, outline=None, width=4):
    d.polygon(pts(seq), fill=fill)
    if outline:
        thick_line(d, seq + [seq[0]], outline, width)


def heart(d, cx, cy, size, color):
    seq = []
    for i in range(61):
        t = i / 60 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        seq.append((cx + x * size / 16, cy - y * size / 16))
    d.polygon(pts(seq), fill=color)


def star(d, cx, cy, r, color):
    seq = []
    for i in range(8):
        ang = i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.32
        seq.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts(seq), fill=color)


def steam(d, cx, cy, scale, color):
    """A lazy S-curl of steam."""
    seq = []
    for i in range(41):
        t = i / 40
        seq.append((cx + math.sin(t * math.pi * 2.2) * 16 * scale,
                    cy - t * 92 * scale))
    thick_line(d, seq, color, 9 * scale)


def gradient(top, bottom, y0=0, y1=H):
    small = Image.new("RGB", (1, 256))
    for i in range(256):
        t = i / 255
        small.putpixel((0, i), tuple(int(top[c] + (bottom[c] - top[c]) * t)
                                     for c in range(3)))
    return small.resize((CW, int(sc(y1 - y0))))


def main():
    rng = random.Random(20261228)
    img = Image.new("RGB", (CW, CH), CREAM)
    img.paste(gradient((253, 240, 216), (244, 205, 165), 0, 880), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ------------------------------------------------------ backsplash tiles
    for row in range(6):
        for col in range(13):
            x = col * 84 - (42 if row % 2 else 0)
            y = 548 + row * 56
            shade = (SAGE, SAGE_L, SAGE)[(row + col) % 3]
            d.rounded_rectangle(box(x + 3, y + 3, x + 81, y + 53),
                                radius=sc(7), fill=shade)
    d.rectangle(box(0, 540, W, 552), fill=WOOD_D)

    # ------------------------------------------------------------ window
    # warm light spilling in
    glow = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.polygon(pts([(90, 430), (330, 430), (560, 880), (60, 880)]),
               fill=(255, 224, 150, 52))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(sc(18))))
              .convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    d.rounded_rectangle(box(62, 78, 338, 452), radius=sc(26), fill=WOOD_D)
    d.rounded_rectangle(box(78, 94, 322, 436), radius=sc(18), fill=(183, 222, 226))
    # sky, sun, hills outside
    d.ellipse(box(112, 118, 196, 202), fill=(255, 214, 110))
    d.ellipse(box(104, 110, 188, 194), fill=(255, 226, 140))
    for cx, cy, r in [(258, 150, 34), (292, 162, 26), (228, 166, 24)]:
        d.ellipse(box(cx - r, cy - r * 0.62, cx + r, cy + r * 0.62),
                  fill=(255, 250, 238))
    blob(d, bez((78, 436), (78, 330), (170, 318), (240, 372)) +
            bez((240, 372), (300, 410), (322, 404), (322, 436)),
         (146, 190, 140))
    blob(d, bez((78, 436), (120, 378), (210, 386), (322, 420)) +
            [(322, 436), (78, 436)], (112, 166, 112))
    # little wheat sprigs outside
    for wx in (120, 150, 282):
        thick_line(d, [(wx, 436), (wx - 4, 386)], (214, 168, 84), 4)
        for k in range(4):
            yy = 392 + k * 10
            d.ellipse(box(wx - 13, yy, wx - 2, yy + 12), fill=(232, 188, 96))
            d.ellipse(box(wx + 2, yy, wx + 13, yy + 12), fill=(232, 188, 96))
    # window cross bars
    d.rectangle(box(193, 94, 207, 436), fill=WOOD_D)
    d.rectangle(box(78, 256, 322, 270), fill=WOOD_D)
    # curtains with dots
    for side, x0 in (("l", 62), ("r", 262)):
        seq = [(x0, 78), (x0 + 76, 78), (x0 + 66, 300)]
        seq += [(x0 + 66 - i * 11, 300 + (18 if i % 2 else 0)) for i in range(7)]
        seq += [(x0 + 4, 300)]
        blob(d, seq, CORAL, ORANGE_D, 3)
        for _ in range(16):
            dx, dy = x0 + rng.uniform(10, 62), rng.uniform(96, 288)
            d.ellipse(box(dx - 4, dy - 4, dx + 4, dy + 4), fill=(255, 220, 205))
    d.rounded_rectangle(box(48, 62, 352, 84), radius=sc(11), fill=WOOD)
    d.ellipse(box(38, 58, 62, 82), fill=WOOD_D)
    d.ellipse(box(338, 58, 362, 82), fill=WOOD_D)
    # plant on the sill
    d.rounded_rectangle(box(150, 438, 252, 458), radius=sc(8), fill=WOOD)
    blob(d, [(176, 438), (226, 438), (218, 486), (184, 486)], ORANGE, ORANGE_D, 3)
    for ang in (-0.9, -0.45, 0.0, 0.45, 0.9):
        ex, ey = 201 + math.sin(ang) * 52, 438 - math.cos(ang) * 56
        thick_line(d, [(201, 440), (ex, ey)], LEAF_D, 5)
        d.ellipse(box(ex - 15, ey - 11, ex + 15, ey + 11), fill=LEAF)

    # ------------------------------------------------------ shelf + jars
    d.rounded_rectangle(box(676, 238, 982, 258), radius=sc(8), fill=WOOD)
    d.polygon(pts([(700, 258), (728, 258), (700, 292)]), fill=WOOD_D)
    d.polygon(pts([(930, 258), (958, 258), (958, 292)]), fill=WOOD_D)
    jars = [(706, 168, 58, 70, (244, 196, 110)), (778, 146, 64, 92, FLOUR),
            (856, 176, 52, 62, (232, 140, 120)), (920, 158, 48, 80, (196, 222, 190))]
    for jx, jy, jw, jh, fill in jars:
        d.rounded_rectangle(box(jx, jy, jx + jw, jy + jh), radius=sc(12),
                            fill=fill, outline=WOOD_D, width=int(sc(3)))
        d.rounded_rectangle(box(jx - 3, jy - 16, jx + jw + 3, jy + 2),
                            radius=sc(8), fill=WOOD)
        d.ellipse(box(jx + 8, jy + 14, jx + 20, jy + jh - 16),
                  fill=(255, 255, 255, 90))
        heart(d, jx + jw / 2, jy + jh / 2 + 4, 11, CORAL)
    # hanging utensils under the shelf
    for ux, kind in [(716, "spoon"), (792, "whisk"), (868, "spatula"), (938, "ladle")]:
        thick_line(d, [(ux, 258), (ux, 292)], WOOD_D, 4)
        if kind == "spoon":
            thick_line(d, [(ux, 292), (ux, 348)], WOOD_L, 9)
            d.ellipse(box(ux - 17, 344, ux + 17, 392), fill=WOOD_L, outline=WOOD_D,
                      width=int(sc(3)))
        elif kind == "whisk":
            thick_line(d, [(ux, 292), (ux, 326)], TEAL, 10)
            for off in (-20, -10, 0, 10, 20):
                thick_line(d, bez((ux, 326), (ux + off, 356), (ux + off, 384),
                                  (ux, 396), 16), (170, 178, 182), 4)
        elif kind == "spatula":
            thick_line(d, [(ux, 292), (ux, 344)], WOOD_L, 9)
            d.rounded_rectangle(box(ux - 22, 342, ux + 22, 394), radius=sc(10),
                                fill=CORAL, outline=ORANGE_D, width=int(sc(3)))
        else:
            thick_line(d, [(ux, 292), (ux, 352)], (170, 178, 182), 8)
            d.pieslice(box(ux - 26, 340, ux + 26, 392), 0, 180,
                       fill=(196, 204, 208), outline=(140, 150, 154),
                       width=int(sc(3)))

    # clock (hands only, no numerals)
    d.ellipse(box(356, 60, 452, 156), fill=FLOUR, outline=TEAL, width=int(sc(9)))
    for k in range(12):
        a = k * math.pi / 6
        r0 = 37 if k % 3 else 31
        thick_line(d, [(404 + r0 * math.sin(a), 108 - r0 * math.cos(a)),
                       (404 + 41 * math.sin(a), 108 - 41 * math.cos(a))], TEAL, 4)
    thick_line(d, [(404, 108), (404 + 23, 108 - 12)], INK, 7)
    thick_line(d, [(404, 108), (404 - 7, 108 - 33)], INK, 5)
    d.ellipse(box(397, 101, 411, 115), fill=ORANGE)

    # string lights across the top
    wire = []
    for i in range(81):
        t = i / 80
        wire.append((t * W, 26 + math.sin(t * math.pi * 3) * 16 + 14))
    thick_line(d, wire, (120, 86, 66), 3, joint=False)
    bulb_cols = [YOLK, CORAL, MINT_D, (250, 196, 120)]
    for i in range(13):
        t = (i + 0.5) / 13
        bx, by = t * W, 26 + math.sin(t * math.pi * 3) * 16 + 14
        thick_line(d, [(bx, by), (bx, by + 14)], (120, 86, 66), 3)
        d.ellipse(box(bx - 10, by + 12, bx + 10, by + 36), fill=bulb_cols[i % 4])
        d.ellipse(box(bx - 4, by + 17, bx + 2, by + 25), fill=(255, 250, 230))

    # ------------------------------------------------------------ counter
    d.rectangle(box(0, 872, W, 904), fill=WOOD)
    d.rectangle(box(0, 872, W, 882), fill=WOOD_L)
    for gx in range(9):                      # wood grain
        gy = 886 + (gx % 3) * 6
        thick_line(d, bez((gx * 128 - 40, gy), (gx * 128 + 30, gy - 4),
                          (gx * 128 + 80, gy + 4), (gx * 128 + 130, gy), 20),
                   WOOD_D, 2)
    d.rectangle(box(0, 904, W, H), fill=TEAL)
    for cx0 in (36, 286, 536, 786):
        d.rounded_rectangle(box(cx0, 922, cx0 + 202, 1006), radius=sc(14),
                            outline=TEAL_D, width=int(sc(5)))
        d.rounded_rectangle(box(cx0 + 66, 936, cx0 + 136, 950), radius=sc(7),
                            fill=YOLK)

    # soft shadow under the robot + props
    sh = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse(box(300, 842, 730, 896), fill=(90, 50, 30, 90))
    sd.ellipse(box(60, 852, 300, 892), fill=(90, 50, 30, 70))
    sd.ellipse(box(740, 848, 990, 892), fill=(90, 50, 30, 70))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    sh.filter(ImageFilter.GaussianBlur(sc(10))))
              .convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ------------------------------------------------- left props: flour sack
    blob(d, bez((96, 876), (82, 760), (104, 700), (150, 688)) +
            bez((150, 688), (196, 700), (222, 762), (214, 876)) + [(96, 876)],
         (240, 220, 188), WOOD_D, 4)
    d.rounded_rectangle(box(104, 676, 208, 712), radius=sc(14), fill=(226, 200, 160),
                        outline=WOOD_D, width=int(sc(3)))
    d.ellipse(box(122, 664, 192, 694), fill=FLOUR)          # flour mound in sack
    heart(d, 156, 786, 26, CORAL)
    thick_line(d, bez((112, 826), (140, 838), (176, 838), (202, 824), 20), WOOD_D, 3)
    # spilled flour + scoop
    d.ellipse(box(196, 852, 316, 884), fill=FLOUR)
    d.ellipse(box(232, 842, 292, 868), fill=FLOUR)
    thick_line(d, [(268, 856), (312, 828)], WOOD_L, 10)
    d.ellipse(box(238, 842, 282, 872), fill=WOOD_L, outline=WOOD_D, width=int(sc(3)))
    d.ellipse(box(244, 840, 276, 862), fill=FLOUR)
    # rolling pin leaning on the sack
    thick_line(d, [(70, 856), (196, 790)], WOOD_L, 30)
    thick_line(d, [(52, 866), (82, 848)], WOOD_D, 14)
    thick_line(d, [(188, 796), (220, 778)], WOOD_D, 14)
    thick_line(d, [(86, 846), (182, 794)], (226, 184, 130), 8)

    # ---------------------------------------------- right props: bowl + bottle
    blob(d, bez((768, 800), (776, 862), (820, 884), (864, 884)) +
            bez((864, 884), (908, 884), (944, 858), (950, 800)) + [(768, 800)],
         CORAL, ORANGE_D, 4)
    d.ellipse(box(762, 782, 956, 818), fill=(244, 132, 116), outline=ORANGE_D,
              width=int(sc(4)))
    d.ellipse(box(784, 788, 934, 812), fill=CRUMB)          # dough in the bowl
    d.ellipse(box(820, 778, 898, 806), fill=(252, 234, 196))
    thick_line(d, [(902, 796), (962, 726)], WOOD_L, 11)    # spoon resting
    d.ellipse(box(946, 700, 982, 740), fill=WOOD_L, outline=WOOD_D, width=int(sc(3)))
    heart(d, 859, 848, 15, (255, 226, 210))
    # milk bottle
    blob(d, [(724, 876), (724, 792), (738, 762), (738, 736), (764, 736),
             (764, 762), (778, 792), (778, 876)], (250, 248, 240), (170, 178, 182), 3)
    d.rounded_rectangle(box(734, 722, 768, 742), radius=sc(6), fill=TEAL)
    d.rounded_rectangle(box(732, 806, 770, 848), radius=sc(8), fill=MINT)
    heart(d, 751, 828, 10, TEAL)
    # eggs in a little dish
    d.ellipse(box(896, 856, 992, 886), fill=TEAL)
    for ex, ey in [(922, 838), (950, 832), (936, 852)]:
        d.ellipse(box(ex - 17, ey - 22, ex + 17, ey + 22), fill=(252, 240, 220),
                  outline=(214, 188, 156), width=int(sc(2)))

    # ============================================================ THE ROBOT
    # legs + shoes (feet planted on the counter, flour footprints)
    for lx, shoe in [(448, ORANGE), (548, ORANGE)]:
        d.rounded_rectangle(box(lx, 768, lx + 34, 848), radius=sc(14), fill=MINT_D)
        for ry in (792, 814):
            thick_line(d, [(lx + 3, ry), (lx + 31, ry)], TEAL, 4)
        blob(d, bez((lx - 14, 876), (lx - 16, 846), (lx + 8, 836), (lx + 34, 844)) +
                bez((lx + 34, 844), (lx + 66, 850), (lx + 72, 862), (lx + 70, 876)) +
                [(lx - 14, 876)], shoe, ORANGE_D, 4)
        d.ellipse(box(lx + 30, 842, lx + 58, 856), fill=FLOUR)   # flour on shoe
    for fx, fy, fr in [(404, 884, 15), (620, 888, 13), (664, 878, 10)]:
        d.ellipse(box(fx - fr, fy - fr * 0.5, fx + fr, fy + fr * 0.5),
                  fill=(255, 252, 244, 200))

    # body
    blob(d, bez((404, 520), (392, 640), (400, 742), (436, 786)) +
            bez((436, 786), (486, 806), (548, 806), (594, 786)) +
            bez((594, 786), (630, 742), (638, 640), (626, 520)) +
            bez((626, 520), (560, 492), (470, 492), (404, 520)),
         MINT, MINT_D, 5)
    d.ellipse(box(430, 540, 600, 780), fill=(196, 232, 216))     # belly panel
    # apron
    blob(d, bez((448, 556), (440, 660), (448, 748), (478, 776)) +
            bez((478, 776), (512, 788), (536, 788), (558, 776)) +
            bez((558, 776), (588, 748), (594, 660), (586, 556)) +
            bez((586, 556), (540, 538), (492, 538), (448, 556)),
         FLOUR, (216, 200, 176), 4)
    thick_line(d, bez((470, 552), (500, 512), (536, 512), (564, 552), 24),
               CORAL, 9)                                          # apron strap
    d.rounded_rectangle(box(482, 688, 552, 752), radius=sc(12),
                        outline=(216, 200, 176), width=int(sc(4)))
    heart(d, 517, 722, 17, CORAL)
    # flour handprint on the apron
    d.ellipse(box(452, 606, 484, 640), fill=(255, 255, 255))
    for hx, hy in [(450, 596), (464, 588), (478, 592), (490, 602)]:
        d.ellipse(box(hx - 6, hy - 10, hx + 6, hy + 8), fill=(255, 255, 255))
    # chest light + buttons peeking above the apron
    d.ellipse(box(500, 522, 534, 556), fill=YOLK, outline=ORANGE_D, width=int(sc(3)))
    star(d, 517, 539, 11, (255, 246, 214))

    # arms reaching forward to hold the board (drawn before the loaf,
    # hands re-drawn over it later)
    for side in (-1, 1):
        sx = 515 + side * 112
        ex = 515 + side * 196
        hx = 515 + side * 252
        thick_line(d, bez((sx, 574), (sx + side * 74, 606), (ex, 668),
                          (hx, 736), 28), MINT_D, 42)
        thick_line(d, bez((sx, 574), (sx + side * 74, 606), (ex, 668),
                          (hx, 736), 28), MINT, 30)
        for t in (0.3, 0.55, 0.8):                                # arm rings
            seq = bez((sx, 574), (sx + side * 74, 606), (ex, 668), (hx, 736), 28)
            px, py = seq[int(t * 28)]
            qx, qy = seq[min(28, int(t * 28) + 2)]
            dx, dy = qx - px, qy - py
            ln = max(1.0, (dx * dx + dy * dy) ** 0.5)
            nx, ny = -dy / ln * 15, dx / ln * 15
            thick_line(d, [(px - nx, py - ny), (px + nx, py + ny)], TEAL, 6)
        d.ellipse(box(sx - 30, 544, sx + 30, 604), fill=ORANGE,
                  outline=ORANGE_D, width=int(sc(4)))             # shoulder
        d.ellipse(box(sx - 11, 563, sx + 11, 585), fill=YOLK)

    # neck + head
    d.rounded_rectangle(box(488, 486, 544, 532), radius=sc(12), fill=MINT_D)
    for ry in (498, 514):
        thick_line(d, [(492, ry), (540, ry)], TEAL, 4)
    # ear knobs
    for ex in (330, 668):
        d.rounded_rectangle(box(ex, 368, ex + 34, 432), radius=sc(14), fill=ORANGE,
                            outline=ORANGE_D, width=int(sc(4)))
        d.ellipse(box(ex + 8, 386, ex + 26, 414), fill=YOLK)
    blob(d, bez((352, 470), (340, 356), (388, 262), (472, 238)) +
            bez((472, 238), (560, 238), (646, 290), (676, 380)) +
            bez((676, 380), (690, 452), (664, 496), (606, 508)) +
            bez((606, 508), (520, 522), (420, 514), (352, 470)),
         (250, 246, 236), MINT_D, 5)
    # face screen
    blob(d, bez((388, 462), (380, 372), (416, 300), (486, 284)) +
            bez((486, 284), (566, 284), (632, 324), (648, 398)) +
            bez((648, 398), (656, 456), (632, 484), (584, 492)) +
            bez((584, 492), (500, 500), (420, 494), (388, 462)),
         SCREEN)
    # eyes: big, earnest, glancing proudly down at the loaf then up
    for ex in (458, 574):
        d.ellipse(box(ex - 34, 348, ex + 34, 424), fill=(255, 252, 244))
        d.ellipse(box(ex - 19, 372, ex + 19, 420), fill=INK)
        d.ellipse(box(ex - 12, 378, ex + 4, 396), fill=(255, 255, 255))
        d.ellipse(box(ex + 6, 402, ex + 15, 412), fill=(255, 255, 255))
    # raised hopeful brows
    thick_line(d, bez((420, 336), (446, 318), (478, 318), (496, 334), 20),
               (255, 240, 214), 9)
    thick_line(d, bez((538, 334), (556, 318), (588, 318), (614, 336), 20),
               (255, 240, 214), 9)
    # rosy cheeks + proud little open smile
    d.ellipse(box(398, 428, 452, 462), fill=(250, 150, 140, 190))
    d.ellipse(box(584, 428, 638, 462), fill=(250, 150, 140, 190))
    blob(d, bez((488, 438), (500, 468), (534, 468), (546, 438)) +
            bez((546, 438), (530, 450), (504, 450), (488, 438)), (255, 240, 214))
    d.ellipse(box(502, 450, 532, 466), fill=CORAL)
    # flour smudge across the screen corner + on the head shell
    d.ellipse(box(606, 300, 646, 330), fill=(255, 255, 255, 215))
    d.ellipse(box(368, 300, 404, 330), fill=(255, 255, 255, 200))
    d.ellipse(box(640, 448, 672, 476), fill=(255, 255, 255, 190))

    # chef hat, tilted, flour-dusted, with a wheat sprig tucked in
    hat = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat)
    for cx, cy, r in [(428, 216, 62), (500, 182, 76), (576, 210, 64),
                      (462, 238, 58), (544, 240, 56)]:
        hd.ellipse(box(cx - r, cy - r * 0.82, cx + r, cy + r * 0.82), fill=FLOUR)
    for cx, cy, r in [(428, 216, 62), (500, 182, 76), (576, 210, 64)]:
        hd.arc(box(cx - r, cy - r * 0.82, cx + r, cy + r * 0.82), 200, 340,
               fill=(222, 208, 186), width=int(sc(5)))
    hd.rounded_rectangle(box(404, 248, 628, 300), radius=sc(20), fill=FLOUR,
                         outline=(216, 200, 176), width=int(sc(4)))
    for fx in (452, 516, 580):                                    # hat folds
        thick_line(hd, bez((fx, 256), (fx - 6, 274), (fx + 6, 286), (fx, 296), 14),
                   (228, 214, 192), 4)
    for _ in range(26):                                           # flour on hat
        fx, fy = rng.uniform(392, 636), rng.uniform(128, 292)
        r = rng.uniform(3, 8)
        hd.ellipse(box(fx - r, fy - r, fx + r, fy + r), fill=(255, 255, 255))
    hat = hat.rotate(7, resample=Image.BICUBIC, center=(sc(515), sc(262)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), hat).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # antenna poking out beside the hat, cherry on top
    thick_line(d, bez((648, 292), (690, 238), (700, 196), (688, 158), 20), TEAL, 8)
    d.ellipse(box(664, 124, 712, 172), fill=CORAL, outline=ORANGE_D, width=int(sc(3)))
    d.ellipse(box(676, 134, 692, 150), fill=(255, 226, 214))
    thick_line(d, bez((688, 128), (700, 106), (720, 100), (734, 108), 14), LEAF_D, 5)
    d.ellipse(box(718, 92, 756, 120), fill=LEAF)

    # ====================================================== THE LOPSIDED LOAF
    # wooden board held out front
    blob(d, bez((238, 800), (252, 764), (340, 748), (470, 748)) +
            bez((470, 748), (640, 748), (772, 762), (792, 798)) +
            bez((792, 798), (796, 830), (700, 846), (540, 848)) +
            bez((540, 848), (380, 850), (246, 836), (238, 800)),
         WOOD_L, WOOD_D, 5)
    for gy in (782, 806, 828):
        thick_line(d, bez((272, gy), (430, gy - 8), (620, gy + 6), (762, gy - 4), 24),
                   WOOD, 3)
    d.ellipse(box(252, 786, 292, 824), fill=FLOUR)                # flour on board
    d.ellipse(box(724, 792, 772, 822), fill=FLOUR)

    # the loaf itself: proud hill on the left, sad slump drooping right
    loaf = (bez((292, 792), (272, 700), (330, 612), (436, 592)) +          # left rise
            bez((436, 592), (500, 580), (540, 606), (574, 652)) +          # summit
            bez((574, 652), (640, 668), (724, 694), (752, 744)) +          # slump bulge
            bez((752, 744), (766, 792), (744, 824), (700, 830)) +          # droop over edge
            bez((700, 830), (620, 806), (470, 800), (380, 798)) +
            bez((380, 798), (330, 798), (298, 798), (292, 792)))
    blob(d, [(x, y + 10) for x, y in loaf], CRUST_D)              # crust shadow edge
    blob(d, loaf, CRUST)
    # golden top light following the proud side
    top = (bez((316, 760), (306, 682), (360, 622), (448, 606)) +
           bez((448, 606), (520, 596), (562, 622), (592, 656)) +
           bez((592, 656), (540, 686), (420, 700), (356, 736)) +
           bez((356, 736), (332, 750), (322, 758), (316, 760)))
    blob(d, top, CRUST_L)
    # the slump gets a paler, sadder patch
    slump = (bez((596, 680), (668, 682), (726, 712), (736, 756)) +
             bez((736, 756), (708, 790), (644, 788), (612, 750)) +
             bez((612, 750), (592, 716), (588, 692), (596, 680)))
    blob(d, slump, (214, 148, 82))
    # a bubble blister on the droop
    d.ellipse(box(694, 748, 742, 790), fill=CRUST_L, outline=CRUST_D, width=int(sc(3)))
    d.ellipse(box(706, 756, 724, 770), fill=(244, 196, 128))
    thick_line(d, bez((586, 664), (618, 706), (624, 754), (606, 796), 24),
               CRUST_D, 6)                                     # the fold crease
    # scoring slashes opening along the summit
    for sx, sy, ln in [(392, 646, 74), (462, 626, 82), (530, 640, 66)]:
        slash = bez((sx, sy), (sx + ln * 0.4, sy - 16), (sx + ln * 0.75, sy - 12),
                    (sx + ln, sy + 6), 20)
        thick_line(d, slash, CRUST_D, 15)
        thick_line(d, [(x, y - 3) for x, y in slash], CRUMB, 9)
    # flour dusting across the crust
    for _ in range(90):
        fx = rng.uniform(316, 736)
        fy = rng.uniform(606, 786)
        if fy < 700 - abs(fx - 480) * 0.28:                       # keep near the top
            r = rng.uniform(2.5, 7)
            d.ellipse(box(fx - r, fy - r * 0.6, fx + r, fy + r * 0.6),
                      fill=(255, 250, 238, 205))
    for fx, fy, r in [(420, 612, 26), (520, 620, 20), (648, 676, 17)]:
        d.ellipse(box(fx - r, fy - r * 0.45, fx + r, fy + r * 0.45),
                  fill=(255, 250, 238, 170))

    # one brave slice leaning against the loaf, crumb holes and all
    slice_seq = (bez((742, 830), (730, 762), (756, 712), (800, 706)) +
                 bez((800, 706), (838, 712), (852, 762), (844, 830)) +
                 [(742, 830)])
    blob(d, slice_seq, CRUST_D)
    inner = [(x + (14 if x < 793 else -14), y - (10 if y < 820 else 0))
             for x, y in slice_seq]
    blob(d, inner, CRUMB)
    for hx, hy, r in [(778, 748, 9), (806, 736, 7), (792, 782, 11),
                      (818, 776, 6), (770, 800, 6)]:
        d.ellipse(box(hx - r, hy - r * 0.75, hx + r, hy + r * 0.75),
                  fill=(232, 198, 148))

    # hands gripping the board edges, oven-mitt style
    for side in (-1, 1):
        hx = 515 + side * 252
        d.ellipse(box(hx - 40, 712, hx + 40, 792), fill=CORAL,
                  outline=ORANGE_D, width=int(sc(4)))
        d.ellipse(box(hx + side * 18 - 20, 700, hx + side * 18 + 20, 748),
                  fill=CORAL, outline=ORANGE_D, width=int(sc(4)))   # thumb
        for fy in (736, 758):
            thick_line(d, bez((hx - 30, fy), (hx, fy + 8), (hx + 30, fy), (hx + 34, fy), 14),
                       ORANGE_D, 3)
        heart(d, hx, 764, 12, (255, 226, 210))
        d.ellipse(box(hx - 26, 716, hx + 6, 740), fill=(255, 255, 255, 200))

    # steam curls + flour puffs + sparkles of pride
    steam(d, 338, 596, 0.85, (255, 252, 246, 185))
    steam(d, 694, 678, 0.7, (255, 252, 246, 175))
    steam(d, 512, 584, 0.65, (255, 252, 246, 170))
    for cx, cy, r in [(238, 690, 30), (268, 660, 22), (212, 724, 20),
                      (796, 664, 24), (826, 700, 17)]:
        d.ellipse(box(cx - r, cy - r * 0.8, cx + r, cy + r * 0.8),
                  fill=(255, 252, 244, 120))
    for sx, sy, r, col in [(300, 540, 17, YOLK), (738, 548, 15, YOLK),
                           (676, 470, 12, CORAL), (330, 448, 12, CORAL),
                           (782, 610, 11, YOLK), (252, 612, 11, YOLK)]:
        star(d, sx, sy, r, col)
    # flour dust floating in the air
    for _ in range(70):
        fx, fy = rng.uniform(180, 860), rng.uniform(300, 860)
        r = rng.uniform(1.6, 4.2)
        d.ellipse(box(fx - r, fy - r, fx + r, fy + r), fill=(255, 252, 244, 150))

    # warm vignette
    vig = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -260, W + 260, H + 260), outline=(120, 62, 32, 120),
               width=int(sc(190)))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    vig.filter(ImageFilter.GaussianBlur(sc(60))))
              .convert("RGB"), (0, 0))

    img = img.resize((W, H), Image.LANCZOS)

    out = os.environ.get("OUTPUT_PATH")
    if not out:
        out_dir = os.environ.get("OUTPUT_DIR")
        if out_dir:
            out = os.path.join(out_dir, "entry.png")
        elif os.path.isdir("/output"):
            out = "/output/entry.png"
        else:
            out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "entry.png")
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    img.save(out, "PNG")
    print(out)


if __name__ == "__main__":
    main()
