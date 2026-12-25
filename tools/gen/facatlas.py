"""собирает модули фасадов в одну ленту: 30 полос 1024x512, цвет + (1-0.5*стекло) в прозрачности; старение: копоть, потёки, иней на стёклах"""
import cv2,numpy as np,os
from PIL import Image
S='/home/claude/ayaz3/site/';D='/home/claude/ayaz3/build/fac/';N=['nur','high','clk','pan','old','blu','trav','red','g0','g1','g2','g3','shy','vgl','vgv','cro','gvw','buq','esi','pro','oli','ory','tul','grd','cas','rom','grq','bjr','hvr','gld'];rg=np.random.default_rng(5)
def noise(w,h,sx,sy):
    f=np.fft.fft2(rg.normal(size=(h,w)));u=np.fft.fftfreq(w)[None]*w;v=np.fft.fftfreq(h)[:,None]*h;a=np.fft.ifft2(f*np.exp(-((u/sx)**2+(v/sy)**2))).real;a=(a-a.mean())/a.std();return a.astype(np.float32)
O=[]
for n in N:
    c=np.clip(cv2.imread(D+n+'_c.png',-1).astype(np.float32)/65535,0,1)[...,::-1];m=cv2.imread(D+n+'_m.png',0).astype(np.float32)/255;c=cv2.resize(c,(1024,512),interpolation=cv2.INTER_AREA);m=cv2.resize(m,(1024,512),interpolation=cv2.INTER_AREA);h,w=m.shape
    l=c@np.array([.3,.59,.11],np.float32);c=c+(l[...,None]-c)*.22          # зола съедает цвет
    st=noise(w,h,90,3)*.6+noise(w,h,30,8)*.5;gr=noise(w,h,6,5);W=1-m
    k=1-.30*np.clip(st-.35,0,1.4)*W-.16*np.clip(gr,0,2)*W;c*=np.clip(k,.35,1)[...,None]
    # потёки под отливами: тёмное тянется вниз от нижнего края стёкол
    e=np.clip(np.roll(m,14,0)-m,0,1);d=np.zeros_like(e);a=np.zeros(w,np.float32)
    for y in range(h*2): a=np.maximum(a*.965,e[y%h]);d[y%h]=a
    d*=np.clip(.5+.5*noise(w,h,140,2),0,1)*W;c*=(1-.42*d)[...,None]
    # иней по краям стёкол
    b=(m>.5).astype(np.uint8);r=cv2.distanceTransform(np.pad(b,((0,0),(8,8)),'wrap'),cv2.DIST_L2,3)[:,8:-8];fr=np.clip(1-r/13+.22*noise(w,h,34,34),0,1)**1.3*m*.5;c=c*(1-fr[...,None])+np.array([.42,.46,.50],np.float32)*fr[...,None]
    c=np.clip(c*1.0,0,1)**(1/2.2);O.append(np.dstack([c*255,(1-.5*m*(1-fr*.6))*255]).round().clip(0,255).astype(np.uint8))
A=Image.fromarray(np.concatenate(O,0),'RGBA');os.makedirs(S+'t',exist_ok=True);os.makedirs(S+'tm',exist_ok=True)
A.save(S+'t/facade.webp',quality=88,method=6,exact=True,alpha_quality=80);A.resize((512,A.height//2),Image.LANCZOS).save(S+'tm/facade.webp',quality=84,method=6,exact=True,alpha_quality=75);print(A.size,[os.path.getsize(S+d+'/facade.webp') for d in('t','tm')])
A.convert('RGB').crop((0,11264,1024,A.height)).resize((768,(A.height-11264)*3//4)).save('/tmp/fa.jpg')
