import sys; sys.path.insert(0,'tools')
import ti99
rom=open('out/yahtzee99.bin','rb').read()
S={l.split()[0]:int(l.split()[1],16) for l in open('out/symbols.txt') if len(l.split())==2}
m=ti99.TI99(rom); m.start(S['START'])
def press(k,hold=3,after=6):
    m.keys={k}; m.run_frames(hold); m.keys=set(); m.run_frames(after)
def shot(n):
    img,bd=m.vdp.render(); ti99.save_png(img,'out/vs_%s.png'%n,2)
m.run_frames(60); press('J1FIRE',after=40); press('1',after=40)
shot('menu3'); press('J1DOWN',after=10); shot('menu3b'); press('J1FIRE',after=40)
print('nplay',m.rw(S['NPLAY']),'mode',m.rw(S['MODE']))
sc=lambda p:[m.rb(S['SCORES']+13*p+i) if hasattr(m,'rb') else -1 for i in range(13)]
log=[]
last=None
for it in range(4000):
    if m.rw(S['SCRN'])==3: break
    cp=m.rw(S['CURP']); ps=m.rw(S['PSTATE']); rd=m.rw(S['ROUND'])
    if cp==0 and ps==0 and m.rw(S['DONE'])==0:
        press('ENTER',after=100); press('J1DOWN',after=4); press('ENTER',after=70)
    else:
        m.run_frames(20)
    if it in (60,):  shot('mid')
    key=(rd,cp)
    if key!=last: last=key
print('stopped at it',it,'frame',m.frame,'round',m.rw(S['ROUND']),'pc=%04X'%m.pc,'unmapped',m.unmapped)
for i in range(60):
    if m.rw(S['SCRN'])==3: break
    m.run_frames(10)
m.run_frames(120); shot('gameover')
print('P1',sc(0)); print('COM',sc(1))
