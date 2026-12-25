# 사용: python emu/nav.py rom instate outtag "KEY:wait KEY:wait ..."  각 단계 후 캡처
import sys; sys.path.insert(0,'emu')
from emu import Emu
from PIL import Image
rom,ins,tag,seq=sys.argv[1:5]
e=Emu(rom)
if ins!='-': e.load(ins)
ims=[]
for t in seq.split():
    k,w=t.split(':'); w=int(w)
    if k=='W': e.run(w)
    else: e.press(k.split("+"),8,w)
    ims.append(e.img())
e.save(f'shots/{tag}.state'); e.close()
cols=6; s=Image.new('RGB',(240*cols,160*((len(ims)+cols-1)//cols)))
for i,im in enumerate(ims): s.paste(im,((i%cols)*240,(i//cols)*160))
s.save(f'shots/{tag}.png')
