import struct,sys; sys.path.insert(0,'tools')
import numpy as np
B=0x8000000
def canvas(d,m,t,n=None):
    w,h=struct.unpack_from('<2H',d,m); mp=np.frombuffer(d,'<u2',w*h,m+4).reshape(h,w).copy()
    im=np.zeros((h*8,w*8),'u1')
    for j in range(h):
        for i in range(w):
            e=int(mp[j,i]); o=t+(e&1023)*32
            b=np.frombuffer(d,'u1',32,o); g=np.stack([b&15,b>>4],1).reshape(8,8)
            if e&0x400:g=g[:,::-1]
            if e&0x800:g=g[::-1]
            im[j*8:j*8+8,i*8:i*8+8]=g
    return im,mp
def show(a): 
    for r in a: print(''.join('.123456789abcdef'[v] for v in r))
if __name__=='__main__':
    d=open('jp.gba','rb').read()
    def tab(at): 
        t,m,p=struct.unpack_from('<3I',d,at); return canvas(d,m-B,t-B)[0]
    for nm,a in [('opt',tab(0x6f214)[16:32,96:128]),('ep',tab(0x6f0b4)[0:16,64:110]),('over',tab(0x6f1f4)[72:88,64:100]),('rank',tab(0x6f1e4)[72:88,64:100]),
       ('chk',canvas(d,0x407080,0x40779a)[0][0:32,32:70]),('chk2',canvas(d,0x407080,0x40779a)[0][24:40,0:40]),('warn',canvas(d,0x408df4,0x408e20)[0][:,:40]),('ready',canvas(d,0x408afc,0x408b34)[0][:,:40]),
       ('save',tab(0x6f1c4)[:40,:70]),('zako',tab(0x6f104)[:20,:60]),('psel',tab(0x6f074)[:,8:50])]:
        print('##',nm); show(a)
