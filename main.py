#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Draws one deterministic 1024x1024 PNG with nothing but the standard
library: a wide-eyed orange cat sitting squarely on a keyboard, one
paw still planted on the keys, the other raised in denial, while the
monitor glows with the gibberish it just typed.
"""
import math
import os
import struct
import zlib

W = 1024
H = 1024

# Palette: deep-night room, glowing screen, loud orange cat.
INK = (38, 32, 48)
WALL_TOP = (34, 38, 74)
WALL_BOT = (58, 48, 96)
DESK = (112, 74, 52)
DESK_EDGE = (84, 54, 38)
FRAME = (26, 28, 40)
SCREEN = (10, 46, 52)
SCREEN_GLOW = (18, 84, 84)
TEXT_GREEN = (120, 255, 170)
TEXT_YELLOW = (255, 224, 92)
CAT = (245, 154, 62)
CAT_DARK = (214, 110, 34)
CAT_CREAM = (255, 232, 196)
PINK = (244, 130, 150)
WHITE = (255, 252, 244)
KEY = (226, 228, 238)
KEY_DARK = (70, 72, 92)
KEY_HOT = (255, 92, 92)
KEY_WARM = (255, 196, 72)
BOARD = (44, 46, 64)
SWEAT = (110, 200, 255)

px = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    y0, y1 = max(0, int(y0)), min(H - 1, int(y1))
    row = bytes(color) * (x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        rect(cx - dx, y, cx + dx, y, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def ring(cx, cy, rx, ry, width, color):
    for y in range(int(cy - ry - width), int(cy + ry + width) + 1):
        for x in range(int(cx - rx - width), int(cx + rx + width) + 1):
            v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 1.0 <= v <= (1 + width / min(rx, ry)) ** 2:
                put(x, y, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(nodes[i], y, nodes[i + 1], y, color)


def line(x1, y1, x2, y2, width, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)


def arc(cx, cy, r, a0, a1, width, color):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2, color)


def rounded(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color)


# A chunky 5x7 bitmap font, just the glyphs this picture needs.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    ";": [".....", "..#..", "..#..", ".....", "..#..", "..#..", ".#..."],
    ",": [".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."],
    ".": [".....", ".....", ".....", ".....", ".....", "..#..", "..#.."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "[": [".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."],
    "]": [".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."],
    ">": ["#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."],
    " ": ["....."] * 7,
}


def text(x, y, s, scale, color):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "#":
                    rect(cx + gx * scale, y + gy * scale,
                         cx + (gx + 1) * scale - 1,
                         y + (gy + 1) * scale - 1, color)
        cx += 6 * scale
    return cx


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def background():
    for y in range(H):
        t = y / H
        color = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                      for i in range(3))
        rect(0, y, W - 1, y, color)
    # Faint wall stars so the night room is not a flat void.
    for i in range(70):
        x = (i * 173 + 41) % W
        y = (i * 97 + 23) % 620
        circle(x, y, 3 if i % 5 else 5, (96, 96, 140))
    rect(0, 800, W - 1, H - 1, DESK)
    rect(0, 800, W - 1, 824, DESK_EDGE)


def monitor():
    # Glow halo, frame, then the glowing screen full of gibberish.
    rounded(24, 44, 626, 556, 36, (30, 90, 96))
    rounded(40, 58, 612, 542, 28, FRAME)
    rounded(66, 84, 586, 478, 16, SCREEN)
    rounded(66, 84, 586, 190, 16, SCREEN_GLOW)
    lines = [
        "ASDFGHJKL;;;;",
        "QWERTYUIOP[]]",
        "ZXCVBNM,,,,,,",
        ";;;;]]]]]]]]]",
    ]
    for i, s in enumerate(lines):
        text(92, 112 + i * 62, s, 6, TEXT_GREEN)
    # The one line that is not gibberish: the cat's secret order.
    rect(84, 372, 568, 448, (64, 52, 16))
    text(100, 388, "> TREATS!", 6, TEXT_YELLOW)
    rect(552, 404, 580, 440, TEXT_GREEN)
    circle(326, 512, 10, TEXT_GREEN)
    # Stand down to the desk.
    polygon([(286, 542), (366, 542), (392, 800), (260, 800)], FRAME)
    ellipse(326, 806, 150, 22, FRAME)


def keyboard():
    # Big trapezoid board the cat is sitting on.
    polygon([(70, 806), (954, 806), (1010, 1006), (14, 1006)], INK)
    polygon([(84, 820), (940, 820), (992, 992), (32, 992)], BOARD)
    rows = ["QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,."]
    for r, row in enumerate(rows):
        y = 838 + r * 52
        inset = 96 - r * 14
        kw = 74
        for c, ch in enumerate(row):
            x = inset + c * (kw + 8)
            hot = (r, c) in ((1, 3), (1, 4), (2, 2))
            warm = (r, c) in ((0, 6), (1, 7), (2, 5))
            color = KEY_HOT if hot else KEY_WARM if warm else KEY
            rounded(x, y, x + kw, y + 42, 8, color)
            text(x + 22, y + 8, ch, 4, KEY_DARK)
    # Spacebar, half-hidden under the cat, still glowing warm.
    rounded(300, 952, 724, 990, 10, KEY_WARM)


def paw(cx, cy, scale, beans=True):
    ellipse(cx, cy, 62 * scale, 52 * scale, INK)
    ellipse(cx, cy, 54 * scale, 44 * scale, CAT_CREAM)
    if beans:
        ellipse(cx, cy + 12 * scale, 24 * scale, 17 * scale, PINK)
        for dx, dy in ((-36, -18), (-13, -30), (13, -30), (36, -18)):
            ellipse(cx + dx * scale, cy + dy * scale,
                    11 * scale, 14 * scale, PINK)


def cat():
    # Tail curls out to the left and its tip presses the keys too.
    arc(430, 800, 150, 2.6, 5.6, 64, INK)
    arc(430, 800, 150, 2.6, 5.6, 48, CAT)
    for a in (3.3, 4.1, 4.9):
        x = 430 + 150 * math.cos(a)
        y = 800 + 150 * math.sin(a)
        circle(x, y, 27, CAT_DARK)
    circle(430 + 150 * math.cos(5.6), 800 + 150 * math.sin(5.6), 34, CAT_CREAM)

    # Body: a round loaf planted over the middle of the board.
    ellipse(692, 782, 272, 238, INK)
    ellipse(692, 782, 256, 222, CAT)
    ellipse(692, 836, 150, 140, CAT_CREAM)
    for dx in (-190, -120, 120, 190):
        arc(692 + dx, 700, 58, 0.4, 2.4, 20, CAT_DARK)

    # Ears, flattened a little: caught, but playing it cool.
    polygon([(512, 330), (470, 128), (660, 226)], INK)
    polygon([(872, 330), (914, 128), (724, 226)], INK)
    polygon([(526, 312), (496, 168), (636, 240)], CAT)
    polygon([(858, 312), (888, 168), (748, 240)], CAT)
    polygon([(532, 292), (516, 202), (604, 248)], PINK)
    polygon([(852, 292), (868, 202), (780, 248)], PINK)

    # The huge innocent head.
    ellipse(692, 432, 238, 208, INK)
    ellipse(692, 432, 224, 194, CAT)
    for dx in (-90, 0, 90):
        line(692 + dx, 252, 692 + dx, 316, 22, CAT_DARK)
    ellipse(692, 540, 128, 84, CAT_CREAM)

    # Wide eyes, pupils slid sideways toward the screen: who, me?
    for cx in (596, 788):
        ellipse(cx, 420, 62, 76, INK)
        ellipse(cx, 420, 54, 68, WHITE)
        circle(cx - 26, 398, 27, INK)
        circle(cx - 34, 388, 10, WHITE)
        circle(cx - 14, 412, 5, WHITE)
    # Raised, pleading eyebrows.
    arc(596, 330, 66, 3.5, 5.9, 16, INK)
    arc(788, 330, 66, 3.5, 5.9, 16, INK)

    # Tiny nose and a small round "o" of pure innocence.
    polygon([(668, 512), (716, 512), (692, 540)], PINK)
    ellipse(692, 578, 26, 32, INK)
    ellipse(692, 578, 17, 23, (120, 52, 64))
    ellipse(692, 590, 12, 10, PINK)
    # Blush and whiskers.
    ellipse(520, 520, 44, 24, (250, 170, 140))
    ellipse(864, 520, 44, 24, (250, 170, 140))
    for dy, tilt in ((-26, -34), (0, 0), (26, 34)):
        line(560, 528 + dy, 408, 528 + dy + tilt, 7, WHITE)
        line(824, 528 + dy, 976, 528 + dy + tilt, 7, WHITE)

    # One foreleg reaches down and stays planted on the keys.
    line(560, 760, 452, 902, 96, INK)
    line(560, 760, 452, 902, 78, CAT)
    paw(438, 922, 1.15, beans=False)
    for dx in (-38, 0, 38):
        line(438 + dx, 892, 438 + dx, 930, 8, CAT_DARK)

    # The other paw is up: stop, denial, not my keyboard.
    line(842, 720, 934, 560, 92, INK)
    line(842, 720, 934, 560, 74, CAT)
    paw(944, 516, 1.25)

    # Sweat drops of a cat who has definitely done nothing.
    for cx, cy, r in ((452, 300, 20), (416, 368, 15), (940, 300, 17)):
        polygon([(cx, cy - r * 2), (cx - r, cy + r), (cx + r, cy + r)],
                SWEAT)
        circle(cx, cy + r // 2, r, SWEAT)


def flying_keycaps():
    # Keycaps popped loose by the planted paw.
    for cx, cy, ch, tilt in ((330, 812, "A", -18), (252, 748, "S", 14),
                              (386, 724, "D", 24)):
        pts = []
        for dx, dy in ((-36, -36), (36, -36), (36, 36), (-36, 36)):
            a = math.radians(tilt)
            pts.append((cx + dx * math.cos(a) - dy * math.sin(a),
                        cy + dx * math.sin(a) + dy * math.cos(a)))
        polygon([(x, y + 8) for x, y in pts], INK)
        polygon(pts, KEY)
        text(cx - 10, cy - 14, ch, 4, KEY_DARK)
    for x, y in ((292, 858), (356, 668), (210, 812)):
        line(x - 18, y, x + 18, y, 8, TEXT_YELLOW)
        line(x, y - 18, x, y + 18, 8, TEXT_YELLOW)


def speech():
    # The denial itself, big enough to read as a thumbnail.
    polygon([(700, 196), (806, 196), (742, 286)], INK)
    polygon([(706, 188), (796, 188), (744, 268)], WHITE)
    rounded(612, 36, 992, 206, 44, INK)
    rounded(622, 46, 982, 196, 38, WHITE)
    s = "WASN'T"
    text(802 - text_width(s, 9) // 2, 66, s, 9, INK)
    s = "ME!"
    text(802 - text_width(s, 8) // 2, 138, s, 8, KEY_HOT)


def front_keys():
    # The board's front edge runs in front of the belly, so the cat is
    # plainly sitting on the keyboard, and the planted paw lands on it.
    polygon([(14, 1006), (1010, 1006), (996, 938), (28, 938)], BOARD)
    for c, ch in enumerate("ZXCVBNM,."):
        x = 52 + c * 82
        color = KEY_HOT if c in (2, 3) else KEY
        rounded(x, 950, x + 70, 992, 8, color)
        text(x + 20, 958, ch, 4, KEY_DARK)
    rounded(800, 950, 972, 992, 8, KEY_WARM)
    paw(438, 962, 1.15, beans=False)
    for dx in (-38, 0, 38):
        line(438 + dx, 932, 438 + dx, 970, 8, CAT_DARK)


def draw():
    background()
    monitor()
    keyboard()
    cat()
    front_keys()
    flying_keycaps()
    speech()


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    with open(path, "rb") as f:
        back = f.read()
    assert back == data and back[:8] == b"\x89PNG\r\n\x1a\n"
    assert len(back) <= 1024 * 1024
    print("wrote", path, len(back), "bytes")


if __name__ == "__main__":
    main()
