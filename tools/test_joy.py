import sys; sys.path.insert(0,'tools')
import ti99
rom=open('out/yahtzee99.bin','rb').read()
S={l.split()[0]:int(l.split()[1],16) for l in open('out/symbols.txt') if len(l.split())==2}
m=ti99.TI99(rom); m.start(S['START'])
def press(*ks,hold=4,after=8):
    m.keys=set(ks); m.run_frames(hold); m.keys=set(); m.run_frames(after)
def shot(n):
    img,bd=m.vdp.render(); ti99.save_png(img,'out/j_%s.png'%n,2)
curs=lambda: m.rw(S['CURS']); rolls=lambda: m.rw(S['ROLLS']); hold=lambda: m.rw(S['HOLDM'])
m.run_frames(60); press('J1FIRE',after=40); press('1',after=40); press('1',after=40)
print('start curs',curs(),'rolls',rolls())
# before first roll: cycle down: should never reach dice
seq=[]
for i in range(16): press('J1DOWN'); seq.append(curs())
print('no-roll cycle',seq)
press('J1UP'); 
while curs()!=0: press('J1DOWN')
press('J1FIRE',after=120); print('rolled: rolls',rolls(),'curs',curs())
seq=[]
for i in range(16): press('J1DOWN'); seq.append(curs())
print('down cycle',seq)
# go to dice
while curs()<14: press('J1DOWN')
shot('dice0'); print('on dice',curs())
press('J1RIGHT'); press('J1RIGHT'); print('after 2 right',curs())
press('J1FIRE'); print('hold mask',bin(hold())); shot('held2')
press('J1LEFT'); press('J1LEFT'); press('J1LEFT'); print('after 3 left (wrap)',curs())
press('J1FIRE'); print('hold mask',bin(hold())); shot('held3')
press('J1UP'); print('up from dice ->',curs())
press('J1DOWN'); print('down ->',curs())
while curs()<14: press('J1DOWN')
press('J1DOWN'); print('down from dice ->',curs())
while curs()<14: press('J1DOWN')
press('J1UP'); print('up from dice ->',curs())
# roll again, then 3rd roll, ensure dice skipped
while curs()!=0: press('J1DOWN')
press('J1FIRE',after=120); print('rolls',rolls())
while curs()!=0: press('J1DOWN')
press('J1FIRE',after=120); print('rolls',rolls(),'curs',curs())
seq=[]
for i in range(16): press('J1DOWN'); seq.append(curs())
print('3 rolls cycle',seq)
print('unmapped',m.unmapped,'bank',m.bank)
