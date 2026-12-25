# 갈무리 폰트를 원래 크기 그대로 0/1 배열로 만든다
from PIL import Image,ImageDraw,ImageFont
import numpy as np, os
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','font')
F={7:('Galmuri7.ttf',8),9:('Galmuri9.ttf',10),11:('Galmuri11.ttf',12),'11b':('Galmuri11-Bold.ttf',12),14:('Galmuri14.ttf',15)}
_c={}
def font(k):
    if k not in _c: _c[k]=ImageFont.truetype(os.path.join(H,F[k][0]),F[k][1])
    return _c[k]
def text(s,k,sp=0,crop=True):
    f=font(k); n=F[k][1]; im=Image.new('L',(len(s)*(n+4)+8,n*2),0); d=ImageDraw.Draw(im); d.fontmode='1'; x=2
    for ch in s:
        d.text((x,4),ch,font=f,fill=255); x+=int(round(f.getlength(ch)))+sp
    a=(np.array(im)>127).astype('u1')
    if not crop: return a
    ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]
    return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def bold(a): b=np.pad(a,((0,0),(0,1))); b[:,1:]|=a; return b
def heavy(a):
    """14줄 제목용: 가로획도 2픽셀로. 획 사이 틈(1픽셀)은 메우지 않고 높이는 그대로"""
    h,w=a.shape; g=lambda y,x: a[y,x] if 0<=y<h else 0
    b=a.copy()
    for y in range(h):
        for x in range(w):
            if not a[y,x]: continue
            if y+1<h:
                if not g(y+1,x) and not g(y+2,x): b[y+1,x]=1
            elif not g(y-1,x) and not g(y-2,x): b[y-1,x]=1
    return b
def outline(a):
    p=np.pad(a,1); o=np.zeros_like(p)
    for dy in(-1,0,1):
        for dx in(-1,0,1): o|=np.roll(np.roll(p,dy,0),dx,1)
    return p,o
if __name__=='__main__':
    for k,L in [(7,['콤보!','서둘러!','스페셜','보너스','점','일시정지','점수','격파','보스','가자!','특별 보너스']),(9,['히트!','슈퍼 방어','HP 회복','도와줘!','고마워!','일시정지','가자']),('11b',['전진','다음','레벨 업!','레벨업!','1업!','아야!','시작!','이어하기','스타트 버튼']),(14,['이어하기','시작 버튼','스타트 버튼','새 게임','시작!','에피소드 클리어'])]:
        for s in L:
            a=text(s,k); print(k,s,a.shape)
            if s in('콤보!','점','보너스','스페셜','서둘러!','전진','이어하기','슈퍼 방어'):
                for r in a: print(''.join('.#'[v] for v in r))
