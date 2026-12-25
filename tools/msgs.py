import sys,struct; sys.path.insert(0,'tools')
from scrs import render
from PIL import Image,ImageDraw
# (맵, 타일, 팔레트)
L=[(0x407080,0x40779a,0x408ada),(0x4072c0,0x40779a,0x408ada),(0x407500,0x40779a,0x408ada),(0x40759a,0x40779a,0x408ada),(0x407648,0x40779a,0x408ada),(0x4076f6,0x40779a,0x408ada),
(0x408afc,0x408b34,0x408dd4),(0x408b20,0x408b34,0x408dd4),(0x408df4,0x408e20,0x4090a0)]
def one(d,m,t,p):
    d=bytearray(d); struct.pack_into('<4I',d,0x6f2d4+0x100000,*(0x8000000+x for x in (t,m,p)),0x2000)
    return render(bytes(d),0x6f2d4+0x100000)[0]
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    nt=struct.unpack_from('<I',d,0x53c9c)[0]-0x8000000; L=[(m,nt if t==0x40779a else t,p) for m,t,p in L]
    cv=Image.new('RGB',(1400,900)); dr=ImageDraw.Draw(cv); x=y=0
    for i,(m,t,p) in enumerate(L):
        im=one(d,m,t,p); im=im.resize((im.width*2,im.height*2),0); 
        if x+im.width>1400: x=0;y+=230
        dr.text((x,y),f'{m:x} {im.width//16}x{im.height//16}',fill=(255,255,0)); cv.paste(im,(x,y+12)); x+=im.width+10
    cv.save(sys.argv[2])
