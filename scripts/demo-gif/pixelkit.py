"""1-bit drawing kit: indexed canvas, 4x4 Bayer fills, two bitmap fonts, sprites.

Everything is drawn at native 400x240 with integer pixels. Nothing here can
antialias, so palette purity is structural rather than quantised afterwards.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Playfield colours are absolute; UI colours flip with the theme.
P, I, T, M, UP, UI, UT, UM = range(8)
CLEAR = 255

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def lit(x, y, level):
    """True when a 0..16 coverage level lights this pixel."""
    return BAYER[y & 3][x & 3] < level


_F5 = """20 0000000000|! 00005F0000|" 0007000700|# 147F147F14|% 2313086462|' 0005030000
( 001C224100|) 0041221C00|* 14083E0814|+ 08083E0808|, 0050300000|- 0808080808|. 0060600000
/ 2010080402|0 3E5149453E|1 00427F4000|2 4261514946|3 2141454B31|4 1814127F10|5 2745454539
6 3C4A494930|7 0171090503|8 3649494936|9 064949291E|: 0036360000|= 1414141414|> 0041221408
? 0201510906|A 7E1111117E|B 7F49494936|C 3E41414122|D 7F4141221C|E 7F49494941|F 7F09090901
G 3E4149497A|H 7F0808087F|I 00417F4100|J 2040413F01|K 7F08142241|L 7F40404040|M 7F020C027F
N 7F0408107F|O 3E4141413E|P 7F09090906|Q 3E4151215E|R 7F09192946|S 4649494931|T 01017F0101
U 3F4040403F|V 1F2040201F|W 3F4038403F|X 6314081463|Y 0708700807|Z 6151494543|_ 4040404040
a 2054545478|b 7F48444438|c 3844444420|d 384444487F|e 3854545418|f 087E090102|g 0C5252523E
h 7F08040478|i 00447D4000|j 2040443D00|k 7F10284400|l 00417F4000|m 7C04180478|n 7C08040478
o 3844444438|p 7C14141408|q 081414187C|r 7C08040408|s 4854545420|t 043F444020|u 3C4040207C
v 1C2040201C|w 3C4030403C|x 4428102844|y 0C5050503C|z 4464544C44"""
FONT5 = {}
for _e in _F5.replace("\n", "|").split("|"):
    _k, _v = _e.split(" ")
    FONT5[" " if _k == "20" else _k] = [int(_v[i:i + 2], 16) for i in range(0, 10, 2)]

# True descenders; the stock 7-row forms make "g" read as "9".
FONT5.update(g=[0x18, 0xA4, 0xA4, 0xA4, 0x7C], p=[0xFC, 0x24, 0x24, 0x24, 0x18],
             q=[0x18, 0x24, 0x24, 0x24, 0xFC], y=[0x1C, 0xA0, 0xA0, 0xA0, 0x7C])
# M and W clog when smeared, so the bold face draws them one pixel wider.
BOLD = {"M": [0x7F, 0x7F, 0x06, 0x0C, 0x06, 0x7F, 0x7F], "W": [0x7F, 0x7F, 0x30, 0x18, 0x30, 0x7F, 0x7F]}

# 5-row capitals for hotkey labels; width varies.
_F4 = """A .##. #..# #### #..# #..#|B ###. #..# ###. #..# ###.|C .### #... #... #... .###
D ###. #..# #..# #..# ###.|E #### #... ###. #... ####|F #### #... ###. #... #...
G .### #... #.## #..# .###|H #..# #..# #### #..# #..#|I ### .#. .#. .#. ###|J ..## ...# ...# #..# .##.
K #..# #.#. ##.. #.#. #..#|L #... #... #... #... ####|M #...# ##.## #.#.# #...# #...#
N #..# ##.# #.## #..# #..#|O .##. #..# #..# #..# .##.|P ###. #..# ###. #... #...
Q .##. #..# #..# #.## .###|R ###. #..# ###. #.#. #..#|S .### #... .##. ...# ###.|T ##### ..#.. ..#.. ..#.. ..#..
U #..# #..# #..# #..# .##.|V #...# #...# #...# .#.#. ..#..|W #...# #...# #.#.# ##.## #...#
X #..# #..# .##. #..# #..#|Y #...# .#.#. ..#.. ..#.. ..#..|Z #### ...# .##. #... ####"""
FONT4 = {" ": ["..."] * 5}
for _e in _F4.replace("\n", "|").split("|"):
    FONT4[_e[0]] = _e[2:].split(" ")


class Canvas:
    def __init__(self, w, h, fill=CLEAR):
        self.w, self.h = w, h
        self.im = Image.new("L", (w, h), fill)
        self.px = self.im.load()
        self.d = ImageDraw.Draw(self.im)

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x, y, w, h, c):
        self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)

    def frame(self, x, y, w, h, line, fill=None):
        self.d.rectangle((x, y, x + w - 1, y + h - 1), outline=line, fill=fill)

    def card(self, x, y, w, h, line, fill):
        """Brand panel: notched corners, 1px rule, hard offset stamp shadow."""
        self.rect(x + 1, y, w - 2, h, line)
        self.rect(x, y + 1, w, h - 2, line)
        self.rect(x + 1, y + 1, w - 2, h - 2, fill)

    def dither(self, x, y, w, h, c, level):
        for yy in range(max(0, y), min(self.h, y + h)):
            for xx in range(max(0, x), min(self.w, x + w)):
                if lit(xx, yy, level):
                    self.px[xx, yy] = c

    def disc(self, cx, cy, r, c, level=16):
        for yy in range(int(cy - r), int(cy + r) + 1):
            for xx in range(int(cx - r), int(cx + r) + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r and lit(xx, yy, level):
                    self.dot(xx, yy, c)

    def text(self, x, y, s, c, bold=False):
        for ch in s:
            cols = FONT5[ch]
            if bold:
                cols = BOLD.get(ch) or [l | r for l, r in zip(cols + [0], [0] + cols)]
            for cx, bits in enumerate(cols):
                for r in range(8):
                    if bits >> r & 1:
                        self.dot(x + cx, y + r, c)
            x += len(cols) + 1
        return x

    def tiny(self, x, y, s, c):
        for ch in s:
            g = FONT4[ch]
            for r, row in enumerate(g):
                for cx, v in enumerate(row):
                    if v == "#":
                        self.dot(x + cx, y + r, c)
            x += len(g[0]) + 1
        return x

    def stamp(self, other, x, y):
        mask = other.im.point(lambda v: 0 if v == CLEAR else 255)
        self.im.paste(other.im, (x, y), mask)
        self.px = self.im.load()


def rim(sp, c):
    """Return `sp` with a 1px outer outline so it separates from any ground."""
    solid = Canvas(sp.w, sp.h)
    solid.im = sp.im.point(lambda v: CLEAR if v == CLEAR else c)
    out = Canvas(sp.w + 2, sp.h + 2)
    for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2)):
        out.stamp(solid, dx, dy)
    out.stamp(sp, 1, 1)
    return out


def bold_width(s):
    return sum(8 if ch in BOLD else 7 for ch in s) - 1


def tiny_width(s):
    return sum(len(FONT4[ch][0]) + 1 for ch in s) - 1


def sprite(art):
    """ASCII art: # ink, . paper, : 50% checker, anything else clear."""
    rows = art.strip("\n").split("\n")
    c = Canvas(max(map(len, rows)), len(rows))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                c.px[x, y] = I
            elif ch == ".":
                c.px[x, y] = P
            elif ch == ":":
                c.px[x, y] = I if (x + y) & 1 else P
    return c


def plex(s, size, c):
    """IBM Plex Mono Bold, rasterised with FreeType's 1-bit mode."""
    f = ImageFont.truetype(str(Path(__file__).parent / "fonts/IBMPlexMono-Bold.woff2"), size)
    x0, y0, x1, y1 = f.getbbox(s)
    cv = Canvas(x1 - x0 + 2, y1 - y0 + 2)
    cv.d.fontmode = "1"
    cv.d.text((-x0, -y0), s, font=f, fill=c)
    box = cv.im.point(lambda v: 0 if v == CLEAR else 255).getbbox()
    out = Canvas(box[2] - box[0], box[3] - box[1])
    out.im.paste(cv.im.crop(box))
    return out


def svg_stamp(path, size, c):
    """Rasterise a 20x20 M/H/V/L/Z evenodd brand icon, then nearest to `size`."""
    import re
    subs, cur, x, y = [], [], 0, 0
    for op, args in re.findall(r"([MHVLZ])([^MHVLZ]*)", path):
        n = [int(v) for v in re.findall(r"-?\d+", args)]
        if op == "Z":
            subs.append(cur)
            continue
        if op == "M":
            cur = []
        if op == "H":
            pts = [(v, y) for v in n]
        elif op == "V":
            pts = [(x, v) for v in n]
        else:
            pts = list(zip(n[::2], n[1::2]))
        cur += pts
        x, y = pts[-1]
    g = Canvas(size, size)
    for oy in range(size):
        for ox in range(size):
            px, py = int((ox + .5) * 20 / size) + .5, int((oy + .5) * 20 / size) + .5
            inside = False
            for s in subs:
                for (xa, ya), (xb, yb) in zip(s, s[1:] + s[:1]):
                    if (ya > py) != (yb > py) and px < (xb - xa) * (py - ya) / (yb - ya) + xa:
                        inside = not inside
            if inside:
                g.px[ox, oy] = c
    return g
