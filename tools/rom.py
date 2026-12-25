# ROM 구간을 4bpp 타일 시트로 렌더: rom.py start end out [w] [cols]
import sys; sys.path.insert(0,'tools')
from sheet import *
from PIL import Image,ImageDraw
def page(a,b,out,w=32,cols=6,rows=128):
    H=rows*8; cv=Image.new('RGB',(cols*(w*8+44),H)); dr=ImageDraw.Draw(cv)
    g=np.arange(16)*17; pal=np.stack([g,g,g],1).astype('u1')
    # 의사색으로 구분
    import colorsys
    pal=np.array([(0,0,0)]+[tuple(int(255*v) for v in colorsys.hsv_to_rgb(i/15*0.8,.35,.35+.65*i/15)) for i in range(1,16)],'u1')
    step=w*32*rows
    for c in range(cols):
        o=a+c*step
        if o>=b: break
        n=min(step,b-o)//32*32
        cv.paste(Image.fromarray(pal[sheet(tiles(d[o:o+n]),w)]),(c*(w*8+44)+42,0))
        for r in range(0,rows,4): dr.text((c*(w*8+44),r*8),'%x'%(o+r*w*32),fill=(255,255,0))
    cv.save(out)
if __name__=='__main__':
    a,b=int(sys.argv[1],16),int(sys.argv[2],16)
    page(a,b,sys.argv[3],*(int(x) for x in sys.argv[4:]))
