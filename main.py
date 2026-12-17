"""World's worst alarm clock failing to wake an impossibly sleepy cat.

Procedural, caption-free illustration drawn with the Python standard
library only.  Writes a deterministic 1024x1024 PNG.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)

# palette
INK = (58, 38, 48)
WALL_TOP = (255, 214, 170)
WALL_BOT = (255, 186, 140)
FLOOR = (176, 110, 72)
FLOOR_D = (150, 88, 58)
CREAM = (255, 244, 214)
WHITE = (255, 252, 244)
RED = (216, 62, 58)
RED_D = (170, 40, 44)
GOLD = (255, 190, 64)
GOLD_D = (224, 150, 40)
TEAL = (48, 166, 160)
TEAL_D = (34, 128, 128)
BLUE = (92, 164, 224)
SKY = (168, 222, 248)
ORANGE = (244, 140, 52)
ORANGE_D = (206, 96, 34)
ORANGE_L = (255, 178, 96)
PINK = (255, 150, 160)
BROWN = (122, 76, 52)


def span(y, x0, x1, c):
    if 0 <= y < H:
        x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
        if x1 >= x0:
            i = (y * W + x0) * 3
            px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x, y, w, h, c):
    for yy in range(int(y), int(y + h)):
        span(yy, x, x + w - 1, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(yy, cx - dx, cx + dx, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def outlined_ellipse(cx, cy, rx, ry, c, thick=8):
    ellipse(cx, cy, rx + thick, ry + thick, INK)
    ellipse(cx, cy, rx, ry, c)


def rrect(x, y, w, h, r, c):
    rect(x + r, y, w - 2 * r, h, c)
    rect(x, y + r, w, h - 2 * r, c)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)]:
        circle(cx, cy, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            span(yy, a, b, c)


def line(x1, y1, x2, y2, thick, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, thick / 2, c)


def arc(cx, cy, rx, ry, a0, a1, thick, c):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry)))
    prev = None
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], thick, c)
        prev = p


def droplet(cx, cy, r, c):
    poly([(cx, cy - r * 1.7), (cx + r * 0.85, cy + r * 0.3),
          (cx - r * 0.85, cy + r * 0.3)], c)
    circle(cx, cy + r * 0.35, r * 0.85, c)


def save(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)


def draw():
    # ---- warm bedroom: wall, floor, skirting ----
    for y in range(760):
        t = y / 760
        span(y, 0, W - 1, tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                                for i in range(3)))
    rect(0, 760, W, 264, FLOOR)
    for i in range(7):
        rect(0, 792 + i * 34, W, 5, FLOOR_D)
    rect(0, 742, W, 20, CREAM)
    # faint wall dots
    for i in range(48):
        x = 40 + (i * 197) % 950
        y = 36 + (i * 131) % 640
        circle(x, y, 5, (255, 226, 190))

    # ---- window with a very awake sun (top right) ----
    rrect(712, 56, 262, 300, 26, INK)
    rrect(726, 70, 234, 272, 18, SKY)
    circle(782, 142, 46, GOLD)
    for k in range(8):
        a = k / 8 * 2 * math.pi
        line(782 + 56 * math.cos(a), 142 + 56 * math.sin(a),
             782 + 76 * math.cos(a), 142 + 76 * math.sin(a), 9, GOLD_D)
    circle(766, 134, 7, INK)
    circle(798, 134, 7, INK)
    arc(782, 148, 20, 14, math.pi * 0.15, math.pi * 0.85, 6, INK)
    ellipse(896, 164, 44, 24, WHITE)
    ellipse(924, 150, 32, 20, WHITE)
    ellipse(800, 286, 66, 28, WHITE)
    ellipse(846, 272, 44, 24, WHITE)
    rect(836, 70, 14, 272, INK)
    rect(726, 198, 234, 14, INK)
    # curtains
    poly([(712, 50), (786, 50), (756, 250), (724, 380), (700, 380)], TEAL)
    poly([(974, 50), (906, 50), (934, 250), (962, 380), (988, 380)], TEAL)
    for x in (730, 752):
        line(x, 70, x - 8, 350, 7, TEAL_D)
    for x in (940, 960):
        line(x, 70, x + 8, 350, 7, TEAL_D)
    rect(690, 38, 310, 16, BROWN)
    circle(690, 46, 15, GOLD)
    circle(1000, 46, 15, GOLD)

    # ---- rug ----
    ellipse(512, 918, 470, 92, INK)
    ellipse(512, 912, 462, 86, TEAL)
    ellipse(512, 912, 360, 60, (86, 196, 188))
    ellipse(512, 912, 250, 40, TEAL)

    # ================= THE CAT, blissfully sprawled =================
    # bed: headboard, mattress, legs
    rrect(892, 430, 104, 400, 34, INK)
    rrect(904, 442, 80, 376, 26, BROWN)
    ellipse(640, 850, 360, 26, FLOOR_D)   # soft shadow under the bed
    rrect(372, 700, 612, 138, 40, INK)
    rrect(384, 712, 588, 114, 34, WHITE)
    rrect(384, 776, 588, 50, 24, (236, 226, 208))
    rect(420, 832, 26, 54, INK)
    rect(916, 832, 26, 54, INK)
    # pillow under the cat's head
    outlined_ellipse(788, 640, 196, 86, WHITE, 8)
    ellipse(788, 632, 160, 58, (244, 238, 226))

    # huge body sprawled on its back/side
    outlined_ellipse(628, 648, 268, 152, ORANGE, 9)
    ellipse(620, 676, 188, 104, CREAM)          # belly
    for x in (540, 620, 700):                   # soft belly stripes
        arc(x, 700, 30, 20, math.pi * 1.1, math.pi * 1.9, 10, (244, 214, 170))
    # tail draped lazily across the belly, striped, tip curled
    arc(612, 742, 196, 62, math.pi * 1.02, math.pi * 1.98, 50, INK)
    arc(612, 742, 196, 62, math.pi * 1.02, math.pi * 1.98, 36, ORANGE)
    for a in (3.7, 4.2, 4.7, 5.2, 5.7):
        x, y = 612 + 196 * math.cos(a), 742 + 62 * math.sin(a)
        line(x - 9, y - 16, x + 9, y + 16, 12, ORANGE_D)
    arc(828, 712, 34, 40, math.pi * 0.4, math.pi * 1.9, 34, INK)
    arc(828, 712, 34, 40, math.pi * 0.4, math.pi * 1.9, 22, ORANGE_L)
    for x, y, ln in [(452, 586, 54), (500, 560, 62), (556, 548, 58),
                     (700, 552, 56), (752, 574, 48)]:
        arc(x, y, ln / 2, 26, math.pi * 1.08, math.pi * 1.92, 15, ORANGE_D)
    # hind paw kicked up in the air, toe beans showing
    line(492, 684, 424, 792, 82, INK)
    line(492, 684, 424, 792, 64, ORANGE)
    arc(462, 736, 26, 20, math.pi * 0.9, math.pi * 1.7, 12, ORANGE_D)
    outlined_ellipse(408, 812, 58, 44, ORANGE, 8)
    ellipse(408, 820, 24, 17, PINK)
    for cx in (372, 396, 422, 446):
        circle(cx, 786, 11, PINK)
    # front paw dangling off the bed, utterly limp
    line(700, 724, 716, 842, 60, INK)
    line(700, 724, 716, 842, 44, ORANGE)
    outlined_ellipse(720, 862, 44, 36, ORANGE, 8)
    for dx in (-18, 0, 18):
        line(720 + dx, 846, 720 + dx, 866, 6, ORANGE_D)

    # head, sunk into the pillow
    poly([(690, 452), (716, 332), (800, 420)], INK)       # ear outlines
    poly([(852, 408), (934, 318), (952, 452)], INK)
    poly([(702, 444), (722, 356), (788, 420)], ORANGE)
    poly([(862, 412), (926, 342), (940, 442)], ORANGE)
    poly([(718, 428), (730, 378), (766, 416)], PINK)
    poly([(880, 410), (918, 364), (926, 428)], PINK)
    outlined_ellipse(818, 548, 158, 138, ORANGE, 9)
    ellipse(818, 612, 104, 66, CREAM)                     # muzzle
    for x in (748, 792, 836, 880):                        # forehead stripes
        line(x, 428, x + (x - 818) // 6, 472, 14, ORANGE_D)
    # blissfully shut eyes (happy arcs), brows relaxed
    arc(748, 528, 34, 24, math.pi * 1.08, math.pi * 1.92, 11, INK)
    arc(888, 528, 34, 24, math.pi * 1.08, math.pi * 1.92, 11, INK)
    ellipse(700, 588, 30, 18, (255, 168, 150))            # cheeks
    ellipse(936, 588, 30, 18, (255, 168, 150))
    poly([(796, 578), (840, 578), (818, 606)], PINK)      # nose
    arc(792, 606, 27, 20, math.pi * 0.08, math.pi * 0.92, 8, INK)
    arc(844, 606, 27, 20, math.pi * 0.08, math.pi * 0.92, 8, INK)
    for sgn in (-1, 1):                                   # whiskers
        for dy in (-16, 4, 24):
            line(818 + sgn * 66, 592 + dy // 2,
                 818 + sgn * 168, 584 + dy, 6, INK)
    # drool bubble at the corner of the mouth
    circle(876, 646, 30, INK)
    circle(876, 646, 24, (196, 232, 250))
    circle(866, 636, 8, WHITE)
    # earplug in the far ear + paw clamped over the near ear:
    # not hearing a thing, and both blissful eyes stay visible
    circle(916, 404, 19, INK)
    circle(916, 404, 13, PINK)
    line(664, 706, 676, 522, 62, INK)
    line(664, 706, 676, 522, 46, ORANGE)
    outlined_ellipse(678, 478, 50, 58, ORANGE, 8)
    for dx in (-24, 0, 24):
        arc(678 + dx, 446, 12, 17, math.pi, math.pi * 2, 6, ORANGE_D)
    ellipse(678, 492, 22, 15, PINK)

    # sleep bubbles drifting up (plain circles, no letters)
    for cx, cy, r in [(962, 362, 16), (968, 306, 22), (972, 240, 29)]:
        circle(cx, cy, r, INK)
        circle(cx, cy, r - 5, (214, 240, 252))
        circle(cx - r // 3, cy - r // 3, max(4, r // 4), WHITE)

    # ================= THE CLOCK, trying EVERYTHING =================
    # tipped bucket + puddle: already tried water, cat stayed dry
    ellipse(352, 902, 108, 24, BLUE)
    ellipse(330, 898, 62, 15, (150, 204, 246))
    poly([(292, 846), (356, 826), (372, 884), (310, 902)], INK)
    poly([(302, 846), (352, 830), (364, 876), (314, 890)], BLUE)
    ellipse(360, 856, 16, 30, (150, 204, 246))
    # discarded cymbal on the floor
    outlined_ellipse(150, 922, 76, 26, GOLD, 7)
    circle(150, 912, 20, GOLD_D)
    # discarded feather, tickling already tried and failed
    poly([(462, 952), (500, 886), (566, 862), (612, 884), (560, 936),
          (496, 962)], INK)
    poly([(474, 946), (508, 892), (562, 872), (596, 886), (552, 926),
          (498, 950)], WHITE)
    line(466, 958, 606, 882, 7, PINK)
    for t in (0.3, 0.5, 0.7):
        x, y = 466 + 140 * t, 958 - 76 * t
        line(x, y, x + 2, y - 22, 5, (232, 214, 226))
        line(x, y, x + 20, y + 8, 5, (232, 214, 226))

    # legs mid-scurry, shoes
    line(206, 640, 168, 736, 34, INK)
    line(206, 640, 168, 736, 20, RED_D)
    line(302, 640, 348, 724, 34, INK)
    line(302, 640, 348, 724, 20, RED_D)
    outlined_ellipse(150, 752, 52, 26, INK, 5)
    outlined_ellipse(372, 740, 52, 26, INK, 5)
    ellipse(150, 746, 44, 19, (70, 54, 66))
    ellipse(372, 734, 44, 19, (70, 54, 66))

    # bells + hammer, ringing off their hinges
    line(168, 356, 128, 292, 22, INK)
    line(340, 356, 384, 292, 22, INK)
    for cx, cy, tilt in [(116, 268, -1), (396, 268, 1)]:
        outlined_ellipse(cx, cy, 78, 58, GOLD, 8)
        ellipse(cx - 22, cy - 20, 30, 16, (255, 220, 130))
        arc(cx, cy + 8, 58, 38, math.pi * 0.12, math.pi * 0.88, 10, GOLD_D)
        circle(cx + tilt * 62, cy + 44, 15, INK)
    line(256, 330, 256, 262, 16, INK)
    circle(256, 248, 26, INK)
    circle(256, 248, 18, RED)
    # motion arcs around both bells
    for cx, cy in [(116, 268), (396, 268)]:
        for r in (104, 134):
            arc(cx, cy, r, r * 0.82, math.pi * 1.12, math.pi * 1.72, 11, INK)
            arc(cx, cy, r, r * 0.82, math.pi * 1.78, math.pi * 2.28, 11, INK)

    # round body leaning toward the cat, face cream, tick dots (no numerals)
    outlined_ellipse(256, 500, 178, 178, RED, 10)
    outlined_ellipse(256, 500, 146, 146, CREAM, 7)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        big = k % 3 == 0
        circle(256 + 122 * math.cos(a), 500 + 122 * math.sin(a),
               11 if big else 6, INK)
    # hands drooping past wake-up time, framing the shouting mouth
    line(256, 500, 196, 556, 14, INK)
    line(256, 500, 330, 540, 12, INK)
    circle(256, 500, 15, RED)
    circle(256, 500, 7, INK)

    # strained face: bulging eyes glancing at the cat, gritted open shout
    for cx in (198, 298):
        outlined_ellipse(cx, 452, 30, 36, WHITE, 6)
        circle(cx + 13, 452, 12, INK)
        circle(cx + 17, 446, 4, WHITE)
    line(168, 402, 226, 424, 13, INK)     # furious brows
    line(330, 402, 274, 424, 13, INK)
    outlined_ellipse(256, 588, 52, 44, (122, 40, 52), 7)   # shouting mouth
    ellipse(256, 612, 30, 17, PINK)                        # tongue
    rect(222, 552, 68, 18, WHITE)                          # top teeth
    for x in (239, 256, 273):
        line(x, 552, x, 570, 5, INK)
    ellipse(160, 548, 26, 17, (255, 150, 140))             # flushed cheeks
    ellipse(352, 548, 26, 17, (255, 150, 140))
    # sweat flying off in every direction
    for cx, cy, r in [(66, 420, 17), (92, 512, 14), (440, 420, 17),
                      (452, 528, 13), (150, 196, 13), (372, 188, 14)]:
        droplet(cx, cy, r, BLUE)
        circle(cx - r // 3, cy, max(3, r // 4), WHITE)

    # left arm waving a second cymbal overhead
    line(104, 540, 44, 430, 40, INK)
    line(104, 540, 44, 430, 26, RED_D)
    outlined_ellipse(58, 398, 66, 30, GOLD, 7)
    circle(58, 388, 17, GOLD_D)
    arc(58, 398, 92, 52, math.pi * 1.15, math.pi * 1.85, 10, INK)

    # right arm thrusting a megaphone straight at the cat's plugged ear
    line(408, 548, 492, 520, 42, INK)
    line(408, 548, 492, 520, 28, RED_D)
    circle(500, 518, 24, INK)
    circle(500, 518, 17, CREAM)
    poly([(492, 486), (618, 420), (618, 600), (492, 552)], INK)   # cone
    poly([(500, 494), (606, 436), (606, 584), (500, 544)], RED)
    poly([(500, 494), (552, 468), (552, 552), (500, 544)], WHITE)
    outlined_ellipse(612, 510, 26, 84, RED_D, 7)
    ellipse(612, 510, 15, 66, (122, 40, 52))
    line(516, 548, 530, 596, 18, INK)                              # handle
    # sound arcs blasting out, dying against the paw over the ear
    for r in (38, 68):
        arc(622, 510, r, r, -0.66, 0.66, 13, INK)


if __name__ == "__main__":
    draw()
    save("/output/entry.png" if os.path.isdir("/output") else "entry.png")
