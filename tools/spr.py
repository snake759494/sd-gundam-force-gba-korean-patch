import struct,sys; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageDraw
B=0x8000000
SZ={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
def w32(d,o): return struct.unpack_from('<I',d,o)[0]
def isr(d,v): return B<=v<B+len(d)
def pieces(d,o):
    r=[]
    for i in range(128):
        a0,a1,a2=struct.unpack_from('<3H',d,o+i*8)
        if a0>>14==3: return None
        r.append((a0,a1,a2,o+i*8))
        if a0&0xc00==0xc00: return r
    return None
def frames(d,an,limit=400):
    fs=[];seen=set();o=an
    # 애니메이션 표: 포인터 나열 (0 종료 또는 비포인터)
    for i in range(limit):
        v=w32(d,o+i*4)
        if not isr(d,v): break
        j=v-B
        for q in range(64):
            f,t=w32(d,j),w32(d,j+4)
            if not isr(d,f): break
            if f-B not in seen: seen.add(f-B); fs.append((i,q,f-B,t))
            j+=8
            if t>=0x80: break
    return fs
def draw(d,pal,til,fo):
    ps=pieces(d,fo)
    if not ps: return None
    c=np.frombuffer(d,'<u2',256,pal).astype(int); P=np.stack([(c&31)<<3,(c>>5&31)<<3,(c>>10&31)<<3],1).astype('u1')
    L=[]
    for a0,a1,a2,_ in ps:
        w,h=SZ[(a0>>14,a1>>14)]; y=a0&255; y-=256*(y>127); x=a1&511; x-=512*(x>255); L.append((x,y,w,h,a1,a2))
    x0=min(l[0] for l in L);y0=min(l[1] for l in L);x1=max(l[0]+l[2] for l in L);y1=max(l[1]+l[3] for l in L)
    im=np.zeros((y1-y0,x1-x0,3),'u1')+np.array([60,0,60],'u1')
    for x,y,w,h,a1,a2 in reversed(L):
        t=a2&1023; n=w*h//64
        b=np.frombuffer(d,'u1',n*32,til+t*32); b=np.stack([b&15,b>>4],1).reshape(h//8,w//8,8,8).transpose(0,2,1,3).reshape(h,w)
        if a1&0x1000:b=b[:,::-1]
        if a1&0x2000:b=b[::-1]
        s=im[y-y0:y-y0+h,x-x0:x-x0+w]; m=b>0; s[m]=P[(b+16*(a2>>12))[m]]
    return Image.fromarray(im),(x0,y0)
def sets(d):
    a=struct.unpack('<%dI'%(len(d)//4),d); out=[]
    for i in range(0x6a0000//4,0x760000//4-2):
        p,t,an=a[i:i+3]
        if isr(d,p) and isr(d,t) and isr(d,an) and 0x20<=t-p<=0x400 and (t-p)%32==0 and an%4==0 and isr(d,a[(an-B)//4]):
            j=(a[(an-B)//4]-B)//4
            if j<len(a)-1 and isr(d,a[j]) and 0<a[j+1]<0x200: out.append((i*4,p-B,t-B,an-B))
    return out
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); pre=sys.argv[2]
    S=sets(d); at=set(s[3] for s in S); W,H=1600,1500
    if len(sys.argv)>3:
        lo,hi=int(sys.argv[3],16),int(sys.argv[4],16); S=[s for s in S if lo<=s[2]<hi]
    S.sort(key=lambda s:s[2])
    cv=Image.new('RGB',(W,H)); dr=ImageDraw.Draw(cv); x=y=rh=0;k=0
    for n,(q,p,t,an) in enumerate(S):
        lim=min([b for b in at if b>an]+[an+1600])-an
        fs=frames(d,an,lim//4); x=0;y+=rh+2;rh=12
        if y+30>H: cv.save(f'shots/{pre}{k}.png');k+=1;cv=Image.new('RGB',(W,H));dr=ImageDraw.Draw(cv);y=0
        dr.text((0,y),f'set {q:x} pal {p:x} tiles {t:x} an {an:x} frames {len(fs)}',fill=(255,255,0)); y+=12;rh=0
        for i,qq,fo,tm in fs:
            r=draw(d,p,t,fo)
            if not r: continue
            im=r[0]
            if x+im.width>W: x=0;y+=rh+1;rh=0
            if y+im.height>H: cv.save(f'shots/{pre}{k}.png');k+=1;cv=Image.new('RGB',(W,H));dr=ImageDraw.Draw(cv);y=0;x=0;rh=0
            cv.paste(im,(x,y)); x+=im.width+1; rh=max(rh,im.height)
    cv.save(f'shots/{pre}{k}.png'); print(k+1,len(S))
