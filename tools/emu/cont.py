# 상태에서 이어서 진행: python emu/cont.py rom state tag 프레임 간격 "키 순환"
import sys;sys.path.insert(0,'emu')
from emu import Emu
from PIL import Image
rom,st,tag,N,ev=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); keys=sys.argv[6].split() if len(sys.argv)>6 else []
e=Emu(rom); e.run(2); e.load(f'shots/{st}.state'); ims=[];f=k=0
while f<N:
    if f%ev==0: ims.append(e.img())
    if keys and f%40==20:
        q=keys[k%len(keys)];k+=1
        if q!='-': e.run(5,q.split('+')); e.run(5); f+=10; continue
    e.run(5); f+=5
e.save(f'shots/{tag}.state'); e.close()
c=Image.new('RGB',(1920,160*-(-len(ims)//8)))
for i,im in enumerate(ims): c.paste(im,(i%8*240,i//8*160))
c.save(f'shots/{tag}.png'); print(tag,len(ims))
