# 스테이지 N을 실제로 불러와 무작위 플레이: python emu/allst.py rom out N1 N2 ...
import sys,random;sys.path.insert(0,'emu')
from emu import Emu
from PIL import Image,ImageDraw
rom,out=sys.argv[1:3]; L=list(map(int,sys.argv[3:])); rows=[]
for s in L:
    e=Emu(rom); e.run(2); e.load('shots/'+('jsel' if 'jp' in rom else 'ksel')+'.state'); random.seed(s)
    e.poke(0x805253a,bytes([s,0x24])); e.poke(0x80525b2,bytes([s,0x24]))
    C=__import__('os').environ.get('CH'); random.seed(s+(777 if C else 0)); C and e.press(C,6,60); e.press('A',8,340); ims=[]; name=None
    for f in range(130):
        e.run(5); 
        if any(e.mem(0x6007190,0x100)): e.run(70); name=e.img(); break
    ims.append(name or e.img())
    for i in range(7):
        n=0
        while n<330:
            k=random.choice([['RIGHT'],['RIGHT','A'],['RIGHT'],['B'],['B'],['A','B'],['UP','B'],['R'],['LEFT','B']]); t=random.randint(4,20); e.run(t,k); e.run(2); n+=t+2
        ims.append(e.img())
    e.save(f'shots/st{s}.state'); e.close(); rows.append((s,ims))
c=Image.new('RGB',(240*8,172*len(rows))); dr=ImageDraw.Draw(c)
for y,(s,ims) in enumerate(rows):
    dr.text((0,y*172),str(s),fill=(255,255,0))
    for x,im in enumerate(ims): c.paste(im,(x*240,y*172+12))
c.save(out)
