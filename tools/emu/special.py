# 스페셜 메뉴 해금 후 각 모드 실행: python emu/special.py rom 항목(-1=목록만) tag 프레임 간격 [키...]
import sys;sys.path.insert(0,'emu')
from emu import Emu
from PIL import Image
rom,item,tag,N,ev=sys.argv[1],int(sys.argv[2]),sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); keys=sys.argv[6].split() if len(sys.argv)>6 else []
e=Emu(rom); e.run(2); e.load('shots/kmenu.state')
e.poke(0x805bd1e,b'\xc0\x46'); e.poke(0x805bd86,b'\xc0\x46')
ims=[]
def P(k,w=30): e.press(k,6,w); ims.append(e.img())
P('DOWN');P('DOWN');P('A',220)
if item==-2: P('A',150); [P('R',60) for _ in range(7)]; P('A',60); P('DOWN');P('DOWN'); P('RIGHT'); P('A')
else:
    P('DOWN');P('DOWN');P('DOWN');P('A',100)
    for _ in range(max(item,0)): P('DOWN',12)
    if item>=0: P('A',60)
    f=k=0
    while f<N:
        if keys: q=keys[k%len(keys)];k+=1; e.run(10,[] if q=='-' else q.split('+')); e.run(4); f+=14
        else: e.run(14); f+=14
        if f//ev!=(f-14)//ev: ims.append(e.img())
e.save(f'shots/{tag}.state'); e.close()
W=8; c=Image.new('RGB',(240*W,160*-(-len(ims)//W)))
for i,im in enumerate(ims): c.paste(im,(i%W*240,i//W*160))
c.save(f'shots/{tag}.png'); print(tag,len(ims))
