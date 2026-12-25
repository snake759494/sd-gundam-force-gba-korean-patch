# 스프라이트 프레임을 색번호 캔버스로 읽고 다시 써넣기
import sys; sys.path.insert(0,'tools')
from spr import pieces,SZ
from idx import show
import numpy as np
def layout(d,fo):
    L=[]
    for a0,a1,a2,o in pieces(d,fo):
        w,h=SZ[(a0>>14,a1>>14)]; y=a0&255; y-=256*(y>127); x=a1&511; x-=512*(x>255); L.append((x,y,w,h,a2&1023,a1>>12&3))
    x0=min(l[0] for l in L);y0=min(l[1] for l in L);x1=max(l[0]+l[2] for l in L);y1=max(l[1]+l[3] for l in L)
    return L,x0,y0,x1-x0,y1-y0
def read(d,til,fo):
    L,x0,y0,W,H=layout(d,fo); im=np.zeros((H,W),'u1'); own=np.full((H,W),-1)
    for x,y,w,h,t,fl in reversed(L):
        n=w*h//64; b=np.frombuffer(bytes(d[til+t*32:til+t*32+n*32]),'u1'); b=np.stack([b&15,b>>4],1).reshape(h//8,w//8,8,8).transpose(0,2,1,3).reshape(h,w)
        assert fl==0; s=im[y-y0:y-y0+h,x-x0:x-x0+w]; s[b>0]=b[b>0]
    return im
def write(d,til,fo,im,only=None):
    L,x0,y0,W,H=layout(d,fo)
    for k,(x,y,w,h,t,fl) in enumerate(L):
        if only is not None and k not in only: continue
        s=im[y-y0:y-y0+h,x-x0:x-x0+w].reshape(h//8,8,w//8,8).transpose(0,2,1,3).reshape(-1,64)
        d[til+t*32:til+t*32+len(s)*32]=(s[:,0::2]|s[:,1::2]<<4).astype('u1').tobytes()
if __name__=='__main__':
    d=open('jp.gba','rb').read()
    for nm,t,fs in [('hud',0x42a9c0,[0x42cb90,0x42cb98,0x42cc30,0x42cc40,0x42cc60,0x42cc80,0x42cc98]),('hurry',0x42cde8,[0x42d308]),('go',0x42f918,[0x430918,0x430938]),('menu',0x6865f4,[0x686db4]),('nx',0x688574,[0x688ef4,0x688efc,0x688e94]),('say',0x3de424,[0x3df4e4,0x3df514,0x3df544,0x3df564]),('b',0x3db0dc,[0x3de1ec,0x3de214])]:
        for f in fs: print('##',nm,hex(f)); show(read(d,t,f))
