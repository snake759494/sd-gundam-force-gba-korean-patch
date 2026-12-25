# 자동 플레이: python emu/bot.py tag 시드 프레임 캐릭터이동(-1/0/1) 시작에피소드(0~4) [시작스테이지]
import sys,random,time;sys.path.insert(0,'emu')
from emu import Emu
from PIL import Image,ImageDraw
tag,seed,N,ch,ep=sys.argv[1],*map(int,sys.argv[2:6]); random.seed(seed)
BOSS=__import__('os').environ.get('BOSS');AR=int(__import__('os').environ.get('AR','0'));J=open('jp.gba','rb').read();K=open('kr.gba','rb').read()
sig={}
for a,b in((0x3dc700,0x3df460),(0x42aec0,0x42d320),(0x42f920,0x42fc60)):
    for i in range(a,b,32):
        t=K[i:i+32]
        if t!=J[i:i+32] and len(set(t))>4: sig[t]=i
e=Emu('kr.gba'); e.run(2); R=__import__('os').environ.get('RES'); e.load(f'shots/{tag}.state' if R else 'shots/ksel.state')
if len(sys.argv)>6:
    s=int(sys.argv[6]); O=[(a,e.mem(a,2)) for a in(0x805253a,0x80525b2)]; e.poke(0x805253a,bytes([s,0x24])); e.poke(0x80525b2,bytes([s,0x24]))
if ch and not R: e.press('RIGHT' if ch>0 else 'LEFT',6,60)
if not R: e.press('A',8,0)
import struct
if (ep or AR) and not R: 
    for i in range(20): e.poke(0x30000a4,struct.pack('<2H',ep,AR)); e.run(5)
seen=set();log=[];shots=[];f=0;last=None;t0=time.time()
O=globals().get('O',[]);mode='RIGHT';left=0;lock=0;pend=[]
while f<N and time.time()-t0<float(__import__('os').environ.get('T','55')):
    if last and last[0]==13:
        e.run(50); e.press('A',5,5); f+=60
        if (f//60)%2==0: shots.append((f'{f} {last}',e.img()))
        st=(e.mem(0x2020854,2)[0],)+tuple(e.mem(a,1)[0] for a in(0x30000a4,0x30000a6,0x30043e8))
        if st!=last: log.append((f,st)); last=st; pend=[f+150,f+420]; idle=f
        continue
    if left<=0: mode='RIGHT' if random.random()<(.68 if not BOSS else .5) else 'LEFT'; left=random.randint(80,320)
    r=random.random(); D=mode
    k=[D,'B'] if r<.2 else [D,'A'] if r<.42 else [D] if r<.52 else ['B'] if r<.66 else ['UP','B'] if r<.72 else ['R'] if r<.75 else ['L'] if r<.78 else ['A',D,'B'] if r<.95 else ['A','B'] if r<.98 else ['DOWN','B']
    if random.random()<.25:
        e.run(26,[D,'A']); e.run(2,[D]); e.run(30,[D,'A']); f+=58; left-=58
    n=random.randint(4,22); e.run(n,k); e.run(2,[D] if 'A' not in k else []); f+=n+2; left-=n
    if f>600 and O:
        for a,b in O: e.poke(a,b)
        O=[]
    P=e.mem(0x20112f0,0xE0*48)
    for q in range(0,len(P),0xE0):
        h,=struct.unpack_from('<H',P,q); g,=struct.unpack_from('<I',P,q+0x20) if q+0x24<=len(P) else (0,)
        if 1<h<2000 and 0x8000100<g<0x806c000: e.poke(0x20112f0+q,b'\x01\x00')
    e.poke(0x30043d5,b'\x03'); e.poke(0x2020842,b'\x03')
    st=(e.mem(0x2020854,2)[0],e.mem(0x30000a4,1)[0],e.mem(0x30000a6,1)[0],e.mem(0x30043e8,1)[0])
    if st!=last: log.append((f,st)); last=st; pend=[f+150,f+420]; idle=f
    if pend and f>=pend[0]: pend.pop(0); shots.append((f'{f} {st}',e.img()))
    L=e.mem(0x30043a8,4); lock=lock+n if L!=b'\xff\xff\xff\xff' else 0
    if lock>2500 and not BOSS: e.poke(0x30043a8,b'\xff\xff\xff\xff'); lock=0
    if st[0]==255 and mode=='LEFT' and L==b'\xff\xff\xff\xff' and f-idle<9000 and not BOSS: left=0
    if f%5<2:
        o=e.mem(0x6010000,0x8000)
        for i in range(0,0x8000,32):
            a=sig.get(o[i:i+32])
            if a is not None and a>>9 not in seen:
                seen.add(a>>9); shots.append((f'{f} obj {a:x}',e.img()))
    if f//3000!=(f-n-2)//3000: shots.append((f'{f} --',e.img()))
e.save(f'shots/{tag}.state'); e.close()
W=8; c=Image.new('RGB',(240*W,172*-(-len(shots)//W))); d=ImageDraw.Draw(c)
for i,(t,im) in enumerate(shots): c.paste(im,(i%W*240,i//W*172+12)); d.text((i%W*240,i//W*172),t,fill=(255,255,0))
c.save(f'shots/{tag}.png'); print(tag,f,len(shots),log)
