"""Procedurally draw a 3 a.m. fridge scene: the leftovers interrogate the milk
carton, who clearly ate the missing slice of cake. Deterministic, Pillow only."""
import os
from PIL import Image, ImageDraw

W = H = 1024
INK = (20, 22, 40)
OL = 8  # outline width

HERE = os.path.dirname(os.path.abspath(__file__))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background(img):
    d = ImageDraw.Draw(img)
    top, bot = (24, 46, 92), (10, 20, 48)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(top, bot, y / H))
    # side walls
    d.polygon([(0, 0), (70, 60), (70, 980), (0, 1024)], fill=(14, 30, 66))
    d.polygon([(W, 0), (W - 70, 60), (W - 70, 980), (W, 1024)], fill=(14, 30, 66))
    # upper glass shelf
    d.polygon([(70, 330), (W - 70, 330), (W, 360), (0, 360)], fill=(120, 170, 220))
    d.rectangle([0, 360, W, 378], fill=(70, 120, 180), outline=INK, width=4)
    # main shelf
    d.polygon([(70, 850), (W - 70, 850), (W, 880), (0, 880)], fill=(150, 200, 240))
    d.rectangle([0, 880, W, 910], fill=(80, 130, 190), outline=INK, width=5)
    # crisper drawer
    d.rectangle([40, 925, W - 40, 1024], fill=(30, 60, 100), outline=INK, width=5)
    d.rounded_rectangle([420, 945, 604, 975], 12, fill=(60, 100, 150), outline=INK, width=4)


def spotlight(img, bulb, target_x0, target_x1, floor_y):
    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    bx, by = bulb
    for i, a in enumerate((40, 40, 45)):
        s = i * 30
        d.polygon([(bx - 20 + s // 3, by), (bx + 20 - s // 3, by),
                   (target_x1 - s, floor_y), (target_x0 + s, floor_y)],
                  fill=(255, 250, 200, a))
    d.ellipse([target_x0, floor_y - 25, target_x1, floor_y + 25], fill=(255, 250, 210, 90))
    img.alpha_composite(over)
    dd = ImageDraw.Draw(img)
    dd.rectangle([bx - 30, 0, bx + 30, by - 18], fill=(60, 70, 90), outline=INK, width=4)
    dd.ellipse([bx - 34, by - 34, bx + 34, by + 26], fill=(255, 252, 215), outline=INK, width=5)


def seg_digit(d, x, y, s, digit, col):
    segs = {
        "0": "abcdef", "3": "abcdg",
    }[digit]
    t = s // 5
    pos = {
        "a": [x, y, x + s, y + t], "g": [x, y + s - t // 2, x + s, y + s + t // 2],
        "d": [x, y + 2 * s - t, x + s, y + 2 * s],
        "f": [x, y, x + t, y + s], "b": [x + s - t, y, x + s, y + s],
        "e": [x, y + s, x + t, y + 2 * s], "c": [x + s - t, y + s, x + s, y + 2 * s],
    }
    for k in segs:
        d.rectangle(pos[k], fill=col)


def clock(d):
    x, y = 110, 90
    d.rounded_rectangle([x, y, x + 200, y + 110], 18, fill=(12, 14, 24), outline=(90, 110, 140), width=6)
    col = (255, 70, 70)
    seg_digit(d, x + 22, y + 20, 36, "3", col)
    d.rectangle([x + 72, y + 36, x + 80, y + 44], fill=col)
    d.rectangle([x + 72, y + 70, x + 80, y + 78], fill=col)
    seg_digit(d, x + 92, y + 20, 36, "0", col)
    seg_digit(d, x + 144, y + 20, 36, "0", col)


def eye(d, cx, cy, r, lx, ly, lid=None):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=INK, width=6)
    pr = int(r * 0.48)
    px, py = cx + int(lx * (r - pr - 4)), cy + int(ly * (r - pr - 4))
    d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=INK)
    d.ellipse([px - pr // 3 - 4, py - pr // 2, px - 4 + pr // 4, py - pr // 2 + pr // 2], fill=(255, 255, 255))
    if lid == "angry_l":  # brow slanting down toward nose (right side)
        d.line([(cx - r - 6, cy - r - 4), (cx + r + 4, cy - r // 3)], fill=INK, width=12)
    elif lid == "angry_r":
        d.line([(cx - r - 4, cy - r // 3), (cx + r + 6, cy - r - 4)], fill=INK, width=12)
    elif lid == "worried_l":
        d.line([(cx - r, cy - r // 2 - 18), (cx + r, cy - r - 22)], fill=INK, width=9)
    elif lid == "worried_r":
        d.line([(cx - r, cy - r - 22), (cx + r, cy - r // 2 - 18)], fill=INK, width=9)


def cheese(d):
    pts = [(90, 845), (330, 845), (330, 640), (90, 760)]
    d.polygon([(90, 760), (330, 640), (300, 610), (70, 735)], fill=(255, 236, 120), outline=INK)
    d.polygon(pts, fill=(255, 205, 50), outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=OL, joint="curve")
    d.line([(90, 760), (70, 735), (300, 610), (330, 640)], fill=INK, width=OL, joint="curve")
    for (x, y, r) in ((130, 810, 16), (290, 690, 14), (300, 810, 12)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(220, 160, 30), outline=INK, width=4)
    eye(d, 200, 755, 30, 1, -0.1, "angry_l")
    eye(d, 270, 740, 30, 1, -0.1, "angry_r")
    d.arc([200, 790, 280, 830], 200, 340, fill=INK, width=8)  # frown


def pickle(d):
    d.rounded_rectangle([340, 420, 470, 845], 65, fill=(90, 170, 60), outline=INK, width=OL)
    for (x, y) in ((360, 520), (450, 600), (370, 700), (445, 780), (400, 470)):
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(60, 130, 40))
    eye(d, 380, 560, 28, 1, 0.2, "angry_l")
    eye(d, 440, 560, 28, 1, 0.2, "angry_r")
    d.line([(385, 625), (445, 615)], fill=INK, width=9)  # flat stern mouth
    # crossed arms
    d.line([(345, 680), (450, 720)], fill=(70, 150, 45), width=22)
    d.line([(465, 680), (360, 720)], fill=(70, 150, 45), width=22)


def egg(d):
    d.ellipse([480, 160, 640, 345], fill=(250, 248, 238), outline=INK, width=OL)
    eye(d, 535, 240, 24, 0.9, 0.8, "angry_l")
    eye(d, 592, 240, 24, 0.9, 0.8, "angry_r")
    d.arc([535, 285, 595, 315], 200, 340, fill=INK, width=7)


def cake(d):
    import math
    x0, x1, top, bot = 475, 705, 690, 815
    cx, rx, ry = (x0 + x1) // 2, (x1 - x0) // 2, 42
    h = bot - top
    sponge, cream, pink = (215, 150, 85), (255, 245, 250), (255, 180, 205)
    # plate
    d.ellipse([x0 - 30, bot + ry - 30, x1 + 30, bot + ry + 26], fill=(240, 244, 250), outline=INK, width=6)
    # full cake body + top
    d.ellipse([x0, bot - ry, x1, bot + ry], fill=pink, outline=INK, width=OL)
    d.rectangle([x0, top, x1, bot], fill=pink)
    d.line([(x0, top), (x0, bot)], fill=INK, width=OL)
    d.line([(x1, top), (x1, bot)], fill=INK, width=OL)
    d.ellipse([x0, top - ry, x1, top + ry], fill=cream, outline=INK, width=OL)

    def rim(deg, y0):
        t = math.radians(deg)
        return (cx + rx * math.cos(t), y0 + ry * math.sin(t))

    # the missing slice: wedge from 25 to 90 degrees (front-right) is GONE
    c, r30 = (cx, top), rim(25, top)
    arc_bot = [rim(a, bot) for a in range(25, 91, 5)]
    d.polygon([(cx, top + h)] + [rim(a, bot) for a in range(90, 24, -5)] + [rim(25, bot)],
              fill=(240, 244, 250))
    d.polygon([rim(a, top) for a in range(25, 91, 5)] + [c], fill=(240, 244, 250))
    # far cut face (sponge with cream layers), seen through the gap
    face = [c, r30, (r30[0], r30[1] + h), (cx, top + h)]
    d.polygon(face, fill=sponge)
    for k in (0.33, 0.66):
        d.line([(cx, top + h * k), (r30[0], r30[1] + h * k)], fill=cream, width=12)
    d.line(face + [face[0]], fill=INK, width=OL, joint="curve")
    d.line(arc_bot, fill=INK, width=5)
    # crumbs on the plate
    for (x, y) in ((640, 868), (665, 858), (690, 872)):
        d.ellipse([x - 7, y - 6, x + 7, y + 6], fill=sponge, outline=INK, width=3)
    # cherry
    d.ellipse([cx - 80, top - 44, cx - 40, top - 4], fill=(220, 30, 50), outline=INK, width=5)
    # shocked face on the intact part, staring at the milk
    eye(d, 508, 745, 22, 1, -0.3, "worried_l")
    eye(d, 558, 745, 22, 1, -0.3, "worried_r")
    d.ellipse([520, 780, 548, 812], fill=INK)


def milk(d):
    x0, x1, top, bot = 735, 945, 470, 845
    d.rectangle([x0, top, x1, bot], fill=(250, 250, 255), outline=INK, width=OL)
    d.polygon([(x0, top), (x1, top), ((x0 + x1) // 2, top - 110)], fill=(235, 240, 250), outline=INK)
    d.line([(x0, top), ((x0 + x1) // 2, top - 110), (x1, top)], fill=INK, width=OL, joint="curve")
    d.rectangle([(x0 + x1) // 2 - 25, top - 140, (x0 + x1) // 2 + 25, top - 100],
                fill=(235, 240, 250), outline=INK, width=6)
    d.rectangle([x0 + 4, 740, x1 - 4, 800], fill=(70, 140, 230))
    # shifty eyes looking AWAY from the group
    eye(d, 805, 580, 36, 1, 0, "worried_l")
    eye(d, 880, 580, 36, 1, 0, "worried_r")
    # nervous wobbly grin, smeared with pink frosting dripping off the mouth
    d.line([(790, 670), (810, 660), (830, 672), (850, 660), (870, 672), (890, 660)], fill=INK, width=8)
    d.polygon([(775, 655), (835, 650), (850, 668), (820, 690), (812, 718), (800, 690), (772, 680)],
              fill=(255, 140, 185), outline=INK)
    d.ellipse([803, 705, 821, 725], fill=(255, 140, 185), outline=INK, width=3)
    for (x, y) in ((860, 690), (878, 700), (765, 700), (895, 686), (790, 712)):
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(215, 150, 85), outline=INK, width=3)
    # big sweat drops
    for (x, y) in ((960, 500), (718, 520), (950, 600)):
        d.polygon([(x, y - 40), (x - 18, y), (x + 18, y)], fill=(140, 210, 255), outline=INK)
        d.ellipse([x - 18, y - 14, x + 18, y + 22], fill=(140, 210, 255), outline=INK, width=4)
    # arm holding the fork with frosting
    d.line([(930, 700), (975, 640)], fill=(250, 250, 255), width=24)
    d.line([(975, 640), (980, 560)], fill=(180, 180, 195), width=10)
    for dx in (-12, 0, 12):
        d.line([(980 + dx, 560), (980 + dx, 525)], fill=(180, 180, 195), width=6)
    d.ellipse([962, 520, 1000, 550], fill=(255, 150, 190), outline=INK, width=4)


def main():
    img = Image.new("RGBA", (W, H))
    background(img)
    spotlight(img, (825, 40), 690, 960, 850)
    d = ImageDraw.Draw(img)
    clock(d)
    egg(d)
    cheese(d)
    pickle(d)
    cake(d)
    milk(d)
    img.convert("RGB").save(os.path.join(HERE, "fridge.png"), optimize=True)


if __name__ == "__main__":
    main()
