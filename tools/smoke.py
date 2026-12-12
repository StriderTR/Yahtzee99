import sys; sys.path.insert(0,'tools')
import ti99
rom=open('out/yahtzee99.bin','rb').read()
syms={l.split()[0]:int(l.split()[1],16) for l in open('out/symbols.txt') if len(l.split())==2}
m=ti99.TI99(rom)
m.start(syms['START'])
for f in (30,90):
    m.run_frames(f if f==30 else 60)
    img,bd=m.vdp.render()
    ti99.save_png(img,'out/shot_title_%d.png'%f,3)
print('pc=%04X bank=%d unmapped=%d frame=%d'%(m.pc,m.bank,m.unmapped,m.frame))
