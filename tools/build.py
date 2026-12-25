# SD건담포스 한글패치 빌드: python -X utf8 build.py jp.gba out.gba
import sys,os,struct,math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'tools'))
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from gal import text,bold,outline,heavy
from idx import canvas,B
from spred import read,write,layout
from credits import CREDITS
from keystone import Ks,KS_ARCH_ARM,KS_MODE_THUMB
src,out=sys.argv[1:3]
org=open(src,'rb').read(); d=bytearray(org)
free=0x738D00; END=0x800000
def alloc(b,al=4):
    global free
    free=(free+al-1)&-al; o=free; assert o+len(b)<=END; assert all(x==255 for x in d[o:o+len(b)])
    d[o:o+len(b)]=b; free+=len(b); return o
def p32(o,v): struct.pack_into('<I',d,o,v)
def p16(o,v): struct.pack_into('<H',d,o,v)
def r32(o): return struct.unpack_from('<I',d,o)[0]
def tiles(im):   # 8의 배수 크기 → 4bpp 타일
    h,w=im.shape; s=im.reshape(h//8,8,w//8,8).transpose(0,2,1,3).reshape(-1,64).astype('u1')
    return [bytes(t[0::2]|t[1::2]<<4) for t in s]
def asm(code,at):
    import re   # ARM7은 16비트 Thumb만 가능 → 플래그 갱신형으로 통일
    code=re.sub(r'(?m)^( *)(lsl|lsr|add|sub|and|mul)( )',r'\1\2s\3',code); code=re.sub(r'(?m)^( *)mov( r\d,#)',r'\1movs\2',code)
    assert at%4==0; b=bytes(Ks(KS_ARCH_ARM,KS_MODE_THUMB).asm(code,at+B)[0])
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
    for i in Cs(CS_ARCH_ARM,CS_MODE_THUMB).disasm(b,at+B):
        assert i.size==2 or i.mnemonic=='bl',(i.mnemonic,i.op_str)
        if i.mnemonic=='bx' and i.op_str=='r3': break
    return b
G={'big':[4,4,4,5,6,7,7,7,7,6,5,4,4,4]}
def paint(im,m,x,y,col,ol=None):
    """m: 0/1 글자. col: 색 또는 행별 색 목록. ol: 외곽선 색"""
    if ol is not None:
        p,o=outline(m); h,w=o.shape
        for j in range(h):
            for i in range(w):
                Y,X=y-1+j,x-1+i
                if o[j,i] and not p[j,i] and 0<=Y<im.shape[0] and 0<=X<im.shape[1]: im[Y,X]=ol
    h,w=m.shape
    for j in range(h):
        c=col if isinstance(col,int) else col[min(len(col)-1,j*len(col)//h)]
        for i in range(w):
            if m[j,i]:
                assert 0<=y+j<im.shape[0] and 0<=x+i<im.shape[1],('넘침',x,y,i,j,im.shape); im[y+j,x+i]=c

# ───────── A. 화면 표(맵+타일) ─────────
class Screen:
    def __init__(s,at):
        s.at=at; s.tl,s.m,s.p,x=struct.unpack_from('<4I',org,at); s.tl-=B; s.m-=B; s.n=x&0xffff; s.x=x>>16&255; s.y=x>>24
        s.im,s.mp=canvas(org,s.m,s.tl); s.o=s.im.copy(); s.bank={}
    def clear(s,x0,y0,x1,y1,c=1): s.im[y0:y1,x0:x1]=c
    def cell(s,sx,dx,y,h=16): s.im[y:y+h,dx:dx+8]=s.o[y:y+h,sx:sx+8]
    def t(s,txt,x,y,al='l',c=12,f='11b',ol=None,sp=0):
        m=text(txt,f,sp) if isinstance(txt,str) else txt; w=m.shape[1]
        x={'l':x,'c':x-w//2,'r':x-w}[al]; paint(s.im,m,x,y,c,ol); return x+w
    def save(s,bank=None):
        t=[org[s.tl+i:s.tl+i+32] for i in range(0,s.n,32)]; ix={}
        for i,b in enumerate(t): ix.setdefault(b,i)
        H,W=s.mp.shape; mp=s.mp.copy(); cells=tiles(s.im); oc=tiles(s.o)
        for k,(a,b) in enumerate(zip(cells,oc)):
            j,i=divmod(k,W)
            if a==b and (j,i) not in s.bank: continue
            if a not in ix: ix[a]=len(t); t.append(a)
            pb=s.bank.get((j,i),bank if bank is not None else int(mp[j,i])>>12)
            mp[j,i]=ix[a]|pb<<12
        assert len(t)<1024
        q=alloc(b''.join(t)); r=alloc(struct.pack('<2H',W,H)+mp.astype('<u2').tobytes())
        struct.pack_into('<3I',d,s.at,q+B,r+B,s.p); struct.pack_into('<HBB',d,s.at+12,len(t)*32,s.x,s.y)
        return len(t)
Y=lambda y:y   # 원본 글자 상자 윗줄(12줄) → 갈무리11 볼드 11줄

def dash(s,y,x0,last):  # last: 원본 마지막 '-' 셀 x. x0 이후를 '-'로 채움
    for x in range((x0+3+7)//8*8,last,8): s.cell(last,x,y)
def label(s,txt,x,y,first,last):  # 왼쪽 정렬 + 대시 채움
    s.clear(x-1,y,first,y+13); e=s.t(txt,x,y+1); dash(s,y-2,e,last)
C=8
# 6F144 결과맵
s=Screen(0x6f144); s.clear(48,18,96,30); s.t('결과',72,19,'c'); s.clear(120,18,176,30); s.t('에피소드',174,19,'r'); s.save()
s=Screen(0x6f1a4)
s.clear(48,18,98,30); s.t('결과',74,19,'c'); s.clear(120,18,176,30); s.t('에피소드',174,19,'r')
for y,x0,t in [(42,24,'격파 수'),(58,24,'최대 콤보'),(74,24,'클리어 시간'),(98,64,'점수'),(122,16,'총 점수')]: e=112 if y>90 else 120; s.clear(x0,y,e,y+12); s.t(t,e-3,y+1,'r')
s.save()
s=Screen(0x6f1b4)
s.clear(48,18,176,30); s.t('결과  엑스트라 맵',113,19,'c')
for y,x0,t in [(42,24,'격파 수'),(58,24,'최대 콤보'),(74,72,'시간'),(98,64,'점수')]: s.clear(x0,y,112,y+12); s.t(t,109,y+1,'r')
s.save()
for at,q in [(0x6f1c4,'저장할까요?'),(0x6f1d4,'계속할까요?')]:
    s=Screen(at); s.clear(10,26,88,38); s.clear(10,42,72,54); s.t(q,47,27,'c'); s.t('예',17,43); s.t('아니오',57,43); s.save()
def g14(t,sp=1): return heavy(bold(text(t,14,sp)))
# 14줄 그라데이션: 원본 행별 색
GR=[4,4,4,4,5,6,7,7,6,5,4,4,4,4]
s=Screen(0x6f1e4); s.clear(80,72,128,88); s.t(g14('랭크'),102,73,'c',c=GR); s.save()
s=Screen(0x6f1f4); s.clear(64,72,176,88); s.t(g14('게임 오버'),121,73,'c',c=GR); s.save()
def nav(s): 
    s.clear(48,130,80,142); s.t('이전',50,131); s.clear(104,130,136,142); s.t('나가기',105,131); s.clear(176,130,208,142); s.t('다음',178,131)
s=Screen(0x6f214)
s.clear(96,18,152,30); s.t('옵션',124,19,'c'); s.clear(72,42,176,54); s.t('개인 기록',73,43)
s.clear(100,58,136,70); s.t('테스트',101,59); s.clear(88,74,136,86); s.t('테스트',101,75)
s.clear(72,90,128,102); s.t('스페셜',73,91); s.clear(104,130,136,142); s.t('나가기',105,131); s.save()
for at,tt in [(0x6f224,'합계'),(0x6f234,'에피소드')]:
    s=Screen(at); s.clear(64,18,168,30); s.t('개인 기록',116,19,'c'); s.clear(32,42,96,55); s.t(tt,33,43); nav(s)
    for y,t,first,last in [(58,'최고 점수',104,120),(74,'최단 시간',96,160 if at==0x6f224 else 168),(90,'최대 콤보',96,184),(106,'격파한 적',152,168)]: label(s,t,25,y,first,last)
    s.save()
for at,tt,x,l,first,last in [(0x6f244,'타임 어택',25,'최단 시간',96,168),(0x6f254,'최대 콤보 어택',25,'최대 콤보',96,184),(0x6f264,'스피드 어택',33,'최대 격파 수',152,168),(0x6f274,'보스 어택',33,'최대 보스 수',144,192),(0x6f284,'서바이벌 어택',25,'최고 점수',104,120)]:
    s=Screen(at); s.clear(64,18,168,30); s.t('개인 기록',116,19,'c'); s.clear(24,32,26,34); s.clear(32,42,168,54); s.t(tt,33,43); nav(s); label(s,l,x,74,first,last); s.save()
s=Screen(0x6f294); s.clear(64,18,176,30); s.t('에피소드 선택',120,19,'c')
for y in range(42,107,16):
    s.clear(88,y,152,y+12); s.t('에피소드',89,y+1); s.cell(152,144,y-2); s.clear(152,y-2,160,y+14)
s.clear(104,130,136,142); s.t('나가기',105,131); s.save()
s=Screen(0x6f2a4); s.clear(96,18,152,30); s.t('스페셜',124,19,'c')
for y,t in zip(range(42,107,16),['에피소드 선택','최대 콤보 어택','스피드 어택','서바이벌 어택','보스 어택']): s.clear(64,y,192,y+12); s.t(t,65,y+1)
s.clear(104,130,136,142); s.t('나가기',105,131); s.save()
s=Screen(0x6f2c4); s.clear(56,66,192,78); s.t('초기화하시겠습니까?',124,67,'c'); s.clear(96,90,120,102); s.t('예',98,91); s.clear(136,90,152,102); s.t('아니오',137,91); s.save()

# 큰 제목 글자(나눔스퀘어 네오 Heavy)
NF=os.path.join(HERE,'..','NanumSquareNeo-eHv.ttf')
def big(t,size,stroke=0,sp=0,ss=1):
    f=ImageFont.truetype(NF,size); W=int(f.getlength(t))+len(t)*abs(sp)+40; im=Image.new('L',(W,size*2),0); dr=ImageDraw.Draw(im); x=16
    for ch in t: dr.text((x,8),ch,font=f,fill=255,stroke_width=stroke); x+=f.getlength(ch)+sp
    return np.array(im)/255.
def crop2(a,b):
    ys=np.where((b>.15).any(1))[0]; xs=np.where((b>.15).any(0))[0]; q=np.s_[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; return a[q],b[q]
for n,(at,t) in enumerate(zip(range(0x6f0b4,0x6f0f5,16),['우리는 SD건담 포스!','거칠게! 무모하게! 통제 불능!','기사도','명예','최종 결전!'])):
    s=Screen(at); s.im[:]=0
    for txt,y1 in [(f'에피소드 {n+1}',16),(t,56)]:
        a,b=crop2(big(txt,15),big(txt,15,1)); v=np.where(b>.35,np.clip(1+np.round(a*9),1,10),0).astype('u1'); h,w=v.shape
        assert w<=224,(txt,w); x=112-w//2; s.im[y1-h:y1,x:x+w]=v
    s.save(bank=1)
s=Screen(0x6f074); H,W=s.im.shape
rows=[0xd]*22+[0xc]*2+[0xb]*2+[0xa]*2+[9]*2+[8]*2+[7]*8
a=big('플레이어 선택',37,0,-2); b=(a>.5).astype('u1'); ys=np.where(b.any(1))[0]; xs=np.where(b.any(0))[0]; b=b[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]; h,w=b.shape
print('플레이어 선택',b.shape); s.im[:]=0; x=(W-w)//2; y=(38-h)//2+1
p,o=outline(b); 
for dx,dy in ((1,1),(2,1),(1,0),(2,0)):
    for j,i in zip(*np.nonzero(o)): 
        yy,xx=y-1+j+dy,x-1+i+dx
        if yy<H and xx<W: s.im[yy,xx]=1
for j,i in zip(*np.nonzero(o)): s.im[y-1+j,x-1+i]=0xe
for j,i in zip(*np.nonzero(b)): s.im[y+j,x+i]=rows[y+j]
s.save()
# 자코자코 아워
mask=np.zeros((64,160),bool); L,x0,y0,_,_=layout(org,0x68845c)
for x,yy,w,h,_,_ in L: mask[yy-y0:yy-y0+h,x-x0:x-x0+w]=1
z=np.zeros((64,160))
f0=NF
for ch,cx,cy,sz,an in [('자',17,29,37,8),('코',45,33,30,-7),('자',70,22,34,6),('코',95,28,27,-6),('아',117,27,33,5),('워',143,33,36,-8)]:
    S=4; f=ImageFont.truetype(f0,sz*S); im=Image.new('L',(80*S,80*S),0); ImageDraw.Draw(im).text((40*S,40*S),ch,font=f,fill=255,anchor='mm')
    im=im.rotate(an,Image.BICUBIC).resize((80,80),Image.BOX); g=np.array(im)/255.
    best=None
    for dy in range(-10,11):
        for dx in range(-3,4):
            q=np.zeros((64+160,160+160)); q[cy+dy-40+80:cy+dy+40+80,cx+dx-40+80:cx+dx+40+80]=g; r=q[80:144,80:240]
            lost=(q>.12).sum()-((r>.12)&mask).sum(); 
            k=(lost,abs(dy)+abs(dx))
            if best is None or k<best[0]: best=(k,r)
    print('자코자코',ch,best[0]); z=np.maximum(z,best[1])
v=np.where(z>.12,np.clip(np.ceil(z*5),1,5),0).astype('u1')
s=Screen(0x6f104); s.im[:]=v; s.save()
fr=np.zeros((layout(org,0x68845c)[4],160),'u1'); fr[:64]=v; write(d,0x68775c,0x68845c,fr)

# 타이틀 로고 위 작은 부제
for at in (0x6efa4,0x6eff4):
    s=Screen(at); s.y=0; H,W=s.im.shape; e=int(s.mp[0,12]); blank=int(s.mp[0,0])
    s.im=np.vstack([np.zeros((8,W),'u1'),s.im]); s.o=np.vstack([np.zeros((8,W),'u1'),s.o])
    s.mp=np.vstack([np.full((1,W//8),blank,'<u2'),s.mp]); m=text('SD건담 포스',9)
    x=104-m.shape[1]//2; paint(s.im,m,x,2,15,1)
    for i in range((x-1)//8,(x+m.shape[1])//8+1): s.bank[(0,i)]=e>>12; s.bank[(1,i)]=int(s.mp[1,12])>>12
    s.save()

# ───────── B. 메시지 그림 ─────────
class Msg:
    def __init__(s,til,n,keep): s.til=til; s.t=[org[til+i*32:til+i*32+32] for i in range(n)]; s.n=n; s.keep=keep; s.jobs=[]
    def add(s,m,fn):
        im,mp=canvas(org,m,s.til); o=im.copy(); fn(im,o); s.jobs.append((m,im,o,mp))
    def save(s,mx):
        used=set(s.keep)
        for m,im,o,mp in s.jobs:   # 그대로 쓰는 셀
            for k,(a,b) in enumerate(zip(tiles(im),tiles(o))):
                if a==b: used.add(int(mp.flat[k])&1023)
        ix={}; fre=[i for i in range(s.n) if i not in used]
        for i in sorted(used): ix.setdefault(s.t[i],i)
        for m,im,o,mp in s.jobs:
            W=mp.shape[1]
            for k,(a,b) in enumerate(zip(tiles(im),tiles(o))):
                if a==b: continue
                if a not in ix:
                    if fre: i=fre.pop(0); s.t[i]=a
                    else: i=len(s.t); s.t.append(a)
                    ix[a]=i
                p16(m+4+2*k,ix[a]|int(mp.flat[k])&0xf000)
        print('메시지 타일',hex(s.til),len(s.t),'남은',len(fre)); assert len(s.t)<=mx; return b''.join(s.t)
def ttl(t,cx):
    def f(im,o): im[0:16]=0; m=g14(t); paint(im,m,cx-m.shape[1]//2,1,GR,1)
    return f
def ln(im,o,y,txt,x,first,dcell=None):
    im[y-1:y+13,x-1:first]=0; m=text(txt,'11b'); paint(im,m,x,y+1,11,1); e=x+m.shape[1]+1
    if dcell is not None:
        for q in range((e+7)//8*8,first,8): im[y-2:y+14,q:q+8]=o[y-2:y+14,dcell:dcell+8]
M=Msg(0x40779a,154,range(0,22))
def cp(t,L):
    def f(im,o):
        ttl(t,88)(im,o)
        for y,x in L: ln(im,o,y,x,5,96,96 if y==90 else 104)
    return f
M.add(0x407080,cp('체크 포인트',[(26,'격파 보너스'),(42,'콤보 보너스'),(90,'총 점수')]))
M.add(0x4072c0,cp('에피소드 클리어',[(26,'격파 보너스'),(42,'콤보 보너스'),(58,'클리어 보너스'),(90,'총 점수')]))
def rs(cx,x,first,dc): 
    def f(im,o): ttl('결과',cx)(im,o); ln(im,o,26,x,1,first,dc)
    return f
M.add(0x407500,rs(64,'최대 콤보',72,80)); M.add(0x40759a,rs(72,'격파 수',88,96)); M.add(0x407648,rs(72,'점수',40,48)); M.add(0x4076f6,rs(64,'보스 수',80,88))
b=M.save(255); o=alloc(b); n=len(b)//32
for a in (0x53C9C,0x54990,0x5516C,0x6C7384,0x6C7394): assert r32(a)==0x40779a+B,hex(a); p32(a,o+B)
for a in (0x53B90,0x548E2,0x550C8): assert d[a:a+4]==bytes([0x9a,0x22,0x12,0x01]),(hex(a),d[a:a+4].hex()); d[a]=n
def one(t,cx,c,w,f=None):
    def g(im,o): im[:]=0; m=g14(t) if f is None else text(t,f); paint(im,m,cx-m.shape[1]//2,1 if f is None else 2,c,1)
    return g
R=Msg(0x408b34,(0x408dd4-0x408b34)//32,[]); R.add(0x408afc,one('준비',32,GR,64)); R.add(0x408b20,one('시작',16,GR,32)); b=R.save((0x408dd4-0x408b34)//32); d[0x408b34:0x408b34+len(b)]=b
W_=Msg(0x408e20,(0x4090a0-0x408e20)//32,[]); W_.add(0x408df4,one('경고!',40,GR,80)); b=W_.save((0x4090a0-0x408e20)//32); d[0x408e20:0x408e20+len(b)]=b

# ───────── C. 스테이지 이름 ─────────
def strip(t,f,c,ol,lim,cx=None):
    """미리 그린 8x16 타일 띠. (타일바이트, 셀수, 셀오프셋) / cx: 기준칸 안의 가운데 px"""
    m=text(t,f); w=m.shape[1]+2; x=cx-w//2; o=x//8; n=-(-(x+w)//8)-o; assert o>=0 and n<=lim,(t,o,n)
    im=np.zeros((16,n*8),'u1'); paint(im,m,x-o*8+1,(17-m.shape[0])//2,c,ol); tl=tiles(im)
    return b''.join(tl[i]+tl[n+i] for i in range(n)),n,o
KO={'NEOTOPIA':'네오토피아','CONSTRUCTION SITE':'공사 현장','WASTELAND':'황무지','WILDNESS':'황야','TUNNEL':'터널','LACROA':'라크로아','S.D.G.BASE':'S.D.G. 기지','CAPTAIN SYSTEM':'캡틴 시스템','DARK AXIS TOWER':'다크 액시즈 타워',
 'EXTRA STAGE':'엑스트라 스테이지','MAX COMBO ATTACK':'최대 콤보 어택','SPEED ATTACK':'스피드 어택','SURVIVAL ATTACK':'서바이벌 어택','BOSS ATTACK':'보스 어택','TIME UP':'타임 업'}
cache={}
def slot(o,sl,cx,lim=20):
    raw=bytes(d[o:o+20]).split(b'\0')[0]; s=raw.decode('ascii').replace('?',' ').replace(';','.').strip()
    if not s: ptr,n,q=0,0,0
    else:
        k=KO.get(s) or s.replace('TEST STAGE','테스트 스테이지').replace('STAGE','스테이지')
        assert not any('A'<=c<='W' and s not in KO for c in k),(s,k)
        if (k,cx) not in cache: b,n,q=strip(k,'11b',11,1,lim,cx); cache[k,cx]=(alloc(b)+B,n,q)
        ptr,n,q=cache[k,cx]
    if o==0x6d1c0: assert n<=40; 
    struct.pack_into('<IHBB',d,o,ptr,n,q,sl)
for i in range(70): slot(0x6d1c8+40*i,0,80); slot(0x6d1dc+40*i,40,80)
slot(0x6d1c0,0,24,10)
free=(free+3)&-4
code=asm(f'''
 push {{r4,r5,r6,r7,lr}}
 ldr r4,[r2]
 cmp r4,#0
 beq fin
 ldrh r5,[r2,#4]
 ldrb r6,[r2,#6]
 lsl r6,r6,#1
 add r6,r0,r6
 ldrb r7,[r2,#7]
 add r7,r1,r7
 ldr r0,=0x03004330
 ldrh r0,[r0]
 lsl r0,r0,#12
 mov r1,#0xc0
 lsl r1,r1,#8
 and r0,r1
 lsl r1,r7,#22
 lsr r1,r1,#17
 add r1,r0,r1
 mov r0,#6
 lsl r0,r0,#24
 add r1,r0,r1
 lsl r2,r5,#4
 lsl r2,r2,#1
 mov r0,r4
 ldr r3,=0x08065b75
 bl  call
loop:
 strh r7,[r6]
 add r0,r7,#1
 mov r1,#0x40
 strh r0,[r6,r1]
 add r7,#2
 add r6,#2
 sub r5,#1
 bne loop
fin:
 pop {{r4,r5,r6,r7}}
 pop {{r0}}
 bx r0
call: bx r3
''',free); o=alloc(code); assert o%4==0
def tramp(at,to,size): b=asm('ldr r3,[pc,#0]\n bx r3',at)+struct.pack('<I',to+B|1); assert at%4==0 and len(b)<=size; d[at:at+len(b)]=b
tramp(0x55454,o,44)

# ───────── D. HUD 라벨 ─────────
DBG=0x4039a4; used=0x60; hx={}
def hudtile(b):
    global used
    if b not in hx:
        assert used<0x80; hx[b]=576+used; d[DBG+used*32:DBG+used*32+32]=b; used+=1
    return hx[b]
hx[bytes(32)]=0xb
for m,t in [(0x404a90,'점수'),(0x404c5e,'콤보'),(0x404c76,'격파'),(0x404c8e,'보스')]:
    im=np.zeros((16,40),'u1'); a=text(t,'11b'); paint(im,a,1+(0 if a.shape[1]>22 else 0),3,4,1)
    for k,b in enumerate(tiles(im)): p16(m+4+2*k,hudtile(b)|struct.unpack_from('<H',org,m+4)[0]&0xf000)
# HUD 타일 적재 직후 새 라벨 타일도 함께 VRAM(문자베이스+0x5400)에 복사
free=(free+3)&-4
code=asm(f'''
 push {{r4,lr}}
 mov r4,r1
 ldr r3,=0x08065b75
 bl call
 sub r4,#0x20
 mov r1,#0x54
 lsl r1,r1,#8
 add r1,r4,r1
 ldr r0,={DBG+0x60*32+B}
 mov r2,#2
 lsl r2,r2,#8
 ldr r3,=0x08065b75
 bl call
 pop {{r4}}
 pop {{r0}}
 bx r0
call: bx r3
''',free); o=alloc(code); tramp(0x55460,o,32)
def bl(at,to):
    x=to-at-4; d[at:at+4]=struct.pack('<2H',0xf000|x>>12&0x7ff,0xf800|x>>1&0x7ff)
bl(0x5905a,0x55460)
def hudown(m,t,c,ol,x):
    w,h=struct.unpack_from('<2H',org,m); im=np.zeros((8,w*8),'u1'); a=text(t,7,1); paint(im,a,x if x is not None else (w*8-a.shape[1])//2,1,c,ol)
    for k,b in enumerate(tiles(im)): e=struct.unpack_from('<H',org,m+4+2*k)[0]; o=0x404ca6+((e&1023)-1)*32; d[o:o+32]=b
hudown(0x404aa8,'콤보!',11,1,None); hudown(0x404c4e,'일시정지',9,2,None)

# ───────── E. 스프라이트 ─────────
def spr(til,fo,fn):
    im=read(org,til,fo); fn(im); write(d,til,fo,im)
H=0x42a9c0
def cen(t,f,y,c,ol,sp=0,clear=True):
    def g(im):
        if clear: im[:]=0
        m=text(t,f,sp); paint(im,m,(im.shape[1]-m.shape[1])//2,y,c,ol)
    return g
arrow=read(org,H,0x42cbb8)
def onarrow(t,x,n,c1,c2):
    def g(im):
        im[:]=0; w=im.shape[1]//2-8; im[:,w:w+16]=arrow; m=text(t,'11b'); paint(im,m,x,8,c1,1)
        q=im[8:19,x+n:]; q[q==c1]=c2 if True else 0
    return g
spr(H,0x42cb98,onarrow('레벨업!',4,25,8,2)); spr(H,0x42cc30,onarrow('1업!',6,4,5,8))
def hits(im): im[:]=0; m=text('히트!','11b'); paint(im,m,1,4,8,1); im[11:][im[11:]==8]=5
spr(H,0x42cb90,hits)
for f,c in ((0x42cc40,5),(0x42cc50,7)): spr(H,f,cen('슈퍼 방어',9,4,c,1))
def two(a,b,c):
    def g(im):
        im[:]=0
        for t,y in ((a,1),(b,9)): m=text(t,7); paint(im,m,(48-m.shape[1])//2,y,c,1)
    return g
for f,c in ((0x42cc60,2),(0x42cc70,7)): spr(H,f,two('스페셜','보너스',c))
for f,c in ((0x42cc98,8),(0x42cca8,5)): spr(H,f,cen('HP 회복',9,4,c,1))
def pts(im): im[8:]=0; m=text('점',7); paint(im,m,21,9,4,7)
spr(H,0x42cc80,pts)
def pt2(im): im[:]=0; paint(im,text('점',7),13,1,4,7)
spr(H,0x42cc90,pt2)
for fo in (0x42d308,0x42d340):
    im=read(org,0x42cde8,fo); h=im.shape[0]; c=im[h-7:h-1]; cols=[int(r[r>1].max()) if (r>1).any() else 15 for r in c]; print('서둘러',cols)
    im[h-9:]=0; paint(im,text('서둘러!',7),(64-25)//2,h-8,[cols[0]]*3+[cols[3]]+[cols[-1]]*3,1); write(d,0x42cde8,fo,im)
def badge(c):
    def g(im):
        for y in range(2,14):
            r=im[y]; k=int(r[37]); 
            for x in range(2,38): im[y,x]=k if not(x==2 and y in()) else 0
        im[2,1:39]=org_n[2,1]; im[13,1:39]=org_n[13,1]
        m=text('다음','11b'); paint(im,m,(40-m.shape[1])//2,3,c,1)
    return g
org_n=read(org,0x42f918,0x430918)
spr(0x42f918,0x430918,badge(4)); spr(0x42f918,0x430928,badge(14))
def go(im): im[:]=0; m=text('전진','11b',-1); paint(im,m,(24-m.shape[1])//2,2,[10,10,11,11,4,4,9,9,8,8,8],1)
spr(0x42f918,0x430938,go)
# 타이틀 메뉴
MN=0x6865f4; MG=[7,7,7,7,7,6,5,4,4,4,4]
p=0x686db4
for k,x in enumerate((4,36,68)): a=struct.unpack_from('<H',d,p+8*k+2)[0]; p16(p+8*k+2,a&~0x1ff|x); d[p+8*k+6]=d[p+8*k+6]
def menu(t):
    def g(im): im[:]=0; m=text(t,'11b'); paint(im,m,(im.shape[1]-m.shape[1])//2,3,MG,1)
    return g
def spr2(til,fo,fn):
    im=read(bytes(d),til,fo); fn(im); write(d,til,fo,im)
spr2(MN,p,menu('스타트 버튼'))
for f,t in ((0x686dcc,'새 게임'),(0x686de4,'이어하기'),(0x686df4,'옵션')): spr2(MN,f,menu(t))
def nx(im): im[:]=9; m=text('다음','11b'); paint(im,m,4,3,12)
spr(0x688574,0x688ef4,nx)
# 말풍선
def bal(t,f,x0,x1,y0,y1,cx,y):
    def g(im):
        im[y0:y1,x0:x1][im[y0:y1,x0:x1]!=99]=12
        m=text(t,f); paint(im,m,cx-m.shape[1]//2,y,5)
    return g
S1=0x3de424; S2=0x3db0dc
spr(S1,0x3df4e4,bal('도와줘!',9,11,45,16,24,28,15)); 
for S,f in ((S1,0x3df514),(S2,0x3de1ec)): spr(S,f,bal('아야!','11b',12,44,16,23,28,14))
for S,f in ((S1,0x3df544),(S2,0x3de214)): spr(S,f,bal('고마워!',9,2,38,9,15,20,8))
def goarrow(im): im[8:16,3:20]=12; paint(im,text('가자',7),3,9,5)
def goplain(im): im[8:16,3:20]=12; m=text('가자!','11b'); paint(im,m,20-m.shape[1]//2,6,5)
spr(S1,0x3df564,goarrow); spr(S1,0x3df574,goplain)

# ───────── F. 스태프롤 ─────────
tab=[]
N=(0x6ee6f-0x6dccf)//32
for i in range(N):
    e=org[0x6dccf+32*i:][:30].decode().strip()
    d[0x6dccf+32*i:0x6dccf+32*i+30]=b'A'*30
    if not e: tab.append((0,0,0)); continue
    b,n,q=strip(CREDITS[e],'11b',12,1,24,120); tab.append((alloc(b)+B,n,q))
tb=alloc(b''.join(struct.pack('<IHH',*t) for t in tab))
free=(free+3)&-4
code=asm(f'''
 push {{r4,r5,r6,r7,lr}}
 mov r4,r0
 mov r5,r1
 ldr r3,=0x0806dccf
 sub r7,r2,r3
 lsr r7,r7,#5
 mov r2,#30
bl0:
 strh r5,[r0]
 add r3,r5,#1
 mov r6,#0x40
 strh r3,[r0,r6]
 add r0,#2
 sub r2,#1
 bne bl0
 ldr r3,={tb+B}
 lsl r2,r7,#3
 add r6,r3,r2
 ldr r0,[r6]
 cmp r0,#0
 beq fin
 mov r3,#15
 and r7,r3
 mov r3,#48
 mul r7,r3
 add r7,#2
 lsl r1,r7,#5
 ldr r3,=0x06008000
 add r1,r1,r3
 ldrh r2,[r6,#4]
 lsl r2,r2,#5
 ldr r3,=0x08065b75
 bl call
 add r5,r5,r7
 ldrh r0,[r6,#6]
 lsl r0,r0,#1
 add r4,r4,r0
 ldrh r2,[r6,#4]
lp:
 strh r5,[r4]
 add r0,r5,#1
 mov r3,#0x40
 strh r0,[r4,r3]
 add r5,#2
 add r4,#2
 sub r2,#1
 bne lp
fin:
 pop {{r4,r5,r6,r7}}
 pop {{r0}}
 bx r0
call: bx r3
''',free); o=alloc(code); tramp(0x56468,o,44)

# 헤더 체크섬은 원본 그대로(제목 영역을 건드리지 않음)
assert len(d)==len(org); open(out,'wb').write(d); print('여유공간 끝',hex(free),'HUD',used-0x60)
