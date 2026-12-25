import struct,sys,os; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageDraw
ROM=0x8000000
LIST=list(range(0x6ef94,0x6f2d4,16))
def render(d,at,full=True):
    t,m,p,x=struct.unpack_from('<4I',d,at); t-=ROM;m-=ROM;p-=ROM
    n=x&0xffff; X=x>>16&255; Y=x>>24
    w,h=struct.unpack_from('<2H',d,m); mp=np.frombuffer(d,'<u2',w*h,m+4).reshape(h,w)
    a=np.frombuffer(d,'u1',n,t); a=np.stack([a&15,a>>4],1).reshape(-1,8,8)
    c=np.frombuffer(d,'<u2',256,p).astype(int); pal=np.stack([(c&31)<<3,(c>>5&31)<<3,(c>>10&31)<<3],1).astype('u1')
    im=np.zeros((h*8,w*8,3),'u1')
    for j in range(h):
        for i in range(w):
            e=int(mp[j,i]); k=e&1023
            
            g=a[k] if k<len(a) else np.zeros((8,8),int)
            if e&0x400:g=g[:,::-1]
            if e&0x800:g=g[::-1]
            im[j*8:j*8+8,i*8:i*8+8]=pal[g+16*(e>>12)]
    return Image.fromarray(im),(X,Y,w,h,n)
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); pre=sys.argv[2]
    L=LIST; k=0
    for s in range(0,len(L),20):
        cv=Image.new('RGB',(5*262,4*276)); dr=ImageDraw.Draw(cv)
        for q,at in enumerate(L[s:s+20]):
            im,inf=render(d,at); cx,cy=q%5*262,q//5*276
            cv.paste(im,(cx,cy+12)); dr.text((cx,cy),f'{at:x} xy{inf[0]},{inf[1]} {inf[2]}x{inf[3]}',fill=(255,255,0))
        cv.save(f'shots/{pre}{k}.png'); k+=1
