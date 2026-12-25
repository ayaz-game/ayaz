"""Большая карта: дороги, газоны, тропы и высоты по карте (mapdata.py)"""
import numpy as np,cv2,os,json
import mapdata as MD
from mb import fbm
WX0,WX1,WZ0,WZ1=-1085,436,-150,326          # где можно ходить
CX0,CX1,CZ0,CZ1=-150,118,-62,130            # центральный квартал, построенный вручную
RX0,RZ0,S=-1180,-300,2.;RW,RH=int(1720*S),int(780*S)
P_='/home/claude/ayaz3/build/map/raster.npz'
HALF={'primary':4.6,'secondary':4.4,'trunk':4.8,'motorway':4.8,'tertiary':3.6,'unclassified':2.9,'residential':2.6,'service':2.2,'pedestrian':3.2,'other':2,'track':1.6}
def px(P): P=np.asarray(P,float);return np.round(np.stack([(MD.fx(P[:,0])-RX0)*S,(MD.fz(P[:,1])-RZ0)*S],1)*16).astype(np.int32)
def raster():
    if os.path.exists(P_): return np.load(P_)
    r=MD.load();road=np.zeros((RH,RW),np.uint8);path=road.copy();bld=road.copy();big=road.copy()
    for k,P in r['roads']:
        k=k[6:];w=HALF.get(k,2.2);cv2.polylines(path if k=='pedestrian' else road,[px(P)],False,255,int(2*w*S),cv2.LINE_AA,4)
        if w>3.5: cv2.polylines(big,[px(P)],False,255,int(2*w*S),cv2.LINE_AA,4)
    for k,P in r['paths']: cv2.polylines(path,[px(P)],False,255,int(2.6*S),cv2.LINE_AA,4)
    for h0,h1,i,p in r['b']:
        if h0<4: cv2.fillPoly(bld,[px(p)],255,cv2.LINE_8,4)
    dr=cv2.distanceTransform(255-(road>100).astype(np.uint8)*255,cv2.DIST_L2,5)/S;dp=cv2.distanceTransform(255-(path>100).astype(np.uint8)*255,cv2.DIST_L2,5)/S;db=cv2.distanceTransform(255-(bld>100).astype(np.uint8)*255,cv2.DIST_L2,5)/S
    np.savez_compressed(P_,road=road,path=path,bld=bld,big=big,dr=dr.astype(np.float16),dp=dp.astype(np.float16),db=db.astype(np.float16));return np.load(P_)
_c={}
def samp(k,x,z):
    if k not in _c: _c[k]=raster()[k].astype(np.float32)
    x=np.asarray(x,np.float32);z=np.asarray(z,np.float32);sh=x.shape;return cv2.remap(_c[k],((np.atleast_1d(x).reshape(-1,1)-RX0)*S).astype(np.float32),((np.atleast_1d(z).reshape(-1,1)-RZ0)*S).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(sh) if x.size<32000 else np.concatenate([samp(k,a,b) for a,b in zip(np.array_split(x.ravel(),x.size//30000+1),np.array_split(z.ravel(),x.size//30000+1))]).reshape(sh)
KEEP=[] # расчищенные площадки: x,z,полуразмеры
def lawn(x,z):
    d=np.minimum(np.minimum(samp('dr',x,z)-3.2,samp('dp',x,z)-.5),samp('db',x,z)-3.4)
    for a,b,p,q in KEEP: d=np.minimum(d,np.maximum(np.abs(x-a)-p,np.abs(z-b)-q))
    return d
def height(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);d=np.clip(lawn(x,z)/3.,0,1);r=np.clip(samp('road',x,z)/255.*1.6-.3,0,1)
    return np.where(d>0,d*(.20+(fbm(x,z,.07)-.25)*.62),0)-.12*r+(1-d)*(1-r)*np.clip((fbm(x+40,z-30,.13,3)-.55)*1.6,0,1)*.22
def mask(x,z):
    d=lawn(x,z);r=samp('road',x,z)/255.;p=np.clip(1-samp('dp',x,z)/1.6,0,1);sn=.60+1.0*(fbm(x,z,.11,4)-.5);sn=np.where(d>0,sn+np.clip(d,0,1)*.75,sn)-.06*r-.36*p*(1-r)
    for s in(-1.35,1.35): pass
    return r,(d>.2)*1.,np.clip(sn,0,1)
