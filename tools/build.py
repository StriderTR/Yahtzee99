#!/usr/bin/env python3
"""Build YAHTZEE 99: assets -> bank 1 -> bank 0 -> combined 32K image."""
import subprocess, sys, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def run(*a):
    r = subprocess.run([sys.executable] + list(a), cwd=R)
    if r.returncode: sys.exit(r.returncode)
run('tools/mkassets.py')
run('tools/tias.py', 'src/yahtzee.asm', '-o', 'out/yahtzee99c.bin', '-l', 'out/listing.txt', '-s', 'out/symbols.txt')
_st = [l.split() for l in open(os.path.join(R, 'out/symbols.txt'))]
open(os.path.join(R, 'src/b0start.inc'), 'w').write('START  EQU  >%s\n' % [t[1] for t in _st if len(t) == 2 and t[0] == 'START'][0])
run('tools/tias.py', 'src/bank1.asm', '-o', 'out/yahtzee99d.bin', '-l', 'out/listing1.txt', '-s', 'out/symbols1.txt')
run('tools/tias.py', 'src/bank2.asm', '-o', 'out/yahtzee99e.bin', '-l', 'out/listing2.txt', '-s', 'out/symbols2.txt')
run('tools/tias.py', 'src/bank3.asm', '-o', 'out/yahtzee99f.bin', '-l', 'out/listing3.txt')
sym = {}
for l in open(os.path.join(R, 'out/symbols.txt')):
    t = l.split()
    if len(t) == 2:
        try: sym[t[0]] = int(t[1], 16)
        except ValueError: pass
assert sym['CODEEND'] <= 0x7FCC, 'bank 0 overflow: code ends at %04X' % sym['CODEEND']
print('bank 0 code ends at >%04X (%d bytes free)' % (sym['CODEEND'], 0x7FCC - sym['CODEEND']))
s1 = {}
for l in open(os.path.join(R, 'out/symbols1.txt')):
    t = l.split()
    if len(t) == 2:
        try: s1[t[0]] = int(t[1], 16)
        except ValueError: pass
assert all(s1[k] == sym[k] for k in ('SNDT1', 'HLPD', 'BCV', 'BMV')), 'bank 1 entry points moved'
assert s1['SNDEND'] <= sym['HLPD'] and s1['HDX'] < sym['BCV'], 'bank 1 code overlap'
s2 = {}
for l in open(os.path.join(R, 'out/symbols2.txt')):
    t = l.split()
    if len(t) == 2:
        try: s2[t[0]] = int(t[1], 16)
        except ValueError: pass
assert s2['CPAI'] == sym['CPAI'], 'bank 2 entry point moved'
print('bank 2 AI code ends at >%04X' % (s2['RAND'] + 24))
r = lambda n: open(os.path.join(R, 'out/yahtzee99%s.bin' % n), 'rb').read()
img = r('c') + r('d') + r('e') + r('f')
open(os.path.join(R, 'out/yahtzee99.bin'), 'wb').write(img)
print('wrote out/yahtzee99.bin (%d bytes)' % len(img))
