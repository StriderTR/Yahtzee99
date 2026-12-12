import sys; sys.path.insert(0,'tools')
import ti99
rom=open('out/yahtzee99.bin','rb').read()
syms={l.split()[0]:int(l.split()[1],16) for l in open('out/symbols.txt') if len(l.split())==2}
m=ti99.TI99(rom); m.start(syms['START'])
def shot(n):
    img,bd=m.vdp.render(); ti99.save_png(img,'out/shot_%s.png'%n,2)
def press(k,hold=4,after=8):
    m.keys={k}; m.run_frames(hold); m.keys=set(); m.run_frames(after)
m.run_frames(60)
press('J1FIRE',after=40); shot('menu1')
press('2',after=30); shot('menu2')
press('1',after=40); press('1',after=40); shot('game0')
press('ENTER',hold=3,after=10); shot('tumble')
m.run_frames(90); shot('rolled')
press('1'); press('3'); m.run_frames(10); shot('held')
press('ENTER',hold=3,after=100); shot('rolled2')
for i in range(3): press('X')
shot('cursor')
print('pc=%04X unmapped=%d frame=%d'%(m.pc,m.unmapped,m.frame))
