import struct,sys
from PIL import Image
SZ={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
def pal(d,i):
    p=d[0x800+0x200+i*32:0x800+0x200+i*32+32]
    return [((c&31)<<3,((c>>5)&31)<<3,((c>>10)&31)<<3) for c in struct.unpack('<16H',p)]
def sprite(d,i):
    a0,a1,a2=struct.unpack_from('<3H',d,0xC00+i*8)
    w,h=SZ[(a0>>14,a1>>14)]; t=a2&1023; P=pal(d,a2>>12)
    im=Image.new('RGB',(w,h),(255,0,255))
    for ty in range(h//8):
        for tx in range(w//8):
            base=0x1000+0x10000+(t+ty*(w//8)+tx)*32
            for y in range(8):
                for x in range(8):
                    b=d[base+y*4+x//2]; c=(b>>((x&1)*4))&15
                    if c: im.putpixel((tx*8+x,ty*8+y),P[c])
    return im,(a1&511,a0&255,w,h,t,a2>>12)
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); ids=[int(x) for x in sys.argv[3].split(',')]
    ims=[sprite(d,i) for i in ids]
    for i,(im,inf) in zip(ids,ims): print(i,inf)
    W=sum(im.width+2 for im,_ in ims); H=max(im.height for im,_ in ims)
    s=Image.new('RGB',(W,H)); x=0
    for im,_ in ims: s.paste(im,(x,0)); x+=im.width+2
    s.resize((W*4,H*4),Image.NEAREST).save(sys.argv[2])
