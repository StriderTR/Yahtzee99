import sys; sys.path.insert(0,'tools'); pass
import ti99, random
from ai_sim import score
rom=open('out/yahtzee99.bin','rb').read()
S={l.split()[0]:int(l.split()[1],16) for l in open('out/symbols.txt') if len(l.split())==2}
m=ti99.TI99(rom); m.start(S['START']); m.run_frames(5)
def ask(dice,openb,rolls):
    for i in range(13): m.wb(S['SCORES']+13+i, 0xFF if i in openb else 0)
    for i,d in enumerate(dice): m.ww(S['DICE']+2*i,d)
    m.ww(S['ROLLS'],rolls); m.ww(S['RNG'],random.randint(1,65535))
    m.ww(0x6004,0); m.ww(m.wp+20,0x8338); m.call(0x6040); mask=m.reg(1); box=m.reg(0); m.ww(0x6000,0)
    return box,mask
rng=random.Random(11); n=int(sys.argv[1]); tot=[]
for g in range(n):
    openb=list(range(13)); t=0; up=0
    for rnd in range(13):
        d=[rng.randint(1,6) for _ in range(5)]
        for rolls in (1,2):
            box,mask=ask(d,openb,rolls)
            if mask==31: break
            d=[x if mask>>i&1 else rng.randint(1,6) for i,x in enumerate(d)]
        box,mask=ask(d,openb,3)
        openb.remove(box); s=score(box,d); t+=s
        if box<6: up+=s
    t+=35 if up>=63 else 0
    tot.append(t); print(g,t,flush=True)
print('avg',sum(tot)/len(tot))
