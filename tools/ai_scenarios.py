import sys; sys.path.insert(0,'tools')
import ti99, random
rom=open('out/yahtzee99.bin','rb').read()
S={l.split()[0]:int(l.split()[1],16) for l in open('out/symbols.txt') if len(l.split())==2}
m=ti99.TI99(rom); m.start(S['START'])
m.run_frames(5)
def ask(dice,openb,rolls):
    for i in range(13):
        m.wb(S['SCORES']+13+i, 0xFF if i in openb else 0)
    for i,d in enumerate(dice): m.ww(S['DICE']+2*i,d)
    m.ww(S['ROLLS'],rolls); m.ww(S['RNG'],random.randint(1,65535))
    m.ww(0x6004,0)   # select bank 2
    m.ww(m.wp+20,m.rw(0x8334) if False else 0x8338)
    m.call(0x6040)
    mask=m.reg(1); box=m.reg(0)
    m.ww(0x6000,0)
    return box,mask
names=['1s','2s','3s','4s','5s','6s','3K','4K','FH','SS','LS','YZ','CH']
for dice,openb,rolls in [([4,4,4,4,2],[11,12],1),([6,6,6,6,1],[11,7],2),([6,6,6,6,1],[11],1),([3,3,3,3,5],[2,11],2),([1,2,3,4,6],list(range(13)),1),([1,2,3,4,6],[9,10,5],1),([2,2,5,5,6],[8,0,5],1),([6,6,6,6,6],[11,12],1)]:
    box,mask=ask(dice,openb,rolls)
    held=[d for i,d in enumerate(dice) if mask>>i&1]
    print(dice,'open',[names[i] for i in openb],'roll',rolls,'->','hold',held if mask!=31 else 'SCORE', names[box])
