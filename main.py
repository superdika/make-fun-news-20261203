#!/usr/bin/env python3
"""make.fun entry: "Sum up 3 December's world news in one image" (direction A).

Self-contained PIL program. Writes /output/entry.png (1024x1024, <1 MiB).
No network, no randomness, no timestamps in the output: running it twice
from any directory writes byte-identical bytes.

Design (v2 — hierarchy fix after Sean's review of v1):
v1 was a uniform 5x5 grid: every card the same size, no hero, the eye
had nowhere to land, masthead thin. v2 gives the page a clear hierarchy:
- Masthead bigger and bolder, red subtitle strip kept.
- HERO band (full width, ~180px): story #01 Kyiv shopping-centre strike,
  large flat-vector scene (building, flames, smoke) on the left, huge
  headline + big "4 DEAD" number on the right. The visual anchor.
- SECOND TIER: two large feature cards side by side, #21 Bitcoin crash
  and #18 India quota bill, headlines clearly bigger than the briefs.
- BRIEFS: the remaining 22 stories as compact uniform cards, 4 columns
  x 6 rows, still numbered 1-25 with status tag, red location line,
  1-2 line headline, red key point, grey date+source line.
- Audit elements kept but smaller so they don't compete with the hero:
  world map with pins + key, status legend folded into the map header,
  DATE CHECK box, slimmer UTC timeline strip.
Illustrations are flat vector shapes drawn by this program — one
consistent style, no AI images. All headlines, numbers, statuses and
sources are identical to v1; footer and DATE CHECK wording unchanged.

v3 (illustration polish, Sean: "illustrations need more character"):
layout, text, facts, numbers, statuses, sources, footer and DATE CHECK
wording are all unchanged — only the drawings change.
- HERO: gradient fire sky, taller building with a rooftop sign band and
  4 rows of lit windows, four layered flames with yellow cores, dark
  smoke, falling embers.
- FEATURES: #21 gets a tilted gold Bitcoin coin + red down arrow +
  jagged crash line; #18 gets the triangular Parliament House + a
  ballot box with a green checkmark.
- BRIEFS: every card now carries a small story-specific mini-icon in
  the top row (missile #11, gavel #07, cooling tower #13, ship+mine
  #04, single person #24); the rest keep their clean geometric icons.

Fact-check (2026-12-04, before drawing):
- India bills VERIFIED (Hindu BusinessLine, The Hindu, TOI, Outlook):
  Lok Sabha 363-166 on Tue Dec 1; Rajya Sabha 177-65 on Thu Dec 3;
  Lok Sabha ceiling 550 -> 850; needs ratification by half the states.
  Both cards upgraded REPORTED -> CONFIRMED; DATE CHECK notes the Dec 1 vote.
- Kyiv 24-dead toll is from the DEC 2 strikes (Al Jazeera, Arab News, CNA):
  Dec 3 toll is at least 8, incl. 4 at a shopping centre (Klitschko).
  Story 2 redrawn as the Dec 3 toll; DATE CHECK carries the correction.
- Cognition VERIFIED (Reuters, company blog, Dec 3): raised over $3bn at
  a $78bn valuation. CONFIRMED.
- Oscars VERIFIED (Reuters/WSJ, Dec 3): YouTube pays $415m over 5 years
  from 2029 ($83m/yr); the move itself was announced Dec 2025, the Dec 3
  news is the price in the Academy filing. Stays REPORTED; DATE CHECK notes it.
- Bitcoin VERIFIED (Reuters, Guardian, Dec 3): fell ~14% to $51,085,
  lowest since Sep 2024; crypto market cap below $2tn (-$200bn in 24h),
  after US agencies + tech firms urged post-quantum crypto. CONFIRMED.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (246, 240, 225)
NAVY = (16, 46, 63)
GOLD = (232, 184, 75)
GOLD_DARK = (150, 110, 30)
TEAL = (33, 90, 90)
TERRA = (198, 93, 59)
RED = (178, 34, 34)
GREEN = (34, 139, 34)
AMBER = (176, 120, 0)
STEEL = (60, 90, 140)
PURPLE = (90, 60, 140)
GREEN2 = (40, 110, 80)
INK = (26, 26, 26)
GREY = (107, 107, 107)
WHITE = (255, 255, 255)
MAP_BG = (226, 235, 240)
MAP_LAND = (188, 200, 206)
MAP_LINE = (120, 132, 140)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def seg(text, gold_words=()):
    out = []
    for w in text.split(" "):
        out.append((w + " ", w.strip(".,;:()") in gold_words))
    return out


def wrap_segments(draw, segments, fnt, max_w):
    words = []
    for text, gold in segments:
        for w in text.split(" "):
            if w:
                words.append((w, gold))
    lines, cur, cur_w = [], [], 0
    space_w = draw.textlength(" ", font=fnt)
    for word, gold in words:
        ww = draw.textlength(word, font=fnt)
        add = ww if not cur else ww + space_w
        if cur and cur_w + add > max_w:
            lines.append(cur)
            cur, cur_w = [(word, gold)], ww
        else:
            cur.append((word, gold))
            cur_w += add
    if cur:
        lines.append(cur)
    # balance: never leave a single word alone on the last line — pull
    # the last word of the previous line down when it still fits.
    if len(lines) > 1 and len(lines[-1]) == 1 and len(lines[-2]) > 1:
        word, gold = lines[-2][-1]
        last_word, last_gold = lines[-1][0]
        new_w = (draw.textlength(word, font=fnt) + space_w
                 + draw.textlength(last_word, font=fnt))
        if new_w <= max_w:
            lines[-2] = lines[-2][:-1]
            lines[-1] = [(word, gold), (last_word, last_gold)]
    return lines


def draw_rich(draw, segments, fnt, x, y, max_w, line_h, color=INK, gold_color=GOLD):
    lines = wrap_segments(draw, segments, fnt, max_w)
    space_w = draw.textlength(" ", font=fnt)
    for li, line in enumerate(lines):
        cx = x
        for word, gold in line:
            col = gold_color if gold else color
            draw.text((cx, y + li * line_h), word, font=fnt, fill=col)
            cx += draw.textlength(word, font=fnt) + space_w
    return len(lines) * line_h


def text_lines(draw, text, fnt, max_w):
    return wrap_segments(draw, seg(text), fnt, max_w)


def draw_wrapped(draw, text, fnt, x, y, max_w, line_h, color):
    lines = text_lines(draw, text, fnt, max_w)
    space_w = draw.textlength(" ", font=fnt)
    for li, line in enumerate(lines):
        cx = x
        for word, _ in line:
            draw.text((cx, y + li * line_h), word, font=fnt, fill=color)
            cx += draw.textlength(word, font=fnt) + space_w
    return len(lines)


# ---------------------------------------------------------------- icons
# Flat vector icons, one consistent style, all drawn with PIL primitives.
# (d, cx, cy, s, fg): d = ImageDraw, cx/cy = centre, s = half-size, fg = colour.
import math


def _star(d, cx, cy, r1, r2, n, fg):
    pts = []
    for i in range(2 * n):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fg)


def _icon_burst(d, cx, cy, s, fg):
    _star(d, cx, cy, s, s * 0.45, 8, fg)
    d.ellipse([cx - s * 0.28, cy - s * 0.28, cx + s * 0.28, cy + s * 0.28],
              fill=MAP_BG)


def _icon_flame(d, cx, cy, s, fg):
    d.polygon([(cx, cy - s), (cx + s * 0.75, cy - s * 0.1),
               (cx + s * 0.55, cy + s * 0.7), (cx - s * 0.55, cy + s * 0.7),
               (cx - s * 0.75, cy - s * 0.1)], fill=fg)
    d.polygon([(cx, cy - s * 0.15), (cx + s * 0.3, cy + s * 0.15),
               (cx, cy + s * 0.55), (cx - s * 0.3, cy + s * 0.15)],
              fill=MAP_BG)


def _icon_building(d, cx, cy, s, fg):
    d.rectangle([cx - s * 0.8, cy - s * 0.3, cx + s * 0.8, cy + s * 0.85],
                fill=fg)
    d.polygon([(cx - s, cy - s * 0.3), (cx, cy - s * 0.95),
               (cx + s, cy - s * 0.3)], fill=fg)
    for dx in (-0.5, 0, 0.5):
        d.rectangle([cx + dx * s - s * 0.09, cy - s * 0.05,
                     cx + dx * s + s * 0.09, cy + s * 0.55], fill=MAP_BG)


def _icon_ship(d, cx, cy, s, fg):
    d.polygon([(cx - s * 0.85, cy + s * 0.1), (cx + s * 0.85, cy + s * 0.1),
               (cx + s * 0.55, cy + s * 0.75), (cx - s * 0.55, cy + s * 0.75)],
              fill=fg)
    d.line([(cx, cy + s * 0.1), (cx, cy - s * 0.85)], fill=fg, width=3)
    d.polygon([(cx, cy - s * 0.85), (cx + s * 0.55, cy - s * 0.55),
               (cx, cy - s * 0.25)], fill=fg)
    d.line([(cx - s, cy + s * 0.95), (cx - s * 0.5, cy + s * 0.8),
            (cx, cy + s * 0.95), (cx + s * 0.5, cy + s * 0.8),
            (cx + s, cy + s * 0.95)], fill=fg, width=2)


def _icon_chip(d, cx, cy, s, fg):
    d.rectangle([cx - s * 0.55, cy - s * 0.55, cx + s * 0.55, cy + s * 0.55],
                fill=fg)
    d.rectangle([cx - s * 0.25, cy - s * 0.25, cx + s * 0.25, cy + s * 0.25],
                fill=MAP_BG)
    for dx in (-0.3, 0, 0.3):
        d.line([(cx + dx * s, cy - s * 0.9), (cx + dx * s, cy - s * 0.55)],
               fill=fg, width=3)
        d.line([(cx + dx * s, cy + s * 0.55), (cx + dx * s, cy + s * 0.9)],
               fill=fg, width=3)
        d.line([(cx - s * 0.9, cy + dx * s), (cx - s * 0.55, cy + dx * s)],
               fill=fg, width=3)
        d.line([(cx + s * 0.55, cy + dx * s), (cx + s * 0.9, cy + dx * s)],
               fill=fg, width=3)


def _icon_doc(d, cx, cy, s, fg):
    d.polygon([(cx - s * 0.6, cy - s * 0.85), (cx + s * 0.3, cy - s * 0.85),
               (cx + s * 0.6, cy - s * 0.55), (cx + s * 0.6, cy + s * 0.85),
               (cx - s * 0.6, cy + s * 0.85)], fill=fg)
    for i, dy in enumerate((-0.35, 0.0, 0.35)):
        d.line([(cx - s * 0.35, cy + dy * s), (cx + s * 0.35, cy + dy * s)],
               fill=MAP_BG, width=2)


def _icon_scales(d, cx, cy, s, fg):
    d.line([(cx, cy - s * 0.85), (cx, cy + s * 0.8)], fill=fg, width=3)
    d.line([(cx - s * 0.8, cy - s * 0.5), (cx + s * 0.8, cy - s * 0.5)],
           fill=fg, width=3)
    for dx in (-0.8, 0.8):
        d.line([(cx + dx * s, cy - s * 0.5), (cx + dx * s, cy - s * 0.05)],
               fill=fg, width=2)
        d.pieslice([cx + dx * s - s * 0.35, cy - s * 0.05,
                    cx + dx * s + s * 0.35, cy + s * 0.55], 0, 180, fill=fg)
    d.rectangle([cx - s * 0.5, cy + s * 0.8, cx + s * 0.5, cy + s * 0.95],
                fill=fg)


def _icon_chart(d, cx, cy, s, fg, up=True):
    d.line([(cx - s * 0.85, cy + s * 0.85), (cx - s * 0.85, cy - s * 0.85)],
           fill=fg, width=3)
    d.line([(cx - s * 0.85, cy + s * 0.85), (cx + s * 0.9, cy + s * 0.85)],
           fill=fg, width=3)
    if up:
        pts = [(cx - s * 0.7, cy + s * 0.5), (cx - s * 0.25, cy + s * 0.1),
               (cx + s * 0.15, cy + s * 0.35), (cx + s * 0.7, cy - s * 0.45)]
    else:
        pts = [(cx - s * 0.7, cy - s * 0.45), (cx - s * 0.25, cy - s * 0.05),
               (cx + s * 0.15, cy - s * 0.3), (cx + s * 0.7, cy + s * 0.5)]
    d.line(pts, fill=fg, width=3, joint="curve")
    ex, ey = pts[-1]
    d.polygon([(ex, ey), (ex - s * 0.28, ey + (s * 0.1 if up else -s * 0.1)),
               (ex - s * 0.05, ey + (s * 0.28 if up else -s * 0.28))], fill=fg)


def _icon_coins(d, cx, cy, s, fg):
    for i, dy in enumerate((0.5, 0.1, -0.3)):
        d.ellipse([cx - s * 0.6, cy + dy * s - s * 0.22,
                   cx + s * 0.6, cy + dy * s + s * 0.22], fill=fg)
    d.text((cx - s * 0.18, cy - s * 0.52), "$", font=font(13, True), fill=fg)


def _icon_flag(d, cx, cy, s, fg):
    d.line([(cx - s * 0.6, cy - s * 0.85), (cx - s * 0.6, cy + s * 0.9)],
           fill=fg, width=3)
    d.polygon([(cx - s * 0.6, cy - s * 0.85), (cx + s * 0.8, cy - s * 0.6),
               (cx + s * 0.45, cy - s * 0.3), (cx + s * 0.8, cy - s * 0.0),
               (cx - s * 0.6, cy - s * 0.25)], fill=fg)


def _icon_people(d, cx, cy, s, fg):
    for dx, r in ((-0.55, 0.30), (0.55, 0.30), (0, 0.38)):
        d.ellipse([cx + dx * s - r * s, cy - s * 0.75,
                   cx + dx * s + r * s, cy - s * 0.75 + 2 * r * s], fill=fg)
        d.pieslice([cx + dx * s - r * s * 1.15, cy - s * 0.05,
                    cx + dx * s + r * s * 1.15, cy + s * 1.6], 180, 360,
                   fill=fg)


def _icon_atom(d, cx, cy, s, fg):
    d.ellipse([cx - s * 0.16, cy - s * 0.16, cx + s * 0.16, cy + s * 0.16],
              fill=fg)
    for ang in (0, 60, 120):
        d.arc([cx - s * 0.85, cy - s * 0.45, cx + s * 0.85, cy + s * 0.45],
              0, 360, fill=fg, width=2)
        # rotate the ellipse by drawing a second arc box swapped (cheap orbit)
        d.arc([cx - s * 0.45, cy - s * 0.85, cx + s * 0.45, cy + s * 0.85],
              0, 360, fill=fg, width=2)
        break


def _icon_shield(d, cx, cy, s, fg):
    d.polygon([(cx - s * 0.7, cy - s * 0.7), (cx + s * 0.7, cy - s * 0.7),
               (cx + s * 0.7, cy + s * 0.1), (cx, cy + s * 0.9),
               (cx - s * 0.7, cy + s * 0.1)], fill=fg)
    d.line([(cx - s * 0.35, cy), (cx - s * 0.05, cy + s * 0.3),
            (cx + s * 0.45, cy - s * 0.35)], fill=MAP_BG, width=3, joint="curve")


def _icon_laurel(d, cx, cy, s, fg):
    for i in range(10):
        a = math.pi * 2 * i / 10
        lx, ly = cx + s * 0.68 * math.cos(a), cy + s * 0.68 * math.sin(a)
        d.ellipse([lx - s * 0.13, ly - s * 0.13, lx + s * 0.13, ly + s * 0.13],
                  fill=fg)
    _star(d, cx, cy, s * 0.4, s * 0.18, 5, fg)


def _icon_lock(d, cx, cy, s, fg):
    d.arc([cx - s * 0.4, cy - s * 0.85, cx + s * 0.4, cy - s * 0.05], 180, 360,
          fill=fg, width=4)
    d.rectangle([cx - s * 0.65, cy - s * 0.15, cx + s * 0.65, cy + s * 0.8],
                fill=fg)
    d.ellipse([cx - s * 0.12, cy + s * 0.1, cx + s * 0.12, cy + s * 0.34],
              fill=MAP_BG)


def _icon_heli(d, cx, cy, s, fg):
    d.ellipse([cx - s * 0.6, cy - s * 0.35, cx + s * 0.35, cy + s * 0.4],
              fill=fg)
    d.polygon([(cx + s * 0.3, cy - s * 0.1), (cx + s * 0.95, cy - s * 0.2),
               (cx + s * 0.95, cy + s * 0.05), (cx + s * 0.3, cy + s * 0.15)],
              fill=fg)
    d.line([(cx - s * 0.9, cy - s * 0.65), (cx + s * 0.9, cy - s * 0.65)],
           fill=fg, width=3)
    d.line([(cx, cy - s * 0.65), (cx, cy - s * 0.35)], fill=fg, width=2)
    d.line([(cx - s * 0.5, cy + s * 0.75), (cx + s * 0.6, cy + s * 0.75)],
           fill=fg, width=2)


def _icon_wave(d, cx, cy, s, fg):
    for j, dy in enumerate((-0.45, 0.0, 0.45)):
        pts = []
        for i in range(13):
            t = i / 12
            pts.append((cx - s * 0.9 + t * s * 1.8,
                        cy + dy * s + s * 0.18 * math.sin(t * math.pi * 2)))
        d.line(pts, fill=fg, width=3, joint="curve")


def _icon_play(d, cx, cy, s, fg):
    d.rounded_rectangle([cx - s * 0.85, cy - s * 0.65, cx + s * 0.85,
                         cy + s * 0.65], radius=6, fill=fg)
    d.polygon([(cx - s * 0.25, cy - s * 0.35), (cx - s * 0.25, cy + s * 0.35),
               (cx + s * 0.45, cy)], fill=MAP_BG)


def _icon_trophy(d, cx, cy, s, fg):
    d.polygon([(cx - s * 0.55, cy - s * 0.8), (cx + s * 0.55, cy - s * 0.8),
               (cx + s * 0.4, cy - s * 0.1), (cx - s * 0.4, cy - s * 0.1)],
              fill=fg)
    d.arc([cx - s * 0.85, cy - s * 0.85, cx - s * 0.15, cy - s * 0.15], 90, 270,
          fill=fg, width=3)
    d.arc([cx + s * 0.15, cy - s * 0.85, cx + s * 0.85, cy - s * 0.15], 270, 90,
          fill=fg, width=3)
    d.rectangle([cx - s * 0.08, cy - s * 0.1, cx + s * 0.08, cy + s * 0.45],
                fill=fg)
    d.rectangle([cx - s * 0.5, cy + s * 0.45, cx + s * 0.5, cy + s * 0.65],
                fill=fg)


# ---------------------------------------------------------------- v3 icons
# Story-specific scenes (Sean's v3 note: "illustrations need more
# character"). Same flat-vector style and palette; each scene is drawn
# from PIL primitives in the story's own colours. Feature icons are
# drawn at s=26 in a colour banner; brief icons at s=9 on a white card.


def _icon_bitcoin(d, cx, cy, s, fg):
    """#21 feature: tilted gold coin with a B + strokes (the Bitcoin
    sign, drawn as text + strokes so no font glyph is needed), a bold
    red downward arrow on the right, and a jagged white crash line
    along the bottom."""
    # coin: squashed ellipse, gold with a darker rim and lighter face
    d.ellipse([cx - s * 0.92, cy - s * 0.85, cx + s * 0.46, cy + s * 0.15],
              fill=GOLD, outline=GOLD_DARK, width=2)
    d.ellipse([cx - s * 0.73, cy - s * 0.69, cx + s * 0.27, cy - s * 0.01],
              fill=(244, 208, 110))
    # B with two vertical strokes through it
    bf = font(17, True)
    tw = d.textlength("B", font=bf)
    d.text((cx - s * 0.23 - tw / 2, cy - s * 0.69), "B", font=bf, fill=NAVY)
    for dx in (-s * 0.38, -s * 0.08):
        d.line([(cx + dx, cy - s * 0.81), (cx + dx, cy - s * 0.03)],
               fill=NAVY, width=2)
    # bold red down arrow, right of the coin
    ax = cx + s * 0.73
    d.line([(ax, cy - s * 0.85), (ax, cy + s * 0.15)], fill=RED, width=5)
    d.polygon([(ax, cy + s * 0.46), (ax - s * 0.27, cy + s * 0.08),
               (ax + s * 0.27, cy + s * 0.08)], fill=RED)
    # jagged crash line along the bottom
    d.line([(cx - s * 0.92, cy + s * 0.62), (cx - s * 0.54, cy + s * 0.85),
            (cx - s * 0.15, cy + s * 0.58), (cx + s * 0.23, cy + s * 0.88),
            (cx + s * 0.62, cy + s * 0.65), (cx + s * 0.92, cy + s * 0.81)],
           fill=WHITE, width=3, joint="curve")


def _icon_parliament(d, cx, cy, s, fg):
    """#18 feature: New Parliament House triangular silhouette with
    floor lines, and a ballot box with a green checkmark below it."""
    # triangular silhouette, wide base, apex at the top
    d.polygon([(cx - s * 0.96, cy + s * 0.31), (cx, cy - s * 0.96),
               (cx + s * 0.96, cy + s * 0.31)], fill=WHITE)
    # floor lines across the triangle (width grows toward the base)
    for y, hw in ((cy - s * 0.31, s * 0.50), (cy, s * 0.73),
                  (cy + s * 0.23, s * 0.88)):
        d.line([(cx - hw, y), (cx + hw, y)], fill=NAVY, width=2)
    # ballot box below the triangle, checkmark rising out of it
    d.rectangle([cx - s * 0.5, cy + s * 0.46, cx + s * 0.5, cy + s],
                fill=WHITE)
    d.line([(cx - s * 0.27, cy + s * 0.62), (cx + s * 0.27, cy + s * 0.62)],
           fill=NAVY, width=2)
    d.line([(cx - s * 0.35, cy + s * 0.77), (cx - s * 0.12, cy + s * 0.96),
            (cx + s * 0.38, cy + s * 0.5)], fill=GREEN, width=3,
           joint="curve")


def _icon_shipmine(d, cx, cy, s, fg):
    """#04 brief: tanker with a spiked mine in the water beside it."""
    d.polygon([(cx - s * 0.85, cy + s * 0.1), (cx + s * 0.85, cy + s * 0.1),
               (cx + s * 0.55, cy + s * 0.7), (cx - s * 0.55, cy + s * 0.7)],
              fill=fg)
    d.line([(cx, cy + s * 0.1), (cx, cy - s * 0.85)], fill=fg, width=2)
    d.polygon([(cx, cy - s * 0.85), (cx + s * 0.55, cy - s * 0.55),
               (cx, cy - s * 0.25)], fill=fg)
    # spiked mine, lower left in the water
    mx, my, mr = cx - s * 0.55, cy + s * 0.62, s * 0.22
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=fg)
    for ang in (0, 45, 90, 135, 180, 225, 270, 315):
        a = math.radians(ang)
        d.line([(mx + mr * 0.8 * math.cos(a), my + mr * 0.8 * math.sin(a)),
                (mx + mr * 1.5 * math.cos(a), my + mr * 1.5 * math.sin(a))],
               fill=fg, width=1)


def _icon_gavel(d, cx, cy, s, fg):
    """#07 brief: judge's gavel, tilted, with a sounding block."""
    d.polygon([(cx - s * 0.75, cy - s * 0.35), (cx + s * 0.35, cy - s * 0.85),
               (cx + s * 0.75, cy - s * 0.45), (cx - s * 0.35, cy + s * 0.05)],
              fill=fg)
    d.line([(cx - s * 0.1, cy - s * 0.1), (cx + s * 0.6, cy + s * 0.8)],
           fill=fg, width=3)
    d.line([(cx - s * 0.6, cy + s * 0.88), (cx + s * 0.6, cy + s * 0.88)],
           fill=fg, width=2)


def _icon_missile(d, cx, cy, s, fg):
    """#11 brief: missile flying up-right, flame at the tail, debris."""
    # body: thick diagonal line, nose cone at the top-right end
    d.line([(cx - s * 0.45, cy + s * 0.45), (cx + s * 0.35, cy - s * 0.35)],
           fill=fg, width=4)
    d.polygon([(cx + s * 0.35, cy - s * 0.35), (cx + s * 0.85, cy - s * 0.85),
               (cx + s * 0.62, cy - s * 0.12)], fill=fg)
    # fins at the tail
    d.polygon([(cx - s * 0.45, cy + s * 0.45), (cx - s * 0.75, cy + s * 0.35),
               (cx - s * 0.55, cy + s * 0.15)], fill=fg)
    d.polygon([(cx - s * 0.45, cy + s * 0.45), (cx - s * 0.35, cy + s * 0.75),
               (cx - s * 0.15, cy + s * 0.55)], fill=fg)
    # flame at the tail + two debris dots
    d.polygon([(cx - s * 0.55, cy + s * 0.55), (cx - s * 0.85, cy + s * 0.85),
               (cx - s * 0.45, cy + s * 0.9)], fill=GOLD)
    d.ellipse([cx + s * 0.55, cy + s * 0.45, cx + s * 0.68, cy + s * 0.58],
              fill=fg)
    d.ellipse([cx - s * 0.85, cy - s * 0.05, cx - s * 0.72, cy + s * 0.08],
              fill=fg)


def _icon_tower(d, cx, cy, s, fg):
    """#13 brief: nuclear cooling tower with steam puffs."""
    d.polygon([(cx - s * 0.55, cy - s * 0.75), (cx + s * 0.55, cy - s * 0.75),
               (cx + s * 0.3, cy + s * 0.8), (cx - s * 0.3, cy + s * 0.8)],
              fill=fg)
    d.line([(cx - s * 0.55, cy - s * 0.75), (cx + s * 0.55, cy - s * 0.75)],
           fill=fg, width=2)
    d.ellipse([cx - s * 0.3, cy - s * 1.0, cx - s * 0.02, cy - s * 0.72],
              fill=GREY)
    d.ellipse([cx + s * 0.02, cy - s * 1.02, cx + s * 0.28, cy - s * 0.76],
              fill=GREY)


def _icon_person(d, cx, cy, s, fg):
    """#24 brief: single person (CEO appointment)."""
    d.ellipse([cx - s * 0.28, cy - s * 0.8, cx + s * 0.28, cy - s * 0.24],
              fill=fg)
    d.pieslice([cx - s * 0.7, cy - s * 0.1, cx + s * 0.7, cy + s * 1.3],
               180, 360, fill=fg)


ICONS = {
    "burst": _icon_burst, "flame": _icon_flame, "building": _icon_building,
    "ship": _icon_ship, "chip": _icon_chip, "doc": _icon_doc,
    "scales": _icon_scales, "coins": _icon_coins, "flag": _icon_flag,
    "people": _icon_people, "atom": _icon_atom, "shield": _icon_shield,
    "laurel": _icon_laurel, "lock": _icon_lock, "heli": _icon_heli,
    "wave": _icon_wave, "play": _icon_play, "trophy": _icon_trophy,
    "bitcoin": _icon_bitcoin, "parliament": _icon_parliament,
    "shipmine": _icon_shipmine, "gavel": _icon_gavel,
    "missile": _icon_missile, "tower": _icon_tower, "person": _icon_person,
}


def icon_chart_up(d, cx, cy, s, fg):
    _icon_chart(d, cx, cy, s, fg, up=True)


def icon_chart_down(d, cx, cy, s, fg):
    _icon_chart(d, cx, cy, s, fg, up=False)


ICONS["chartup"] = icon_chart_up
ICONS["chartdown"] = icon_chart_down


def _flame_poly(d, cx, base_y, w, h, col):
    """Teardrop flame silhouette: bulging base, tapering to a point."""
    pts = [
        (cx - 0.50 * w, base_y),
        (cx - 0.44 * w, base_y - 0.28 * h),
        (cx - 0.30 * w, base_y - 0.52 * h),
        (cx - 0.18 * w, base_y - 0.68 * h),
        (cx - 0.05 * w, base_y - 0.85 * h),
        (cx, base_y - h),
        (cx + 0.10 * w, base_y - 0.80 * h),
        (cx + 0.22 * w, base_y - 0.62 * h),
        (cx + 0.34 * w, base_y - 0.40 * h),
        (cx + 0.44 * w, base_y - 0.20 * h),
        (cx + 0.50 * w, base_y),
    ]
    d.polygon(pts, fill=col)


def draw_hero_scene(d, x0, y0, w, h):
    """Flat-vector Kyiv shopping-centre strike scene for the hero band.

    v3 (Sean: illustrations need more character): a red-orange gradient
    fire sky behind the building, a taller building with a rooftop sign
    band and 4 rows of lit windows, four layered teardrop flames with
    bright yellow cores, dark charcoal smoke rising, and falling embers.
    All PIL primitives, same flat style as the small icons.
    """
    roof_y = y0 + h * 0.44
    # gradient sky: deep maroon at the top -> bright fire orange at the roof
    bands = 18
    top_col, bot_col = (105, 22, 16), (205, 75, 25)
    for i in range(bands):
        t = i / (bands - 1)
        col = tuple(int(top_col[c] + (bot_col[c] - top_col[c]) * t)
                    for c in range(3))
        y_a = y0 + int(i * (roof_y - y0) / bands)
        y_b = y0 + int((i + 1) * (roof_y - y0) / bands)
        d.rectangle([x0, y_a, x0 + w, y_b], fill=col)
    # ground strip + dark panel behind the building
    d.rectangle([x0, y0 + h - 26, x0 + w, y0 + h], fill=(60, 14, 14))
    d.rectangle([x0, roof_y, x0 + w, y0 + h], fill=(96, 22, 22))
    # smoke: dark charcoal puffs rising between the flames
    smoke = [(0.12, 0.10, 16), (0.34, 0.06, 20), (0.55, 0.09, 17),
             (0.76, 0.05, 19), (0.93, 0.11, 14)]
    for fx, fy, fr in smoke:
        cx, cy = x0 + fx * w, y0 + fy * h
        d.ellipse([cx - fr, cy - fr * 0.8, cx + fr, cy + fr * 0.8],
                  fill=(58, 52, 50))
        d.ellipse([cx - fr * 0.55, cy - fr * 0.5, cx + fr * 0.45,
                   cy + fr * 0.45], fill=(88, 80, 76))
    # embers: small gold sparks with short streaks, scattered in the sky
    embers = [(0.08, 0.30, 2), (0.18, 0.20, 3), (0.40, 0.16, 2),
              (0.62, 0.22, 3), (0.86, 0.30, 2), (0.95, 0.18, 2),
              (0.28, 0.34, 2), (0.70, 0.36, 2)]
    for fx, fy, fr in embers:
        ex, ey = x0 + fx * w, y0 + fy * h
        d.ellipse([ex - fr, ey - fr, ex + fr, ey + fr], fill=(255, 200, 80))
        d.line([(ex, ey), (ex + 5, ey + 7)], fill=(255, 160, 60), width=1)
    # flames: four layered teardrops — outer, mid, bright yellow core
    for fx, fw, fh, col, mid, core in (
            (0.24, 0.20, 0.42, (232, 90, 30), (255, 140, 0),
             (255, 210, 80)),
            (0.44, 0.26, 0.47, (255, 120, 0), (255, 170, 40),
             (255, 220, 100)),
            (0.64, 0.24, 0.44, (255, 140, 0), (255, 190, 60),
             (255, 225, 120)),
            (0.84, 0.16, 0.34, (255, 170, 40), (255, 200, 80),
             (255, 235, 150))):
        cx = x0 + fx * w
        _flame_poly(d, cx, roof_y + 6, fw * w, fh * h, col)
        _flame_poly(d, cx, roof_y + 6, fw * w * 0.62, fh * h * 0.62, mid)
        _flame_poly(d, cx, roof_y + 6, fw * w * 0.32, fh * h * 0.32, core)
    # building: taller block with a sloped roof and glass front
    bx0, bx1 = x0 + w * 0.05, x0 + w * 0.95
    by1 = y0 + h - 26
    d.polygon([(bx0, roof_y), (bx0 + w * 0.08, roof_y - h * 0.08),
               (bx1 - w * 0.08, roof_y - h * 0.08), (bx1, roof_y)],
              fill=(70, 48, 52))
    d.rectangle([bx0, roof_y, bx1, by1], fill=(88, 58, 58))
    # rooftop sign band
    d.rectangle([bx0, roof_y + 3, bx1, roof_y + 15], fill=(52, 24, 24))
    sign = "SHOPPING CENTRE"
    sf = font(9, True)
    d.text((x0 + w / 2 - d.textlength(sign, font=sf) / 2, roof_y + 4),
           sign, font=sf, fill=GOLD)
    # glass front: 4 rows of lit windows, three dark (broken)
    cols, rows = 9, 4
    ww = (bx1 - bx0 - 24) / cols
    wh = (by1 - roof_y - 24) / rows
    for ci in range(cols):
        for ri in range(rows):
            wx0 = bx0 + 12 + ci * ww
            wy0 = roof_y + 18 + ri * wh
            broken = (ci, ri) in ((3, 1), (6, 2), (2, 3))
            d.rectangle([wx0 + 2, wy0 + 2, wx0 + ww - 2, wy0 + wh - 2],
                        fill=(40, 26, 28) if broken else (240, 196, 90))
    # gold burst top right + small debris stars
    _star(d, x0 + w * 0.88, y0 + h * 0.16, 16, 7, 8, GOLD)
    _star(d, x0 + w * 0.12, y0 + h * 0.24, 9, 4, 5, (255, 220, 130))
    _star(d, x0 + w * 0.82, y0 + h * 0.40, 7, 3, 5, (255, 220, 130))


# ---------------------------------------------------------------- content
# (num, location, icon, colour, status, headline, key point, date+source)
STORIES = [
    (1, "KYIV", "burst", TERRA, "CONFIRMED",
     "Strike on shopping centre kills 4",
     "4 DEAD \u00b7 3rd day of strikes on Kyiv", "3 Dec \u00b7 AP"),
    (2, "KYIV", "flame", TERRA, "CONFIRMED",
     "Kyiv hit for a third straight day",
     "8 killed Dec 3; Dec 2 toll was 24", "3 Dec \u00b7 AP"),
    (3, "BERLIN", "building", GOLD_DARK, "CONFIRMED",
     "Germany summons Russian ambassador",
     "AMBASSADOR SUMMONED over embassy hit", "3 Dec \u00b7 Reuters"),
    (4, "STRAIT OF HORMUZ", "shipmine", TERRA, "CLAIM",
     "IRGC: tanker hit a mine, caught fire",
     "TANKER ABLAZE \u00b7 claim unverified", "3 Dec \u00b7 IRGC claim"),
    (5, "WASHINGTON", "chip", GREEN2, "CONFIRMED",
     "Huang faces Senate over Nvidia China sales",
     "SENATE HEARING on AI chip exports", "3 Dec \u00b7 Reuters"),
    (6, "WASHINGTON", "doc", TEAL, "CONFIRMED",
     "Senate votes to force out more Epstein files",
     "UNANIMOUS \u00b7 files must be released", "3 Dec \u00b7 AP"),
    (7, "WASHINGTON", "gavel", TEAL, "REPORTED",
     "Supreme Court cool on assault-weapons bans",
     "JUSTICES SCEPTICAL of state bans", "3 Dec \u00b7 Reuters"),
    (8, "WASHINGTON", "chartdown", TEAL, "CONFIRMED",
     "Trump: US should cut rates",
     "SPOKE TO FED CHAIR WARSH in the morning", "3 Dec \u00b7 Reuters"),
    (9, "WASHINGTON", "coins", TEAL, "CONFIRMED",
     "Suit seeks refund of $31bn in tariffs",
     "$31BN in expired global tariffs", "3 Dec \u00b7 Reuters"),
    (10, "JERUSALEM", "flag", NAVY, "REPORTED",
     "Eisenkot poised to replace Netanyahu",
     "ALLIED MKs DEFECT to PM-elect", "3 Dec \u00b7 AP"),
    (11, "RIYADH", "missile", TERRA, "CONFIRMED",
     "Houthi missile debris hits office block",
     "4 INJURED in Riyadh", "3 Dec \u00b7 Reuters"),
    (12, "BEIRUT", "people", NAVY, "REPORTED",
     "Protesters block roads over Hezbollah case",
     "ROADS BLOCKED as case moves to court", "3 Dec \u00b7 Reuters"),
    (13, "PARIS", "tower", GREEN2, "CONFIRMED",
     "Macron to unveil 8 new nuclear reactors",
     "8 REACTORS to be announced next week", "3 Dec \u00b7 Reuters"),
    (14, "PARIS", "shield", GOLD_DARK, "CONFIRMED",
     "France, Denmark sign nuclear pact",
     "NUCLEAR DETERRENCE cooperation", "3 Dec \u00b7 Reuters"),
    (15, "OSLO", "laurel", GOLD_DARK, "CONFIRMED",
     "Nobel Peace chair removed by Labour",
     "CHAIR OUSTED \u00b7 Frydnes out", "3 Dec \u00b7 Reuters"),
    (16, "LONDON", "lock", NAVY, "REPORTED",
     "UK to ban ransom payouts by hospitals",
     "RANSOM BAN for schools, power, NHS", "3 Dec \u00b7 Reuters"),
    (17, "LONDON", "heli", GOLD_DARK, "CONFIRMED",
     "Norway picks British frigate helicopters",
     "FRIGATE DEAL for UK helicopters", "3 Dec \u00b7 Reuters"),
    (18, "NEW DELHI", "parliament", NAVY, "CONFIRMED",
     "Lower house passes women's quota bill",
     "363\u2013166 \u00b7 Lok Sabha vote was Dec 1", "3 Dec \u00b7 The Hindu"),
    (19, "NEW DELHI", "doc", NAVY, "CONFIRMED",
     "Upper house passes delimitation bill",
     "177\u201365 \u00b7 Lok Sabha to grow to 850", "3 Dec \u00b7 The Hindu"),
    (20, "KATHMANDU", "wave", STEEL, "CONFIRMED",
     "4,000 missing in floods declared dead",
     "~4,000 DEAD \u00b7 floods were in August", "3 Dec \u00b7 Reuters"),
    (21, "GLOBAL MARKETS", "bitcoin", GREEN2, "CONFIRMED",
     "Bitcoin crashes below $55,000",
     "\u201314% IN A DAY \u00b7 low $51,085", "3 Dec \u00b7 Reuters"),
    (22, "TECH", "chartup", GREEN2, "CONFIRMED",
     "Cognition raises $3bn at $78bn value",
     "$78BN \u00b7 up from $48bn in Sept", "3 Dec \u00b7 Reuters"),
    (23, "TECH", "play", PURPLE, "REPORTED",
     "Oscars move to YouTube from 2029",
     "$415M \u00b7 5 YRS \u00b7 $83M A YEAR", "3 Dec \u00b7 WSJ"),
    (24, "TECH", "person", GREEN2, "CONFIRMED",
     "Twitch names Discord chair as CEO",
     "STEPHEN GILLETT takes over", "3 Dec \u00b7 Reuters"),
    (25, "SPORT", "trophy", PURPLE, "REPORTED",
     "Australia beat England by 33 runs",
     "MARSH 105 \u00b7 GUKESH DRAWS", "3 Dec \u00b7 AP"),
]

STATUS_COLOR = {"CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": RED,
                "OFFICIAL": STEEL}

ONELINE = ("Kyiv hit again \u00b7 India passes quota bills \u00b7 "
           "Bitcoin \u201314% \u00b7 Cognition $78bn")

DATE_CHECK = [
    "24 dead = Dec 2 strikes; Dec 3 toll 8+",
    "Embassy damage Dec 2; summons Dec 3",
    "Nepal floods were Aug; declaration Dec 3",
    "India Lok Sabha vote Dec 1; Rajya Sabha Dec 3",
    "Oscars move announced Dec 2025; $415M price Dec 3",
    "Spotify Wrapped (Dec 2) excluded",
]

TIMELINE = [
    ("MORNING", "Kyiv shopping-centre strike"),
    ("DAYTIME", "Huang hearing \u00b7 Germany summons \u00b7 Nepal declaration"),
    ("EVENING", "Trump\u2013Warsh \u00b7 Cognition $78bn \u00b7 France reactors"),
]

# Simplified continent outlines as (lon, lat) points.
CONTINENTS = [
    [(-168, 66), (-155, 71), (-140, 70), (-125, 71), (-110, 73), (-95, 80),
     (-85, 70), (-75, 62), (-70, 58), (-65, 50), (-60, 47), (-65, 44),
     (-70, 42), (-75, 38), (-76, 35), (-80, 32), (-81, 26), (-84, 30),
     (-90, 21), (-95, 19), (-97, 16), (-100, 18), (-105, 20), (-110, 23),
     (-115, 29), (-120, 34), (-124, 40), (-125, 48), (-130, 55), (-140, 60),
     (-150, 60), (-160, 58), (-168, 66)],
    [(-58, 64), (-45, 60), (-30, 70), (-50, 76), (-60, 74), (-58, 64)],
    [(-80, 10), (-77, 8), (-75, 10), (-72, 12), (-64, 10), (-60, 8),
     (-52, 5), (-50, 0), (-44, -3), (-35, -8), (-38, -15), (-40, -22),
     (-48, -28), (-55, -35), (-58, -38), (-65, -45), (-68, -52), (-70, -55),
     (-73, -50), (-73, -40), (-72, -30), (-70, -20), (-75, -15), (-80, -5),
     (-81, 0), (-80, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (30, 70), (25, 71),
     (18, 69), (12, 65), (5, 60), (-5, 58), (-10, 54), (-10, 36)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (40, 15), (43, 11), (48, 11), (51, 2), (40, -5), (40, -15), (35, -25),
     (30, -35), (20, -35), (15, -27), (12, -18), (9, -5), (9, 4), (0, 5),
     (-8, 5), (-13, 8), (-17, 15)],
    [(30, 70), (40, 68), (60, 69), (70, 72), (90, 75), (110, 77), (130, 72),
     (150, 70), (170, 66), (180, 65), (170, 60), (160, 55), (150, 45),
     (140, 40), (135, 35), (130, 33), (127, 35), (122, 30), (120, 25),
     (110, 20), (108, 12), (105, 8), (100, 7), (97, 15), (92, 20), (88, 22),
     (80, 15), (77, 8), (72, 20), (66, 25), (60, 25), (55, 26), (50, 28),
     (48, 30), (45, 30), (40, 32), (36, 36), (30, 36), (28, 40), (30, 42),
     (30, 70)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (137, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
]

# (lon, lat, first story no., display offset dx, dy)
# Offsets displace crowded Europe / Middle East pins so the numbered dots
# never overlap; the key below the map names every pin.
PINS = [
    (-77.0, 38.9, "5", 0, 0),      # WASHINGTON
    (30.5, 50.4, "1", 8, -7),      # KYIV
    (13.4, 52.5, "3", 14, -4),     # BERLIN
    (2.35, 48.85, "13", -6, 16),   # PARIS
    (10.75, 59.9, "15", 0, 0),     # OSLO
    (-0.12, 51.5, "16", -14, -4),  # LONDON
    (35.2, 31.8, "10", 14, 10),    # JERUSALEM
    (35.5, 33.9, "12", -22, 8),    # BEIRUT
    (46.7, 24.7, "11", -2, -14),   # RIYADH
    (56.5, 27.0, "4", 8, 8),       # HORMUZ
    (77.2, 28.6, "18", 0, 0),      # NEW DELHI
    (85.3, 27.7, "20", 6, -12),    # KATHMANDU
]

PIN_KEY = [
    "WASHINGTON 5\u20139 \u00b7 KYIV 1\u20132 \u00b7 BERLIN 3 \u00b7 PARIS 13\u201314 \u00b7 OSLO 15 \u00b7 LONDON 16\u201317",
    "JERUSALEM 10 \u00b7 BEIRUT 12 \u00b7 RIYADH 11 \u00b7 HORMUZ 4 \u00b7 NEW DELHI 18\u201319 \u00b7 KATHMANDU 20",
]

FOOTER = ("3 Dec 2026 \u00b7 All 25 stories are 3 Dec 2026 events "
          "(see DATE CHECK) \u00b7 Illustrations are program-drawn editorial "
          "icons, not photos.")


# ---------------------------------------------------------------- layout
# v2 vertical map (1024 tall):
#   masthead 0-74 | subtitle 74-96 | hero 100-272 | features 280-388
#   audit (map + DATE CHECK) 396-506 | timeline 511-534
#   briefs 538-996 (4 cols x 6 rows) | footer 1004
MX = 20
CW = W - 2 * MX
HERO_Y0, HERO_H = 100, 172
FEAT_Y0, FEAT_H = 280, 108
AUDIT_Y0, AUDIT_H = 396, 110
TIME_Y = 511
BRIEFS_Y0 = 538
HERO_CORAL = (255, 110, 90)
HERO_GREEN = (110, 205, 110)


def draw_masthead(draw):
    draw.rectangle([0, 0, W, 74], fill=NAVY)
    draw.text((MX, 7), "3 DECEMBER 2026 \u00b7 THURSDAY \u00b7 UTC FULL-DAY EDITION",
              font=font(12, True), fill=GOLD)
    draw.text((MX, 24), "THE WORLD IN ONE IMAGE", font=font(42, True),
              fill=WHITE)
    badge = "25 STORIES"
    draw.text((W - MX - draw.textlength(badge, font=font(20, True)), 9),
              badge, font=font(20, True), fill=GOLD)
    sub = "A magazine of one day"
    draw.text((W - MX - draw.textlength(sub, font=font(11)), 40), sub,
              font=font(11), fill=WHITE)
    draw.rectangle([0, 74, W, 76], fill=GOLD)


def draw_subtitle(draw):
    draw.rectangle([0, 76, W, 96], fill=TERRA)
    draw.text((MX, 79), ONELINE, font=font(15, True), fill=WHITE)


def draw_map(draw):
    # v2: smaller (580x110); the status legend is folded into the header.
    mx0, my0, mw, mh = MX, AUDIT_Y0, 580, AUDIT_H
    draw.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=MAP_BG)
    draw.rectangle([mx0, my0, mx0 + mw, my0 + mh], outline=MAP_LINE, width=1)
    draw.text((mx0 + 8, my0 + 5), "WHERE IT HAPPENED",
              font=font(9, True), fill=NAVY)
    lx = mx0 + 150
    for name in ("CONFIRMED", "REPORTED", "CLAIM", "OFFICIAL"):
        col = STATUS_COLOR[name]
        draw.ellipse([lx, my0 + 7, lx + 8, my0 + 15], fill=col)
        draw.text((lx + 11, my0 + 5), name, font=font(9, True), fill=INK)
        lx += 11 + draw.textlength(name, font=font(9, True)) + 12

    def proj(lon, lat):
        # lat 84..-60 maps into the top part, leaving room for the key
        return (mx0 + 6 + (lon + 180) / 360.0 * (mw - 12),
                my0 + 20 + (84 - lat) / 144.0 * (mh - 52))

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=MAP_LAND, outline=MAP_LINE)
    for lon, lat, num, dx, dy in PINS:
        px, py = proj(lon, lat)
        px, py = px + dx, py + dy
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                     outline=WHITE, width=1)
        nf = font(8, True)
        tw = draw.textlength(num, font=nf)
        draw.text((px - tw / 2, py - 6), num, font=nf, fill=WHITE)
    for i, line in enumerate(PIN_KEY):
        draw.text((mx0 + 8, my0 + mh - 26 + i * 12), line, font=font(8),
                  fill=NAVY)


def draw_date_check(draw):
    x0, y0, w, h = 612, AUDIT_Y0, 392, AUDIT_H
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=WHITE,
                   outline=RED, width=2)
    draw.text((x0 + 10, y0 + 6), "DATE CHECK \u2014 WHAT IS / ISN'T 3 DEC",
              font=font(11, True), fill=RED)
    draw.line([(x0 + 10, y0 + 24), (x0 + w - 10, y0 + 24)], fill=RED, width=1)
    cy = y0 + 28
    for line in DATE_CHECK:
        draw.text((x0 + 10, cy), "\u2022  " + line, font=font(9), fill=INK)
        cy += 13


def draw_timeline(draw):
    # v2: one slim strip, labels above the line, notes below it.
    y = TIME_Y
    draw.text((MX, y), "3 DEC \u00b7 UTC TIMELINE", font=font(9, True),
              fill=NAVY)
    line_y = y + 12
    draw.line([(MX + 170, line_y), (W - MX, line_y)], fill=GOLD, width=2)
    xs = [330, 610, 880]
    for (when, what), nx in zip(TIMELINE, xs):
        draw.ellipse([nx - 5, line_y - 5, nx + 5, line_y + 5], fill=NAVY)
        draw.text((nx - draw.textlength(when, font=font(8, True)) / 2, y - 1),
                  when, font=font(8, True), fill=TERRA)
        draw.text((nx - draw.textlength(what, font=font(8)) / 2, line_y + 6),
                  what, font=font(8), fill=GREY)


# ---------------------------------------------------------------- cards
BRIEF_W, BRIEF_H, BRIEF_GX, BRIEF_GY = 240, 73, 8, 4
FEAT_W, FEAT_GAP = 486, 12


def draw_hero(draw, s):
    """Full-width hero band: story #01 Kyiv. Dark navy text panel on the
    right, flat-vector strike scene on the left, huge headline and a big
    gold '4 DEAD' number. The visual anchor of the page."""
    num, loc, icon, col, status, title, key, date = s
    x0, y0, w, h = MX, HERO_Y0, CW, HERO_H
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=NAVY)
    draw_hero_scene(draw, x0, y0, 340, h)
    tx = x0 + 356
    # top row: CONFIRMED tag left, date right
    draw.ellipse([tx, y0 + 14, tx + 10, y0 + 24], fill=GREEN)
    draw.text((tx + 14, y0 + 11), status, font=font(12, True),
              fill=HERO_GREEN)
    draw.text((x0 + w - 8 - draw.textlength(date, font=font(11)), y0 + 12),
              date, font=font(11), fill=(180, 180, 180))
    # red location line
    draw.text((tx, y0 + 30), loc, font=font(13, True), fill=HERO_CORAL)
    # huge headline, explicit two-line break (no orphan "4" alone)
    draw.text((tx, y0 + 48), "Strike on shopping centre",
              font=font(34, True), fill=WHITE)
    draw.text((tx, y0 + 86), "kills 4", font=font(34, True), fill=WHITE)
    # big number + sub-line on one row
    draw.text((tx, y0 + 126), "4 DEAD", font=font(40, True), fill=GOLD)
    sub = "  \u00b7  3rd day of strikes on Kyiv"
    draw.text((tx + draw.textlength("4 DEAD", font=font(40, True)), y0 + 138),
              sub, font=font(15), fill=WHITE)
    return 2, 1


def draw_feature(draw, s, x, y):
    """Large feature card (#21 Bitcoin, #18 India): colour banner with a
    big icon + number on the left, larger headline than the briefs."""
    num, loc, icon, col, status, title, key, date = s
    fw, fh = FEAT_W, FEAT_H
    draw.rectangle([x, y, x + fw, y + fh], fill=WHITE,
                   outline=(210, 205, 190), width=1)
    draw.rectangle([x + 1, y + 1, x + 140, y + fh - 1], fill=col)
    ntxt = f"{num:02d}"
    draw.text((x + 70 - draw.textlength(ntxt, font=font(24, True)) / 2, y + 8),
              ntxt, font=font(24, True), fill=WHITE)
    ICONS[icon](draw, x + 70, y + 66, 26, WHITE)
    tx = x + 152
    scol = STATUS_COLOR[status]
    draw.ellipse([tx, y + 10, tx + 9, y + 19], fill=scol)
    draw.text((tx + 13, y + 7), status, font=font(9, True), fill=scol)
    draw.text((tx, y + 21), loc, font=font(10, True), fill=RED)
    hl = draw_wrapped(draw, title, font(15, True), tx, y + 35,
                      fw - 164, 18, NAVY)
    draw_wrapped(draw, key, font(12), tx, y + 73, fw - 164, 14, RED)
    draw.text((tx, y + 93), date, font=font(9), fill=GREY)
    return hl


def draw_brief(draw, s, x, y):
    """Compact uniform brief card for the remaining 22 stories.

    v3: a small story-specific mini-icon sits in the top row, left of
    the number, drawn in the story's own colour."""
    num, loc, icon, col, status, title, key, date = s
    draw.rectangle([x, y, x + BRIEF_W, y + BRIEF_H], fill=WHITE,
                   outline=(210, 205, 190), width=1)
    scol = STATUS_COLOR[status]
    draw.ellipse([x + 8, y + 6, x + 15, y + 13], fill=scol)
    draw.text((x + 19, y + 3), status, font=font(9, True), fill=scol)
    ntxt = f"{num:02d}"
    draw.text((x + BRIEF_W - 8 - draw.textlength(ntxt, font=font(12, True)),
               y + 2), ntxt, font=font(12, True), fill=col)
    ICONS[icon](draw, x + BRIEF_W - 36, y + 10, 9, col)
    draw.text((x + 8, y + 15), loc, font=font(9, True), fill=RED)
    hl = draw_wrapped(draw, title, font(11, True), x + 8, y + 27,
                      BRIEF_W - 16, 12, NAVY)
    kl = draw_wrapped(draw, key, font(9), x + 8, y + 52,
                      BRIEF_W - 16, 11, RED)
    draw.text((x + 8, y + 63), date, font=font(8), fill=GREY)
    return hl, kl


def main():
    import pathlib
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_subtitle(draw)
    # hero: story #01 Kyiv, the visual anchor
    draw_hero(draw, STORIES[0])
    # second tier: #21 Bitcoin (left), #18 India (right)
    overflow = []
    for i, num in enumerate((21, 18)):
        s = STORIES[num - 1]
        x = MX + i * (FEAT_W + FEAT_GAP)
        hl = draw_feature(draw, s, x, FEAT_Y0)
        if hl > 2:
            overflow.append((num, hl, 1))
    # audit row, shrunk so it does not compete with the hero
    draw_map(draw)
    draw_date_check(draw)
    draw_timeline(draw)
    # briefs: the remaining 22 stories, 4 columns x 6 rows
    briefs = [s for s in STORIES if s[0] not in (1, 21, 18)]
    for i, s in enumerate(briefs):
        row, col_i = divmod(i, 4)
        x = MX + col_i * (BRIEF_W + BRIEF_GX)
        y = BRIEFS_Y0 + row * (BRIEF_H + BRIEF_GY)
        hl, kl = draw_brief(draw, s, x, y)
        if hl > 2 or kl > 1:
            overflow.append((s[0], hl, kl))
    draw.text((MX, 1004), FOOTER, font=font(9), fill=GREY)
    out = pathlib.Path("/output/entry.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG", optimize=True)
    print(f"saved {out} bytes={out.stat().st_size} overflow={overflow}")


if __name__ == "__main__":
    main()
