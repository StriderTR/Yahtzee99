import sys, itertools; sys.path.insert(0,'tools')
import ti99
rom=open('out/yahtzee99.bin','rb').read()
S={l.split()[0]:int(l.split()[1],16) for l in open('out/symbols.txt') if len(l.split())==2}
m=ti99.TI99(rom); m.start(S['START'])
m.run_frames(60)
def ref(d):
    c=[d.count(i) for i in range(1,7)]
    s=sum(d); r=[]
    for i in range(6): r.append(c[i]*(i+1))
    r.append(s if max(c)>=3 else 0)
    r.append(s if max(c)>=4 else 0)
    r.append(25 if sorted(c)[-2:]==[2,3] else 0)
    st=set(d)
    r.append(30 if any(set(range(a,a+4))<=st for a in (1,2,3)) else 0)
    r.append(40 if st in ({1,2,3,4,5},{2,3,4,5,6}) else 0)
    r.append(50 if max(c)==5 else 0)
    r.append(s)
    return r
# make sure no yahtzee box is filled -> joker off
for i in range(26): m.mem  # no-op
bad=0; n=0
for d in itertools.product(range(1,7),repeat=5):
    for i,v in enumerate(d): m.ww(S['DICE']+2*i,v)
    for i in range(26): m.wb(0x8000+(S['SCORES']&0xFF)+i,0xFF)
    m.call(S['CALCCNT'])
    got=[]
    for cat in range(13):
        m.call(S['SCOREOF'],r0=cat)
        got.append(m.reg(0))
    n+=1
    if got!=ref(list(d)):
        bad+=1
        if bad<5: print('MISMATCH',d,got,ref(list(d)))
print('checked',n,'rolls x 13 categories; mismatches:',bad)
