#!/usr/bin/env python3
"""
tias.py - small two-pass TMS9900 assembler (xas99-compatible subset).

Supported directives: AORG EQU DATA BYTE TEXT BSS EVEN COPY END DEF REF IDT
Operands: Rn  *Rn  *Rn+  @expr  @expr(Rn)  expr
Expressions: numbers (>HEX, decimal, :BIN), 'c', symbols, $, + - * / & | ^ ~ << >> ( )

Usage: tias.py source.asm -o out.bin [-l listing.txt] [-s symbols.txt] [--base 6000] [--size 8192]
"""
import sys, re, os, argparse

# ---------------------------------------------------------------- opcodes
FMT1 = {'SZC': 0x4000, 'SZCB': 0x5000, 'S': 0x6000, 'SB': 0x7000, 'C': 0x8000,
        'CB': 0x9000, 'A': 0xA000, 'AB': 0xB000, 'MOV': 0xC000, 'MOVB': 0xD000,
        'SOC': 0xE000, 'SOCB': 0xF000}
FMT3 = {'COC': 0x2000, 'CZC': 0x2400, 'XOR': 0x2800, 'MPY': 0x3800, 'DIV': 0x3C00}
FMT_CRU = {'LDCR': 0x3000, 'STCR': 0x3400}
FMT_SHIFT = {'SRA': 0x0800, 'SRL': 0x0900, 'SLA': 0x0A00, 'SRC': 0x0B00}
FMT_ONE = {'BLWP': 0x0400, 'B': 0x0440, 'X': 0x0480, 'CLR': 0x04C0, 'NEG': 0x0500,
           'INV': 0x0540, 'INC': 0x0580, 'INCT': 0x05C0, 'DEC': 0x0600, 'DECT': 0x0640,
           'BL': 0x0680, 'SWPB': 0x06C0, 'SETO': 0x0700, 'ABS': 0x0740}
FMT_IMM = {'LI': 0x0200, 'AI': 0x0220, 'ANDI': 0x0240, 'ORI': 0x0260, 'CI': 0x0280}
FMT_REGONLY = {'STWP': 0x02A0, 'STST': 0x02C0}
FMT_IMMONLY = {'LWPI': 0x02E0, 'LIMI': 0x0300}
FMT_NONE = {'IDLE': 0x0340, 'RSET': 0x0360, 'RTWP': 0x0380, 'CKON': 0x03A0,
            'CKOF': 0x03C0, 'LREX': 0x03E0}
JUMPS = {'JMP': 0x1000, 'JLT': 0x1100, 'JLE': 0x1200, 'JEQ': 0x1300, 'JHE': 0x1400,
         'JGT': 0x1500, 'JNE': 0x1600, 'JNC': 0x1700, 'JOC': 0x1800, 'JNO': 0x1900,
         'JL': 0x1A00, 'JH': 0x1B00, 'JOP': 0x1C00}
CRUBIT = {'SBO': 0x1D00, 'SBZ': 0x1E00, 'TB': 0x1F00}
PSEUDO = {'NOP': (0x1000, None), 'RT': (0x045B, None)}   # JMP $+2, B *R11


class AsmError(Exception):
    pass


def split_args(s):
    out, cur, depth, q = [], '', 0, False
    for ch in s:
        if ch == "'":
            q = not q
        if not q:
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
            elif ch == ',' and depth == 0:
                out.append(cur.strip())
                cur = ''
                continue
        cur += ch
    if cur.strip() != '':
        out.append(cur.strip())
    return out


class Asm:
    def __init__(self):
        self.sym = {}
        self.segs = {}        # org -> bytearray
        self.listing = []
        self.errors = []

    # ------------------------------------------------------------ expression
    def ev(self, expr, loc, final):
        toks = re.findall(r"'(?:[^']|'')'|>[0-9A-Fa-f]+|:[01]+|[0-9]+|\$|[A-Za-z_@#][A-Za-z0-9_@#.]*|<<|>>|[-+*/&|^~()]", expr)
        pos = [0]

        def peek():
            return toks[pos[0]] if pos[0] < len(toks) else None

        def nxt():
            t = peek()
            pos[0] += 1
            return t

        def prim():
            t = nxt()
            if t is None:
                raise AsmError('bad expression: ' + expr)
            if t == '(':
                v = orx()
                if nxt() != ')':
                    raise AsmError('missing ) in ' + expr)
                return v
            if t == '-':
                return -prim()
            if t == '+':
                return prim()
            if t == '~':
                return ~prim()
            if t == '$':
                return loc
            if t[0] == '>':
                return int(t[1:], 16)
            if t[0] == ':':
                return int(t[1:], 2)
            if t[0].isdigit():
                return int(t)
            if t[0] == "'":
                return ord(t[1:-1].replace("''", "'"))
            if t in self.sym:
                return self.sym[t]
            if final:
                raise AsmError('undefined symbol: ' + t)
            return 0

        def mul():
            v = prim()
            while peek() in ('*', '/'):
                o = nxt()
                r = prim()
                v = v * r if o == '*' else (v // r if r else 0)
            return v

        def add():
            v = mul()
            while peek() in ('+', '-'):
                o = nxt()
                r = mul()
                v = v + r if o == '+' else v - r
            return v

        def shf():
            v = add()
            while peek() in ('<<', '>>'):
                o = nxt()
                r = add()
                v = v << r if o == '<<' else v >> r
            return v

        def andx():
            v = shf()
            while peek() == '&':
                nxt()
                v &= shf()
            return v

        def xorx():
            v = andx()
            while peek() == '^':
                nxt()
                v ^= andx()
            return v

        def orx():
            v = xorx()
            while peek() == '|':
                nxt()
                v |= xorx()
            return v

        v = orx()
        if peek() is not None:
            raise AsmError('trailing junk in expression: ' + expr)
        return v

    # ------------------------------------------------------------ operands
    def operand(self, text, loc, final, wordop=True):
        """returns (mode_bits, reg, extra_word_or_None)"""
        t = text.strip()
        m = re.fullmatch(r'[Rr](\d+)', t)
        if m and int(m.group(1)) < 16:
            return 0, int(m.group(1)), None
        m = re.fullmatch(r'\*[Rr](\d+)(\+?)', t)
        if m:
            return (3 if m.group(2) else 1), int(m.group(1)), None
        if t.startswith('@'):
            m = re.fullmatch(r'@(.*)\([Rr](\d+)\)', t)
            if m:
                r = int(m.group(2))
                if r == 0:
                    raise AsmError('cannot index with R0: ' + t)
                return 2, r, self.ev(m.group(1), loc, final) & 0xFFFF
            return 2, 0, self.ev(t[1:], loc, final) & 0xFFFF
        raise AsmError('bad operand: ' + t)

    # ------------------------------------------------------------ passes
    def lines_of(self, path):
        with open(path) as f:
            for n, line in enumerate(f, 1):
                yield path, n, line.rstrip('\n')

    def parse_line(self, line):
        if not line.strip() or line[0] == '*':
            return None, None, ''
        # strip comments (not inside quotes)
        out, q = '', False
        for ch in line:
            if ch == "'":
                q = not q
            if ch == ';' and not q:
                break
            out += ch
        line = out
        label = None
        if line and not line[0].isspace():
            m = re.match(r'([A-Za-z_@#][A-Za-z0-9_@#.]*):?', line)
            if not m:
                raise AsmError('bad label')
            label = m.group(1)
            line = line[m.end():]
        line = line.strip()
        if not line:
            return label, None, ''
        parts = line.split(None, 1)
        op = parts[0].upper()
        args = parts[1].strip() if len(parts) > 1 else ''
        # operands end at the first unquoted blank; anything after is a comment
        q = False
        for i, ch in enumerate(args):
            if ch == "'":
                q = not q
            elif ch.isspace() and not q:
                args = args[:i]
                break
        return label, op, args

    def run(self, path, base_default=0):
        self.path = path
        for final in (False, True):
            self.cur = base_default
            self.org = base_default
            self.segs = {}
            self.listing = []
            self.errors = []
            self.cur_seg = None
            self._pass(path, final)
            if self.errors and not final:
                break
        return not self.errors

    def emit(self, loc, data):
        # data: bytes to place at loc
        if self.cur_seg is None or self.cur_seg_end != loc:
            self.cur_seg = bytearray()
            self.segs[loc] = self.cur_seg
            self.cur_seg_start = loc
        self.cur_seg.extend(data)
        self.cur_seg_end = loc + len(data)

    def _pass(self, path, final):
        self.cur_seg = None
        self.cur_seg_end = None
        self.loc = 0
        self.ended = False
        self._file(path, final)

    def align(self, final):
        if self.loc & 1:
            if final:
                self.emit(self.loc, b'\x00')
            self.loc += 1

    def _file(self, path, final):
        for src, n, line in self.lines_of(path):
            if self.ended:
                return
            try:
                label, op, args = self.parse_line(line)
                self._stmt(label, op, args, final, src, n)
            except AsmError as e:
                self.errors.append('%s:%d: %s\n    %s' % (os.path.basename(src), n, e, line.strip()))
            except RecursionError:
                raise

    def _stmt(self, label, op, args, final, src, n):
        if op in ('DATA', 'EVEN') or (op in FMT1 or op in FMT3 or op in FMT_CRU or op in FMT_SHIFT
                                    or op in FMT_ONE or op in FMT_IMM or op in FMT_REGONLY
                                    or op in FMT_IMMONLY or op in FMT_NONE or op in JUMPS
                                    or op in CRUBIT or op in PSEUDO):
            self.align(final)
        if label:
            if op == 'EQU':
                self.sym[label] = self.ev(args, self.loc, final)
                return
            if not final:
                if label in self.sym and self.sym.get('__def_' + label):
                    raise AsmError('duplicate label ' + label)
                self.sym['__def_' + label] = 1
            self.sym[label] = self.loc
        if op is None:
            return
        loc0 = self.loc
        data = self.assemble(op, args, final)
        if data:
            if final:
                self.emit(loc0, data)
                self.listing.append('%04X  %-18s %s %s' % (loc0, data[:8].hex().upper() +
                                                           ('..' if len(data) > 8 else ''), op, args))
            self.loc = loc0 + len(data)

    def assemble(self, op, a, final):
        L = self.loc
        ev = lambda e: self.ev(e, L, final)
        if op == 'AORG':
            self.loc = ev(a)
            return None
        if op in ('END', 'DEF', 'REF', 'IDT', 'LIST', 'UNL', 'PAGE', 'TITL', 'RORG', 'SREF'):
            if op == 'END':
                self.ended = True
            return None
        if op == 'EVEN':
            return None
        if op == 'COPY':
            fn = a.strip().strip('"\'')
            fn = os.path.join(os.path.dirname(self.path), fn)
            self._file(fn, final) if True else None
            return None
        if op == 'BSS':
            k = ev(a)
            return bytes(k)
        if op == 'DATA':
            out = bytearray()
            for e in split_args(a):
                v = ev(e) & 0xFFFF
                out += bytes((v >> 8, v & 0xFF))
            return bytes(out)
        if op == 'BYTE':
            out = bytearray()
            for e in split_args(a):
                out.append(ev(e) & 0xFF)
            return bytes(out)
        if op == 'TEXT':
            m = re.fullmatch(r"'((?:[^']|'')*)'", a.strip())
            if not m:
                raise AsmError('TEXT needs quoted string')
            return m.group(1).replace("''", "'").encode('latin-1')
        args = split_args(a)

        def need(k):
            if len(args) != k:
                raise AsmError('%s needs %d operand(s)' % (op, k))

        def w(*words):
            out = bytearray()
            for x in words:
                out += bytes(((x >> 8) & 0xFF, x & 0xFF))
            return bytes(out)

        if op in FMT_NONE:
            return w(FMT_NONE[op])
        if op in PSEUDO:
            if op == 'NOP':
                return w(0x1000)
            return w(0x045B)
        if op in JUMPS:
            need(1)
            tgt = ev(args[0])
            d = (tgt - (L + 2))
            if final:
                if d & 1:
                    raise AsmError('jump target odd')
                d //= 2
                if d < -128 or d > 127:
                    raise AsmError('jump out of range (%d words)' % d)
            else:
                d = 0
            return w(JUMPS[op] | (d & 0xFF))
        if op in CRUBIT:
            need(1)
            d = ev(args[0])
            return w(CRUBIT[op] | (d & 0xFF))
        if op in FMT1:
            need(2)
            ts, s, se = self.operand(args[0], L, final)
            td, d, de = self.operand(args[1], L, final)
            words = [FMT1[op] | (td << 10) | (d << 6) | (ts << 4) | s]
            if se is not None:
                words.append(se)
            if de is not None:
                words.append(de)
            return w(*words)
        if op in FMT3:
            need(2)
            ts, s, se = self.operand(args[0], L, final)
            d = self.regnum(args[1])
            words = [FMT3[op] | (d << 6) | (ts << 4) | s]
            if se is not None:
                words.append(se)
            return w(*words)
        if op in FMT_CRU:
            need(2)
            ts, s, se = self.operand(args[0], L, final)
            c = ev(args[1])
            if not 0 <= c <= 16:
                raise AsmError('bad CRU count')
            words = [FMT_CRU[op] | ((c & 15) << 6) | (ts << 4) | s]
            if se is not None:
                words.append(se)
            return w(*words)
        if op in FMT_SHIFT:
            need(2)
            r = self.regnum(args[0])
            c = ev(args[1])
            if not 0 <= c <= 15:
                raise AsmError('bad shift count')
            return w(FMT_SHIFT[op] | (c << 4) | r)
        if op in FMT_ONE:
            need(1)
            ts, s, se = self.operand(args[0], L, final)
            words = [FMT_ONE[op] | (ts << 4) | s]
            if se is not None:
                words.append(se)
            return w(*words)
        if op in FMT_IMM:
            need(2)
            r = self.regnum(args[0])
            v = ev(args[1]) & 0xFFFF
            return w(FMT_IMM[op] | r, v)
        if op in FMT_REGONLY:
            need(1)
            return w(FMT_REGONLY[op] | self.regnum(args[0]))
        if op in FMT_IMMONLY:
            need(1)
            return w(FMT_IMMONLY[op], ev(args[0]) & 0xFFFF)
        if op == 'XOP':
            need(2)
            ts, s, se = self.operand(args[0], L, final)
            words = [0x2C00 | ((ev(args[1]) & 15) << 6) | (ts << 4) | s]
            if se is not None:
                words.append(se)
            return w(*words)
        raise AsmError('unknown opcode ' + op)

    def regnum(self, t):
        m = re.fullmatch(r'[Rr](\d+)', t.strip())
        if not m or int(m.group(1)) > 15:
            raise AsmError('register expected: ' + t)
        return int(m.group(1))


def build_image(asm, base, size, fill=0xFF):
    img = bytearray([fill] * size)
    for org, seg in asm.segs.items():
        if org < base or org + len(seg) > base + size:
            raise AsmError('segment %04X-%04X outside image %04X-%04X' %
                           (org, org + len(seg) - 1, base, base + size - 1))
        img[org - base: org - base + len(seg)] = seg
    return bytes(img)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('-o', '--out')
    ap.add_argument('-l', '--listing')
    ap.add_argument('-s', '--symbols')
    ap.add_argument('--base', default='6000')
    ap.add_argument('--size', type=int, default=8192)
    o = ap.parse_args()
    a = Asm()
    ok = a.run(o.src)
    if not ok:
        print('\n'.join(a.errors[:40]), file=sys.stderr)
        print('%d error(s)' % len(a.errors), file=sys.stderr)
        sys.exit(1)
    end = max((org + len(s) for org, s in a.segs.items()), default=0)
    start = min(a.segs) if a.segs else 0
    print('assembled %04X-%04X (%d bytes used)' % (start, end - 1, end - start))
    if o.listing:
        open(o.listing, 'w').write('\n'.join(a.listing) + '\n')
    if o.symbols:
        with open(o.symbols, 'w') as f:
            for k, v in sorted(a.sym.items(), key=lambda kv: kv[1]):
                if not k.startswith('__def_'):
                    f.write('%-14s %04X\n' % (k, v & 0xFFFF))
    if o.out:
        base = int(o.base, 16)
        try:
            open(o.out, 'wb').write(build_image(a, base, o.size))
        except AsmError as e:
            print('ERROR: %s' % e, file=sys.stderr)
            sys.exit(2)


if __name__ == '__main__':
    main()
