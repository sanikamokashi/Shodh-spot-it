#!/usr/bin/env python3
"""Lays out every card so no two symbols touch and nothing crosses the edge.

Round cards (both decks): one symbol in the middle, the rest in a ring.
Rectangular cards (the full deck): each card is a quarter of the page, so the page
is cut into four with two cuts; one layout for US Letter (4.25 x 5.5in) and one for
A4 (4.13 x 5.85in). Symbols scattered at mixed sizes, kept 0.3in from every edge
(printers can't print to the paper's edge); of many tries, the most evenly spread
layout is kept.

Reads deck.js, places each card's symbols (one in the middle, the rest in a ring;
mixed sizes, tilted, now and then upside down) using the transparent symbol
pictures in images/symbols-cut/, retries until every symbol keeps a clear gap
from its neighbours and from the edge, and writes card-layouts.js for cards.html.
Needs Pillow and numpy:  python3 tools/card-layouts.py
"""
import re, random, numpy as np
from PIL import Image

S = 600                      # a card drawn 600px across while checking
GAP = 7                      # clear space kept between symbols, in those pixels (about 0.04in)
EDGE = 0.035 * S             # clear space kept inside the cutting line

def read_deck(name):
    js = open('deck.js').read()
    body = re.search(r'window\.' + name + r' = \[(.*?)\n\];', js, re.S).group(1)
    return [re.findall(r"'([a-z-]+)'", line) for line in body.strip().split('\n')]

_cache = {}
def outline(sid, size, rot):
    key = (sid, size, rot)
    if key not in _cache:
        im = Image.open(f'images/symbols-cut/{sid}.png').convert('RGBA').resize((size, size), Image.LANCZOS)
        a = np.array(im.rotate(-rot, resample=Image.BICUBIC, expand=True).getchannel('A')) > 40
        _cache[key] = a
    return _cache[key]

def grow(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out

yy, xx = np.mgrid[0:S, 0:S]
INSIDE = (xx - S / 2) ** 2 + (yy - S / 2) ** 2 <= (S / 2 - EDGE) ** 2

def try_card(ids, rand, scale):
    n = len(ids)
    ring, r, w = n - 1, (31 if n > 6 else 29), (23 if n > 6 else 27)
    turn = rand.random() * 360
    slots = [(50, 50, w * 1.25 * scale)]
    for i in range(ring):
        a = np.radians(turn + i * 360 / ring + rand.uniform(-5, 5))
        slots.append((50 + r * np.cos(a), 50 + r * np.sin(a), w * rand.uniform(0.86, 1.10) * scale))
    order = ids[:]; rand.shuffle(order)
    taken = np.zeros((S, S), bool); placed = []
    for sid, (cx, cy, sw) in zip(order, slots):
        rot = (180 if rand.random() < 0.12 else 0) + rand.randint(-35, 35)
        m = outline(sid, round(sw / 100 * S), rot)
        big = np.zeros((S + 2 * S, S + 2 * S), bool)
        y0, x0 = int(round(cy / 100 * S - m.shape[0] / 2)) + S, int(round(cx / 100 * S - m.shape[1] / 2)) + S
        big[y0:y0 + m.shape[0], x0:x0 + m.shape[1]] = m
        mm = big[S:2 * S, S:2 * S]
        if mm.sum() != m.sum() or (mm & ~INSIDE).any():   # past the edge
            return None
        if (grow(mm, GAP) & taken).any():                  # too close to a neighbour
            return None
        taken |= mm
        placed.append([sid, round(cx, 1), round(cy, 1), round(sw, 1), rot])
    return placed

def lay_out(deck, seed):
    out = []
    for k, ids in enumerate(deck):
        rand = random.Random(seed * 1000 + k)
        for attempt in range(4000):
            scale = 1.0 - 0.04 * (attempt // 400)          # if it won't fit, shrink a little and keep trying
            got = try_card(ids, rand, scale)
            if got: break
        else:
            raise SystemExit(f'card {k + 1} would not fit')
        out.append(got)
        print(f'  card {k + 1}: {attempt + 1} tries, scale {scale:.2f}', flush=True)
    return out

def to_js(name, cards):
    rows = ',\n'.join('  [' + ', '.join(f"['{s}', {x}, {y}, {w}, {r}]" for s, x, y, w, r in c) + ']' for c in cards)
    return f'window.{name} = [\n{rows}\n];\n'

# ---- rectangular cards ----
RW, RH, REDGE, RINSIDE = 500, 700, 0, None      # set per paper size by use_page()

def use_page(w_in, h_in):
    """Check cards w_in x h_in inches, drawn 500px wide, with 0.3in clear at every edge."""
    global RW, RH, REDGE, RINSIDE
    RW, RH = 500, round(500 * h_in / w_in)
    REDGE = 0.3 / w_in * RW
    RINSIDE = np.zeros((RH, RW), bool); RINSIDE[int(REDGE):RH - int(REDGE), int(REDGE):RW - int(REDGE)] = True
SIZES = [44, 40, 38, 36, 34, 33, 32, 30]   # symbol widths, % of the card's width

def try_rect(ids, rand, scale):
    """Biggest symbol first; each goes in the emptiest spot it fits (best of many
    random spots that keep the gap), so the card fills evenly."""
    order = ids[:]; rand.shuffle(order)
    taken = np.zeros((RH, RW), bool); placed = []; centres = []
    for sid, sw in zip(order, SIZES):
        sw = sw * scale * rand.uniform(0.95, 1.05)
        rot = (180 if rand.random() < 0.12 else 0) + rand.randint(-35, 35)
        m = outline(sid, round(sw / 100 * RW), rot)
        h, w = m.shape
        if RW - 2 * int(REDGE) <= w or RH - 2 * int(REDGE) <= h: return None
        halo = grow(np.pad(m, GAP), GAP)
        best = None
        for _ in range(400):
            x0 = rand.randint(int(REDGE), RW - int(REDGE) - w); y0 = rand.randint(int(REDGE), RH - int(REDGE) - h)
            ys, xs = slice(y0 - GAP, y0 + h + GAP), slice(x0 - GAP, x0 + w + GAP)
            if (halo & taken[ys, xs]).any(): continue
            cx, cy = x0 + w / 2, y0 + h / 2
            # room around it: distance to the nearest symbol already placed, and to the edges
            room = min([np.hypot(cx - a, cy - b) for a, b in centres] + [2 * min(cx, RW - cx, cy, RH - cy)])
            if best is None or room > best[0]: best = (room, x0, y0)
        if best is None: return None
        _, x0, y0 = best
        taken[y0:y0 + h, x0:x0 + w] |= m
        centres.append((x0 + w / 2, y0 + h / 2))
        placed.append([sid, round((x0 + w / 2) / RW * 100, 1), round((y0 + h / 2) / RH * 100, 1), round(sw, 1), rot])
    return placed

def spread(p):
    # the closest two symbols' centres, in card pixels: bigger means more evenly spread
    pts = [(x / 100 * RW, y / 100 * RH) for _, x, y, _, _ in p]
    return min(np.hypot(a[0] - b[0], a[1] - b[1]) for i, a in enumerate(pts) for b in pts[i + 1:])

def lay_out_rect(deck, seed, keep=6):
    out = []
    for k, ids in enumerate(deck):
        rand = random.Random(seed * 1000 + k); good = []; scale = 1.0; tries = 0
        while len(good) < keep:
            tries += 1
            got = try_rect(ids, rand, scale)
            if got: good.append(got)
            if tries % 40 == 0 and not good: scale -= 0.03
        best = max(good, key=spread)
        out.append(best)
        print(f'  card {k + 1}: {tries} tries, scale {scale:.2f}, closest centres {spread(best):.0f}px', flush=True)
    return out

if __name__ == '__main__':
    js = ('// Where each symbol sits on each round card: [symbol, x %, y %, width %, rotation deg].\n'
          '// Made by tools/card-layouts.py so no two symbols touch and nothing crosses the edge.\n')
    for name, seed in (('SHODH_DECK', 1), ('SHODH_DECK_6', 2)):
        print(name)
        js += to_js(name.replace('DECK', 'LAYOUT'), lay_out(read_deck(name), seed))
    for name, (w_in, h_in), seed in (('SHODH_LAYOUT_RECT_LETTER', (4.25, 5.5), 3), ('SHODH_LAYOUT_RECT_A4', (210 / 50.8, 297 / 50.8), 4)):
        print(name)
        use_page(w_in, h_in)
        js += to_js(name, lay_out_rect(read_deck('SHODH_DECK'), seed))
    open('card-layouts.js', 'w').write(js)
    print('wrote card-layouts.js')
