#!/usr/bin/env python3
"""
ti99.py - minimal headless TI-99/4A emulator with a PICO9918/F18A-style VDP.

Purpose: test cartridge code without real hardware.  It models
  * TMS9900 CPU (the full documented instruction set except XOP/IDLE/etc.)
  * 256-byte scratchpad (mirrored), 8K cartridge ROM at >6000
  * CRU keyboard matrix + two joysticks
  * VDP ports >8800/>8802/>8C00/>8C02, TMS9918A graphics-I rendering, and the
    F18A enhancements used by the game: unlock sequence, 64-entry 12-bit palette,
    ECM1-3 tiles with position attributes, ECM1-3 16x16 sprites, per-line limit
  * SN76489 write log (for checking/rendering sound)
Timing is approximate (a flat cycle estimate per instruction).
"""
import struct
import numpy as np

FRAME_CYCLES = 50000

TMS_PAL = [(0, 0, 0), (0, 0, 0), (33, 200, 66), (94, 220, 120), (84, 85, 237), (125, 118, 252),
           (212, 82, 77), (66, 235, 245), (252, 85, 84), (255, 121, 120), (212, 193, 84),
           (230, 206, 128), (33, 176, 59), (201, 91, 186), (204, 204, 204), (255, 255, 255)]

KEYMAP = {}   # name -> (col,row)
_cols = [
    ['=', ' ', 'ENTER', None, 'FCTN', 'SHIFT', 'CTRL', None],
    ['.', 'L', 'O', '9', '2', 'S', 'W', 'X'],
    [',', 'K', 'I', '8', '3', 'D', 'E', 'C'],
    ['M', 'J', 'U', '7', '4', 'F', 'R', 'V'],
    ['N', 'H', 'Y', '6', '5', 'G', 'T', 'B'],
    ['/', ';', 'P', '0', '1', 'A', 'Q', 'Z'],
    ['J1FIRE', 'J1LEFT', 'J1RIGHT', 'J1DOWN', 'J1UP', None, None, None],
    ['J2FIRE', 'J2LEFT', 'J2RIGHT', 'J2DOWN', 'J2UP', None, None, None],
]
for c, rows in enumerate(_cols):
    for r, nm in enumerate(rows):
        if nm:
            KEYMAP[nm] = (c, r)


class Quit(Exception):
    pass


class VDP:
    def __init__(self, f18a=True):
        self.f18a = f18a
        self.vram = bytearray(16384)
        self.reg = [0] * 64
        self.pal = [0] * 64
        self.addr = 0
        self.latch = None
        self.rbuf = 0
        self.status = 0
        self.unlocked = False
        self.unlock_armed = False
        self.dpm = False
        self.pal_idx = 0
        self.pal_hi = None
        self.pal_ai = False
        self.writes = 0
        for i, c in enumerate(TMS_PAL):
            r, g, b = c
            self.pal[i] = ((r >> 4) << 8) | ((g >> 4) << 4) | (b >> 4)

    # ------------------------------------------------------------
    def write_data(self, v):
        self.latch = None
        if self.dpm:
            if self.pal_hi is None:
                self.pal_hi = v & 0x0F
            else:
                self.pal[self.pal_idx & 63] = (self.pal_hi << 8) | v
                self.pal_hi = None
                if self.pal_ai:
                    self.pal_idx += 1
                    if self.pal_idx > 63:
                        self.dpm = False
                        self.reg[47] &= 0x3F
                else:
                    self.dpm = False
            return
        self.vram[self.addr] = v
        self.rbuf = v
        self.addr = (self.addr + 1) & 0x3FFF
        self.writes += 1

    def read_data(self):
        self.latch = None
        v = self.rbuf
        self.rbuf = self.vram[self.addr]
        self.addr = (self.addr + 1) & 0x3FFF
        return v

    def read_status(self):
        self.latch = None
        self.dpm = False
        self.pal_hi = None
        sel = self.reg[15] & 15 if self.unlocked else 0
        if sel == 0:
            v = self.status
            self.status &= 0x1F
            self.status &= ~0xE0
            return v
        if sel == 1:
            return 0xE8
        if sel == 14:
            return 0x1A
        return 0

    def write_ctrl(self, v):
        if self.latch is None:
            self.latch = v
            return
        first, second = self.latch, v
        self.latch = None
        if second & 0x80:
            r = second & (0x3F if self.unlocked else 0x07)
            raw = second & 0x3F
            if self.f18a and not self.unlocked:
                if raw == 57 and 0x1C <= first <= 0x1F:
                    if self.unlock_armed:
                        self.unlocked = True
                        self.unlock_armed = False
                        self.reg[30] = 31
                        # the writes still landed on R1
                    else:
                        self.unlock_armed = True
                else:
                    self.unlock_armed = False
            self.setreg(r, first)
        else:
            self.addr = ((second & 0x3F) << 8) | first
            if not (second & 0x40):
                self.rbuf = self.vram[self.addr]
                self.addr = (self.addr + 1) & 0x3FFF

    def setreg(self, r, v):
        self.reg[r] = v
        if r == 47:
            self.dpm = bool(v & 0x80)
            self.pal_ai = bool(v & 0x40)
            self.pal_idx = v & 0x3F
            self.pal_hi = None
        if r == 50 and self.unlocked and (v & 0x80):
            self.unlocked = False

    # ------------------------------------------------------------ rendering
    def rgb(self, idx):
        c = self.pal[idx & 63]
        r, g, b = (c >> 8) & 15, (c >> 4) & 15, c & 15
        return (r * 17, g * 17, b * 17)

    def render(self):
        R = self.reg
        img = np.zeros((192, 256, 3), np.uint8)
        enhanced = self.unlocked
        bd = R[7] & 15
        bdcol = self.rgb(((R[24] & 3) << 4 | bd) if enhanced else bd)
        img[:, :] = bdcol
        if not (R[1] & 0x40):
            return img, bdcol
        ecmt = (R[49] >> 4) & 3 if enhanced else 0
        pos_attr = enhanced and (R[50] & 2)
        name_base = ((R[2] & 0x0F) << 10) & 0x3FFF
        col_base = (R[3] << 6) & 0x3FFF
        pat_base = ((R[4] & 7) << 11)
        tpgs = (R[29] >> 2) & 3 if enhanced else 0
        plane_off = 0x800 >> tpgs
        text80 = False
        vr = self.vram
        if R[1] & 0x10 == 0 and (R[0] & 2) == 0:  # graphics I
            for row in range(24):
                for col in range(32):
                    nm = vr[(name_base + row * 32 + col) & 0x3FFF]
                    if ecmt == 0:
                        cb = vr[(col_base + (nm >> 3)) & 0x3FFF]
                        fg, bg = cb >> 4, cb & 15
                        pb = (R[24] & 3) << 4 if enhanced else 0
                        pat = vr[(pat_base + nm * 8):(pat_base + nm * 8 + 8)]
                        fgc = self.rgb(pb | fg) if fg else bdcol
                        bgc = self.rgb(pb | bg) if bg else bdcol
                        for y in range(8):
                            b = pat[y]
                            for x in range(8):
                                img[row * 8 + y, col * 8 + x] = fgc if (b >> (7 - x)) & 1 else bgc
                    else:
                        if pos_attr:
                            at = vr[(col_base + row * 32 + col) & 0x3FFF]
                        else:
                            at = vr[(col_base + nm) & 0x3FFF]
                        ps = at & 15
                        fx, fy, tr, pri = bool(at & 0x40), bool(at & 0x20), bool(at & 0x10), bool(at & 0x80)
                        planes = []
                        for p in range(ecmt):
                            o = pat_base + p * plane_off + nm * 8
                            planes.append(vr[o:o + 8])
                        for y in range(8):
                            yy = 7 - y if fy else y
                            for x in range(8):
                                xx = 7 - x if fx else x
                                v = 0
                                for p in range(ecmt):
                                    v |= ((planes[p][yy] >> (7 - xx)) & 1) << p
                                if ecmt == 1:
                                    idx = (((R[24] >> 1) & 1) << 5) | (ps << 1) | v
                                elif ecmt == 2:
                                    idx = (ps << 2) | v
                                else:
                                    idx = ((ps >> 1) << 3) | v
                                if v == 0 and tr:
                                    continue
                                img[row * 8 + y, col * 8 + x] = self.rgb(idx)
        # ---------------------------------------------------- sprites
        sat = ((R[5] & 0x7F) << 7) & 0x3FFF
        spt = (R[6] & 7) << 11
        big = bool(R[1] & 2)
        mag = bool(R[1] & 1)
        ecms = R[49] & 3 if enhanced else 0
        spgs = (R[29] >> 6) & 3 if enhanced else 0
        splane = 0x800 >> spgs
        sprites = []
        maxs = R[51] if (enhanced and R[51]) else 32
        for i in range(min(32, maxs)):
            y = vr[sat + i * 4]
            if y == 0xD0:
                break
            x = vr[sat + i * 4 + 1]
            nm = vr[sat + i * 4 + 2]
            fl = vr[sat + i * 4 + 3]
            sprites.append((i, y, x, nm, fl))
        limit = R[30] if enhanced and R[30] else 4
        if limit < 4:
            limit = 4
        size = (16 if big else 8) * (2 if mag else 1)
        linecount = [0] * 192
        drawn = np.zeros((192, 256), bool)
        for (i, y, x, nm, fl) in sprites:
            top = (y + 1) & 0xFF
            if top > 224:
                top -= 256
            if fl & 0x80:
                x -= 32
            if big:
                nm &= 0xFC
            for sy in range(size):
                py = top + sy
                if not 0 <= py < 192:
                    continue
                if linecount[py] >= limit:
                    continue
                linecount[py] += 1
                ry = sy // 2 if mag else sy
                for sx in range(size):
                    px = x + sx
                    if not 0 <= px < 256:
                        continue
                    rx = sx // 2 if mag else sx
                    # locate pattern byte
                    if big:
                        q = (0 if rx < 8 else 2) + (0 if ry < 8 else 1)
                        pi = nm + q
                        row8 = ry & 7
                        bit = 7 - (rx & 7)
                    else:
                        pi = nm
                        row8 = ry
                        bit = 7 - rx
                    if ecms == 0:
                        b = (vr[spt + pi * 8 + row8] >> bit) & 1
                        if not b:
                            continue
                        cidx = fl & 15
                        if cidx == 0:
                            continue
                        if drawn[py, px]:
                            continue
                        drawn[py, px] = True
                        img[py, px] = self.rgb(((R[24] >> 4 & 3) << 4) | cidx if enhanced else cidx)
                    else:
                        v = 0
                        for p in range(ecms):
                            v |= ((vr[spt + p * splane + pi * 8 + row8] >> bit) & 1) << p
                        if v == 0 or drawn[py, px]:
                            continue
                        drawn[py, px] = True
                        ps = fl & 15
                        if ecms == 2:
                            idx = (ps << 2) | v
                        elif ecms == 1:
                            idx = ((R[24] >> 4 & 2) << 4) | (ps << 1) | v
                        else:
                            idx = ((ps >> 1) << 3) | v
                        img[py, px] = self.rgb(idx)
        return img, bdcol


class TI99:
    def __init__(self, rom=None, base=0x6000, f18a=True):
        self.mem = bytearray(65536)
        self.pad = bytearray(256)
        self.vdp = VDP(f18a)
        self.bank = 0
        self.banks = None
        if rom:
            if len(rom) > 0x2000:       # banked cartridge: 8K banks, write >6000/>6002 selects
                self.banks = [bytes(rom[i:i + 0x2000]).ljust(0x2000, b'\xff') for i in range(0, len(rom), 0x2000)]
                self.mem[0x6000:0x8000] = self.banks[0]
            else:
                self.mem[base:base + len(rom)] = rom
        self.pc = 0
        self.wp = 0x83E0
        self.st = 0
        self.cycles = 0
        self.frame = 0
        self.next_frame = FRAME_CYCLES
        self.instr = 0
        self.keys = set()
        self.kcol = 0
        self.alpha = 0
        self.sound = []     # (frame, byte)
        self.frame_hook = None
        self.unmapped = 0
        self.halt = False
        self.trace = False
        self.breakpoints = {}
        self.cru_bits = {}

    # ------------------------------------------------------------ memory
    def rb(self, a):
        a &= 0xFFFF
        if 0x8000 <= a < 0x8400:
            return self.pad[a & 0xFF]
        if a < 0x2000 or 0x6000 <= a < 0x8000:
            return self.mem[a]
        if 0x8800 <= a < 0x8C00:
            if a & 2:
                return self.vdp.read_status()
            return self.vdp.read_data()
        if 0x9800 <= a < 0x9C00 or 0x8C00 <= a < 0x9000:
            return 0
        self.unmapped += 1
        return 0

    def wb(self, a, v):
        a &= 0xFFFF
        v &= 0xFF
        if 0x8000 <= a < 0x8400:
            self.pad[a & 0xFF] = v
        elif 0x8C00 <= a < 0x9000:
            if a & 2:
                self.vdp.write_ctrl(v)
            else:
                self.vdp.write_data(v)
        elif 0x8400 <= a < 0x8800:
            self.sound.append((self.frame, v))
        elif 0x6000 <= a < 0x8000:
            if self.banks:
                b = (a >> 1) % len(self.banks)
                if b != self.bank:
                    self.bank = b
                    self.mem[0x6000:0x8000] = self.banks[b]
        elif a < 0x2000:
            pass
        elif 0x9C00 <= a < 0xA000:
            pass
        else:
            self.unmapped += 1

    def rw(self, a):
        a &= 0xFFFE
        if 0x8000 <= a < 0x8400:
            i = a & 0xFF
            return (self.pad[i] << 8) | self.pad[i + 1]
        return (self.rb(a) << 8) | self.rb(a + 1)

    def ww(self, a, v):
        a &= 0xFFFE
        v &= 0xFFFF
        if 0x8000 <= a < 0x8400:
            i = a & 0xFF
            self.pad[i] = v >> 8
            self.pad[i + 1] = v & 0xFF
            return
        self.wb(a, v >> 8)
        self.wb(a + 1, v & 0xFF)

    # ------------------------------------------------------------ flags
    def f_cmp0(self, v, byte=False):
        st = self.st & ~0xE000
        if byte:
            v &= 0xFF
            if v:
                st |= 0x8000
            if 0 < v < 0x80:
                st |= 0x4000
            if v == 0:
                st |= 0x2000
            st = (st & ~0x0400) | (0x0400 if bin(v).count('1') & 1 else 0)
        else:
            v &= 0xFFFF
            if v:
                st |= 0x8000
            if 0 < v < 0x8000:
                st |= 0x4000
            if v == 0:
                st |= 0x2000
        self.st = st

    def ea(self, mode, reg, byte):
        if mode == 0:
            return (self.wp + 2 * reg) & 0xFFFF
        if mode == 1:
            return self.rw(self.wp + 2 * reg)
        if mode == 2:
            w = self.rw(self.pc)
            self.pc = (self.pc + 2) & 0xFFFF
            if reg:
                w = (w + self.rw(self.wp + 2 * reg)) & 0xFFFF
            return w
        a = self.rw(self.wp + 2 * reg)
        self.ww(self.wp + 2 * reg, a + (1 if byte else 2))
        return a

    # ------------------------------------------------------------ CRU
    def cru_read(self, bit):
        if 3 <= bit <= 10:
            row = bit - 3
            if self.kcol < 8:
                for nm in self.keys:
                    if KEYMAP.get(nm) == (self.kcol, row):
                        return 0
            return 1
        return 1

    def cru_write(self, bit, v):
        if 18 <= bit <= 20:
            m = 1 << (bit - 18)
            self.kcol = (self.kcol | m) if v else (self.kcol & ~m)
        elif bit == 21:
            self.alpha = v

    # ------------------------------------------------------------ run
    def jump_taken(self, op):
        st = self.st
        k = (op >> 8) & 0xF
        L, A, E, C, O, P = (st & 0x8000) != 0, (st & 0x4000) != 0, (st & 0x2000) != 0, \
            (st & 0x1000) != 0, (st & 0x0800) != 0, (st & 0x0400) != 0
        if k == 0:
            return True
        if k == 1:
            return (not A) and (not E)
        if k == 2:
            return (not L) or E
        if k == 3:
            return E
        if k == 4:
            return L or E
        if k == 5:
            return A
        if k == 6:
            return not E
        if k == 7:
            return not C
        if k == 8:
            return C
        if k == 9:
            return not O
        if k == 10:
            return (not L) and (not E)
        if k == 11:
            return L and not E
        if k == 12:
            return P
        raise RuntimeError('bad jump %04X' % op)

    def step(self):
        pc = self.pc
        if self.breakpoints and pc in self.breakpoints:
            self.breakpoints[pc](self)
        op = self.rw(pc)
        self.pc = (pc + 2) & 0xFFFF
        self.instr += 1
        cyc = 22
        hi = op >> 12
        if hi >= 4:
            cyc += self._fmt1(op, hi)
        elif hi == 1:
            k = op >> 8
            if k <= 0x1C:
                if self.jump_taken(op):
                    d = op & 0xFF
                    if d & 0x80:
                        d -= 256
                    self.pc = (self.pc + 2 * d) & 0xFFFF
                    cyc += 4
            else:
                base = (self.rw(self.wp + 24) >> 1) & 0x7FFF
                d = op & 0xFF
                if d & 0x80:
                    d -= 256
                bit = (base + d) & 0x7FFF
                if k == 0x1D:
                    self.cru_write(bit, 1)
                elif k == 0x1E:
                    self.cru_write(bit, 0)
                else:
                    if self.cru_read(bit):
                        self.st |= 0x2000
                    else:
                        self.st &= ~0x2000
        elif hi == 0:
            cyc += self._misc(op)
        else:
            cyc += self._fmt3(op)
        self.cycles += cyc
        if self.cycles >= self.next_frame:
            self.next_frame += FRAME_CYCLES
            self.frame += 1
            self.vdp.status |= 0x80
            if self.frame_hook:
                self.frame_hook(self)

    # ---- format I
    def _fmt1(self, op, hi):
        byte = bool(hi & 1)
        code = hi >> 1
        ts, s = (op >> 4) & 3, op & 15
        td, d = (op >> 10) & 3, (op >> 6) & 15
        sa = self.ea(ts, s, byte)
        sv = self.rb(sa) if byte else self.rw(sa)
        da = self.ea(td, d, byte)
        extra = 6 * ((ts == 2) + (td == 2))
        mask = 0xFF if byte else 0xFFFF
        top = 0x80 if byte else 0x8000
        if code == 6:                                   # MOV(B)
            (self.wb if byte else self.ww)(da, sv)
            self.f_cmp0(sv, byte)
            return extra
        dv = self.rb(da) if byte else self.rw(da)
        if code == 4:                                   # C(B)
            st = self.st & ~0xE000
            if sv > dv:
                st |= 0x8000
            ss = sv - (mask + 1) if sv & top else sv
            ds = dv - (mask + 1) if dv & top else dv
            if ss > ds:
                st |= 0x4000
            if sv == dv:
                st |= 0x2000
            if byte:
                st = (st & ~0x0400) | (0x0400 if bin(sv).count('1') & 1 else 0)
            self.st = st
            return extra
        if code == 2:                                   # SZC
            r = dv & ~sv & mask
        elif code == 7:                                 # SOC
            r = dv | sv
        elif code == 5:                                 # A
            r = dv + sv
            c = r > mask
            ov = (~(sv ^ dv) & (sv ^ r) & top) != 0
            r &= mask
            (self.wb if byte else self.ww)(da, r)
            self.f_cmp0(r, byte)
            self.st = (self.st & ~0x1800) | (0x1000 if c else 0) | (0x0800 if ov else 0)
            return extra
        elif code == 3:                                 # S
            r = dv - sv
            c = dv >= sv
            ov = ((sv ^ dv) & (dv ^ r) & top) != 0
            r &= mask
            (self.wb if byte else self.ww)(da, r)
            self.f_cmp0(r, byte)
            self.st = (self.st & ~0x1800) | (0x1000 if c else 0) | (0x0800 if ov else 0)
            return extra
        else:
            raise RuntimeError('bad op %04X' % op)
        (self.wb if byte else self.ww)(da, r)
        self.f_cmp0(r, byte)
        return extra

    # ---- format III / CRU
    def _fmt3(self, op):
        k = op & 0xFC00
        ts, s = (op >> 4) & 3, op & 15
        d = (op >> 6) & 15
        if k in (0x3000, 0x3400):
            c = d if d else 16
            base = (self.rw(self.wp + 24) >> 1) & 0x7FFF
            byte = c <= 8
            a = self.ea(ts, s, byte)
            if k == 0x3000:                              # LDCR
                v = self.rb(a) if byte else self.rw(a)
                if byte and c <= 8:
                    self.f_cmp0(v, True)
                else:
                    self.f_cmp0(v)
                for i in range(c):
                    self.cru_write((base + i) & 0x7FFF, (v >> i) & 1)
            else:                                        # STCR
                v = 0
                for i in range(c):
                    v |= self.cru_read((base + i) & 0x7FFF) << i
                if byte:
                    self.wb(a, v)
                    self.f_cmp0(v, True)
                else:
                    self.ww(a, v)
                    self.f_cmp0(v)
            return 20 + 2 * c
        a = self.ea(ts, s, False)
        sv = self.rw(a)
        da = (self.wp + 2 * d) & 0xFFFF
        if k == 0x2000:                                  # COC
            dv = self.rw(da)
            self.st = (self.st & ~0x2000) | (0x2000 if (sv & dv) == sv else 0)
        elif k == 0x2400:                                # CZC
            dv = self.rw(da)
            self.st = (self.st & ~0x2000) | (0x2000 if (sv & dv) == 0 else 0)
        elif k == 0x2800:                                # XOR
            r = self.rw(da) ^ sv
            self.ww(da, r)
            self.f_cmp0(r)
        elif k == 0x3800:                                # MPY
            p = self.rw(da) * sv
            self.ww(da, p >> 16)
            self.ww(da + 2, p & 0xFFFF)
            return 40
        elif k == 0x3C00:                                # DIV
            hi_w = self.rw(da)
            if sv <= hi_w:
                self.st |= 0x0800
            else:
                self.st &= ~0x0800
                n = (hi_w << 16) | self.rw(da + 2)
                self.ww(da, n // sv)
                self.ww(da + 2, n % sv)
            return 80
        else:
            raise RuntimeError('unsupported op %04X at %04X' % (op, self.pc - 2))
        return 0

    # ---- single operand, shifts, immediates
    def _misc(self, op):
        hi8 = op >> 8
        if hi8 in (8, 9, 10, 11):                        # shifts
            c = (op >> 4) & 15
            r = op & 15
            ra = (self.wp + 2 * r) & 0xFFFF
            if c == 0:
                c = self.rw(self.wp) & 15
                if c == 0:
                    c = 16
            v = self.rw(ra)
            st = self.st & ~0x1800
            k = hi8 & 3
            if k == 0:                                   # SRA
                sign = v & 0x8000
                for _ in range(c):
                    st = (st & ~0x1000) | (0x1000 if v & 1 else 0)
                    v = (v >> 1) | sign
            elif k == 1:                                 # SRL
                for _ in range(c):
                    st = (st & ~0x1000) | (0x1000 if v & 1 else 0)
                    v >>= 1
            elif k == 2:                                 # SLA
                sign = v & 0x8000
                ov = False
                for _ in range(c):
                    st = (st & ~0x1000) | (0x1000 if v & 0x8000 else 0)
                    v = (v << 1) & 0xFFFF
                    if (v & 0x8000) != sign:
                        ov = True
                if ov:
                    st |= 0x0800
            else:                                        # SRC
                for _ in range(c):
                    lo = v & 1
                    v = (v >> 1) | (lo << 15)
                    st = (st & ~0x1000) | (0x1000 if lo else 0)
            self.st = st
            self.ww(ra, v)
            self.f_cmp0(v)
            return 12 + 2 * c
        k = op & 0xFFE0
        if 0x0200 <= op < 0x0400:
            r = op & 15
            ra = (self.wp + 2 * r) & 0xFFFF
            kk = op & 0xFFF0
            if kk in (0x0200, 0x0220, 0x0240, 0x0260, 0x0280, 0x02E0, 0x0300):
                imm = self.rw(self.pc)
                self.pc = (self.pc + 2) & 0xFFFF
            if kk == 0x0200:
                self.ww(ra, imm)
                self.f_cmp0(imm)
            elif kk == 0x0220:
                dv = self.rw(ra)
                r_ = dv + imm
                c = r_ > 0xFFFF
                ov = (~(imm ^ dv) & (imm ^ r_) & 0x8000) != 0
                r_ &= 0xFFFF
                self.ww(ra, r_)
                self.f_cmp0(r_)
                self.st = (self.st & ~0x1800) | (0x1000 if c else 0) | (0x0800 if ov else 0)
            elif kk == 0x0240:
                r_ = self.rw(ra) & imm
                self.ww(ra, r_)
                self.f_cmp0(r_)
            elif kk == 0x0260:
                r_ = self.rw(ra) | imm
                self.ww(ra, r_)
                self.f_cmp0(r_)
            elif kk == 0x0280:
                dv = self.rw(ra)
                st = self.st & ~0xE000
                if dv > imm:
                    st |= 0x8000
                sd = dv - 65536 if dv & 0x8000 else dv
                si = imm - 65536 if imm & 0x8000 else imm
                if sd > si:
                    st |= 0x4000
                if dv == imm:
                    st |= 0x2000
                self.st = st
            elif kk == 0x02A0:
                self.ww(ra, self.wp)
            elif kk == 0x02C0:
                self.ww(ra, self.st)
            elif kk == 0x02E0:
                self.wp = imm
            elif kk == 0x0300:
                self.st = (self.st & ~15) | (imm & 15)
            elif op == 0x0380:                           # RTWP
                self.st = self.rw(self.wp + 30)
                self.pc = self.rw(self.wp + 28)
                self.wp = self.rw(self.wp + 26)
            else:
                raise RuntimeError('unsupported %04X at %04X' % (op, self.pc - 2))
            return 6
        if 0x0400 <= op < 0x0800:
            kk = op & 0xFFC0
            ts, s = (op >> 4) & 3, op & 15
            if kk in (0x0400,):                          # BLWP
                a = self.ea(ts, s, False)
                if a == 0:
                    raise Quit('BLWP @0 (console reset / QUIT)')
                nwp, npc = self.rw(a), self.rw(a + 2)
                self.ww(nwp + 26, self.wp)
                self.ww(nwp + 28, self.pc)
                self.ww(nwp + 30, self.st)
                self.wp, self.pc = nwp, npc
                return 20
            byte = kk == 0x06C0 and False
            a = self.ea(ts, s, False)
            if kk == 0x0440:                             # B
                self.pc = a
            elif kk == 0x0680:                           # BL
                self.ww(self.wp + 22, self.pc)
                self.pc = a
            elif kk == 0x04C0:
                self.ww(a, 0)
            elif kk == 0x0700:
                self.ww(a, 0xFFFF)
            elif kk == 0x06C0:                           # SWPB
                v = self.rw(a)
                self.ww(a, ((v & 0xFF) << 8) | (v >> 8))
            elif kk == 0x0540:                           # INV
                v = ~self.rw(a) & 0xFFFF
                self.ww(a, v)
                self.f_cmp0(v)
            elif kk == 0x0500:                           # NEG
                dv = self.rw(a)
                v = (-dv) & 0xFFFF
                self.ww(a, v)
                self.f_cmp0(v)
                self.st = (self.st & ~0x1800) | (0x0800 if dv == 0x8000 else 0) | (0x1000 if dv == 0 else 0)
            elif kk == 0x0740:                           # ABS
                dv = self.rw(a)
                v = (-dv) & 0xFFFF if dv & 0x8000 else dv
                self.ww(a, v)
                self.f_cmp0(dv)
                self.st = (self.st & ~0x1800) | (0x0800 if dv == 0x8000 else 0)
                self.ww(a, v)
            elif kk in (0x0580, 0x05C0, 0x0600, 0x0640):
                dv = self.rw(a)
                if kk in (0x0580, 0x05C0):
                    n = 1 if kk == 0x0580 else 2
                    r = dv + n
                    c = r > 0xFFFF
                    ov = (dv & 0x8000) == 0 and (r & 0x8000) != 0
                else:
                    n = 1 if kk == 0x0600 else 2
                    r = dv - n
                    c = dv >= n
                    ov = (dv & 0x8000) != 0 and (r & 0x8000) == 0
                r &= 0xFFFF
                self.ww(a, r)
                self.f_cmp0(r)
                self.st = (self.st & ~0x1800) | (0x1000 if c else 0) | (0x0800 if ov else 0)
            elif kk == 0x0480:                           # X
                raise RuntimeError('X not supported')
            else:
                raise RuntimeError('unsupported %04X at %04X' % (op, self.pc - 2))
            return 4
        raise RuntimeError('unsupported opcode %04X at %04X' % (op, self.pc - 2))

    # ------------------------------------------------------------ helpers
    def run_frames(self, n):
        target = self.frame + n
        while self.frame < target:
            self.step()

    def run_until(self, addr, limit=2_000_000):
        for _ in range(limit):
            if self.pc == addr:
                return
            self.step()
        raise RuntimeError('run_until: limit hit, pc=%04X' % self.pc)

    def call(self, addr, **regs):
        """BL-style call to addr; registers given as r0=..; returns after RT."""
        sentinel = 0x7FFE
        for k, v in regs.items():
            self.ww(self.wp + 2 * int(k[1:]), v)
        self.ww(self.wp + 22, sentinel)
        self.pc = addr
        self.run_until(sentinel)

    def reg(self, n):
        return self.rw(self.wp + 2 * n)

    def start(self, entry, wp=0x8300):
        self.pc = entry
        self.wp = wp


def save_png(img, path, scale=3):
    from PIL import Image
    im = Image.fromarray(img)
    im = im.resize((img.shape[1] * scale, img.shape[0] * scale), Image.NEAREST)
    im.save(path)
