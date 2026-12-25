# 상태 강제 이동: python emu/force.py rom 상태코드번지(hex) ep area tag 프레임 간격 "키 순환"
import sys;sys.path.insert(0,'emu')
from emu import Emu
from PIL import Image
import struct
rom,case,ep,ar,tag,N,ev=sys.argv[1],int(sys.argv[2],16),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],int(sys.argv[6]),int(sys.argv[7]); keys=sys.argv[8].split() if len(sys.argv)>8 else []
e=Emu(rom); e.run(2); e.load('shots/'+('jmenu' if 'jp' in rom else 'kmenu')+'.state')
e.poke(0x8003374+6*4,struct.pack('<I',case+0x8000000))
e.press('A',6,0); ims=[]
def fix():
    e.poke(0x30000a4,struct.pack('<2H',ep,ar)); 
f=0;k=0
while f<N:
    if f<200: fix()
    if f%ev==0 : ims.append(e.img())
    if keys and f%40==20: 
        q=keys[k%len(keys)];k+=1
        if q!='-': e.run(5,q.split('+')); f+=5; e.run(5); f+=5; continue
    e.run(5); f+=5
e.save(f'shots/{tag}.state'); e.close()
W=8; c=Image.new('RGB',(240*W,160*-(-len(ims)//W)))
for i,im in enumerate(ims): c.paste(im,(i%W*240,i//W*160))
c.save(f'shots/{tag}.png'); print(tag,len(ims))
