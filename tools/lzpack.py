"""
lzpack - tiny LZ format decoded straight into VRAM (matches are copied by reading VRAM back)
  0x00            end
  0x01..0x3F      literal run of n bytes follow
  0x40..0x7F      run: next byte repeated (c-0x40+3) times   (3..66)
  0x80..0xFF      match: len=((c>>4)&7)+3 (3..10), offset=((c&15)<<8 | next)+1 (1..4096)
"""
def pack(data):
    data = bytes(data); n = len(data)
    INF = 10 ** 9
    # best[i] = (cost, kind, a, b) to encode data[i:]
    best = [None] * (n + 1)
    best[n] = (1, None)        # end marker
    # precompute run lengths
    runlen = [1] * (n + 1)
    for i in range(n - 2, -1, -1):
        if data[i] == data[i + 1]:
            runlen[i] = runlen[i + 1] + 1
    for i in range(n - 1, -1, -1):
        cands = []
        # literal of k bytes (cost 1 + k) -> handled by extending: try k up to 63
        for k in range(1, min(63, n - i) + 1):
            cands.append((1 + k + best[i + k][0], 'L', k, 0))
        # run
        r = runlen[i]
        if r >= 3:
            for k in {min(r, 66), 3}:
                if k >= 3:
                    cands.append((2 + best[i + k][0], 'R', k, 0))
        # match
        lo = max(0, i - 4096)
        bl, bo = 0, 0
        for j in range(i - 1, lo - 1, -1):
            l = 0
            while l < 10 and i + l < n and data[j + l] == data[i + l]:
                l += 1
            if l > bl:
                bl, bo = l, i - j
                if l == 10:
                    break
        if bl >= 3:
            for k in range(3, bl + 1):
                cands.append((2 + best[i + k][0], 'M', k, bo))
        best[i] = min(cands, key=lambda c: c[0])
    out = bytearray(); i = 0
    while i < n:
        cost, kind, a, b = best[i]
        if kind == 'L':
            out.append(a); out += data[i:i + a]; i += a
        elif kind == 'R':
            out.append(0x40 + a - 3); out.append(data[i]); i += a
        else:
            off = b - 1
            out.append(0x80 | ((a - 3) << 4) | (off >> 8)); out.append(off & 0xFF); i += a
    out.append(0)
    return bytes(out)


def unpack(blob):
    out = bytearray(); i = 0
    while True:
        c = blob[i]; i += 1
        if c == 0:
            return bytes(out)
        if c < 0x40:
            out += blob[i:i + c]; i += c
        elif c < 0x80:
            out += bytes([blob[i]]) * (c - 0x40 + 3); i += 1
        else:
            ln = ((c >> 4) & 7) + 3
            off = (((c & 15) << 8) | blob[i]) + 1; i += 1
            for _ in range(ln):
                out.append(out[-off])
