#!/usr/bin/env python3
"""Swarm: a 1-bit tactics game for the README, drawn at 400x240 and scaled 2x.

    python3 make_gif.py                 # swarm-demo.gif (paper)
    python3 make_gif.py --theme ink     # dark HUD
    python3 make_gif.py --frames 2      # evenly sampled, same total duration
"""
import argparse
import math
import random
import sys
from pathlib import Path
from PIL import Image
from gifwrite import write_gif
from pixelkit import CLEAR, I, P, UI, UM, UP, UT, Canvas, bold_width, lit, plex, rim, sprite, svg_stamp

W, H, SCALE = 400, 240, 2
FIELD_Y, HUD_Y = 13, 160
PAPER, INK, TILE, MUTED = "#ECE6D8", "#1B1A17", "#F4F0E5", "#5A564D"
THEMES = {  # playfield paper/ink/tile/muted, then UI paper/ink/tile/muted
    "paper": [PAPER, INK, TILE, MUTED, PAPER, INK, TILE, MUTED],
    "ink": [PAPER, INK, TILE, MUTED, INK, PAPER, "#252420", "#B4AFA4"],
}

# ---------------------------------------------------------------- timeline
PHASES = [("ready", 0), ("debate", 6), ("vote", 15), ("build", 21), ("bug", 32),
          ("zerg", 36), ("prompt", 46), ("launch", 50)]
TOTAL = 60
HOLD = {0: 700, 5: 220, 6: 220, 9: 420, 12: 420, 15: 200, 18: 900, 21: 220, 32: 260,
        34: 520, 36: 260, 37: 420, 45: 500, 47: 500, 49: 360, 55: 300, 56: 1700}
DELAY = 120


def phase(t):
    return [p for p in PHASES if p[1] <= t][-1]


def ease(a, b, t0, t1, t):
    k = min(1, max(0, (t - t0) / (t1 - t0)))
    return round(a[0] + (b[0] - a[0]) * k), round(a[1] + (b[1] - a[1]) * k)


# ---------------------------------------------------------------- sprites
HEADS = {
    "OPUS": """
     #######     
        #        
   ###########   
  #...........#  
  #.#########.#  
  #.#..###..#.#  
  #.#########.#  
  #...........#  
   ###########   """,
    "NEON": """
        #        
      ##.##      
        #        
    #########    
   ###########   
  ##.........##  
  ##.##...##.##  
  ##.##...##.##  
   ###########   """,
    "ASTRA": """
  ##         ##  
   #         #   
   ###########   
  #...........#  
  #.###...###.#  
  #.#.#...#.#.#  
  #.###...###.#  
  #...#####...#  
   ###########   """,
}
BODIES = {
    "OPUS": """
     #.....#     
 ############### 
#.#...........#.#
#.#..#######..#.#
#.#..#.....#..#.#
###..#.###.#..###
#.#..#######..#.#
###...........###
  #############  """,
    "NEON": """
     #.#.#.#     
 ############### 
##.###########.##
##.####...####.##
##.###..#..###.##
######.###.######
##.###..#..###.##
#######...#######
  #############  """,
    "ASTRA": """
     #.....#     
 ############### 
#.#:::::::::::#.#
#.#:#########:#.#
#.#:#..#..#.#:#.#
###:#.#..#..#:###
#.#:#########:#.#
###:::::::::::###
  #############  """,
}
LEGS = ["""
    ##     ##    
    ##     ##    
   ###     ###   """, """
    ##     ##    
   ###     ##    
           ###   """, """
    ##     ##    
    ##     ###   
   ###           """]
HEAD = {k: sprite(v) for k, v in HEADS.items()}
BOT = {k: [sprite(HEADS[k].rstrip("\n") + BODIES[k] + l) for l in LEGS] for k in HEADS}

ANT = ["  ##     ##  \n    #   #    ", "      #      \n     ###     ", "  #       #  \n  ##     ##  ",
       "    #####    \n      #      ", "     # #     \n      #      ", "   #  #  #   \n   #  #  #   ",
       " ##       ## \n  #       #  ", "       ##    \n      ##     ", "    ## ##    \n     # #     ",
       "      #      \n    #####    "]
MINI_A = """
  #########  
 #.........# 
 #.##...##.# 
 #.##...##.# 
 #.........# 
  #########  
 ##.......## 
#.#.#####.#.#
 ##.......## 
  #########  
   ##   ##   """
MINI_B = """
  #########  
 ##.......## 
 #..#...#..# 
 #.........# 
 ##.#####.## 
  #########  
 ########### 
###..###..###
 ########### 
  #########  
   ##   ##   """
MINI = [rim(sprite("\n" + a + (MINI_A if n % 2 else MINI_B)), P) for n, a in enumerate(ANT)]

PINE = sprite("""
       #       
      ###      
      #.#      
     ##.##     
    ###.###    
      #.##     
    ###.####   
   ####.#####  
     ##.###    
   ####.#####  
  #####.###### 
 ######.#######
       #       
      ###      """)
ROCK = sprite("""
   ####   
  #...:## 
 #...::###
#...:::###
##########""")
POINTER = sprite("""
##          
#.#         
#..#        
#...#       
#....#      
#.....#     
#......#    
#.......#   
#....####   
#.##..#     
##  #..#    
     ###    """)
POINTER = rim(POINTER, P)
HAMMER = [sprite("""
 #####
 #...#
 #####
   #  
   #  
  #   """), sprite("""
      ###
  #####.#
 #    #.#
      ###""")]

KEYS = [  # key, name, brand icon (20x20 Beige Factory crispEdges pixel stamps)
    ("Q", "setup", "M4 2H16V4H18V16H16V18H4V16H2V4H4ZM6 5V7H14V5ZM6 9V11H11V9ZM6 13V15H13V13Z"),
    ("W", "ask", "M4 2H16V4H18V12H16V14H10V16H8V17H6V19H4V14H2V4H4ZM6 5V7H14V5ZM6 9V11H11V9Z"),
    ("E", "debate", "M3 1H10V3H12V7H10V9H7V10H5V11H3V9H1V3H3ZM4 4V6H10V4ZM10 10H17V12H19V17H17V19H15V18H13V17H10V15H8V12H10ZM11 13V15H16V13Z"),
    ("A", "vote", "M11 1H14V5H13V6H12V7H11V8H10V9H8V7H7V6H6V4H9V6H10V5H11ZM1 6H3V11H17V6H19V14H17V19H3V14H1ZM6 14V16H14V14Z"),
    ("S", "prototype", "M8 1H12V2H14V3H16V4H18V5H16V6H14V7H12V8H8V7H6V6H4V5H2V4H4V3H6V2H8ZM1 7H3V8H5V9H7V10H9V19H7V18H5V17H3V16H1ZM19 7V16H17V17H15V18H13V19H11V10H13V9H15V8H17V7Z"),
    ("D", "judge", "M9 1H11V3H17V6H18V7H19V13H18V14H17V15H15V14H14V13H13V7H14V6H15V5H11V16H15V19H5V16H9V5H5V6H6V7H7V13H6V14H5V15H3V14H2V13H1V7H2V6H3V3H9ZM2 10H6V11H2ZM14 10H18V11H14Z"),
    ("Z", "build", "M2 4H8V6H12V4H18V10H16V14H18V18H2V14H4V10H2ZM5 7V15H15V7H13V9H7V7Z"),
    ("X", "zerg", "M9 2H11V6H15V4H17V8H14V11H18V13H14V16H17V18H13V14H11V18H9V14H7V18H3V16H6V13H2V11H6V8H3V4H5V6H9Z"),
    ("C", "status", "M2 15H18V17H2ZM3 10H6V14H3ZM8 6H11V14H8ZM13 3H16V14H13Z"),
]
ICON = {(n, c): svg_stamp(p, 16, c) for _, n, p in KEYS for c in (UI, UP)}


def button_xy(name):
    n = [k[1] for k in KEYS].index(name)
    return 219 + n % 3 * 60, HUD_Y + 3 + n // 3 * 25


# ---------------------------------------------------------------- terrain
CX, TOP = 200, 18


def iso(i, j):
    return CX + (i - j) * 16, TOP + (i + j) * 8 + 8


def diamond(c, x, y, hw, fill, level=16, edge=None):
    hh = hw // 2
    for dy in range(-hh, hh):
        half = 2 * (hh - abs(dy + (1 if dy >= 0 else 0)))
        for xx in range(x - half, x + half):
            if lit(xx, y + dy, level):
                c.dot(xx, y + dy, fill)
        if edge is not None and half:
            for xx in (x - half, x - half + 1, x + half - 2, x + half - 1):
                c.dot(xx, y + dy, edge)


def slab(c, x, y, hw, depth):
    """Raised iso block: dithered left face, solid right face, paper top."""
    for d in range(depth, 0, -1):
        for dx in range(hw):
            yy = y + (hw - dx) // 2 - 1 + d
            c.dot(x - dx - 1, yy, P if lit(x - dx - 1, yy, 7) else I)
            c.dot(x + dx, yy, P if lit(x + dx, yy, 2) else I)
    diamond(c, x, y, hw, P, edge=I)


def terrain():
    c = Canvas(W, H, I)
    rnd = random.Random(7)
    for _ in range(70):
        c.dot(rnd.randrange(W), rnd.randrange(FIELD_Y, HUD_Y), P)
    slab(c, CX, TOP + 64, 128, 11)
    for i in range(8):
        for j in range(8):
            x, y = iso(i, j)
            if (i + j) & 1:
                diamond(c, x, y, 16, I, 4)
            elif rnd.random() < .35:
                for _ in range(2):
                    gx, gy = x + rnd.randrange(-7, 7), y + rnd.randrange(-3, 3)
                    for q in (-1, 1):
                        c.dot(gx + q, gy - 1, I)
                    c.dot(gx, gy, I)
    diamond(c, CX, TOP + 64, 128, P, 0, edge=I)
    slab(c, CX, 86, 40, 5)
    for dx in range(-32, 32):  # landing-pad ring
        if dx % 4 < 2:
            c.dot(CX + dx, 86 - (32 - abs(dx)) // 2, I)
            c.dot(CX + dx, 85 + (32 - abs(dx)) // 2, I)
    return c


TERRAIN = terrain()
PROPS = [(PINE, 186, 41), (PINE, 203, 37), (PINE, 218, 44), (ROCK, 104, 88), (PINE, 88, 84),
         (ROCK, 206, 141)]


# ---------------------------------------------------------------- rocket
def rocket(kind):
    w, h = (34, 44) if kind == "A" else (22, 62)
    c = Canvas(w + 20, h + 6)
    mid = c.w // 2
    nose = 16 if kind == "A" else 20
    for y in range(h):
        half = w / 2 * (1 - (1 - y / nose) ** 2) ** .5 if y < nose else w / 2
        half = int(half)
        for x in range(-half, half):
            k = (x + half) / max(1, 2 * half)
            level = 0 if k < .5 else int((k - .5) * 26)
            c.px[mid + x, y] = I if x in (-half, half - 1) or lit(x, y, level) else P
    for y in range(h - 16, h + 2):  # fins
        s = min(9, (y - h + 16) * 2 // 3 + 1)
        for x in range(s):
            c.dot(mid - w // 2 - 1 - x, y, I)
            c.dot(mid + w // 2 + x, y, I)
    c.rect(mid - w // 2, nose, w, 2, I)
    c.rect(mid - w // 2, h - 14, w, 2, I)
    c.rect(mid - 6, h, 12, 3, I)
    c.rect(mid - 8, h - 1, 16, 2, I)
    if kind == "B":
        c.disc(mid, nose + 9, 5, I)
        c.disc(mid, nose + 9, 3, P)
        c.dot(mid + 1, nose + 8, I)
    c.rect(mid - 5, h - 27 if kind == "B" else h - 26, 9, 11, I)
    c.text(mid - 3, h - 25 if kind == "B" else h - 24, kind, P)
    return c


def ghost(r):
    """Dotted blueprint outline of a rocket, for RTS-style placement."""
    g = Canvas(r.w + 2, r.h + 2)
    op = lambda x, y: 0 <= x < r.w and 0 <= y < r.h and r.px[x, y] != CLEAR
    for y in range(-1, r.h + 1):
        for x in range(-1, r.w + 1):
            if not op(x, y) and (op(x + 1, y) or op(x - 1, y) or op(x, y + 1) or op(x, y - 1)):
                g.px[x + 1, y + 1] = P if (x + y) % 4 == 3 else I
            elif op(x, y):
                g.px[x + 1, y + 1] = I if lit(x, y, 2) else P
    return rim(g, P)


ROCKET = {k: rocket(k) for k in "AB"}
GHOST = {}
for _k in "AB":
    _g = ghost(ROCKET[_k])
    _l = plex(_k, 24, I)
    _x, _y = (_g.w - _l.w) // 2, (26 if _k == "B" else 16)
    _g.rect(_x - 3, _y - 3, _l.w + 6, _l.h + 6, P)
    _g.stamp(_l, _x, _y)
    GHOST[_k] = _g
BASE_Y = 90


def draw_rocket(c, stage, t, lift=0):
    r, g = ROCKET["B"], GHOST["B"]
    x, y = CX - r.w // 2, BASE_Y - r.h - lift
    if stage < 1:
        c.stamp(g, x - 2, y - 2)
    cut = r.h - round(r.h * stage)
    if cut < r.h:
        part = Canvas(r.w, r.h)
        part.im.paste(r.im.crop((0, cut, r.w, r.h)), (0, cut))
        c.stamp(rim(part, P), x - 1, y - 1)  # separates the hull from the sky
        if 0 < stage < 1:
            c.rect(CX - 16, y + cut - 1, 32, 3, I)
            for k in range(8):
                c.rect(CX - 15 + k * 4 + t % 2 * 2, y + cut, 2, 1, P)


# ---------------------------------------------------------------- bug boss
def bug(t, flash=False):
    c = Canvas(48, 38)
    a, b = (P, I) if flash else (I, P)
    for s in (-1, 1):  # legs
        for n, (ly, ln) in enumerate(((15, 6), (21, 7), (27, 5))):
            up = (t + n) % 2
            x0 = 24 + s * 15
            for k in range(ln):
                c.rect(x0 + s * k - 1, ly + (k if k > 2 else -k) // 2 - up, 2, 3, I)
            c.rect(x0 + s * ln - 1, ly + 1 - up, 2, 5, I)
    c.disc(24, 18, 16.6, P)
    c.disc(24, 18, 15.5, I)
    c.disc(24, 18, 14.4, a)
    for yy in range(4, 24):  # shell seam, gloss, spots
        c.dot(23, yy, b)
        c.dot(24, yy, b)
    for sx, sy, r in ((15, 10, 2.5), (32, 10, 2.5), (12, 18, 2), (35, 18, 2)):
        c.disc(sx, sy, r, b)
    c.rect(11, 21, 26, 13, I)  # face
    c.rect(12, 22, 24, 11, a)
    for k in range(6):  # angry eyes
        c.rect(14 + k, 24 + k // 2, 1, 5 - k // 2, b)
        c.rect(33 - k, 24 + k // 2, 1, 5 - k // 2, b)
    c.rect(17, 26, 2, 2, a)
    c.rect(29, 26, 2, 2, a)
    for k in range(5):
        c.rect(16 + k * 3 + (1 if k > 2 else 0), 31, 2, 2 + (t + k) % 2, b)
    for s in (-1, 1):  # antennae
        for k in range(6):
            c.rect(24 + s * (5 + k), 4 - k + (t % 2 if k > 3 else 0), 2, 2, I) if 4 - k >= 0 else None
    return c


# ---------------------------------------------------------------- actors
HOME = {"OPUS": (140, 82), "NEON": (200, 126), "ASTRA": (260, 82)}
SITE = {"OPUS": (146, 86), "NEON": (176, 112), "ASTRA": (226, 112)}
BUG_AT = (284, 92)
BALLOT = {"OPUS": "B", "NEON": "A", "ASTRA": "B"}
OPENING = {"OPUS": "A", "NEON": "A", "ASTRA": "B"}
REBUTTAL = {"OPUS": "B", "NEON": "A", "ASTRA": "B"}
ORDER = list(HOME)

_r = random.Random(3)
SLOTS = [(-34, 2), (-26, 14), (-10, 20), (6, 17), (21, 9), (33, 0), (-36, -12), (-22, -20), (-2, -25), (14, -18)]
SPAWN = [(60, 150), (90, 158), (150, 170), (210, 172), (330, 150), (400, 110), (40, 60), (110, 10), (290, 10), (380, 50)]
GO = [38, 38, 38, 39, 39, 39, 38, 39, 38, 39]


def bubble(c, x, y, s, invert=False):
    w = 6 + 7 * len(s)
    x -= w // 2
    a, b = (I, P) if invert else (P, I)
    c.rect(x - 1, y - 1, w + 2, 15, P)
    c.card(x, y, w, 13, I, a)
    c.rect(x + w // 2 - 2, y + 12, 4, 2, I)
    c.rect(x + w // 2 - 1, y + 12, 2, 2, a)
    c.rect(x + w // 2 - 1, y + 14, 2, 1, I)
    c.text(x + 3, y + 3, s, b, bold=True)


def shadow(c, x, y, hw):
    for dy in range(-2, 3):
        for dx in range(-hw, hw + 1):
            if abs(dx) / hw + abs(dy) / 3 <= 1 and (x + dx + y + dy) & 1:
                c.dot(x + dx, y + dy, I)


def bot(c, t, name, ph, t0):
    n = ORDER.index(name)
    moving = False
    x, y = HOME[name]
    if ph == "build":
        x, y = ease(HOME[name], SITE[name], t0, t0 + 3, t)
        moving = t < t0 + 3
    elif ph in ("bug", "zerg", "prompt"):
        x, y = SITE[name]
    elif ph == "launch":
        x, y = ease(SITE[name], HOME[name], t0, t0 + 3, t)
        moving = t < t0 + 3
    hop = 0
    if ph == "ready" or ph == "vote":
        hop = (t + n) % 4 == 0
    if ph == "launch" and t >= t0 + 3:
        hop = (0, 4, 6, 4)[(t + n) % 4]
    if ph == "prompt":
        hop = (0, 2)[(t + n) % 2]
    sp = BOT[name][1 + t % 2 if moving else 0]
    shadow(c, x, y - 1, 9)
    c.stamp(sp, x - 8, y - sp.h - hop)
    if ph == "build" and not moving and name != "ASTRA":
        up = (t + n) % 2
        side = 1 if x < CX else -1
        hm = HAMMER[0] if up else HAMMER[1]
        if side < 0:
            m = Canvas(hm.w, hm.h)
            m.im = hm.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            hm = m
        c.stamp(hm, x + (8 if side > 0 else -8 - hm.w), y - (18 if up else 11))
        if not up:
            for q, (sx, sy) in enumerate(((3, -2), (5, 1), (2, 3))):
                c.rect(x + side * (18 + sx), y - 11 + sy, 2, 1, I)
    top = y - sp.h - 17
    if ph == "debate":
        k = t - t0
        if k >= 1 + n and k < 5:
            bubble(c, x, top, OPENING[name] + "!" if (k + n) % 2 else OPENING[name])
        elif k >= 5 and k - 5 >= n - 1:
            bubble(c, x, top, REBUTTAL[name] + "!" if (k + n) % 2 else REBUTTAL[name], invert=True)
    if ph == "build" and name == "ASTRA" and t >= t0 + 5:  # second vendor reviews
        bubble(c, x + 8, top, "OK" if (t - t0) % 5 < 3 else "?")
    if ph == "vote":
        s = BALLOT[name] if t - t0 >= 2 + (n > 0) else "?"
        bubble(c, x, top, s, invert=s == "B")
    if ph == "bug" and t >= t0 + 1:
        bubble(c, x, top, "!")


def mini_pos(n, t):
    k = (t - GO[n]) / 3
    if k < 0:
        return None
    sx, sy = SPAWN[n]
    ex, ey = BUG_AT[0] + SLOTS[n][0], BUG_AT[1] + SLOTS[n][1]
    if k < 1:
        hop = 14 * 4 * k * (1 - k)
        return round(sx + (ex - sx) * k), round(sy + (ey - sy) * k), round(hop)
    if t < 44:  # lunge in and out
        q = .18 if (t + n) % 2 else 0
        return round(ex - SLOTS[n][0] * q), round(ey - SLOTS[n][1] * q), 3 if (t + n) % 2 else 0
    return ex, ey, (0, 5)[(t + n) % 2]


def boss_hp(t):
    return max(0, min(10, 10 - (t - 40) * 10 / 4)) if t >= 40 else 10


def burst(c, x, y, r, t):
    """Comic starburst: ink rim, paper core, then loose shell fragments."""
    def star(rad, col):
        pts = []
        for k in range(24):
            q = rad * (1 if k % 2 else .62)
            a = k * math.pi / 12 + (t % 2) * .13
            pts.append((round(x + q * math.cos(a) * 1.25), round(y + q * math.sin(a))))
        c.d.polygon(pts, fill=col)
    star(r + 3, P)
    star(r, I)
    star(r - 5, P)
    rnd = random.Random(t)
    for _ in range(12):
        a = rnd.uniform(0, 6.28)
        c.rect(int(x + (r + 5) * 1.2 * math.cos(a)), int(y + (r + 5) * math.sin(a)), 3, 3, I)
    c.stamp(POW, x - POW.w // 2, y - POW.h // 2)


# ---------------------------------------------------------------- field
def field(c, t):
    ph, t0 = phase(t)
    c.im.paste(TERRAIN.im)
    c.px = c.im.load()
    rnd = random.Random(11)  # twinkle
    for n in range(14):
        x, y = rnd.choice([rnd.randrange(2, 70), rnd.randrange(332, 398)]), rnd.randrange(90, 156)
        if (t + n) % 5 == 0:
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                c.dot(x + dx, y + dy, P)

    ents = [(y, 0, lambda s=s, x=x, y=y: c.stamp(s, x - s.w // 2, y - s.h)) for s, x, y in PROPS]
    for name in ORDER:
        y = (SITE if ph in ("build", "bug", "zerg", "prompt") else HOME)[name][1]
        ents.append((y, 2, lambda name=name: bot(c, t, name, ph, t0)))

    def pad():
        if ph == "debate":
            k = "A" if (t - t0) // 2 % 2 == 0 else "B"
            g = GHOST[k]
            c.stamp(g, CX - g.w // 2, BASE_Y - g.h)
        elif ph == "vote" and t - t0 >= 3:
            draw_rocket(c, 0, t)
        elif ph == "build":
            draw_rocket(c, max(0, t - t0 - 2) / 8 if t < t0 + 10 else 1, t)
        elif ph in ("bug", "zerg", "prompt"):
            draw_rocket(c, 1, t)
        elif ph == "launch" and t < t0 + 6:
            k = t - t0
            lift = (0, 5, 16, 36, 66, 110)[k]
            if k:
                fy = BASE_Y - lift
                for q in range(6, 0, -1):
                    c.disc(CX, fy + 3 * q - 2, 8 - q + t % 2, I)
                    c.disc(CX, fy + 3 * q - 2, 6.5 - q + t % 2, P)
            draw_rocket(c, 1, t, lift)
            rs = random.Random(5)
            for q in range(16):
                sx = rs.uniform(-1, 1)
                rad = rs.uniform(5, 9) + k * 1.1
                px, py = CX + sx * (12 + k * 9), BASE_Y + 2 - rs.uniform(0, 5 + k * 2)
                lev = 16 - k * 2 + (2 if q % 2 else 0)
                if lev > 0:
                    c.disc(px, py, rad + 1, I, lev)
                    c.disc(px - 1, py - 1, rad, P, 16 if k < 4 else lev)
    ents.append((88, 1, pad))

    if ph in ("bug", "zerg") and t < 44:
        def boss():
            x, y = BUG_AT
            k = t - 32
            drop = (70, 0, 0, 0)[k] if k < 4 else 0
            shadow(c, x, y - 1, 20)
            hit = t >= 41 and t % 2
            s = bug(t, hit)
            c.stamp(s, x - 24 + (2 if hit else 0), y - 36 - drop)
            if k == 1:
                for q in (-1, 1):
                    for z in range(3):
                        c.disc(x + q * (22 + z * 6), y - 2 - z * 2, 4 - z, I)
                        c.disc(x + q * (22 + z * 6), y - 2 - z * 2, 3 - z, P)
        ents.append((BUG_AT[1], 1, boss))
    if ph in ("zerg", "prompt") or (ph == "launch" and t < t0 + 6):
        for n in range(len(SLOTS)):
            pos = mini_pos(n, t)
            if pos:
                x, y, hop = pos
                def mini(n=n, x=x, y=y, hop=hop):
                    shadow(c, x, y, 5)
                    c.stamp(MINI[n], x - 7, y - MINI[n].h - hop)
                ents.append((y, 3, mini))
    for _, _, fn in sorted(ents, key=lambda e: e[:2]):
        fn()

    if ph == "zerg":
        if 40 <= t < 44:  # party fires bolts
            for n, name in enumerate(ORDER[1:]):
                x0, y0 = SITE[name][0] + 10, SITE[name][1] - 14
                for q in range(6):
                    if (q + t) % 3 == 0:
                        f = (q + .5) / 6
                        bx, by = int(x0 + (BUG_AT[0] - 16 - x0) * f), int(y0 + (BUG_AT[1] - 18 - y0) * f)
                        c.rect(bx - 1, by - 1, 7, 4, P)
                        c.rect(bx, by, 5, 2, I)
        if t in (44, 45):
            burst(c, BUG_AT[0], BUG_AT[1] - 16, 30 if t == 44 else 36, t)
    if ph in ("bug", "zerg") and 33 <= t < 44:  # boss health
        hp = boss_hp(t)
        x, y = BUG_AT[0] - 24, BUG_AT[1] - 54
        c.rect(x - 1, y - 1, 52, 13, P)
        c.card(x, y, 50, 11, I, P)
        c.tiny(x + 3, y + 3, "BUG", I)
        c.rect(x + 19, y + 3, 28, 5, I)
        c.rect(x + 20, y + 4, round(26 * hp / 10), 3, P)


# ---------------------------------------------------------------- overlays
QUEST = [("DEBATE", 15), ("VOTE", 21), ("BUILD", 31), ("FIX BUG", 44), ("SHIP", 54)]


def overlays(c, t):
    ph, t0 = phase(t)
    c.text(5, 18, "QUEST", P, bold=True)
    c.rect(5, 27, 58, 1, P)
    for n, (label, done) in enumerate(QUEST):
        y = 31 + n * 10
        if label == "FIX BUG" and t < 32:
            label = "???"
        ok = t >= done
        c.frame(5, y, 7, 7, P, P if ok else I)
        if ok:
            for px, py in ((1, 3), (2, 4), (3, 3), (4, 2), (5, 1), (2, 3), (3, 4)):
                c.dot(5 + px, y + py, I)
        active = not ok and (n == 0 or t >= QUEST[n - 1][1])
        if active and t % 2:
            c.rect(7, y + 2, 3, 3, P)
        c.text(16, y, label, P)
        if active and t >= 6:
            c.rect(16, y + 8, len(label) * 6 - 1, 1, P)

    # minimap
    x, y = 366, 35
    c.frame(333, 17, 64, 36, P, I)
    diamond(c, x, y, 30, P, 5)
    diamond(c, x, y, 30, P, 0, edge=P)
    to = lambda px, py: (x + (px - CX) * 30 // 128, y + (py - 82) * 30 // 128)
    for name in ORDER:
        px, py = to(*(SITE if ph in ("build", "bug", "zerg", "prompt") else HOME)[name])
        c.rect(px - 3, py - 3, 6, 6, I)
        c.rect(px - 2, py - 2, 4, 4, P)
    if 32 <= t < 44 and t % 2:
        px, py = to(*BUG_AT)
        c.rect(px - 4, py - 4, 7, 7, I)
        c.rect(px - 3, py - 3, 5, 5, P)
    for n in range(len(SLOTS)):
        pos = mini_pos(n, t) if ph == "zerg" else None
        if pos:
            px, py = to(pos[0], pos[1])
            if 335 < px < 394 and 19 < py < 50:
                c.rect(px, py, 2, 2, P)

    def toast(s, yy=140):
        w = bold_width(s) + 12
        x0 = (W - w) // 2
        c.rect(x0 - 1, yy - 1, w + 2, 17, P)
        c.card(x0, yy, w, 15, I, I)
        c.text(x0 + 6, yy + 4, s, P, bold=True)

    if ph == "vote" and t - t0 >= 3:
        toast("B WINS 2-1")
    if ph == "build" and t >= 30:
        toast("BUILD COMPLETE")
    if ph == "bug" and t >= 33:
        toast("A BUG APPEARED")
    if t in (44, 45):
        toast("BUG FIXED")

    if t in (36, 37):  # fighting-game cut-in
        k = t - 36
        for yy in range(52, 120):
            sk = (120 - yy) // 3
            edge = yy in (52, 53, 118, 119)
            for xx in range(0, W):
                if edge:
                    c.px[xx, yy] = P
                elif yy in (54, 55, 116, 117):
                    c.px[xx, yy] = I
                else:
                    c.px[xx, yy] = P if (xx + sk + k * 9) % 37 < 3 and (yy < 66 or yy > 105) else I
        c.stamp(ZERG, 138 - k * 4, 70)
        for n in range(10):
            bx = (n * 25 if n < 5 else 271 + (n - 5) * 25) + k * 6
            c.stamp(MINI[n], bx, 79 - (n + k) % 2 * 4)

    if ph == "prompt":
        x0, y0, w = 118, 116, 164
        c.rect(x0 - 2, y0 - 2, w + 4, 44, P)
        c.card(x0, y0, w, 39, I, P)
        c.frame(x0 + 2, y0 + 2, w - 4, 35, I)
        c.text(x0 + 10, y0 + 8, "CHECKS PASS. SHIP IT?", I, bold=False)
        yes = t >= 47
        if yes:
            c.rect(x0 + 26, y0 + 20, 42, 13, I)
        c.text(x0 + 31, y0 + 23, ">" if t % 2 or yes else " ", P if yes else I, bold=True)
        c.text(x0 + 41, y0 + 23, "YES", P if yes else I, bold=True)
        c.text(x0 + 101, y0 + 23, "NO", I, bold=True)

    if ph == "launch" and t >= t0 + 5:
        k = t - t0 - 5
        y0 = 40 if k else 34
        c.rect(0, y0, W, 62, P)
        c.rect(0, y0 + 2, W, 58, I)
        for xx in range(W):
            for yy in (y0 + 4, y0 + 5, y0 + 56, y0 + 57):
                if (xx + yy + k) & 1:
                    c.px[xx, yy] = P
        c.stamp(TAG1, (W - TAG1.w) // 2, y0 + 11)
        c.stamp(TAG2, (W - TAG2.w) // 2, y0 + 34)


POW = plex("POW", 17, I)
ZERG = plex("ZERG!", 46, P)
TAG1 = plex("Different models.", 24, P)
TAG2 = plex("One team.", 24, P)

# ---------------------------------------------------------------- HUD
LINES = {"ready": "Three models ready. Your move.", "debate": "/swarm:debate rocket A or B?",
         "vote": "/swarm:vote rocket A or B?", "build": "/swarm:build rocket B",
         "bug": "Launch blocked. Call the team.", "zerg": "/swarm:zerg fix the bug",
         "prompt": "A human owns the release.", "launch": "Shipped. Next quest?"}
STATUS = {"ready": ["READY"] * 3, "debate": ["PLAN A", "PLAN A", "PLAN B"], "vote": ["VOTES ?"] * 3,
          "build": ["HULL", "ENGINE", "REVIEW"], "bug": ["ALERT"] * 3, "zerg": ["FLANK", "ATTACK", "ATTACK"],
          "prompt": ["DONE"] * 3, "launch": ["SHIPPED"] * 3}
PARTY = [("OPUS", "5.5", "CLAUDE"), ("NEON", "4", "GEMINI"), ("ASTRA", "6.3", "GPT")]


def hud(c, t):
    ph, t0 = phase(t)
    c.rect(0, 0, W, FIELD_Y, UI)
    x = c.text(5, 3, "SWARM", UP, bold=True)
    c.text(x + 4, 3, "3 MODELS / 9 MOVES", UP)
    step = {"ready": 0, "debate": 1, "vote": 2, "build": 3, "bug": 4, "zerg": 4, "prompt": 5, "launch": 5}[ph]
    c.text(W - 60, 3, "TURN", UP)
    for n in range(5):
        c.frame(W - 33 + n * 6, 4, 5, 5, UP, UP if n < step else UI)

    c.rect(0, HUD_Y, W, H - HUD_Y, UP)
    c.rect(0, HUD_Y, W, 1, UI)
    # command line
    c.card(3, HUD_Y + 3, 212, 15, UI, UT)
    c.rect(4, HUD_Y + 4, 11, 13, UI)
    c.text(7, HUD_Y + 7, ">", UP)
    s = LINES[ph]
    if t >= 1:
        s = s[:(t - t0 + 1) * 15] if ph != "ready" else s
    x = c.text(19, HUD_Y + 7, s, UI, bold=False)
    if t % 2 == 0:
        c.rect(x + 1, HUD_Y + 6, 4, 9, UI)
    # party
    for n, (name, ver, vendor) in enumerate(PARTY):
        x, y = 3 + n * 71, HUD_Y + 21
        c.card(x, y, 70, 56, UI, UT)
        c.frame(x + 3, y + 3, 25, 25, UI, P)
        talk = ph in ("debate", "launch") and (t + n) % 2
        bust = Canvas(17, 18)
        bust.im.paste(BOT[name][0].im.crop((0, 0, 17, 18)))
        c.stamp(bust, x + 7, y + (8 if talk else 10))
        c.rect(x + 3, y + 27, 25, 1, UI)
        c.rect(x + 1, y + 28, 30, 3, UT)
        c.text(x + 32, y + 5, name, UI, bold=True)
        c.text(x + 32, y + 15, ver, UI)
        c.tiny(x + 32, y + 24, vendor, UM)
        st = STATUS[ph][n]
        if ph == "debate" and t - t0 >= 5:
            st = "PLAN " + REBUTTAL[name]
        if ph == "vote" and t - t0 >= 3:
            st = "VOTES " + BALLOT[name]
        c.rect(x + 3, y + 32, 64, 11, UI)
        c.text(x + 3 + (64 - len(st) * 6 + 1) // 2, y + 34, st, UP)
        busy = ph in ("debate", "build", "zerg")
        for k in range(8):  # activity lamps, not a metric
            on = busy and (k - t - n) % 4 < 2 or ph in ("prompt", "launch")
            c.frame(x + 3 + k * 8, y + 46, 7, 6, UI, UI if on else UT)
    # command card
    for key, name, _ in KEYS:
        x, y = button_xy(name)
        down = name == ph and t - t0 < 2
        on = name == ph
        fg, bg = (UP, UI) if on else (UI, UT)
        if not down:
            c.rect(x + 1, y + 1, 58, 23, UI)
        x, y = x + down, y + down
        c.card(x, y, 58, 23, UI, bg)
        c.rect(x + 3, y + 3, 9, 11, fg)
        c.text(x + 5, y + 5, key, bg)
        c.stamp(ICON[name, fg], x + 39, y + 1)
        c.tiny(x + 4, y + 16, name.upper(), fg)


REST = (300, 138)


def pointer(t):
    b = lambda n: (button_xy(n)[0] + 30, button_xy(n)[1] + 10)
    yes = (184, 142)
    for a, z, t0, t1 in ((REST, b("debate"), 1, 5), (b("debate"), b("vote"), 11, 14),
                         (b("vote"), b("build"), 18, 20), (b("build"), b("zerg"), 33, 35),
                         (b("zerg"), yes, 44, 47), (yes, REST, 51, 59)):
        if t <= t1:
            return ease(a, z, t0, t1, t)
    return REST


def scene(t):
    c = Canvas(W, H, I)
    field(c, t)
    overlays(c, t)
    hud(c, t)
    x, y = pointer(t)
    c.stamp(POINTER, x - 1, y - 1)
    return c


def render(t):
    if t < 57:
        return scene(t)
    # Bayer wipe from the title card back to frame 0, so the loop has no cut.
    a, b = scene(t), scene(0)
    level = (t - 56) * 4
    for y in range(FIELD_Y, HUD_Y):
        for x in range(W):
            if lit(x, y, level):
                a.px[x, y] = b.px[x, y]
    return a


# ---------------------------------------------------------------- encode
def schedule(n):
    """Pick n frames across the timeline; each keeps the time it stands in for."""
    starts = [round(k * TOTAL / n) for k in range(n)] + [TOTAL]
    return [(a, sum(HOLD.get(q, DELAY) for q in range(a, b))) for a, b in zip(starts, starts[1:])]


def build(theme, n):
    roles = THEMES[theme]
    colours = list(dict.fromkeys(roles))
    lut = [colours.index(r) for r in roles] + [0] * 248
    rgb = [tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in colours]
    size = (W * SCALE, H * SCALE)
    frames = [(render(t).im.point(lut).resize(size, Image.Resampling.NEAREST).tobytes(), ms)
              for t, ms in schedule(n)]
    return size, rgb, frames


def main(argv=None):
    def count(v):
        n = int(v)
        if not 2 <= n <= TOTAL:
            raise argparse.ArgumentTypeError(f"must be 2..{TOTAL}")
        return n
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--theme", choices=THEMES, default="paper")
    ap.add_argument("--frames", type=count, default=TOTAL)
    ap.add_argument("--out", type=Path, default=Path(__file__).parent / "swarm-demo.gif")
    a = ap.parse_args(argv)
    size, rgb, frames = build(a.theme, a.frames)
    total = write_gif(a.out, size, rgb, frames)
    print(f"{a.out} {size[0]}x{size[1]} {len(frames)} frames "
          f"{sum(f[1] for f in frames) / 1000:.1f}s {total / 1024:.1f} KB")


if __name__ == "__main__":
    sys.exit(main())
