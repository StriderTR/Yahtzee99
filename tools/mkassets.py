#!/usr/bin/env python3
"""
mkassets.py - generates all graphics / sound data for the cartridge.

Output: ../src/assets.inc  (assembly data, RLE packed)
        ../out/preview_*.png (so the art can be inspected)

VRAM layout (must match yahtzee.asm):
  NAME   >0000  T1 name table (32x24)
  ATTR   >0400  T1 per-position attribute table (palette quad in low nibble)
  PAT0   >0800  tile pattern plane 0 (256 tiles x 8)
  PAT1   >1000  tile pattern plane 1
  SAT    >1800  sprite attribute table
  SPT0   >2000  sprite pattern plane 0
  SPT1   >2800  sprite pattern plane 1
ECM2: a pixel value (0-3) = plane0 bit | plane1 bit << 1 ; palette index = quad*4 + value.
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lzpack

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'src')
OUT = os.path.join(HERE, '..', 'out')
os.makedirs(SRC, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

# --------------------------------------------------------------------------
# palette: 16 quads x 4 entries, (r,g,b) in 0..15
# --------------------------------------------------------------------------
Q = {}
Q['FELT'] = 0
Q['GOLD'] = 1
Q['PAPER_A'] = 2
Q['PAPER_B'] = 3
Q['P1_A'] = 4
Q['P1_B'] = 5
Q['P2_A'] = 6
Q['P2_B'] = 7
Q['CURSOR'] = 8
Q['PANEL'] = 9
Q['DIE1'] = 10
Q['HELD'] = 11
Q['DIE2'] = 12
Q['ALERT'] = 13
Q['LOGO'] = 14
Q['TRAY'] = 15

FELT = (1, 6, 3)
FELT_D = (0, 3, 2)
INK = (3, 2, 1)
PALETTE = [None] * 64


def setq(name, cols):
    q = Q[name]
    assert len(cols) == 4
    for i, c in enumerate(cols):
        PALETTE[q * 4 + i] = c


setq('FELT', [FELT, (15, 15, 15), (6, 12, 8), (0, 4, 2)])
setq('GOLD', [FELT, (15, 12, 3), (12, 8, 1), (6, 3, 0)])
setq('PAPER_A', [(15, 14, 11), INK, (10, 8, 6), (13, 3, 1)])
setq('PAPER_B', [(14, 12, 9), INK, (9, 7, 5), (13, 3, 1)])
setq('P1_A', [(15, 14, 7), INK, (9, 7, 3), (13, 3, 1)])
setq('P1_B', [(14, 12, 5), INK, (8, 6, 2), (13, 3, 1)])
setq('P2_A', [(11, 13, 15), (1, 1, 4), (5, 6, 11), (13, 3, 1)])
setq('P2_B', [(9, 11, 14), (1, 1, 4), (4, 5, 10), (13, 3, 1)])
setq('CURSOR', [(15, 9, 2), (15, 15, 15), (15, 14, 11), (6, 2, 0)])
setq('PANEL', [(2, 3, 6), (15, 15, 15), (15, 12, 3), (9, 7, 2)])
setq('DIE1', [(0, 4, 2), (15, 14, 12), (11, 9, 6), (2, 1, 2)])
setq('HELD', [(0, 4, 2), (12, 15, 12), (6, 11, 7), (1, 3, 1)])
setq('DIE2', [(0, 4, 2), (13, 14, 15), (8, 10, 13), (1, 1, 4)])
setq('ALERT', [(12, 2, 2), (15, 15, 15), (15, 15, 5), (5, 0, 0)])
setq('LOGO', [FELT, (15, 14, 6), (14, 9, 2), (4, 2, 0)])
setq('TRAY', [(0, 4, 2), (15, 15, 15), (15, 15, 5), FELT_D])


def pal_words():
    out = []
    for r, g, b in PALETTE:
        out.append((r << 8) | (g << 4) | b)
    return out


# --------------------------------------------------------------------------
# RLE packer.  control: 0=end, 1..127 literal run, 128..255 -> repeat next byte (c-126) times
# --------------------------------------------------------------------------
def rle(data):
    data = bytes(data)
    out = bytearray()
    i = 0
    n = len(data)
    lit = bytearray()

    def flush():
        nonlocal lit
        while lit:
            chunk = lit[:127]
            out.append(len(chunk))
            out.extend(chunk)
            lit = lit[127:]
    while i < n:
        j = i
        while j < n and data[j] == data[i] and j - i < 129:
            j += 1
        run = j - i
        if run >= 3:
            flush()
            out.append(126 + run)
            out.append(data[i])
            i = j
        else:
            lit.append(data[i])
            i += 1
    flush()
    out.append(0)
    return bytes(out)


def unrle(blob):
    out = bytearray()
    i = 0
    while True:
        c = blob[i]
        i += 1
        if c == 0:
            break
        if c < 128:
            out += blob[i:i + c]
            i += c
        else:
            out += bytes([blob[i]]) * (c - 126)
            i += 1
    return bytes(out)


# --------------------------------------------------------------------------
# font: classic 5x7 column font, ASCII 32..95 (uppercase only)
# --------------------------------------------------------------------------
F57 = {
    ' ': [0x00, 0x00, 0x00, 0x00, 0x00], '!': [0x00, 0x00, 0x5F, 0x00, 0x00],
    '"': [0x00, 0x07, 0x00, 0x07, 0x00], '#': [0x14, 0x7F, 0x14, 0x7F, 0x14],
    '$': [0x24, 0x2A, 0x7F, 0x2A, 0x12], '%': [0x23, 0x13, 0x08, 0x64, 0x62],
    '&': [0x36, 0x49, 0x56, 0x20, 0x50], "'": [0x00, 0x08, 0x07, 0x03, 0x00],
    '(': [0x00, 0x1C, 0x22, 0x41, 0x00], ')': [0x00, 0x41, 0x22, 0x1C, 0x00],
    '*': [0x2A, 0x1C, 0x7F, 0x1C, 0x2A], '+': [0x08, 0x08, 0x3E, 0x08, 0x08],
    ',': [0x00, 0x80, 0x70, 0x30, 0x00], '-': [0x08, 0x08, 0x08, 0x08, 0x08],
    '.': [0x00, 0x00, 0x60, 0x60, 0x00], '/': [0x20, 0x10, 0x08, 0x04, 0x02],
    '0': [0x3E, 0x51, 0x49, 0x45, 0x3E], '1': [0x00, 0x42, 0x7F, 0x40, 0x00],
    '2': [0x72, 0x49, 0x49, 0x49, 0x46], '3': [0x21, 0x41, 0x49, 0x4D, 0x33],
    '4': [0x18, 0x14, 0x12, 0x7F, 0x10], '5': [0x27, 0x45, 0x45, 0x45, 0x39],
    '6': [0x3C, 0x4A, 0x49, 0x49, 0x31], '7': [0x41, 0x21, 0x11, 0x09, 0x07],
    '8': [0x36, 0x49, 0x49, 0x49, 0x36], '9': [0x46, 0x49, 0x49, 0x29, 0x1E],
    ':': [0x00, 0x00, 0x14, 0x00, 0x00], ';': [0x00, 0x40, 0x34, 0x00, 0x00],
    '<': [0x00, 0x08, 0x14, 0x22, 0x41], '=': [0x14, 0x14, 0x14, 0x14, 0x14],
    '>': [0x00, 0x41, 0x22, 0x14, 0x08], '?': [0x02, 0x01, 0x59, 0x09, 0x06],
    '@': [0x3E, 0x41, 0x5D, 0x59, 0x4E],
    'A': [0x7C, 0x12, 0x11, 0x12, 0x7C], 'B': [0x7F, 0x49, 0x49, 0x49, 0x36],
    'C': [0x3E, 0x41, 0x41, 0x41, 0x22], 'D': [0x7F, 0x41, 0x41, 0x41, 0x3E],
    'E': [0x7F, 0x49, 0x49, 0x49, 0x41], 'F': [0x7F, 0x09, 0x09, 0x09, 0x01],
    'G': [0x3E, 0x41, 0x41, 0x51, 0x73], 'H': [0x7F, 0x08, 0x08, 0x08, 0x7F],
    'I': [0x00, 0x41, 0x7F, 0x41, 0x00], 'J': [0x20, 0x40, 0x41, 0x3F, 0x01],
    'K': [0x7F, 0x08, 0x14, 0x22, 0x41], 'L': [0x7F, 0x40, 0x40, 0x40, 0x40],
    'M': [0x7F, 0x02, 0x1C, 0x02, 0x7F], 'N': [0x7F, 0x04, 0x08, 0x10, 0x7F],
    'O': [0x3E, 0x41, 0x41, 0x41, 0x3E], 'P': [0x7F, 0x09, 0x09, 0x09, 0x06],
    'Q': [0x3E, 0x41, 0x51, 0x21, 0x5E], 'R': [0x7F, 0x09, 0x19, 0x29, 0x46],
    'S': [0x26, 0x49, 0x49, 0x49, 0x32], 'T': [0x03, 0x01, 0x7F, 0x01, 0x03],
    'U': [0x3F, 0x40, 0x40, 0x40, 0x3F], 'V': [0x1F, 0x20, 0x40, 0x20, 0x1F],
    'W': [0x3F, 0x40, 0x38, 0x40, 0x3F], 'X': [0x63, 0x14, 0x08, 0x14, 0x63],
    'Y': [0x03, 0x04, 0x78, 0x04, 0x03], 'Z': [0x61, 0x59, 0x49, 0x4D, 0x43],
    '[': [0x00, 0x7F, 0x41, 0x41, 0x00], '\\': None, ']': [0x00, 0x41, 0x41, 0x7F, 0x00],
    '^': [0x04, 0x02, 0x01, 0x02, 0x04], '_': [0x40, 0x40, 0x40, 0x40, 0x40],
}
ARROW = ["..#.....", "..##....", "..###...", "..####..", "..###...", "..##....", "..#.....", "........"]


def glyph_rows(ch):
    if ch == '\\':
        return [sum(1 << (7 - x) for x in range(8) if r[x] == '#') for r in ARROW]
    cols = F57[ch]
    rows = []
    for y in range(8):
        b = 0
        if y < 7:
            for c in range(5):
                if (cols[c] >> y) & 1:
                    b |= 1 << (7 - (c + 1))
        rows.append(b)
    return rows


# --------------------------------------------------------------------------
# tile planes
# --------------------------------------------------------------------------
P0 = bytearray(256 * 8)
P1 = bytearray(256 * 8)


def put_tile(idx, rows):
    """rows: 8 strings of 8 chars '.', '1','2','3'"""
    for y, r in enumerate(rows):
        b0 = b1 = 0
        for x, ch in enumerate(r):
            v = 0 if ch == '.' else int(ch)
            b0 |= (v & 1) << (7 - x)
            b1 |= ((v >> 1) & 1) << (7 - x)
        P0[idx * 8 + y] = b0
        P1[idx * 8 + y] = b1


def put_array(idx, arr):
    """arr: 8x8 numpy of 0..3"""
    for y in range(8):
        b0 = b1 = 0
        for x in range(8):
            v = int(arr[y, x])
            b0 |= (v & 1) << (7 - x)
            b1 |= ((v >> 1) & 1) << (7 - x)
        P0[idx * 8 + y] = b0
        P1[idx * 8 + y] = b1


for code in range(32, 96):
    rows = glyph_rows(chr(code))
    for y in range(8):
        P0[code * 8 + y] = rows[y]

# digit variants: preview (value 2: plane1 only) at 160.., cursor (value 3: both) at 170..
T_PREV, T_CUR = 160, 170
for d in range(10):
    rows = glyph_rows(chr(48 + d))
    for y in range(8):
        P1[(T_PREV + d) * 8 + y] = rows[y]
        P0[(T_CUR + d) * 8 + y] = rows[y]
        P1[(T_CUR + d) * 8 + y] = rows[y]

# UI tiles
T_FELT, T_HLINE, T_PIPON, T_PIPOFF = 96, 97, 98, 99
T_FR = 100            # frame: TL,T,TR,L,R,BL,B,BR = 100..107
T_VLINE = 108
T_CHECK = 109
put_tile(T_FELT, ["........", "...3....", "........", ".3....3.", "........", "....3...", "3.......", "......3."])
put_tile(T_HLINE, ["........", "........", "........", "11111111", "22222222", "........", "........", "........"])
put_tile(T_PIPON, ["..1111..", ".122211.", "12211221", "12211221", "12222221", "12222221", ".122221.", "..1111.."])
put_tile(T_PIPON, ["..3333..", ".311113.", "31122113", "31211213", "31211213", "31122113", ".311113.", "..3333.."])
put_tile(T_PIPOFF, ["..3333..", ".3....3.", "3......3", "3......3", "3......3", "3......3", ".3....3.", "..3333.."])
# frame tiles: gold 2px line.  value 2 = line, 1 = bright inner edge
fr = {
    'TL': ["........", "..222222", ".2111111", ".21.....", ".21.....", ".21.....", ".21.....", ".21....."],
    'T': ["........", "22222222", "11111111", "........", "........", "........", "........", "........"],
    'TR': ["........", "222222..", "1111112.", ".....12.", ".....12.", ".....12.", ".....12.", ".....12."],
    'L': [".21.....", ".21.....", ".21.....", ".21.....", ".21.....", ".21.....", ".21.....", ".21....."],
    'R': [".....12.", ".....12.", ".....12.", ".....12.", ".....12.", ".....12.", ".....12.", ".....12."],
    'BL': [".21.....", ".21.....", ".21.....", ".21.....", ".21.....", ".2111111", "..222222", "........"],
    'B': ["........", "........", "........", "........", "........", "11111111", "22222222", "........"],
    'BR': [".....12.", ".....12.", ".....12.", ".....12.", ".....12.", "1111112.", "222222..", "........"],
}
for i, k in enumerate(['TL', 'T', 'TR', 'L', 'R', 'BL', 'B', 'BR']):
    put_tile(T_FR + i, fr[k])
put_tile(T_VLINE, [".1......"] * 8)

# --------------------------------------------------------------------------
# logo
# --------------------------------------------------------------------------
LOGO_BASE = 180
LOGO_W, LOGO_H = 4, 3          # tiles per letter
LETTERS = "YAHTZEE"


def render_letter(ch, w=LOGO_W * 8, h=LOGO_H * 8):
    path = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
    if not os.path.exists(path):
        path = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    font = ImageFont.truetype(path, 220)
    big = Image.new('L', (400, 400), 0)
    d = ImageDraw.Draw(big)
    d.text((40, 20), ch, font=font, fill=255)
    bb = big.getbbox()
    glyph = big.crop(bb)
    gw, gh = w - 4, h - 4          # leave room for outline
    glyph = glyph.resize((gw, gh), Image.LANCZOS)
    m = np.array(glyph) > 110
    canvas = np.zeros((h, w), bool)
    canvas[2:2 + gh, 2:2 + gw] = m
    dil = canvas.copy()
    dil[1:, :] |= canvas[:-1, :]
    dil[:-1, :] |= canvas[1:, :]
    dil[:, 1:] |= canvas[:, :-1]
    dil[:, :-1] |= canvas[:, 1:]
    # drop shadow (down-right)
    sh = np.zeros_like(canvas)
    sh[1:, 1:] = dil[:-1, :-1]
    px = np.zeros((h, w), np.uint8)
    px[sh] = 3
    px[dil] = 3
    px[canvas] = 2
    # light upper half of the fill
    ys = np.arange(h)[:, None] * np.ones((1, w), int)
    top = canvas & (ys < 2 + int(gh * 0.45))
    px[top] = 1
    return px


logo_tiles = {}        # letter -> tile index list (row-major)
next_tile = LOGO_BASE
logo_preview = Image.new('RGB', (LOGO_W * 8 * 7 + 8, LOGO_H * 8 + 8), (1 * 17, 6 * 17, 3 * 17))
for li, ch in enumerate(LETTERS):
    if ch in logo_tiles:
        continue
    px = render_letter(ch)
    idxs = []
    for ty in range(LOGO_H):
        for tx in range(LOGO_W):
            put_array(next_tile, px[ty * 8:(ty + 1) * 8, tx * 8:(tx + 1) * 8])
            idxs.append(next_tile)
            next_tile += 1
    logo_tiles[ch] = idxs
assert next_tile <= 256, next_tile
LOGO_MAP = []
for ty in range(LOGO_H):
    for ch in LETTERS:
        for tx in range(LOGO_W):
            LOGO_MAP.append(logo_tiles[ch][ty * LOGO_W + tx])

# --------------------------------------------------------------------------
# dice sprites
# --------------------------------------------------------------------------
def die_face(n):
    S = 32
    yy, xx = np.mgrid[0:S, 0:S]
    r = 7.0
    cx = np.clip(xx + 0.5, r, S - r)
    cy = np.clip(yy + 0.5, r, S - r)
    inside = ((xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2) <= r * r
    er = inside.copy()
    er[1:, :] &= inside[:-1, :]
    er[:-1, :] &= inside[1:, :]
    er[:, 1:] &= inside[:, :-1]
    er[:, :-1] &= inside[:, 1:]
    er[0, :] = er[-1, :] = False
    er[:, 0] = er[:, -1] = False
    img = np.zeros((S, S), np.uint8)
    img[inside] = 3
    img[er] = 1
    lit = np.zeros_like(er)
    lit[:-2, :-2] = er[2:, 2:]
    shade = er & ~lit
    img[shade] = 2
    pos = {
        1: [(16, 16)], 2: [(9, 9), (23, 23)], 3: [(9, 9), (16, 16), (23, 23)],
        4: [(9, 9), (23, 9), (9, 23), (23, 23)],
        5: [(9, 9), (23, 9), (16, 16), (9, 23), (23, 23)],
        6: [(10, 8), (22, 8), (10, 16), (22, 16), (10, 24), (22, 24)],
    }[n]
    for (px_, py_) in pos:
        pip = ((xx + 0.5 - px_) ** 2 + (yy + 0.5 - py_) ** 2) <= 3.2 ** 2
        img[pip] = 3
        hl = ((xx + 0.5 - (px_ - 1.2)) ** 2 + (yy + 0.5 - (py_ - 1.2)) ** 2) <= 1.0
        img[hl & pip] = 2
    return img


SP0 = bytearray()
SP1 = bytearray()
die_imgs = []
for face in range(1, 7):
    img = die_face(face)
    die_imgs.append(img)
    for (py, px_) in [(0, 0), (0, 1), (1, 0), (1, 1)]:      # TL, TR, BL, BR pieces
        blk = img[py * 16:(py + 1) * 16, px_ * 16:(px_ + 1) * 16]
        for (qy, qx) in [(0, 0), (1, 0), (0, 1), (1, 1)]:    # TL, BL, TR, BR 8x8
            sub = blk[qy * 8:(qy + 1) * 8, qx * 8:(qx + 1) * 8]
            for y in range(8):
                b0 = b1 = 0
                for x in range(8):
                    v = int(sub[y, x])
                    b0 |= (v & 1) << (7 - x)
                    b1 |= ((v >> 1) & 1) << (7 - x)
                SP0.append(b0)
                SP1.append(b1)

# --------------------------------------------------------------------------
# sound streams (SN76489).  stream bytes: >=0x80 / <0x40 -> chip, 0x40..0x7E wait n+1-0x40.., 0x7F end
# --------------------------------------------------------------------------
NOTE = {}
names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
for o in range(1, 8):
    for i, nm in enumerate(names):
        NOTE['%s%d' % (nm, o)] = 440.0 * 2 ** (((o + 1) * 12 + i - 69) / 12.0)


def div(f):
    return max(1, min(1023, int(round(111861.0 / f))))


def tone_bytes(ch, f):
    d = div(f)
    return [0x80 | (ch << 5) | (d & 15), (d >> 4) & 0x3F]


def vol_byte(ch, att):
    return 0x90 | (ch << 5) | att


def compile_events(events):
    """events: list of (frame, [bytes]) -> stream"""
    events = sorted(events, key=lambda e: e[0])
    out = []
    t = 0
    for (f, bs) in events:
        d = f - t
        while d > 0:
            w = min(d, 63)
            out.append(0x40 + w - 1)
            d -= w
            t += w
        out += bs
    out.append(0x7F)
    return bytes(out)


def seq(notes, silence=True):
    """notes: (start, dur, ch, note|freq, att)"""
    ev = []
    for (s, d, ch, nt, att) in notes:
        f = NOTE[nt] if isinstance(nt, str) else nt
        ev.append((s, tone_bytes(ch, f) + [vol_byte(ch, att)]))
        ev.append((s + d, [vol_byte(ch, 15)]))
    return compile_events(ev)


def noise(frame, rate, att, white=True):
    return (frame, [0xE0 | (4 if white else 0) | rate, 0xF0 | att])


def noise_off(frame):
    return (frame, [0xF0 | 15])


SND = {}
SND['BLIP'] = seq([(0, 2, 0, 1568.0, 3)])
SND['SELECT'] = seq([(0, 3, 0, 'C6', 2), (3, 5, 0, 'G6', 2)])
SND['HOLD'] = seq([(0, 2, 0, 'E5', 3), (2, 2, 0, 'A5', 3)])
SND['UNHOLD'] = seq([(0, 2, 0, 'A5', 4), (2, 2, 0, 'E5', 4)])
SND['ERROR'] = seq([(0, 4, 0, 150.0, 2), (5, 6, 0, 110.0, 2)])
SND['RATTLE'] = compile_events([noise(0, 1, 3), noise(2, 0, 5), noise(3, 2, 4), noise(5, 1, 7), noise(6, 0, 9),
                                noise_off(8)])
SND['CLACK'] = compile_events([noise(0, 0, 0), (0, tone_bytes(0, 180.0) + [vol_byte(0, 2)]),
                               noise(1, 1, 4), (2, tone_bytes(0, 120.0) + [vol_byte(0, 6)]),
                               noise_off(3), (4, [vol_byte(0, 15)])])
SND['SCORE'] = seq([(0, 3, 0, 'C5', 2), (3, 3, 0, 'E5', 2), (6, 3, 0, 'G5', 2), (9, 8, 0, 'C6', 2),
                    (9, 8, 1, 'E6', 5)])
SND['ZERO'] = seq([(0, 5, 0, 'E4', 2), (5, 5, 0, 'D#4', 2), (10, 5, 0, 'D4', 2), (15, 12, 0, 'C#4', 2)])
SND['BONUS'] = seq([(0, 3, 0, 'G5', 2), (3, 3, 0, 'C6', 2), (6, 3, 0, 'E6', 2), (9, 3, 0, 'G6', 2),
                    (12, 10, 0, 'C7', 2), (12, 10, 1, 'E6', 5)])
yz = []
t = 0
for (nt, d) in [('C5', 4), ('C5', 4), ('C5', 4), ('G5', 14), ('E5', 4), ('E5', 4), ('E5', 4), ('C6', 18)]:
    yz.append((t, d, 0, nt, 1))
    t += d + 1
yz += [(0, 70, 1, 'C4', 6), (19, 52, 1, 'G4', 6)]
SND['YAHTZEE'] = seq(yz)
def remix():
    """Title remix: F major, ~150 BPM (eighth = 12 frames).  Legato retunes, no per-note vol-off."""
    E = 12
    ev = {}

    def put(fr, bs):
        ev.setdefault(fr, []).extend(bs)

    def tone(ch, nt):
        return tone_bytes(ch, NOTE[nt])
    put(0, [vol_byte(0, 2), vol_byte(1, 5), vol_byte(2, 9)])
    mel = [  # one list of 8 eighths per bar (None = hold previous)
        ['F5', 'F4', 'A4', 'F5', 'C5', 'F5', 'A4', 'C5'],
        ['D5', 'Bb4', 'D5', 'F4', 'Bb4', 'D5', 'F5', 'D5'],
        ['C5', 'F4', 'A4', 'C5', 'F5', 'C5', 'A4', 'F4'],
        ['B4', 'D5', 'F5', 'D5', 'C5', 'E5', 'G5', 'E5'],
        ['F5', 'C5', 'A4', 'C5', 'F5', 'A5', 'F5', 'C5'],
        ['F5', None, 'A5', None, 'C6', None, None, None],
    ]
    bass = [[('F2', 0)], [('Bb2', 0)], [('F2', 0), ('A2', 4)], [('B2', 0), ('C3', 4)], [('F2', 0), ('C3', 4)],
            [('F2', 0)]]
    pad = [[('C4', 0)], [('D4', 0)], [('C4', 0)], [('D4', 0), ('E4', 4)], [('A3', 0)], [('A4', 0)]]
    for bar in range(6):
        t0 = bar * 8 * E
        for i, nt in enumerate(mel[bar]):
            if nt:
                put(t0 + i * E, tone(0, nt.replace('Bb', 'A#')))
        for nt, i in bass[bar]:
            put(t0 + i * E, tone(1, nt.replace('Bb', 'A#')))
        for nt, i in pad[bar]:
            put(t0 + i * E, tone(2, nt.replace('Bb', 'A#')))
        if bar >= 2 and bar < 5:                     # snare on 2 and 4
            for i in (2, 6):
                put(t0 + i * E, [0xE0 | 4 | 1, 0xF0 | 6])
                put(t0 + i * E + 3, [0xFF])
    end = 6 * 8 * E
    put(end - 4 * E, [vol_byte(0, 2)])
    put(end + 20, [vol_byte(0, 15), vol_byte(1, 15), vol_byte(2, 15), 0xFF])
    return compile_events(list(ev.items()))


SND['TITLE'] = remix()
SND['OVER'] = seq([(0, 8, 0, 'C5', 2), (8, 8, 0, 'E5', 2), (16, 8, 0, 'G5', 2), (24, 8, 0, 'E5', 2),
                   (32, 8, 0, 'G5', 2), (40, 8, 0, 'C6', 2), (48, 24, 0, 'E6', 2),
                   (0, 24, 1, 'C4', 6), (24, 24, 1, 'F3', 6), (48, 30, 1, 'C4', 6)])
SND['START'] = seq([(0, 3, 0, 'G5', 2), (4, 3, 0, 'C6', 2), (8, 8, 0, 'E6', 2), (8, 8, 1, 'C5', 6)])


# --------------------------------------------------------------------------
# help pages (24 rows x 32, ASCII tile codes; blanks use the felt tile 96)
# --------------------------------------------------------------------------
HELP_PAGES = [
 [('G', " HOW TO PLAY               1/3"), ('W', ""),
  ('W', " SCORE THE MOST POINTS OVER"),
  ('W', " 13 ROUNDS. EACH TURN YOU"),
  ('W', " MAY ROLL THE FIVE DICE UP"),
  ('W', " TO 3 TIMES, THEN FILL ONE"),
  ('W', " BOX ON THE SCORE CARD."), ('W', ""),
  ('G', " CONTROLS"),
  ('W', " ROLL    FIRE OR ENTER"),
  ('W', " HOLD    KEYS 1-5 ON A DIE"),
  ('W', " MOVE    E/X OR JOYSTICK"),
  ('W', " SCORE   FIRE OR ENTER"),
  ('W', " QUIT    Q    HELP FCTN+7"), ('W', ""),
  ('G', " TIPS"),
  ('W', " BLINKING NUMBERS PREVIEW"),
  ('W', " THE POINTS FOR A BOX."),
  ('W', " USE EACH BOX ONCE. TAKE"),
  ('W', " A 0 IF NOTHING FITS."), ('W', ""),
  ('W', " 2 PLAYERS TAKE TURNS."),
  ('W', " CHALLENGE: SAME 1ST ROLL."),
  ('G', "       FIRE = NEXT PAGE")],
 [('G', " SCORING                   2/3"), ('W', ""),
  ('W', " ONES-SIXES  SUM OF THAT NO."),
  ('W', " UPPER BONUS +35 IF UPPER"),
  ('W', "             TOTAL IS 63+"),
  ('W', " 3 OR 4 KIND SUM OF DICE"),
  ('W', " FULL HOUSE  25 (3+2)"),
  ('W', " SM STRAIGHT 30 (4 IN ROW)"),
  ('W', " LG STRAIGHT 40 (5 IN ROW)"),
  ('W', " YAHTZEE     50 (5 ALIKE)"),
  ('W', " CHANCE      SUM OF DICE"), ('W', ""),
  ('G', " EXTRA YAHTZEES"),
  ('W', " IF YOUR YAHTZEE BOX HOLDS"),
  ('W', " 50, EACH EXTRA YAHTZEE"),
  ('W', " EARNS A YZ BONUS OF 100."),
  ('W', " IT ALSO ACTS AS A JOKER:"),
  ('W', " IT MAY SCORE AS A FULL"),
  ('W', " HOUSE OR A STRAIGHT."), ('W', ""),
  ('W', " TOTAL = ALL BOXES + UPPER"),
  ('W', " BONUS + YZ BONUS."), ('W', ""),
  ('G', "       FIRE = NEXT PAGE")],
 [('G', " ABOUT                     3/3"), ('W', ""),
  ('W', " YAHTZEE 99"),
  ('W', " A MODERN TAKE ON THE 1979"),
  ('W', " TI-99/4A DICE CLASSIC,"),
  ('W', " MADE FOR THE PICO9918 AND"),
  ('W', " F18A VIDEO CHIPS."), ('W', ""),
  ('G', " CREATED BY"),
  ('W', " THE CLASSIC GEEK"),
  ('W', " AND CLAUDE  2026"), ('W', ""),
  ('G', " KEYS"),
  ('W', " FCTN+=  EXIT TO TI SCREEN"),
  ('W', " Q       BACK TO TITLE"),
  ('W', " FCTN+7  THIS HELP"), ('W', ""), ('W', ""), ('W', ""), ('W', ""),
  ('W', ""), ('W', ""), ('W', ""),
  ('G', "       FIRE = BACK TO GAME")],
]
def build_help():
    name = bytearray(); att = bytearray()
    for pg in HELP_PAGES:
        rows = list(pg)
        assert len(rows) == 24, len(rows)
        for q, t in rows:
            assert len(t) <= 31, (len(t), t)
            t = t.ljust(32)
            for ch in t:
                name.append(96 if ch == ' ' else ord(ch))
            att.append(1 if q == 'G' else 0)
    return bytes(name), bytes(att)
HELP_NAME, HELP_ATT = build_help()


def rle(d):
    """token 0 = end, 1..127 = literal run, 0x80|n = repeat next byte n times (n>=3)"""
    out = bytearray(); i = 0; n = len(d)
    while i < n:
        j = i
        while j < n and d[j] == d[i] and j - i < 127:
            j += 1
        if j - i >= 3:
            out += bytes([0x80 | (j - i), d[i]]); i = j
        else:
            lit = bytearray(); k = i
            while k < n and len(lit) < 127:
                m = k
                while m < n and d[m] == d[k] and m - k < 127:
                    m += 1
                if m - k >= 3:
                    break
                lit.append(d[k]); k += 1
            out += bytes([len(lit)]) + lit; i = k
    out.append(0)
    return bytes(out)

# --------------------------------------------------------------------------
# emit assets.inc
# --------------------------------------------------------------------------
def emit_bytes(label, data):
    lines = ['%s' % label]
    for i in range(0, len(data), 16):
        lines.append('       BYTE ' + ','.join(str(b) for b in data[i:i + 16]))
    return lines


def main():
    lines = ['* generated by tools/mkassets.py - do not edit', '       EVEN']
    pw = pal_words()
    def trim(b):
        b = bytes(b)
        n = len(b)
        while n and b[n - 1] == 0:
            n -= 1
        return b[:(n + 7) & ~7]
    pal = bytearray()
    for w in pw:
        pal += bytes([w >> 8, w & 255])
    parts = [('B1_PAL', None, bytes(pal)), ('B1_P0', 0x0800, trim(P0)), ('B1_P1', 0x1000, trim(P1)),
             ('B1_S0', 0x2000, bytes(SP0)), ('B1_S1', 0x2800, bytes(SP1)),
             ('B1_HATT', None, HELP_ATT)]
    for i in range(3):
        parts.append(('B1_HELP%d' % i, None, rle(HELP_NAME[i * 768:(i + 1) * 768])))
    for k, v in SND.items():
        parts.append(('SND_' + k, None, bytes(v)))
    parts.append(('SND_NONE', None, bytes([0x7F])))
    b1 = ['* generated by tools/mkassets.py - bank 1 raw asset data']
    rom = 0x6000
    lines.append('ATAB')
    eq = []
    for (lab, addr, data) in parts:
        eq.append('%-8s EQU  >%04X' % (lab, rom))
        eq.append('%sL     EQU  %d' % (lab, len(data)))
        b1 += emit_bytes(lab, data)
        if addr is not None:
            lines.append('       DATA >%04X,%s,%sL' % (addr, lab, lab))
        rom += len(data)
        print('%-8s %5d bytes raw' % (lab, len(data)))
    assert rom <= 0x7F00, 'bank 1 data overflow (%x)' % rom
    lines.append('       DATA 0')
    lines = eq + lines
    open(os.path.join(SRC, 'bank1.inc'), 'w').write('\n'.join(b1) + '\n')
    total = 0
    lines.append('       EVEN')
    lines.append('LOGOMAP')
    for i in range(0, len(LOGO_MAP), 14):
        lines.append('       BYTE ' + ','.join(str(b) for b in LOGO_MAP[i:i + 14]))
    total += len(LOGO_MAP)
    lines.append('       EVEN')
    open(os.path.join(SRC, 'assets.inc'), 'w').write('\n'.join(lines) + '\n')
    print('palette 128 + data %d bytes' % total)
    # previews
    sheet = Image.new('RGB', (16 * 8 * 4, 16 * 8 * 4), (0, 0, 0))
    # tile sheet with a neutral palette (quad 2 = paper) and logo quad for logo tiles
    def tile_img(idx, quad):
        im = np.zeros((8, 8, 3), np.uint8)
        for y in range(8):
            for x in range(8):
                v = ((P0[idx * 8 + y] >> (7 - x)) & 1) | (((P1[idx * 8 + y] >> (7 - x)) & 1) << 1)
                r, g, b = PALETTE[quad * 4 + v]
                im[y, x] = (r * 17, g * 17, b * 17)
        return im
    big = np.zeros((16 * 8, 16 * 8, 3), np.uint8)
    for idx in range(256):
        q = Q['LOGO'] if idx >= LOGO_BASE else (Q['PAPER_A'] if idx < 160 else Q['P1_A'])
        big[(idx // 16) * 8:(idx // 16) * 8 + 8, (idx % 16) * 8:(idx % 16) * 8 + 8] = tile_img(idx, q)
    Image.fromarray(big).resize((16 * 8 * 4, 16 * 8 * 4), Image.NEAREST).save(os.path.join(OUT, 'preview_tiles.png'))
    # dice
    dsheet = np.zeros((32 + 8, 6 * 40 + 8, 3), np.uint8)
    dsheet[:] = (FELT[0] * 17, FELT[1] * 17, FELT[2] * 17)
    for i, img in enumerate(die_imgs):
        for y in range(32):
            for x in range(32):
                v = img[y, x]
                if v:
                    r, g, b = PALETTE[Q['DIE1'] * 4 + v]
                    dsheet[4 + y, 4 + i * 40 + x] = (r * 17, g * 17, b * 17)
    Image.fromarray(dsheet).resize((dsheet.shape[1] * 4, dsheet.shape[0] * 4), Image.NEAREST).save(
        os.path.join(OUT, 'preview_dice.png'))


if __name__ == '__main__':
    main()
