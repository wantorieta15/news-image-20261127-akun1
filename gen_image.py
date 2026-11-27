#!/usr/bin/env python3
"""Build the front-page image for 27 November 2026 (PIL, build time only).

Draws a 1024x1024 newspaper front page with the Pillow library and
writes entry.png next to this file. The submitted program (main.py)
only copies those bytes to /output/entry.png, so the graded program
needs no fonts and no Pillow at all.

Lead story (verified 27 Nov 2026, 00:05 UTC, via Reuters / CNN / WSJ):
  Iranian drones hit a vital site in Kuwait on Thursday; two Italian
  Rheinmetall technicians were killed at an air-defence station, two
  more people were hurt, flights were diverted as Kuwait's airspace
  shut, and Tehran denied any role.
Secondaries: Bangkok Bangchak refinery blast (9 hurt, 3 critical);
  world stocks slide on Trump tariffs; Kim Jong Un vows more nuclear
  weapons. Footer: Black Friday opens in the US; Egypt tanker-fire
  toll 31; Hong Kong marks one year since the Wang Fuk Court fire.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

NAVY = (18, 30, 55)
NAVY_DARK = (10, 18, 34)
GOLD = (205, 170, 60)
PAPER = (247, 243, 233)
INK = (20, 20, 24)
RED = (170, 30, 30)
GREY = (96, 96, 100)
WHITE = (255, 255, 255)
CREAM = (255, 244, 214)


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(draw, text, path, size, max_w):
    """Largest font size <= size that fits max_w."""
    while size > 8:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return font(path, size)


def wrap(draw, text, f, max_w):
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def vgrad(draw, x0, y0, x1, y1, top, bottom):
    span = max(1, y1 - y0)
    for y in range(y0, y1):
        t = (y - y0) / span
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        draw.line([(x0, y), (x1, y)], fill=c)


def flame(draw, cx, base_y, height, width):
    """Layered teardrop flame: red outside, orange, yellow core."""
    hw = width // 2
    outer = [(cx - hw, base_y), (cx - hw, base_y - height // 2),
             (cx - hw // 2, base_y - (3 * height) // 4),
             (cx, base_y - height),
             (cx + hw // 2, base_y - (2 * height) // 3),
             (cx + hw, base_y - height // 2), (cx + hw, base_y)]
    draw.polygon(outer, fill=(214, 48, 10))
    mw, mh = int(width * 0.62), int(height * 0.66)
    mhw = mw // 2
    mid = [(cx - mhw, base_y), (cx - mhw, base_y - mh // 2),
           (cx - mhw // 2, base_y - (3 * mh) // 4),
           (cx, base_y - mh),
           (cx + mhw // 2, base_y - (2 * mh) // 3),
           (cx + mhw, base_y - mh // 2), (cx + mhw, base_y)]
    draw.polygon(mid, fill=(255, 130, 20))
    iw, ih = int(width * 0.34), int(height * 0.42)
    ihw = iw // 2
    inner = [(cx - ihw, base_y), (cx - ihw, base_y - ih // 2),
             (cx, base_y - ih), (cx + ihw, base_y - ih // 2),
             (cx + ihw, base_y)]
    draw.polygon(inner, fill=(255, 205, 70))


def smoke(draw, cx, cy, r, base):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=base)
    draw.ellipse([cx - r // 2 - r // 3, cy - r // 4 - int(r * 0.72),
                  cx - r // 3 + r // 2, cy - r // 4 + int(r * 0.72)],
                 fill=tuple(min(255, v + 22) for v in base))
    draw.ellipse([cx + r // 4 - int(r * 0.5), cy - r // 3 - int(r * 0.5),
                  cx + r // 4 + int(r * 0.5), cy - r // 3 + int(r * 0.5)],
                 fill=tuple(min(255, v + 42) for v in base))


def drone(draw, cx, cy, s):
    """Small quadcopter silhouette with red/green lights."""
    body = (12, 12, 16)
    draw.ellipse([cx - s, cy - s // 3, cx + s, cy + s // 3], fill=body)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        draw.line([(cx, cy), (cx + dx * s * 2, cy + dy * s)], fill=body,
                  width=max(2, s // 3))
        draw.ellipse([cx + dx * s * 2 - s // 2, cy + dy * s - 2,
                      cx + dx * s * 2 + s // 2, cy + dy * s + 2],
                     fill=(60, 60, 66))
    draw.ellipse([cx - s - 4, cy - 3, cx - s + 2, cy + 3], fill=(255, 60, 50))
    draw.ellipse([cx + s - 2, cy - 3, cx + s + 4, cy + 3], fill=(80, 255, 120))


def dashed(draw, x0, y0, x1, y1, color, dash=9, gap=6, width=2):
    import math
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = int(dist / (dash + gap))
    for i in range(steps + 1):
        t0 = i * (dash + gap) / dist
        t1 = min(1.0, t0 + dash / dist)
        draw.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0),
                   (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)],
                  fill=color, width=width)


def draw_hero(draw):
    """Night over Kuwait City: drones, tracers, blast over a vital site."""
    x0, y0, x1, y1 = 24, 118, 1000, 548
    vgrad(draw, x0, y0, x1, y1, (16, 12, 30), (150, 52, 12))
    for sx, sy in ((90, 150), (180, 185), (950, 160), (880, 205),
                   (60, 240), (990, 250), (700, 150), (330, 170),
                   (520, 140), (120, 300), (840, 300)):
        draw.rectangle([sx, sy, sx + 3, sy + 3], fill=(220, 200, 180))
    # Blast glow on the horizon, right of centre.
    draw.ellipse([560, 330, 960, 560], fill=(255, 140, 40))
    draw.ellipse([640, 380, 900, 560], fill=(255, 180, 60))
    draw.ellipse([700, 430, 850, 548], fill=(255, 215, 110))
    # Skyline silhouettes.
    for bx, bw, bh in ((24, 130, 90), (154, 90, 60), (244, 120, 100),
                       (364, 80, 70), (700, 90, 110), (790, 110, 80),
                       (900, 100, 120)):
        draw.rectangle([bx, y1 - bh, bx + bw, y1], fill=(16, 10, 12))
    # Kuwait Towers: two spires with spheres, left of centre.
    for tx, th, sr in ((480, 150, 26), (540, 120, 20)):
        draw.rectangle([tx - 5, y1 - th, tx + 5, y1], fill=(16, 10, 12))
        draw.ellipse([tx - sr, y1 - th - sr - 12, tx + sr, y1 - th + sr - 12],
                     fill=(16, 10, 12))
        draw.ellipse([tx - sr // 2, y1 - th - sr // 2 - 12,
                      tx + sr // 2, y1 - th + sr // 2 - 12],
                     fill=(60, 55, 60))
    # Lit windows.
    for wx, wy in ((44, 480), (84, 500), (124, 480), (164, 500), (264, 470),
                   (304, 490), (384, 500), (724, 470), (764, 490),
                   (814, 480), (924, 470), (964, 490), (200, 510),
                   (740, 510), (850, 510)):
        draw.rectangle([wx, wy, wx + 5, wy + 6], fill=(200, 160, 70))
    # Air-defence tracers climbing from the rooftops.
    dashed(draw, 300, 500, 430, 210, (255, 220, 150), width=3)
    dashed(draw, 760, 490, 660, 230, (255, 220, 150), width=3)
    dashed(draw, 880, 500, 800, 260, (255, 220, 150), width=3)
    # Drones in the sky with dotted flight paths.
    dashed(draw, 120, 260, 330, 300, (180, 180, 190), dash=6, gap=8, width=2)
    dashed(draw, 950, 210, 760, 250, (180, 180, 190), dash=6, gap=8, width=2)
    drone(draw, 340, 302, 9)
    drone(draw, 750, 252, 8)
    drone(draw, 620, 190, 7)
    # Smoke columns over the blast.
    smoke(draw, 760, 300, 52, (38, 34, 36))
    smoke(draw, 820, 260, 60, (52, 48, 50))
    smoke(draw, 700, 340, 44, (60, 55, 56))
    smoke(draw, 860, 330, 46, (40, 36, 38))
    # Flames licking the vital-site building, right side.
    flame(draw, 780, 548, 150, 110)
    flame(draw, 880, 548, 110, 80)
    # Radar dish on a rooftop, lower left.
    draw.rectangle([150, 500, 156, 548], fill=(16, 10, 12))
    draw.pieslice([110, 440, 190, 520], start=200, end=340, fill=(40, 40, 48))
    draw.line([(150, 480), (150, 500)], fill=(40, 40, 48), width=4)
    # Ground line.
    draw.rectangle([x0, y1 - 4, x1, y1], fill=(10, 8, 10))


def draw_panel_bangkok(draw, x0, y0, w):
    draw.rectangle([x0, y0, x0 + w, y0 + 100], fill=(30, 12, 8))
    vgrad(draw, x0, y0, x0 + w, y0 + 100, (60, 20, 8), (200, 80, 15))
    # Refinery towers.
    for tx, th in ((30, 55), (80, 70), (150, 50), (210, 62), (260, 45)):
        draw.rectangle([x0 + tx, y0 + 100 - th, x0 + tx + 22, y0 + 100],
                       fill=(20, 14, 12))
        draw.rectangle([x0 + tx + 4, y0 + 100 - th - 12, x0 + tx + 18,
                        y0 + 100 - th], fill=(20, 14, 12))
    flame(draw, x0 + 130, y0 + 100, 85, 90)
    flame(draw, x0 + 220, y0 + 100, 60, 60)
    smoke(draw, x0 + 130, y0 + 22, 26, (40, 36, 38))
    smoke(draw, x0 + 190, y0 + 14, 20, (52, 48, 50))


def draw_panel_markets(draw, x0, y0, w):
    draw.rectangle([x0, y0, x0 + w, y0 + 100], fill=WHITE)
    for gx in range(0, w, 44):
        draw.line([(x0 + gx, y0 + 8), (x0 + gx, y0 + 92)],
                  fill=(232, 232, 228), width=1)
    for gy in range(12, 96, 21):
        draw.line([(x0 + 8, y0 + gy), (x0 + w - 8, y0 + gy)],
                  fill=(232, 232, 228), width=1)
    pts = [(x0 + 14, y0 + 18), (x0 + 66, y0 + 26), (x0 + 118, y0 + 22),
           (x0 + 170, y0 + 44), (x0 + 222, y0 + 40), (x0 + 274, y0 + 74),
           (x0 + 298, y0 + 88)]
    draw.line(pts, fill=(178, 34, 34), width=5, joint="curve")
    draw.polygon([(x0 + 298, y0 + 88), (x0 + 282, y0 + 84),
                  (x0 + 296, y0 + 70)], fill=(178, 34, 34))
    f = font(SANS, 18)
    draw.text((x0 + 158, y0 + 8), "NVIDIA -3.9%", font=f, fill=(178, 34, 34))
    f2 = font(SERIF, 34)
    draw.text((x0 + 14, y0 + 56), "-4%", font=f2, fill=(178, 34, 34))


def draw_panel_korea(draw, x0, y0, w):
    draw.rectangle([x0, y0, x0 + w, y0 + 100], fill=(12, 16, 36))
    for sx, sy in ((18, 14), (52, 44), (96, 22), (140, 60), (190, 18),
                   (240, 48), (280, 30), (70, 74), (220, 78)):
        draw.rectangle([x0 + sx, y0 + sy, x0 + sx + 3, y0 + sy + 3],
                       fill=WHITE)
    # Missile climbing on a smoke arc, kept inside the picture box.
    draw.arc([x0 + 90, y0 + 3, x0 + 260, y0 + 120], start=300, end=30,
             fill=(200, 200, 210), width=4)
    draw.polygon([(x0 + 205, y0 + 12), (x0 + 213, y0 + 12),
                  (x0 + 217, y0 + 42), (x0 + 201, y0 + 42)],
                 fill=(235, 235, 238))
    draw.polygon([(x0 + 205, y0 + 12), (x0 + 209, y0 + 2),
                  (x0 + 213, y0 + 12)], fill=(214, 48, 10))
    draw.polygon([(x0 + 201, y0 + 42), (x0 + 217, y0 + 42),
                  (x0 + 209, y0 + 62)], fill=(255, 130, 20))
    # Silhouetted launch site.
    draw.rectangle([x0, y0 + 84, x0 + w, y0 + 100], fill=(8, 10, 22))
    draw.rectangle([x0 + 30, y0 + 62, x0 + 60, y0 + 84], fill=(8, 10, 22))
    draw.rectangle([x0 + 240, y0 + 70, x0 + 268, y0 + 84], fill=(8, 10, 22))


def draw_panel(draw, x0, y0, w, kicker, lines, pic):
    draw.rectangle([x0, y0, x0 + w, y0 + 196], fill=WHITE)
    draw.rectangle([x0, y0, x0 + w, y0 + 3], fill=NAVY)
    draw.rectangle([x0, y0, x0 + 3, y0 + 196], fill=NAVY)
    draw.rectangle([x0 + w - 3, y0, x0 + w, y0 + 196], fill=NAVY)
    draw.rectangle([x0, y0 + 193, x0 + w, y0 + 196], fill=NAVY)
    pic(draw, x0 + 3, y0 + 3, w - 6)
    draw.rectangle([x0 + 3, y0 + 103, x0 + w - 3, y0 + 193], fill=WHITE)
    draw.rectangle([x0, y0, x0 + w, y0 + 3], fill=NAVY)
    draw.rectangle([x0, y0, x0 + 3, y0 + 196], fill=NAVY)
    draw.rectangle([x0 + w - 3, y0, x0 + w, y0 + 196], fill=NAVY)
    draw.rectangle([x0, y0 + 193, x0 + w, y0 + 196], fill=NAVY)
    fk = fit(draw, kicker, SANS, 18, w - 24)
    draw.text((x0 + 12, y0 + 106), kicker, font=fk, fill=RED)
    ly = y0 + 126
    for ln in lines:
        fl = fit(draw, ln, SERIF, 23, w - 24)
        draw.text((x0 + 12, ly), ln, font=fl, fill=INK)
        ly += 21


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    # Masthead.
    draw.rectangle([0, 0, W, 118], fill=NAVY)
    fm = fit(draw, "THE WORLD", SERIF, 64, 700)
    draw.text((W // 2, 10), "THE WORLD", font=fm, fill=WHITE, anchor="ma")
    draw.rectangle([212, 82, W - 212, 85], fill=GOLD)
    fd = fit(draw, "FRIDAY 27 NOVEMBER 2026", SANS, 26, 620)
    draw.text((W // 2, 90), "FRIDAY 27 NOVEMBER 2026", font=fd,
              fill=GOLD, anchor="ma")
    fs = font(SANS, 16)
    draw.text((24, 94), "VOL. I - NO. 27", font=fs, fill=GOLD)
    fe = font(SANS, 16)
    tw = draw.textlength("LATE EDITION", font=fe)
    draw.text((W - 24 - tw, 94), "LATE EDITION", font=fe, fill=GOLD)
    # Hero picture.
    draw_hero(draw)
    draw.rectangle([24, 118, 1000, 122], fill=NAVY)
    draw.rectangle([24, 544, 1000, 548], fill=NAVY)
    # Headline band.
    draw.rectangle([24, 548, 1000, 752], fill=WHITE)
    draw.rectangle([24, 548, 1000, 552], fill=RED)
    fk = fit(draw, "KUWAIT CITY - GULF IN FLAMES", SANS, 22, 952)
    draw.text((36, 560), "KUWAIT CITY - GULF IN FLAMES", font=fk, fill=RED)
    fh1 = fit(draw, "DRONES OVER KUWAIT", SERIF, 66, 952)
    draw.text((36, 584), "DRONES OVER KUWAIT", font=fh1, fill=INK)
    fh2 = fit(draw, "TWO ITALIANS KILLED IN ATTACK", SERIF, 40, 952)
    draw.text((36, 652), "TWO ITALIANS KILLED IN ATTACK", font=fh2, fill=INK)
    draw.text((36, 692), "BLAMED ON IRAN", font=fh2, fill=INK)
    fdeck = fit(draw, "RHEINMETALL TECHNICIANS DIE AT AIR-DEFENCE STATION",
                SANS_REG, 20, 952)
    draw.text((36, 736 - 6), "RHEINMETALL TECHNICIANS DIE AT AIR-DEFENCE "
              "STATION", font=fdeck, fill=GREY)
    # Divider + three panels.
    draw.rectangle([24, 756, 1000, 760], fill=NAVY)
    panels = [
        (24, "BANGKOK", ["REFINERY BLAST", "IN BANGKOK", "9 HURT, 3 CRITICAL"],
         draw_panel_bangkok),
        (356, "MARKETS", ["WORLD STOCKS", "SLIDE AS TRUMP", "TARIFFS BITE"],
         draw_panel_markets),
        (688, "NORTH KOREA", ["KIM VOWS MORE", "NUCLEAR WEAPONS",
                              "IGNORES US OVERTURE"], draw_panel_korea),
    ]
    for x0, kicker, lines, pic in panels:
        draw_panel(draw, x0, 764, 312, kicker, lines, pic)
    draw.rectangle([0, 962, W, 968], fill=PAPER)
    # Footer strip.
    draw.rectangle([0, 968, W, H], fill=NAVY)
    ff = fit(draw, "ALSO: BLACK FRIDAY OPENS IN THE US - EGYPT TANKER FIRE "
             "TOLL 31 - HONG KONG MARKS ONE YEAR SINCE TOWER FIRE",
             SANS, 19, 990)
    draw.text((W // 2, 990), "ALSO: BLACK FRIDAY OPENS IN THE US - EGYPT "
              "TANKER FIRE TOLL 31 - HONG KONG MARKS ONE YEAR SINCE TOWER "
              "FIRE", font=ff, fill=WHITE, anchor="ma")
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "entry.png")
    img = build()
    img.save(out, "PNG", optimize=True)
    print("wrote %s %d bytes %dx%d" % (out, os.path.getsize(out), W, H))


if __name__ == "__main__":
    main()
