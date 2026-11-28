#!/usr/bin/env python3
"""Draws the card back designs (round and rectangular) in jade and off-white with
kolam patterns, and writes card-backs.js for cards.html (?side=back&back=NAME).
Uses the kolam artwork in images/ and the शोध wordmark from site.js.
Run:  python3 tools/card-backs.py
"""
import re, math, json

JADE, JADE_DEEP, IVORY, GOLD, GOLD_LIGHT = '#0f6e6e', '#0b5453', '#fbf6ea', '#c9a227', '#e9cf7a'
WORD = re.search(r'<symbol id="shodh-word" viewBox="-20 -790 1672 794"><path d="([^"]+)"', open('site.js').read()).group(1)

def kolam_parts(name):
    """The lines and dots of one of the site's kolam drawings, without its background."""
    s = open(f'images/{name}.svg').read()
    path = re.search(r'<path d="([^"]+)"', s).group(1)
    dots = re.findall(r'<circle cx="([-\d.]+)" cy="([-\d.]+)" r="([\d.]+)"', s)
    scale = float(re.search(r'scale\(([\d.]+)\)', s).group(1)) if 'scale(' in s else 1
    return path, dots, scale

def wordmark(cx, cy, width, fill):
    k = width / 1672
    return (f'<g transform="translate({cx - width / 2:.2f} {cy + 395 * k:.2f}) scale({k:.5f}) translate(20 0)">'
            f'<path d="{WORD}" fill="{fill}"/></g>')

def big_kolam(name, cx, cy, size, line, dot, lw, dot_r=None, opacity=1, rot=0):
    path, dots, scale = kolam_parts(name)
    k = size / 1000 * scale
    ds = ''.join(f'<circle cx="{x}" cy="{y}" r="{dot_r or float(r) * 1.6}"/>' for x, y, r in dots)
    return (f'<g transform="translate({cx} {cy}) rotate({rot}) scale({k:.4f})" opacity="{opacity}">'
            f'<path d="{path}" fill="none" stroke="{line}" stroke-width="{lw / k:.2f}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<g fill="{dot}">{ds}</g></g>')

def motif(cx, cy, size, line, dot, accent, lw=1.6, rot=0):
    """A small kolam: a looped diamond around a dot, with four accent dots."""
    k = size / 88
    return (f'<g transform="translate({cx:.2f} {cy:.2f}) rotate({rot}) scale({k:.4f})">'
            f'<g fill="none" stroke="{line}" stroke-width="{lw / k:.2f}" stroke-linejoin="round">'
            f'<path d="M0 -34C9 -9 9 -9 34 0C9 9 9 9 0 34C-9 9 -9 9 -34 0C-9 -9 -9 -9 0 -34Z"/><circle r="13"/></g>'
            f'<circle r="5" fill="{dot}"/><g fill="{accent}">' +
            ''.join(f'<circle cx="{x}" cy="{y}" r="4.2"/>' for x, y in ((24, 24), (-24, 24), (24, -24), (-24, -24))) + '</g></g>')

def dot_grid(w, h, step, r, fill, opacity):
    return (f'<pattern id="P" width="{step}" height="{step}" patternUnits="userSpaceOnUse"><circle cx="{step / 2}" cy="{step / 2}" r="{r}" fill="{fill}" opacity="{opacity}"/></pattern>'
            f'<rect x="-50" y="-50" width="{w + 100}" height="{h + 100}" fill="url(#P)"/>')

# card sizes in hundredths of an inch. Round backs run 0.1in past the cut line (bleed) so
# a slightly off duplex print still has no white edge. Rectangular cards are a quarter of
# the page (their outer edges are the paper's edges, which most printers can't print to),
# so their backs have an off-white frame instead of a bleed.
BLEED = 10
SHAPES = {'round': (350, 350), 'rect-letter': (425, 550), 'rect-a4': (413.39, 584.65)}
FRAME = 30                      # the off-white frame on rectangular backs (0.3in)

def svg(shape, body, bg):
    w, h = SHAPES[shape]; b = BLEED if shape == 'round' else 0
    vb = f'{-b} {-b} {w + 2 * b} {h + 2 * b}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" preserveAspectRatio="none">'
            f'<rect x="{-b}" y="{-b}" width="{w + 2 * b}" height="{h + 2 * b}" fill="{bg}"/>{body}</svg>')

def back_lattice(shape):
    """Jade with an all-over ivory kolam lattice and a gold शोध: round cards have an ivory
    medallion; quarter-page rectangles have an off-white frame, a jade panel with rounded
    corners, and an ivory rounded-rectangle panel in the middle."""
    w, h = SHAPES[shape]; cx, cy = w / 2, h / 2
    # the lattice is a diamond (its edge sits about 0.47 x size from the centre along each
    # axis), so it's drawn big enough to pass every corner: no plain patches on the diagonals
    if shape == 'round':
        pat = big_kolam('kolam-lattice', cx, cy, (w + 2 * BLEED) * 1.6, IVORY, GOLD_LIGHT, 1.4, opacity=.5)
        med = (f'<circle cx="{cx}" cy="{cy}" r="78" fill="{IVORY}"/>'
               f'<circle cx="{cx}" cy="{cy}" r="71" fill="none" stroke="{GOLD}" stroke-width="1.6"/>' + wordmark(cx, cy, 104, GOLD))
        return svg(shape, pat + med, JADE)
    iw, ih = w - 2 * FRAME, h - 2 * FRAME
    clip = f'clip-{shape}'
    pat = big_kolam('kolam-lattice', cx, cy, (iw + ih) * 1.15, IVORY, GOLD_LIGHT, 1.4, opacity=.5)
    pw, ph = 200, 134
    body = (f'<defs><clipPath id="{clip}"><rect x="{FRAME}" y="{FRAME}" width="{iw}" height="{ih}" rx="14"/></clipPath></defs>'
            f'<rect x="{FRAME}" y="{FRAME}" width="{iw}" height="{ih}" rx="14" fill="{JADE}"/>'
            f'<g clip-path="url(#{clip})">{pat}</g>'
            f'<rect x="{FRAME + 6}" y="{FRAME + 6}" width="{iw - 12}" height="{ih - 12}" rx="10" fill="none" stroke="{GOLD}" stroke-width="1.2" opacity=".8"/>'
            f'<rect x="{cx - pw / 2}" y="{cy - ph / 2}" width="{pw}" height="{ph}" rx="16" fill="{IVORY}"/>'
            f'<rect x="{cx - pw / 2 + 7}" y="{cy - ph / 2 + 7}" width="{pw - 14}" height="{ph - 14}" rx="11" fill="none" stroke="{GOLD}" stroke-width="1.6"/>'
            + wordmark(cx, cy, 130, GOLD))
    return svg(shape, body, IVORY)

def back_border(shape):
    """Off-white, a jade kolam frame of small motifs, a jade शोध."""
    w, h = SHAPES[shape]; cx, cy = w / 2, h / 2; parts = ''
    if shape == 'round':
        for i in range(16):
            a = math.radians(i * 360 / 16); r = 148
            parts += motif(cx + r * math.cos(a), cy + r * math.sin(a), 30, JADE, JADE, GOLD, rot=i * 360 / 16 + 45)
        parts += f'<circle cx="{cx}" cy="{cy}" r="126" fill="none" stroke="{GOLD}" stroke-width="1.2" stroke-dasharray="0 6" stroke-linecap="round"/>'
    else:
        m, n_w, n_h = 22, 7, 10
        for i in range(n_w):
            x = m + i * (w - 2 * m) / (n_w - 1)
            parts += motif(x, m, 28, JADE, JADE, GOLD) + motif(x, h - m, 28, JADE, JADE, GOLD)
        for j in range(1, n_h - 1):
            y = m + j * (h - 2 * m) / (n_h - 1)
            parts += motif(m, y, 28, JADE, JADE, GOLD) + motif(w - m, y, 28, JADE, JADE, GOLD)
        parts += f'<rect x="46" y="46" width="{w - 92}" height="{h - 92}" fill="none" stroke="{GOLD}" stroke-width="1.2" stroke-dasharray="0 6" stroke-linecap="round"/>'
    parts += wordmark(cx, cy, 150, JADE)
    return svg(shape, dot_grid(w, h, 14, 1.1, GOLD, .35) + parts, IVORY)

def back_diamond(shape):
    """Jade, one big ivory kolam with gold dots in the middle (on rectangles, a small शोध above and below)."""
    w, h = SHAPES[shape]; cx, cy = w / 2, h / 2
    size = min(w, h) * (1.05 if shape == 'round' else 0.92)
    k = big_kolam('kolam-diamond', cx, cy, size, IVORY, GOLD_LIGHT, 2.2, dot_r=4.6)
    extra = ''
    if shape == 'rect':
        extra = wordmark(cx, 52, 70, GOLD_LIGHT) + wordmark(cx, h - 52, 70, GOLD_LIGHT)
    return svg(shape, k + extra, JADE)

def back_rice(shape):
    """Off-white with rice-flour dots, a kolam in each corner, a jade medallion with an ivory शोध."""
    w, h = SHAPES[shape]; cx, cy = w / 2, h / 2; parts = ''
    if shape == 'round':
        for i in range(4):
            a = math.radians(45 + i * 90); r = 118
            parts += motif(cx + r * math.cos(a), cy + r * math.sin(a), 46, JADE, JADE, GOLD)
    else:
        for x, y in ((50, 50), (w - 50, 50), (50, h - 50), (w - 50, h - 50)):
            parts += motif(x, y, 52, JADE, JADE, GOLD)
    med = (f'<circle cx="{cx}" cy="{cy}" r="84" fill="{JADE}"/>'
           f'<circle cx="{cx}" cy="{cy}" r="76" fill="none" stroke="{GOLD_LIGHT}" stroke-width="1.4"/>' + wordmark(cx, cy, 112, IVORY))
    return svg(shape, dot_grid(w, h, 16, 1.6, JADE, .28) + parts + med, IVORY)

BACKS = {'lattice': back_lattice, 'frame': back_border, 'kolam': back_diamond, 'rice': back_rice}
out = {name: {shape: f(shape) for shape in SHAPES} for name, f in BACKS.items()}
for name, d in out.items():
    for shape, s in d.items(): out[name][shape] = s.replace('id="P"', f'id="P-{name}-{shape}"').replace('url(#P)', f'url(#P-{name}-{shape})')
open('card-backs.js', 'w').write('// Card back designs, drawn by tools/card-backs.py. cards.html?side=back&back=NAME uses them.\n'
                                 '// Each runs 0.1in past the cutting line so an off-centre duplex print has no white edge.\n'
                                 'window.SHODH_BACKS = ' + json.dumps(out, indent=1) + ';\n')
print('wrote card-backs.js', ', '.join(BACKS))
