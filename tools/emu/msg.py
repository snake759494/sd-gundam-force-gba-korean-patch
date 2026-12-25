# 메시지 태스크 강제 표시
import sys,struct;sys.path.insert(0,'emu')
from emu import Emu
from PIL import Image
rom,out=sys.argv[1:3]; ims=[]
for fn,st in [(0x53b31,0),(0x54891,0),(0x55069,62),(0x55069,63),(0x55069,64),(0x559f1,0),(0x54251,0),(0x544b1,0)]:
    e=Emu(rom); e.run(2); e.load('shots/'+('jsel' if 'jp' in rom else 'ksel')+'.state'); e.poke(0x80554b4,struct.pack('<I',0x8000000+fn))
    e.poke(0x805253a,bytes([st,0x24])); e.poke(0x80525b2,bytes([st,0x24])); e.press('A',8,1660)
    best=[]
    for i in range(12): e.run(40); best.append(e.img())
    ims+=[best[int(x)] for x in (sys.argv[3].split(',') if len(sys.argv)>3 else (1,3,5))]; e.close()
c=Image.new('RGB',(240*6,160*-(-len(ims)//6)))
for i,im in enumerate(ims): c.paste(im,(i%6*240,i//6*160))
c.save(out)
