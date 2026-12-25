"""Город 1:1 из карты: плитки 256 м (вблизи) и силуэт по клеткам 1024 м (вдали).
python3 real.py [i j ...] — собрать всё или отдельные плитки"""
import sys,json,math,os,time,base64,struct,gzip,random,pickle;sys.path.insert(0,'/home/claude/ayaz3/gen')
import numpy as np,cv2,mb,kit,hao,realmap as RM,export
from kit import *
from skyline import orient
from town import porches,grow,SHOP,inside,KIND,ground_of
from shapely.geometry import Polygon,LineString,Point,box as sbox
from shapely.strtree import STRtree
from shapely.ops import unary_union
TS=128;IX0,IX1,IZ0,IZ1=-26,13,-18,33          # плитки: x0=i*TS, z0=j*TS
GX0,GZ0,GW,GH=IX0*TS-128,IZ0*TS-128,(IX1-IX0)*TS+256,(IZ1-IZ0)*TS+256
OUT='/home/claude/ayaz3/site/w/t/';CA='/home/claude/ayaz3/build/real/'
HALF={'primary':4.9,'trunk':5.2,'motorway':5.2,'secondary':4.6,'tertiary':3.7,'unclassified':3.,'residential':2.7,'service':2.2,'pedestrian':3.2,'track':1.6,'other':2.,'living':2.6}
D=RM.load()
# ——— здания, которые построены вручную, и куски, которые им мешают ———
import places as PL
B=[]
for b in D['b']:
    if b['i'] in PL.GONE: continue
    p=Polygon(b['p'])
    if not p.is_valid: p=p.buffer(0)
    if any(p.intersects(c) and p.intersection(c).area>.3*p.area for c in PL.HUL): continue
    for c in PL.CUT+PL.HUL:
        if p.intersects(c): p=p.difference(c)
    for q in (p.geoms if hasattr(p,'geoms') else [p]):
        if q.geom_type=='Polygon' and q.area>8: e=dict(b);e['g']=q;e['rnd']=b['h']>20 and len(q.exterior.coords)>9 and 12.566*q.area/q.length**2>.92;e['P']=orient(list(q.exterior.coords)[:-1]);B.append(e)
BT=STRtree([b['g'] for b in B])
import land
land2=None
_br=unary_union([q[0].buffer(9.5) for q in land.BRS])      # под эстакадой своей разметки и машин нет
RL=[(k,l) for k,l in((k,LineString(p)) for k,p in D['roads'] if len(p)>1) if not(_br.contains(l) and l.length>25)];RT=STRtree([l for _,l in RL])
print('зданий',len(B),'дорог',len(RL))
def raster():
    f=CA+'mask.npz'
    if os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime(CA+'real.json'): z=np.load(f);return z['road'],z['path'],z['wat'],z['bld'],z['H']
    px=lambda P:np.round((np.asarray(P,float)-[GX0,GZ0]-.0)*16).astype(np.int32);Z=lambda:np.zeros((GH,GW),np.uint8);road,path,wat,bld,H=Z(),Z(),Z(),Z(),Z()
    for w in D['water']: cv2.fillPoly(wat,[px(w)],255,cv2.LINE_AA,4)
    for k,P in D['roads']: cv2.polylines(path if k=='pedestrian' else road,[px(P)],False,255,int(round(2*HALF.get(k,2.6))),cv2.LINE_AA,4)
    for k,P in D['paths']: cv2.polylines(path,[px(P)],False,255,3,cv2.LINE_AA,4)
    for b in B: cv2.fillPoly(bld,[px(b['P'])],255,cv2.LINE_8,4);cv2.fillPoly(H,[px(b['P'])],int(min(255,max(int(H[min(GH-1,max(0,int(b['P'][0][1]-GZ0))),min(GW-1,max(0,int(b['P'][0][0]-GX0)))]),b['h']))),cv2.LINE_8,4)
    for a in PL.HUL:
        q=[px(list(a.exterior.coords))];cv2.fillPoly(bld,q,255,cv2.LINE_8,4);cv2.fillPoly(road,q,0,cv2.LINE_8,4);cv2.fillPoly(H,q,28,cv2.LINE_8,4)
    for a in PL.FLAT: cv2.fillPoly(path,[px(a)],255,cv2.LINE_AA,4);cv2.fillPoly(road,[px(a)],0,cv2.LINE_AA,4)
    np.savez_compressed(f,road=road,path=path,wat=wat,bld=bld,H=H);return road,path,wat,bld,H
road,path,wat,bld,HM=raster()
def playable():
    """где можно ходить: застройка с запасом; сетка 64 м"""
    s=32;h,w=GH//s,GW//s;c=np.zeros((h,w),np.uint8)
    for b in B:
        m=b['g'].centroid;q=int((m.y-GZ0)/s),int((m.x-GX0)/s)
        if 0<=q[0]<h and 0<=q[1]<w: c[q]=1
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9));c=cv2.morphologyEx(c,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)));c=cv2.morphologyEx(c,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)));c=cv2.dilate(c,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)));n,l,st,_=cv2.connectedComponentsWithStats(c);k=l[int((0-GZ0)/s),int((0-GX0)/s)];c=(l==k).astype(np.uint8)
    for x0,z0,x1,z1 in((-345,1200,30,1575),(-90,2215,190,2470)): c[int((z0-GZ0)//s):int((z1-GZ0)//s)+1,int((x0-GX0)//s):int((x1-GX0)//s)+1]=1   # сад и ЭКСПО
    return c
PLAY=playable()
def isplay(x,z): i,j=int((x-GX0)/32),int((z-GZ0)/32);return 0<=i<PLAY.shape[1] and 0<=j<PLAY.shape[0] and PLAY[j,i]>0
# ——— поднятые дворы ———
import decks
if not os.path.exists(decks.OUT) or os.path.getmtime(decks.OUT)<max(os.path.getmtime(f) for f in(decks.__file__,RM.__file__,PL.__file__)): decks.make()
DECK=[dict(d,g=Polygon(d['p']).buffer(0)) for d in json.load(open(decks.OUT))];DT_=STRtree([d['g'] for d in DECK]);_dk={i:d for d in DECK for i in d['b']};DKM=np.zeros((GH,GW),np.uint8)
for d in DECK: cv2.fillPoly(DKM,[np.round((np.asarray(d['p'])-[GX0,GZ0])*16).astype(np.int32)],int(d['h']*20),cv2.LINE_8,4)
for b in B: b['dk']=_dk.get(b['i'])
# ——— окно плитки ———
class Win:
    def __init__(s,i,j,m=64):
        s.x0,s.z0=i*TS-m,j*TS-m;s.n=TS+2*m;a,b=s.x0-GX0,s.z0-GZ0;c=lambda A:A[max(0,b):b+s.n,max(0,a):a+s.n]
        pad=lambda A,v=0:cv2.copyMakeBorder(c(A),max(0,-b),s.n-c(A).shape[0]-max(0,-b),max(0,-a),s.n-c(A).shape[1]-max(0,-a),cv2.BORDER_CONSTANT,value=v)
        s.road,s.path,s.wat,s.bld=[pad(A) for A in(road,path,wat,bld)];s.dkm=pad(DKM);dt=lambda M:cv2.distanceTransform(255-(M>127).astype(np.uint8)*255,cv2.DIST_L2,5);s.dr,s.dp,s.db=dt(s.road),dt(s.path),dt(np.maximum(s.bld,(s.dkm>0).astype(np.uint8)*255));s.dw=cv2.distanceTransform((s.wat>127).astype(np.uint8)*255,cv2.DIST_L2,5)*(s.road<100)
        s.road,s.path=s.road.astype(np.float32)/255,s.path.astype(np.float32)/255
    def at(s,A,x,z):
        x=np.asarray(x,np.float32);z=np.asarray(z,np.float32);return cv2.remap(A,np.atleast_2d(x-s.x0-.5).astype(np.float32),np.atleast_2d(z-s.z0-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(x.shape)
    def a1(s,A,x,z): i,j=int(x-s.x0),int(z-s.z0);return float(A[min(s.n-1,max(0,j)),min(s.n-1,max(0,i))])
    def lawn(s,x,z): return np.minimum(np.minimum(s.at(s.dr,x,z)-3.6,s.at(s.dp,x,z)-.8),s.at(s.db,x,z)-3.2)
    def height(s,x,z):
        x=np.asarray(x,float);z=np.asarray(z,float);d=np.clip(s.lawn(x,z)/4.,0,1);r=np.clip(s.at(s.road,x,z)*1.6-.3,0,1);w=np.clip(s.at(s.dw,x,z)/6.,0,1)
        h=np.where(d>0,d*(.16+(fbm(x,z,.05)-.25)*.52),0)+(1-d)*(1-r)*np.clip((fbm(x+40,z-30,.13,3)-.55)*1.6,0,1)*.12;h=h*(1-w)-.55*w;f=PL.flat(x,z);return h*(1-f)
    def mask(s,x,z):
        d=s.lawn(x,z);r=s.at(s.road,x,z);p=np.clip(1-s.at(s.dp,x,z)/2.,0,1);w=np.clip(s.at(s.dw,x,z)/3,0,1);sn=.60+1.0*(fbm(x,z,.11,4)-.5);sn=np.where(d>0,sn+np.clip(d/1.5,0,1)*.75,sn)-.44*r-.30*p*(1-r)+.55*np.clip(1-np.abs(s.at(s.dr,x,z)-1.4)/1.5,0,1)*(1-r)+(fbm(x,z,.9,3)-.5)*.16;return r*(1-w),np.clip(np.where(w>0,np.maximum(sn,.9*w),sn),0,1)
# ——— облик дома ———
import re
_r=lambda p:re.compile(p,re.I)
STY=[(_r(p),k) for p,k in(('времена года',(9,10)),('crocus|champion|premier|премьера',(11,)),('garden view|манхэттен|manhattan|brussels|canada|soul park',(12,)),('buqar',(23,13)),('nova city|mechta|athletic',(13,24)),('зелён|green quarter|зелен',(22,)),('есиль плаза|миланск|итальянск|delta|qyran',(14,)),('promenade|sezim|asyl mura|водно',(15,)),('олимп|грандком|градком|француз|версаль|palace|caspian',(16,)),('orynbor|arena|самрук|wtowers|highvill',(17,)),('жагалау|crystal|aruna',(9,13,1)),('seoul|expo|экспо',(9,12)),('greenline|green',(10,9)))]
_w=(.70,.70,.70)
IDST={**{i:(5,(.80,.78,.72)) for i in(7988,7990,807,818,785)},7827:(10,_w),**{i:(13,(.70,.66,.59)) for i in(2157,2158,3112,3638)},**{i:(18,_w) for i in(7909,389,378)},**{i:(19,_w) for i in(7906,7907,7715,7706)},7504:(20,(.20,.52,.40)),7674:(21,(.72,.72,.72)),356:(18,(.70,.66,.58)),**{i:(22,(.74,.74,.74)) for i in(4090,4091,3184,3185,2562,2563,2564,2565,2566,2568,3646)},3182:(25,(.80,.80,.80)),**{i:(23,(.74,.74,.72)) for i in(7452,7453,7454,3848)},**{i:(24,_w) for i in(7703,6935,6936,6937,4012,6471)},6812:(24,(.74,.62,.50)),6814:(20,(.62,.26,.10)),**{i:(9,_w) for i in(7852,7854,7855,7843)},**{i:(10,_w) for i in(7844,7845,7846,7847,7848,7849,7850,7859)}}
GLASS=[('fac_blue',(.09,.16,.24)),('fac_dark',(.20,.27,.30)),('fac_adp',(.12,.20,.23)),('fac_blue',(.12,.20,.26)),('fac_dark',(.30,.33,.35))]
OFFICE={'commercial','office','hotel','retail','public','government','civic'};LOW_={'garage','garages','service','kiosk','roof','carport','container','guardhouse','shed','parking'};HOME={'detached','house','chapel'}
def hs(*a): return random.Random('|'.join(map(str,a))).random()
import land2
def look(b):
    h=b['h0'];k=b['k'];a=b['g'].area/.27;i=b['i'];m=b['g'].centroid;grp=b['n'].split(' ')[0]+str(int(m.x//170))+'_'+str(int(m.y//170)) if not b['n'] else ''.join(c for c in b['n'].lower() if c.isalpha())[:12]
    if i in PL.LOOK: return PL.LOOK[i]
    if i in IDST: n_,t_=IDST[i];return 'fac_t%d'%n_,('fac_g%d'%ground_of(n_ if n_<18 else 1,i)),t_,0
    if i==7451: return 'fac_blue','fac_adp',(.10,.19,.34),0
    if b['rnd']: return ('fac_t5','fac_t9')[int(hs(i,'r')*2)] if 0 else 'fac_mfa','fac_shop',(.74*v if 0 else .70,.62,.50),0
    u=b['use'];r1,r2=hs(grp,'u'),hs(i,'u2');vv=.92+.16*hs(i)
    if u=='школа' and h>5: return ('fac_t13','fac_t5','fac_t9')[int(r1*3)],'fac_g1',[(.70,.62,.44),(.70,.71,.70),(.66,.50,.34),(.52,.62,.68)][int(r2*4)],0
    if u=='больница' and h>5: return ('fac_t13','fac_t9')[int(r1*2)],'fac_g3',(.70*vv,.73*vv,.74*vv),0
    if u=='тц' and h>5: return 'panel','fac_shop',[(.60,.60,.58),(.42,.12,.08),(.20,.28,.36),(.58,.46,.26),(.30,.36,.28)][int(r2*5)],0
    if u=='магазин' and h>5 and h<16: return 'panel','fac_shop',[(.52,.14,.08),(.10,.30,.16),(.60,.58,.52),(.12,.20,.42)][int(r2*4)],0
    if u=='авто' and h>5: return 'fac_dark','fac_dark',(.26,.29,.31),0
    if u=='спорт' and h>5: return ('panel','fac_ktz')[int(r1*2)],'fac_adp',[(.62,.64,.66),(.16,.34,.52),(.60,.36,.10)][int(r2*3)],0
    if u=='храм': return 'plain',None,(.80,.79,.75),0
    if u=='зал' and h>5:
        if r1<.55: s_,t_=GLASS[int(r2*5)];return s_,'fac_shop',tuple(x*vv for x in t_),0
        return ('fac_t14','fac_t17','fac_t15')[int(r2*3)],'fac_g%d'%ground_of(1,i),(.66*vv,.66*vv,.66*vv),0
    q=hs(grp,'k');v=.94+.12*hs(i);cot=k in HOME or h<9 and a<330 and k not in LOW_|OFFICE
    if k=='construction': return 'fac_t4','fac_g3',(.52*v,.50*v,.47*v),0
    if cot: c=[(.78,.70,.58),(.66,.60,.52),(.80,.78,.72),(.60,.42,.34),(.70,.66,.50),(.56,.60,.62)][int(q*6)%6];return ('fac_t5','fac_t0','fac_t6','fac_t2')[int(hs(i,2)*4)],None,tuple(x*v for x in c),1
    if k in LOW_ or h<5: return ('metal' if hs(i)<.5 else'panel'),None,[(.50,.52,.54),(.42,.34,.28),(.36,.42,.44),(.56,.54,.48)][int(hs(i,3)*4)],0
    if h>58 and hs(grp,'g')<.45 or k in OFFICE and hs(grp,'g')<.62 and h>10:
        s,t=GLASS[int(q*5)];return s,'fac_shop',tuple(x*v for x in t),0
    n=(0,6,2,7,1,3,5,9,10,11,12,13,14,15,16,17,8,18,19,20,21,22,23,24)[int(q*24)]
    for r_,k_ in STY:
        if b['n'] and r_.search(b['n']): n=k_[int(hs(i,7)*len(k_))];break
    if h<17 and hs(grp,'o')<.16: n=4
    m=((1,1,1),(1.10,1.02,.90),(.94,1.0,1.06),(1.08,.96,.88),(.86,.86,.89),(1.08,1.06,1.0))[int(hs(grp,'c')*6)];return 'fac_t%d'%n,'fac_g%d'%ground_of(n,i),tuple(.68*v*c for c in m),0
TXM=lambda m:m[:5] in('fac_t','fac_g') and m[5:].isdigit()
KN=lambda m:int(m[5:])
def bwall(m,P,y0,y1,t,dl,ok,ys=None):
    ys=[y0]+[y for y in(ys or[]) if y0+.5<y<y1-.5]+[y1];TX=TXM(m);L=0;n=len(P);n_=0
    for i in range(n):
        a,b=np.array(P[i],float),np.array(P[(i+1)%n],float);l=float(np.linalg.norm(b-a))
        if l<.05: continue
        k=max(1,int(math.ceil(l/dl)));lu=l
        if TX: L=0 if l>=8 else .1;lu=12.8*max(1,round(l/12.8)) if l>=8 else l
        for q in range(k):
            p,r=a+(b-a)*q/k,a+(b-a)*(q+1)/k
            if ok and not ok((p+r)/2): continue
            u,v=L+lu*q/k,L+lu*(q+1)/k
            for c,d in zip(ys,ys[1:]): quad(m,(p[0],c,p[1]),(r[0],c,r[1]),(r[0],d,r[1]),(p[0],d,p[1]),tint=t,uv=[(u,c),(v,c),(v,d),(u,d)]);n_+=1
        L+=l
    return n_
def cornice(P,y,h,d,t,ok,m='plain'):
    Q=grow(P,d);n=len(P);bwall(m,Q,y,y+h,t,60,ok)
    if len(Q)!=n: return
    for i in range(n):
        j=(i+1)%n;c=(np.array(P[i])+P[j])/2
        if ok and not ok(c): continue
        a,b,e,f=Q[i],Q[j],P[j],P[i]
        for yy,s in((y+h,1),(y,-1)):
            if s<0 and y>16: continue
            q=[(a[0],yy,a[1]),(b[0],yy,b[1]),(e[0],yy,e[1]),(f[0],yy,f[1])];nn=np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0]);quad(m,*(q if nn[1]*s>0 else q[::-1]),tint=t if s>0 else[v*.7 for v in t])
def rooft(P,y,t,cl,m='roof'):
    g=Polygon(P)
    if cl is not None: g=(g if g.is_valid else g.buffer(0)).intersection(cl)
    for q in(g.geoms if hasattr(g,'geoms') else[g]):
        if q.geom_type=='Polygon' and q.area>.3: mb.poly(m,orient(list(q.exterior.coords)[:-1]),y,True,t)
def hip(P,y,h,t):
    c=np.mean(P,0);n=len(P)
    for i in range(n):
        a,b=P[i],P[(i+1)%n];q=[(a[0],y,a[1]),(b[0],y,b[1]),(c[0],y+h,c[1])];nn=np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0])
        if nn[1]<0: q=[q[1],q[0],q[2]];nn=-nn
        nn=nn/(np.linalg.norm(nn)+1e-9);raw('metal',q,np.tile(nn,(3,1)),None,[0,1,2],t)
def rich(b):
    """дом с подробной моделью в файле: берём сетку как есть"""
    global SRC_
    if SRC_ is None: SRC_=pickle.load(open(CA+'b.pkl','rb'))
    return SRC_['B'][b['i']]
SRC_=None;MESH=set(PL.MESH)
def meshb(b,cl,far=False):
    s=rich(b);st,gb,t,_=look(b);v=s['v'].astype(float);P=RM.gnew(v);V=np.stack([P[:,0],v[:,2],P[:,1]],1);hx=lambda c:tuple((int(c[i:i+2],16)/255)**2*.9+.02 for i in(0,2,4));NM=dict(yellow=(.75,.55,.10),white=(.8,.8,.8),red=(.5,.05,.04),blue=(.05,.12,.4),gold=(.6,.42,.10),brown=(.25,.13,.07),green=(.06,.25,.10),gray=(.3,.3,.3),grey=(.3,.3,.3),black=(.03,.03,.03));o=0
    for f,mi in zip(s['f'],s['mi']):
        q=V[list(f)][::-1];c=q.mean(0)
        if cl is not None and not cl.intersects(Point(c[0],c[2])): continue
        n=np.zeros(3)
        for i in range(len(q)): n+=np.cross(q[i-1],q[i])
        A=np.linalg.norm(n)
        if A<.02: continue
        n/=A;nm=s['m'][mi] if mi<len(s['m']) else 'wall'
        col=None
        try: col=hx(nm) if len(nm)==6 else None
        except ValueError: pass
        if col is None: col=NM.get(nm)
        w=abs(n[1])<.45;u=np.array([-n[2],0,n[0]]);u=u/(np.linalg.norm(u)+1e-9);uv=np.stack([q@u,q[:,1]],1) if w else None
        if w and A*.5>5 and nm=='wall': m,tt=st if q[:,1].max()>4 else gb or st,t
        elif w and A*.5>12 and col is not None: m,tt=('fac_dark' if sum(col)<.5 else'fac_mfa'),tuple(min(.8,x*1.1) for x in col)
        else: m,tt=('roof' if nm=='roof' and not w else 'plain'),(col or ((.42,.42,.43) if not w else t));uv=uv if w else None
        if len(q)<5: T=[(0,i,i+1) for i in range(1,len(q)-1)]
        else:
            ax=np.argmax(np.abs(n));r=[i for i in range(3) if i!=ax];from mapbox_earcut import triangulate_float64 as TR;T=TR(q[:,r],np.array([len(q)],np.uint32)).reshape(-1,3)
            if len(T):
                a=q[T[0]]
                if np.cross(a[1]-a[0],a[2]-a[0])@n<0: T=T[:,::-1]
        if len(T): raw(m,q,np.tile(n,(len(q),1)),uv,T,tt);o+=1
    return o
YS=[1.4,4.2,9,18,36,72]
# выступы на фасаде стоят ровно там, где на текстуре нарисованы лоджии: x0,x1 внутри модуля 12.8 м, вынос
LOG={0:((3.35,6.05,1.0),),1:((3.3,8.3,.8),),2:((6.6,9.9,.45),),3:((7.4,11.9,.9),),4:((3.1,6.2,.9),),5:((2.7,6.3,.7),(9.0,12.2,.7)),6:((4.9,8.25,.5),),7:((3.0,5.9,1.0),),8:((6.0,12.8,.9),),9:((3.73,4.6,.4),),10:((2.24,4.5,.8),(8.53,10.8,.8)),11:((4.1,5.0,.35),(8.85,9.75,.35)),12:((1.9,2.43,.35),(6.17,6.7,.35),(10.44,11.0,.35)),13:((5.4,8.6,.6),),14:((1.42,1.82,.4),(4.62,5.02,.4),(7.8,8.2,.4),(11.0,11.4,.4)),15:((.87,3.93,.6),(10.4,12.2,.6)),16:((2.9,5.15,.7),(6.05,8.6,.7)),17:((1.0,1.2,.4),(4.2,4.4,.4),(7.45,7.65,.4),(10.6,10.8,.4)),18:((.45,3.55,.55),(7.2,10.2,.55)),19:((.2,4.1,.4),(9.1,12.6,.4)),20:(),21:((3.05,3.39,.25),(9.45,9.8,.25)),22:((5.85,6.95,.35),(12.2,12.8,.35)),23:((11.45,12.75,.4),),24:((1.42,1.76,.4),(4.62,4.96,.4),(7.82,8.16,.4),(11.02,11.36,.4)),25:()}
PIL={0:((.12,.54),(9.15,9.57)),1:(),2:(),3:(),4:(),5:(),6:((.2,.5),(12.3,12.6)),7:(),**{k:() for k in range(8,26)}}
WIN_={0:((.9,2.5,.85),(10.3,11.9,.85),(6.9,8.4,.85)),1:((.7,2.7,.8),(8.9,10.9,.8)),2:((.8,2.7,.55),(4.3,5.7,.55)),3:((.6,2.3,.7),(5.3,7.0,.7)),4:((.8,2.3,.85),(7.2,8.7,.85)),5:((.5,2.2,.7),(6.9,8.4,.7)),6:((1.0,2.15,.6),(10.9,12.05,.6)),7:((.7,2.3,.8),(6.6,8.2,.8)),8:((2.8,3.75,.95),(4.4,5.5,.95)),9:((.45,1.55,1.05),(5.1,6.2,1.05),(8.35,9.5,1.05)),10:((.65,1.45,.95),(5.45,6.25,.95),(7.0,7.8,.95)),11:((.65,1.75,.95),(5.15,6.2,.95),(7.6,8.7,.95)),12:((.55,1.8,.85),(2.6,3.8,.85),(4.75,6.0,.85)),13:((1.6,2.4,.95),(3.6,4.6,.95),(9.2,10.1,.95)),14:((.55,1.35,1.0),(5.3,6.1,1.0)),15:((5.1,5.95,.85),(6.8,7.7,.85),(8.6,9.4,.85)),16:((.8,1.95,.95),(8.9,9.9,.95)),17:((1.35,2.0,.8),(5.6,6.3,.8)),18:((4.45,5.2,1.0),(5.85,6.6,1.0),(11.0,11.75,1.0)),19:((4.8,5.55,1.0),(6.4,7.15,1.0),(7.7,8.45,1.0)),20:((.8,2.1,.9),(4.1,4.9,.9),(6.7,8.0,.9),(10.0,11.3,.9)),21:((.45,1.2,.9),(2.05,2.8,.9),(5.25,6.0,.9),(6.85,7.6,.9)),22:((.65,1.6,.95),(2.75,3.7,.95),(7.1,8.0,.95),(9.2,10.1,.95)),23:((3.45,4.6,.9),(5.25,6.4,.9),(10.2,11.0,.7)),24:((.4,1.2,.7),(2.0,2.8,.7),(5.2,6.0,.7),(8.4,9.2,.7)),25:()}
SIDE=((.76,.71,.60),(.72,.72,.69),(.60,.57,.52),(.19,.20,.21),(.36,.36,.36),(.34,.42,.43),(.60,.50,.37),(.66,.63,.57),(.70,.49,.20),(.70,.71,.68),(.70,.71,.69),(.74,.68,.56),(.55,.50,.40),(.68,.70,.71),(.50,.19,.09),(.66,.57,.44),(.72,.70,.64),(.74,.77,.79),(.72,.72,.70),(.70,.71,.70),(.60,.60,.59),(.70,.69,.66),(.66,.64,.59),(.38,.12,.055),(.70,.70,.69),(.05,.05,.055))
def relief(b,P,st,t,lo,h,ok,W_,own):
    k=KN(st);sd=[a*c*.95 for a,c in zip(SIDE[k],t)];y0=lo if lo else 1.2;y1=h-.75;dt=tuple(v*1.08 for v in t);lit=0
    if y1-y0<3: return
    for q in range(len(P)):
        a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=float(np.linalg.norm(c-a))
        if l<8: continue
        u=(c-a)/l;n=np.array([-u[1],u[0]]);M=max(1,round(l/12.8));sc=l/(12.8*M);ry=math.atan2(-u[1],u[0])
        for m in range(M):
            for x0,x1,d in LOG[k]:
                s0,s1=(m*12.8+x0)*sc,(m*12.8+x1)*sc;mid=a+u*(s0+s1)/2
                if not ok(mid) or W_.a1(W_.bld,*(mid+n*(d+1.3)))>60: continue
                f=a+n*d;p0,p1=f+u*s0,f+u*s1;b0,b1=a+u*s0,a+u*s1;U0,U1=m*12.8+x0,m*12.8+x1;D=(p0,p1,b0,b1)
                quad(st,(p0[0],y0,p0[1]),(p1[0],y0,p1[1]),(p1[0],y1,p1[1]),(p0[0],y1,p0[1]),tint=dt,uv=[(U0,y0),(U1,y0),(U1,y1),(U0,y1)])
                quad('plain',(b0[0],y0,b0[1]),(p0[0],y0,p0[1]),(p0[0],y1,p0[1]),(b0[0],y1,b0[1]),tint=sd);quad('plain',(p1[0],y0,p1[1]),(b1[0],y0,b1[1]),(b1[0],y1,b1[1]),(p1[0],y1,p1[1]),tint=sd)
                quad('roof',(p0[0],y1,p0[1]),(p1[0],y1,p1[1]),(b1[0],y1,b1[1]),(b0[0],y1,b0[1]),tint=(.42,.42,.43))
                if y0<16: quad('plain',(b0[0],y0,b0[1]),(b1[0],y0,b1[1]),(p1[0],y0,p1[1]),(p0[0],y0,p0[1]),tint=[v*.6 for v in sd])
            for x0,x1 in PIL[k]:
                s0,s1=(m*12.8+x0)*sc,(m*12.8+x1)*sc;mid=a+u*(s0+s1)/2+n*.1
                if ok(mid): box('plain',mid[0],y0,mid[1],s1-s0,y1-y0,.42,ry=ry,tint=[v*1.1 for v in sd],skip='y-')
            # в редких окнах горит свет: в доме ещё кто-то живёт
            if RN.random()<.05 and lit<3:
                x0,x1,yb=WIN_[k][RN.randrange(len(WIN_[k]))];fl=RN.randrange(1,max(2,int((h-2)/3.2)));y=fl*3.2+yb+.12
                if y>lo and y+1.4<h-.6:
                    s0,s1=(m*12.8+x0+.1)*sc,(m*12.8+x1-.1)*sc;p0,p1=a+u*s0+n*.06,a+u*s1+n*.06
                    if ok((p0+p1)/2): lit+=1;quad('emit',(p0[0],y,p0[1]),(p1[0],y,p1[1]),(p1[0],y+1.35,p1[1]),(p0[0],y+1.35,p0[1]),tint=RN.choice(((.30,.15,.045),(.24,.13,.05),(.34,.17,.05))))
    # верхний этаж с отступом
    g=b['g'].buffer(-1.7,join_style=2)
    if own and h>17 and g.geom_type=='Polygon' and g.area>45 and hs(b['i'],'att')<.8:
        Q=orient(list(g.exterior.coords)[:-1]);bwall('fac_dark',Q,h+.2,h+3.0,(.20,.24,.27),60,None);cornice(Q,h+2.9,.35,.35,[min(.8,v*1.05) for v in t],None);rooft(Q,h+3.2,(.42,.42,.43),None)
import texts
def entrance(P,q,b,ac):
    """подъезд: портал, остеклённый тамбур, козырёк со светильником, крыльцо, пандус с поручнем, лавка, урна, номер"""
    a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=float(np.linalg.norm(c-a))
    if l<8: return
    u=(c-a)/l;n=np.array([-u[1],u[0]]);ry=math.atan2(n[0],n[1]);k=max(1,round(l/12.8));w=l/k;v=hs(b['i'],'en');AC=[ac,(.46,.10,.05),(.55,.33,.05),(.08,.26,.40),(.10,.30,.16),(.10,.10,.11)][int(v*6)];ST=(.62,.61,.58)
    for e in range(min(k,5)):
        if k>2 and e%2 and hs(b['i'],q,e)<.35: continue
        f=a+u*(w*(e+2.3/12.8));at=lambda s,o:f+u*s+n*o
        if DSIDE is None and any(math.hypot(f[0]+n[0]*2-x,f[1]+n[1]*2-z)<5 for x,z in PL.YPT): continue
        for s in(-1,1): g=at(s*1.62,.75);box('plain',g[0],0,g[1],.34,3.35,1.5,ry=ry,tint=AC,skip='y-')
        g=at(0,.95);box('plain',g[0],3.1,g[1],3.9,.42,2.2,ry=ry,tint=AC);box('snow',g[0],3.52,g[1],3.8,.13,2.1,ry=ry,tint=(.62,.62,.61));g=at(0,2.0);box('steel',g[0],3.2,g[1],3.4,.12,.1,ry=ry,tint=(.62,.64,.66))
        g=at(0,.10);box('dark',g[0],.15,g[1],2.9,2.95,.2,ry=ry,skip='z-y-')
        for s in(-.72,.72): g=at(s,.24);box('carglass',g[0],.35,g[1],1.2,2.05,.05,ry=ry,tint=(.10,.13,.15),skip='z-')
        for s in(-1.42,-.06,.06,1.42): g=at(s,.27);box('steel',g[0],.15,g[1],.09,2.4,.08,ry=ry,tint=(.40,.42,.44),skip='y-z-')
        g=at(0,.27);box('steel',g[0],2.48,g[1],2.9,.10,.08,ry=ry,tint=(.40,.42,.44));g=at(.16,.33);box('steel',g[0],1.1,g[1],.04,.5,.05,ry=ry,tint=(.7,.7,.7))
        g=at(1.62,1.53);box('steel',g[0],1.25,g[1],.18,.36,.05,ry=ry,tint=(.55,.57,.60));g=at(-1.62,1.53);box('plain',g[0],2.35,g[1],.30,.30,.04,ry=ry,tint=(.06,.20,.45))
        for h_,o,ww in((.30,1.0,3.9),(.15,1.35,4.3)): g=at(0,o);box('granite',g[0],0,g[1],ww,h_,o*2-.1,ry=ry,tint=ST,skip='y-')
        s0,s1=1.95,4.6;A,B_,C_,D2=at(s0,1.05),at(s1,1.05),at(s1,2.15),at(s0,2.15);quad('concrete',(A[0],.30,A[1]),(D2[0],.30,D2[1]),(C_[0],.02,C_[1]),(B_[0],.02,B_[1]),tint=ST)
        qn=[(D2[0],0,D2[1]),(C_[0],0,C_[1]),(C_[0],.02,C_[1]),(D2[0],.30,D2[1])];quad('concrete',*qn,tint=ST)
        for y in(.55,.95): g0,g1=at(s0,2.1),at(s1,2.1);tube('steel',[(g0[0],.3+y,g0[1]),(g1[0],y,g1[1])],.03,4,(.62,.64,.66))
        for s in(s0,s1): g=at(s,2.1);box('steel',g[0],0,g[1],.05,1.27 if s==s0 else .97,.05,ry=ry,tint=(.62,.64,.66),skip='y-')
        if e%2==0 and w>8.5:
            g=at(-3.4,.75);box('wood',g[0],.42,g[1],1.6,.07,.45,ry=ry,tint=(.70,.48,.30));g=at(-3.4,.56);box('wood',g[0],.62,g[1],1.6,.34,.05,ry=ry,tint=(.70,.48,.30))
            for s in(-3.95,-2.85): g=at(s,.72);box('dark',g[0],0,g[1],.07,.43,.4,ry=ry)
            g=at(-2.35,.7);cyl('plain',(g[0],0,g[1]),(g[0],.6,g[1]),.17,.2,7,(.12,.12,.13))
def deck(d,W_,ok,cl,P_,TR,RN_):
    """поднятый двор: стена с въездом в паркинг, лестницы, перила, плитка, площадки, клумбы с деревьями"""
    D=d['h'];g_=d['g'];big_=d.get('g_') or d['y']==9999;C=np.array(g_.exterior.coords);ccw=g_.exterior.is_ccw;BL=[B[k] for k in BT.query(g_) if B[k]['dk'] is d];U=unary_union([b['g'] for b in BL]);S=[np.array(q) for q in d['s']];V=[np.array(q) for q in d['w']];area('n')
    c=g_.intersection(cl).difference(U.buffer(-.4))
    for q in(c.geoms if hasattr(c,'geoms') else[c]):
        if q.geom_type=='Polygon' and q.area>1:
            q=orient_poly(q.simplify(.05));H_=[list(r.coords)[:-1] for r in q.interiors];polyh('pave',list(q.exterior.coords)[:-1],H_,D,(.92,.86,.78))
    # пол для ног: полосы вдоль длинной стороны
    R_=g_.minimum_rotated_rectangle;rc=np.array(R_.exterior.coords)[:4];e0,e1=rc[1]-rc[0],rc[2]-rc[1];ex=e0 if np.hypot(*e0)>np.hypot(*e1) else e1;an=math.atan2(ex[1],ex[0]);ca,sa=math.cos(an),math.sin(an);L=affine_transform(g_,[ca,sa,-sa,ca,0,0]);x0,y0,x1,y1=L.bounds;T=[]
    for y in np.arange(y0,y1,.6):
        a_,b_=(LineString([(x0-1,q),(x1+1,q)]) for q in(y+.06,min(y+.54,y1-.03)));l1,l2=L.intersection(a_),L.intersection(b_);l2=affine_transform(l2,[1,0,0,1,0,a_.coords[0][1]-b_.coords[0][1]]);ln=l1.buffer(.02).intersection(l2)
        for s_ in(ln.geoms if hasattr(ln,'geoms') else[ln]):
            if s_.is_empty or s_.length<.4: continue
            a,b,_,_=s_.bounds[0],s_.bounds[2],0,0;h_=min(.6,y1-y)
            for t in T:
                if abs(t[3]-y)<1e-6 and abs(t[0]-a)<.3 and abs(t[1]-b)<.3 and t[3]-t[2]<22: t[3]=y+h_;break
            else: T.append([a,b,y,y+h_])
    for a,b,c0,c1 in T:
        for k in range(max(1,int((b-a)/30))):
            n_=max(1,int((b-a)/30));u0=a+(b-a)*k/n_;u1=a+(b-a)*(k+1)/n_;mx,my=(u0+u1)/2,(c0+c1)/2;w=(mx*ca-my*sa,mx*sa+my*ca)
            if ok(w): solid(w[0],w[1],(u1-u0)/2,(c1-c0)/2,-.5,D,-an)
    # стены, перила
    area('n')
    for a,b in zip(C,C[1:]):
        l=np.hypot(*(b-a))
        if l<.3: continue
        u=(b-a)/l;n=np.array([u[1],-u[0]])*(1 if ccw else -1);k=max(1,int(math.ceil(l/3.2)));ry=math.atan2(n[0],n[1])
        for e in range(k):
            p,q=a+u*l*e/k,a+u*l*(e+1)/k;m=(p+q)/2
            if not ok(m) or U.distance(Point(*m))<.75: continue
            area('n');f=[(p[0],0,p[1]),(q[0],0,q[1]),(q[0],D,q[1]),(p[0],D,p[1])];nn=np.cross(np.array(f[1])-f[0],np.array(f[3])-f[0]);f=f if nn[0]*n[0]+nn[2]*n[1]>0 else [f[1],f[0],f[3],f[2]]
            wd=l/k;gl=big_ and e%4!=3
            if big_:
                quad('granite',*f,tint=(.40,.39,.37));area('d');o=m+n*.08
                if gl: box('fac_dark',o[0],.35,o[1],wd*.94,D-1.5,.12,ry=ry,tint=(.16,.26,.33),skip='z-y-');o=m+n*.16;box('plain',o[0],D-1.05,o[1],wd*.98,.75,.12,ry=ry,tint=(.10,.11,.12),skip='z-')
            else:
                quad('concrete',*f,tint=(.80,.76,.69));area('d')
                if e%2==0 and l>5 and all(np.hypot(*(m-t[:2]))>3.4 for t in S+V): o=m+n*.04;box('dark',o[0],1.7,o[1],wd*.7,.75,.08,ry=ry,skip='z-');[box('steel',o[0]+n[0]*.05,1.76+y*.16,o[1]+n[1]*.05,wd*.68,.05,.06,ry=ry,tint=(.45,.47,.49),skip='z-x-x+') for y in range(4)]
            iv=[(0.,wd)]      # проёмы под лестницы
            for t in S:
                v=t[:2]-p;c_=v@u
                if abs(v@n)<.6: iv=[q for a_,b_ in iv for q in((a_,min(b_,c_-1.80)),(max(a_,c_+1.80),b_)) if q[1]-q[0]>.15]
            for a_,b_ in iv:
                o=p+u*(a_+b_)/2-n*.16;w_=b_-a_;box('concrete',o[0],D,o[1],w_+.04,.22,.34,ry=ry,tint=(.86,.84,.80));solid(o[0],o[1],w_/2+.02,.12,D-.2,D+1.15,-math.atan2(u[1],u[0]))
                for y in(.62,1.1): box('steel',o[0],D+y,o[1],w_+.03,.05,.05,ry=ry,tint=(.30,.31,.33),skip='x-x+')
                for t in np.arange(.1,w_,.42 if w_<4 else .6): s=p+u*(a_+t)-n*.16;box('steel',s[0],D+.2,s[1],.035,.92,.035,ry=ry,tint=(.30,.31,.33),skip='y+y-')
    # лестницы
    for t in S:
        m,n=t[:2],t[2:];u=np.array([-n[1],n[0]]);ry=math.atan2(n[0],n[1])
        if not ok(m): continue
        k=int(round(D/.30));area('n')
        for e in range(k):
            y=D-(e+1)*D/(k+1);o=m+n*(.17+e*.34);box('concrete',o[0],0,o[1],3.3,y,.35,ry=ry,tint=(.90,.88,.84),skip='z-y-');solid(o[0],o[1],1.65,.18,0,y,ry)
        o=m-n*.42;solid(o[0],o[1],1.65,.46,0,D,ry);ln=k*.34;area('d')
        for sg in(-1,1):
            A=m+u*sg*1.72;E_=A+n*(ln+.2);f=[(A[0],0,A[1]),(E_[0],0,E_[1]),(E_[0],.35,E_[1]),(A[0],D+.12,A[1])]
            for w in(0,.18):
                g=[(x+u[0]*sg*w,y,z+u[1]*sg*w) for x,y,z in f];quad('granite',*g,tint=(.55,.53,.49));quad('granite',*g[::-1],tint=(.55,.53,.49))
            g0,g1=[(x+u[0]*sg*.18,y,z+u[1]*sg*.18) for x,y,z in(f[3],f[2])];quad('granite',f[3],f[2],g1,g0,tint=(.62,.6,.56));quad('granite',g0,g1,f[2],f[3],tint=(.62,.6,.56))
            tube('steel',[(A[0],D+1.05,A[1]),(E_[0],1.25,E_[1])],.035,5,(.62,.64,.66));c_=(A+E_)/2;solid(c_[0],c_[1],.10,ln/2,0,D+.2,ry)
            for w in(0,.33,.66,1.): p=A+(E_-A)*w;box('steel',p[0],D*(1-w)+.1,p[1],.05,1.0,.05,ry=ry,tint=(.62,.64,.66),skip='y+y-')
    # въезд в паркинг
    for t in V:
        m,n=t[:2],t[2:];u=np.array([-n[1],n[0]]);ry=math.atan2(n[0],n[1])
        if not ok(m): continue
        area('d');at=lambda s,o:m+u*s+n*o;g=at(0,.05);box('dark',g[0],.02,g[1],4.0,2.55,.1,ry=ry,skip='z-');gd=hs(round(m[0]),'gt')
        if gd<.6:
            y_=0 if gd<.35 else 1.2
            for y in np.arange(y_,2.45,.30): g=at(0,.12);box('steel',g[0],.04+y,g[1],3.9,.27,.05,ry=ry,rz=.04 if gd<.12 else 0,tint=(.44,.46,.48),skip='z-')
        for s in(-2.2,2.2): g=at(s,.35);box('plain',g[0],0,g[1],.42,2.95,.7,ry=ry,tint=(.55,.38,.03),skip='y-');[box('dark',*(lambda q:(q[0],.25+k*.6,q[1]))(at(s,.71)),.43,.26,.03,ry=ry,skip='z-') for k in range(3)]
        g=at(0,.7);box('plain',g[0],2.6,g[1],4.9,.6,1.4,ry=ry,tint=(.14,.15,.16));g=at(0,1.42);box('plain',g[0],2.66,g[1],.52,.48,.04,ry=ry,tint=(.05,.18,.52));texts.put('P',g[0]+n[0]*.03,2.74,g[1]+n[1]*.03,ry,.34,.02,'plain',(.75,.75,.75));g=at(1.5,1.42)
        texts.put('ПАРКИНГ',g[0],2.80,g[1],ry,.2,.02,'plain',(.70,.70,.70));g=at(-2.7,2.6);box('plain',g[0],0,g[1],.3,1.0,.3,ry=ry,tint=(.55,.38,.03));p0,p1=at(-2.6,2.6),at(1.0,2.6);tube('plain',[(p0[0],.95,p0[1]),(p1[0],.95 if gd<.5 else 2.6,p1[1])],.05,5,(.70,.12,.08));solid(m[0]+n[0]*.3,m[1]+n[1]*.3,2.1,.4,0,3,ry)
    # двор сверху
    Y=g_.difference(U.buffer(3.4)).buffer(-2.2);Y=max(Y.geoms,key=lambda q:q.area) if hasattr(Y,'geoms') and len(Y.geoms) else Y
    if Y.is_empty: return
    r=random.Random(int(abs(C[0][0]*7+C[0][1])));N=max(1,min(26,int(Y.area/210)));pts=[];bx=Y.bounds;kind=['play','gaz','ring','sport','garden','ring','garden']
    for _ in range(N*30):
        if len(pts)>=N: break
        p=np.array([r.uniform(bx[0],bx[2]),r.uniform(bx[1],bx[3])]);R1=5.2 if len(pts)<4 else 3.2
        if Y.contains(Point(*p).buffer(R1*.8)) and all(np.hypot(*(p-q[0]))>R1+q[1]+.8 for q in pts) and all(np.hypot(*(p-(t[:2]-t[2:]*3)))>R1+1 for t in S): pts.append((p,R1,kind[len(pts)%7]))
    disc_=lambda p,R1,t,y:mb.poly('dark',[(p[0]+R1*math.cos(a),p[1]+R1*math.sin(a)) for a in np.linspace(0,6.2832,21)[:-1]][::-1],D+y,True,tuple(v/.012 for v in t))
    def bed(p,R1,k=10,gap=2):
        area('d')
        for e in range(k):
            if e%k<gap: continue
            a0,a1=e/k*6.2832,(e+1)/k*6.2832;am=(a0+a1)/2;q=(p[0]+R1*math.cos(am),p[1]+R1*math.sin(am));ln=2*R1*math.sin(math.pi/k)+.1;box('granite',q[0],D,q[1],ln,.45,.35,ry=-am-math.pi/2,tint=(.66,.63,.58),skip='y-');q2=(p[0]+(R1-.6)*math.cos(am),p[1]+(R1-.6)*math.sin(am));box('plain',q2[0],D,q2[1],ln*.9,.80,.7,ry=-am-math.pi/2,tint=(.045,.06,.035),skip='y-')
    for p,R1,kd in pts:
        if not ok(p): continue
        a=r.uniform(0,6.28);M=R(0,a,0);W=lambda x,z:(p[0]+(M@np.array([x,0,z]))[0],p[1]+(M@np.array([x,0,z]))[2]);area('d')
        if kd=='play': disc_(p,R1,(.32,.09,.05),.03);disc_(p,R1*.55,(.42,.30,.05),.045);P_('slide',*W(-2.6,0),a);P_('swing',*W(2.0,-2),a);P_('karus',*W(1.4,2.2),a);P_('bench',*W(0,4.6),a+math.pi)
        elif kd=='gaz': bed(p,R1);P_('gazeb',p[0],p[1],a)
        elif kd=='sport': disc_(p,R1,(.05,.20,.08),.03);[(box('steel',*(lambda q:(q[0],D,q[1]))(W(x,0)),.12,2.9,.12,ry=a,tint=(.5,.5,.52)),box('plain',*(lambda q:(q[0],D+2.5,q[1]))(W(x*.97,0)),.06,.9,1.4,ry=a,tint=(.62,.62,.6))) for x in(-R1*.85,R1*.85)];P_('bench',*W(0,4.4),a+math.pi)
        else:
            bed(p,R1,12,3 if kd=='ring' else 2)
            for k in range(3 if R1>4 else 1): e=k*2.09+a;TR.append(['birch' if r.random()<.6 else'fir',round(p[0]+R1*.42*math.cos(e),2),round(p[1]+R1*.42*math.sin(e),2),round(r.uniform(0,6.28),2),round(r.uniform(.5,.85),2),D])
            if kd=='ring': P_('bench',*W(R1+.9,0),a-math.pi/2)
        q=W(R1*.75,R1*.75);P_('lamps',q[0],q[1],0)
NAMES={'тц':('САПАР','КӨКТЕМ','АСПАН','ЖІБЕК','МЕРЕКЕ','АЛТЫН КҮЗ'),'магазин':('АЗЫҚ-ТҮЛІК','ЖИҺАЗ','ТЕХНИКА','ҚҰРЫЛЫС','КИІМ'),'авто':('АВТОСАЛОН','АВТО ОРТАЛЫҚ'),'школа':('МЕКТЕП',),'больница':('ЕМХАНА',),'спорт':('СПОРТ КЕШЕНІ',),'офис':('БИЗНЕС ОРТАЛЫҚ',)}
def civ(b,P,h,W_,ok):
    """школы, поликлиники, магазины, автосалоны, спорт: свои входы, пояса, козырьки и вывески"""
    u=b['use'];c0=b['g'].centroid;E=[]
    for q in range(len(P)):
        a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=float(np.linalg.norm(c-a))
        if l<7: continue
        d=(c-a)/l;n=np.array([-d[1],d[0]]);m=(a+c)/2;rd=W_.a1(W_.dr,*(m+n*6));E.append((l-min(40,max(0,rd))*.9,q,a,d,n,l))
    if not E: return
    E.sort(key=lambda e:-e[0]);_,q,a,d,n,l=E[0];m=a+d*l/2;ry=math.atan2(n[0],n[1]);v=hs(b['i'],'cv');AC=[(.55,.10,.05),(.62,.40,.04),(.06,.24,.50),(.08,.36,.16),(.50,.22,.04)]
    ac=AC[int(v*5)]
    if u=='школа':
        for k,y in enumerate((4.2,7.5,10.8)):
            if y<h-1.5: cornice(P,y,.55,.10,AC[(int(v*5)+k)%5],ok)
        for e in E:
            for s in np.arange(3.2,e[5]-2,6.4):
                w=e[2]+e[3]*s+e[4]*.16
                if ok(w): box('plain',w[0],4.4,w[1],.34,h-5.2,.32,ry=math.atan2(e[4][0],e[4][1]),tint=AC[int(s/6.4)%5],skip='y-')
    elif u in('тц','магазин'):
        cornice(P,h-.4,1.0,.35,ac,ok);cornice(P,4.0,.6,.9,(.30,.31,.33),ok)
        for e in E[:3]:
            k=min(7,int(e[5]/7))
            for f in range(k):
                w=e[2]+e[3]*e[5]*(f+.5)/k+e[4]*.1
                if h>8 and ok(w) and hs(b['i'],f,e[1])<.8: box('plain',w[0],5.0,w[1],e[5]/k*.74,min(5.5,h-6.4),.16,ry=math.atan2(e[4][0],e[4][1]),tint=AC[(f+e[1])%5] if (f+e[1])%3 else (.50,.50,.48))
    elif u=='авто':
        cornice(P,h-1.6,1.9,.6,(.66,.67,.68),ok)
        for e in E[:3]:
            for s in np.arange(1,e[5],5.):
                w=e[2]+e[3]*s+e[4]*.5
                if ok(w): box('steel',w[0],0,w[1],.3,h-1.6,.3,ry=math.atan2(e[4][0],e[4][1]),tint=(.62,.64,.66))
    elif u=='больница':
        for y in(4.2,7.4): y<h-2 and cornice(P,y,.5,.12,(.06,.30,.24),ok)
    elif u=='спорт': cornice(P,h-1.4,1.8,.7,(.58,.60,.62),ok);cornice(P,h*.5,.5,.2,ac,ok)
    elif u=='храм':
        r=min(5.5,math.sqrt(b['g'].area)*.24)
        if ok((c0.x,c0.y)): lathe('plain',[(r,0),(r,r*.7)],c0.x,h,c0.y,16,(.82,.81,.77));lathe('gold',[(r*1.05*math.cos(t),r*.7+r*1.1*math.sin(t)) for t in np.linspace(0,1.5,8)]+[(.05,r*2.1)],c0.x,h,c0.y,18,(.76,.50,.12))
        return
    if not ok(m) or u not in NAMES or h<6: return
    w=min(9,l*.4);g=m+n*1.7;box('plain',g[0],3.5,g[1],w,.32,3.4,ry=ry,tint=(.56,.57,.58));box('snow',g[0],3.82,g[1],w-.1,.16,3.3,ry=ry,tint=(.62,.62,.61));box('dark',*(lambda e:(e[0],.1,e[1]))(m+n*.08),w*.62,3.1,.16,ry=ry)
    for s in(-.5,.5): g=m+d*w*s*.86+n*3.;box('plain',g[0],0,g[1],.3,3.5,.3,ry=ry,tint=(.6,.6,.6));solid(g[0],g[1],.2,.2,0,3.5)
    N=NAMES[u];nm=N[int(hs(b['i'],'nm')*len(N))];nm='БАЛАБАҚША' if u=='школа' and b['g'].area<420 else nm;sz=min(2.0 if u in('тц',) else 1.3,l*.8/len(nm)/.8);g=m+n*(.75 if u in('тц','магазин','авто') else .5)
    try: texts.put(nm,g[0],(h+1.0 if u=='тц' else h-1.35 if u=='авто' else 4.6),g[1],ry,sz,.2,'plain',(.70,.68,.62) if u!='больница' else (.05,.30,.22))
    except Exception as e: print('вывеска',nm,e)
# ——— дома, которые узнаются по одной детали ———
def _long(P,d):
    d=np.array(d,float);best=None
    for q in range(len(P)):
        a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=np.linalg.norm(c-a)
        if l<3: continue
        u=(c-a)/l;n=np.array([-u[1],u[0]])
        if n@d>.8 and(best is None or l>best[3]): best=(a,u,n,l)
    return best
def h_circ(b,P,h,ok):      # круглые проёмы под крышей, терракотовые вставки, магазины с цветным козырьком
    a,u,n,l=_long(P,(0,-1));ry=math.atan2(n[0],n[1]);k=max(2,round(l/21));TC=(.46,.17,.11);area('d')
    for e in range(k):
        s=l*(e+.5)/k;at=lambda t,o:a+u*(s+t)+n*o;m=at(0,0)
        if not ok(m): continue
        g=at(0,.36);box('plain',g[0],7.2,g[1],2.3,h-14,.72,ry=ry,tint=TC,skip='z-')
        for t in(-1.65,1.65): g=at(t,.12);box('dark',g[0],7.2,g[1],.9,h-13.6,.24,ry=ry,skip='z-')
        g=at(0,.0);v=lambda r,o,y=h-4.0:[(*(at(r*math.cos(t),o)),y+r*math.sin(t)) for t in np.linspace(0,6.2832,25)];O=v(2.25,.62);I=v(1.95,.62);Z=v(1.95,.05)
        for q in range(24):
            f=lambda p:(p[0],p[2],p[1]);quad('plain',f(O[q+1]),f(O[q]),f(I[q]),f(I[q+1]),tint=(.74,.74,.72),two=True);quad('plain',f(I[q+1]),f(I[q]),f(Z[q]),f(Z[q+1]),tint=(.55,.55,.53),two=True);c_=at(0,.05);quad('dark',f(Z[q]),f(Z[q+1]),(c_[0],h-4.0,c_[1]),(c_[0],h-4.0,c_[1]),two=True)
        g=at(0,.25);box('plain',g[0],h-5.7,g[1],2.9,1.1,.4,ry=ry,tint=TC,skip='z-')
    for e in range(int(l/9)):
        s=l*(e+.5)/int(l/9);g=a+u*s+n*1.3
        if not ok(g): continue
        w=l/int(l/9);cc=[(.10,.14,.40),(.10,.14,.40),(.52,.10,.07),(.26,.13,.075),(.26,.13,.075),(.50,.22,.05)][e%6];box('fac_shop',g[0],0,g[1],w,4.4,2.6,ry=ry,tint=(.40,.36,.33));g=a+u*s+n*1.6;box('plain',g[0],4.3,g[1],w-.1,1.15,3.4,ry=ry,tint=cc);box('snow',g[0],5.45,g[1],w-.2,.14,3.3,ry=ry,tint=(.62,.62,.61));solid(g[0],g[1],w/2,1.3,0,5,ry)
def h_rom(b,P,h,ok):       # бурый пояс на втором-третьем этаже, угловые ризалиты, широкая лестница
    a,u,n,l=_long(P,(1,0)) or _long(P,(0,1));ry=math.atan2(n[0],n[1]);area('d');m=a+u*l/2
    if not ok(m): return
    g=m+n*.18;box('plain',g[0],4.4,g[1],l*.62,.7,.6,ry=ry,tint=(.62,.44,.24))
    for y in(5.6,7.0,8.6,10.2): g=m+n*.2;box('plain',g[0],y,g[1],l*.62,.55,.5,ry=ry,tint=(.36,.17,.10),skip='z-')
    for s in np.linspace(-.31,.31,9): g=m+u*l*s+n*.2;box('plain',g[0],5.1,g[1],.5,6.0,.55,ry=ry,tint=(.36,.17,.10),skip='z-y-')
    for sg in(-1,1): g=m+u*sg*(l/2-l*.07)+n*.4;box('plain',g[0],0,g[1],l*.15,h*.9,1.,ry=ry,tint=(.72,.72,.70),skip='z-');box('plain',g[0],h*.9,g[1],l*.17,.6,1.3,ry=ry,tint=(.62,.61,.58))
    for k in range(6): g=m+n*(.6+k*.36);box('granite',g[0],0,g[1],7.5,1.2-k*.2,.4,ry=ry,tint=(.62,.61,.58),skip='z-y-')
    g=m+n*.35;box('dark',g[0],1.2,g[1],5.,2.7,.3,ry=ry);box('steel',g[0],3.9,g[1],8.5,.3,1.6,ry=ry,tint=(.30,.31,.33));solid(g[0]+n[0]*1.2,g[1]+n[1]*1.2,3.8,1.4,0,.6,ry)
def h_open(b,P,h,ok):      # открытая рама над крышей
    area('d')
    for q in range(len(P)):
        a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=np.linalg.norm(c-a)
        if l<4 or not ok((a+c)/2): continue
        u=(c-a)/l;ry=math.atan2(-u[1],u[0]);m=(a+c)/2;box('plain',m[0],h+2.6,m[1],l+.4,.7,.6,ry=ry,tint=(.16,.42,.32));[box('plain',*(lambda g:(g[0],h+.3,g[1]))(a+u*t),.7,2.4,.6,ry=ry,tint=(.16,.42,.32)) for t in np.arange(.3,l,3.4)]
def h_mar(b,P,h,ok):       # бордовый низ в два этажа
    area('d');Q=grow(P,.10);bwall('plain',Q,4.3,7.6,(.20,.035,.035),30,ok);cornice(P,7.5,.3,.3,(.55,.54,.50),ok)
def h_band(b,P,h,ok):      # белые ленты между синими стёклами, этажи чуть сдвинуты
    area('d')
    for k,y in enumerate(np.arange(4.2,h+.5,4.0)): bwall('plain',grow(P,.35+.55*(k%2)),y,y+1.0,(.74,.75,.75),40,ok);cornice(P,y+.9,.12,.9,(.62,.62,.62),ok)
HERO={7909:h_circ,7451:h_band,7674:h_rom,7504:h_open,7906:h_mar}
DSIDE=None
def house(b,W_,ok,cl,i,j):
    """дом на стилобате: сам дом поднят, снизу — торговый цоколь"""
    global DSIDE
    d=b['dk']
    if not d: DSIDE=None;return house_(b,W_,ok,cl,i,j)
    P=[p for q,p in enumerate(b['P']) if math.hypot(p[0]-b['P'][q-1][0],p[1]-b['P'][q-1][1])>.35];D=d['h'];E=[]
    for q in range(len(P)):
        a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=np.linalg.norm(c-a)+1e-9;u=(c-a)/l;n=np.array([-u[1],u[0]]);m=(a+c)/2+n*1.6;E.append((a,u,l,d['g'].contains(Point(*m))))
    def side(p):
        p=np.array(p,float)[:2];return min(E,key=lambda e:np.hypot(*(p-(e[0]+e[1]*min(e[2],max(0,(p-e[0])@e[1]))))))[3]
    k0={k:len(v['p']) for k,v in mb.A.items()};c0=len(mb.COL);DSIDE=side;house_(b,W_,ok,cl,i,j);DSIDE=None
    for k,v in mb.A.items():
        for q in range(k0.get(k,0),len(v['p'])): v['p'][q]=v['p'][q]+np.array([0,D,0])
    for c in mb.COL[c0:]: c[5]=0 if c[5]<=.01 else c[5]+D;c[6]+=D
    area('n');out=lambda p:ok(p) and not side(p);bwall('fac_shop',P,0,D,(.34,.34,.34),14,out,[1.4]);area('d');cornice(P,D-.35,.5,.35,(.30,.31,.33),out)
def house_(b,W_,ok,cl,i,j):
    """ближний облик"""
    st,gb,t,cot=look(b);P=b['P'];h=b['h'];y=b['y'];a=b['g'].area
    P=[p for q,p in enumerate(P) if math.hypot(p[0]-P[q-1][0],p[1]-P[q-1][1])>.35]
    if len(P)<3: return
    own=ok(np.array([b['g'].centroid.x,b['g'].centroid.y]));area('n')
    if y<2.5:
        for q in range(len(P)):
            c0,c1=np.array(P[q]),np.array(P[(q+1)%len(P)]);l=np.linalg.norm(c1-c0)
            if l<.15: continue
            u=(c1-c0)/l;n=np.array([-u[1],u[0]]);k=max(1,int(math.ceil(l/40)))
            for e in range(k):
                m=c0+(c1-c0)*(e+.5)/k
                if ok(m): c=m-n*.35;solid(c[0],c[1],l/k/2,.35,0,min(h,30),math.atan2(-u[1],u[0]))
    if b['i'] in MESH: meshb(b,cl);return
    if y>2.5: bwall(st,P,y,h,t,30,ok);rooft(P,h,(.42,.42,.43),cl);return
    if cot:
        hw=max(2.6,h-(1.4 if a<100 else .4));bwall(st,P,0,hw,t,30,ok,[1.4]);area('d')
        if own: hip(grow(P,.45),hw,min(3.2,1.2+a**.5*.12),[(.30,.10,.07),(.10,.16,.13),(.20,.21,.23),(.28,.20,.13)][int(hs(b['i'],9)*4)])
        rooft(grow(P,.45),hw-.02,(.3,.3,.3),cl);return
    if b['use']=='храм' and h>4: bwall(st,P,0,h,t,30,ok,[1.4]);cornice(P,h-.2,.6,.4,t,ok);rooft(P,h,(.5,.5,.5),cl);civ(b,P,h,W_,ok);return
    if gb is None: bwall(st,P,0,h,t,30,ok,[1.4]);rooft(P,h,(.40,.40,.41),cl);return
    if b['i'] in land.LAZ:
        bwall('fac_shop',P,0,4.2,(.60,.42,.10),14,ok,[1.4]);bwall('plain',P,4.2,h,land.AZ,26,ok,YS);cornice(P,4.05,.5,.55,(.62,.46,.14),ok);cornice(P,h-.1,.8,.35,land.AZ,ok);rooft(P,h+.6,(.42,.42,.43),cl);land.azur(b,P,h,ok,own);area('d')
        if b['i']==1837: land.rentad(P,ok)
        for q in range(len(P)): 
            c_=(np.array(P[q])+P[(q+1)%len(P)])/2
            if ok(c_) and math.dist(P[q],P[(q+1)%len(P)])>12: entrance(P,q,b,(.62,.46,.14))
        return
    if b['i'] in land.SWP:       # белый с синим: этажи лентами, верх уступами-террасами
        bwall('fac_shop',P,0,4.2,(.72,.74,.76),14,ok,[1.4]);cornice(P,4.05,.5,1.2,land.SWT,ok);y=4.2;g=b['g'];hs_=[h*.62,h*.76,h*.88,h]
        for k_,y1 in enumerate(hs_):
            q_=g if k_==0 else g.buffer(-1.9*k_,join_style=2);q_=max(q_.geoms,key=lambda e:e.area) if hasattr(q_,'geoms') else q_
            if q_.is_empty or q_.area<60: break
            Q_=orient(list(q_.exterior.coords)[:-1]);bwall('fac_sw',Q_,y,y1,land.SWT,26,ok,YS);cornice(Q_,y1-.2,1.0,.45,land.SWT,ok);rooft(Q_,y1+.5,(.42,.42,.43),cl);y=y1
        area('d')
        for q in range(len(P)):
            c_=(np.array(P[q])+P[(q+1)%len(P)])/2
            if ok(c_) and math.dist(P[q],P[(q+1)%len(P)])>12: entrance(P,q,b,(.30,.42,.56))
        return
    if b['i'] in land2.MED: land2.med(b,P,h,ok,cl,own,sys.modules[__name__]);return
    if b['i'] in land2.GQA or b['i'] in land2.GQT or b['i']==land2.GQB: land2.gq(b,P,h,ok,cl,own,sys.modules[__name__]);return
    if gb=='fac_kmgb' and h>12:      # каменные дома круглой площади и соседи высотки: пилястры и пояса
        ct=(.84,.82,.76) if b['i'] in(2280,2282,3900,3902) else (.78,.72,.62) if st=='fac_kmg' else(.74,.65,.52);st='fac_st' if st=='fac_kmg' else st;t=(.70,.66,.585) if st=='fac_st' else t;bwall('fac_kmgb',P,0,7.4,(.36,.28,.23) if st=='fac_st' else(.50,.42,.33),14,ok,[1.4]);bwall(st,P,7.4,h,t,26,ok,YS);cornice(P,7.1,.8,.5,ct,ok);cornice(P,h-6.8,.6,.4,ct,ok);cornice(P,h-.2,1.2,.8,ct,ok);rooft(P,h+1.0,(.42,.42,.43),cl);area('d');L_=0.
        for q in range(len(P)):
            a_,c1=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l_=float(np.linalg.norm(c1-a_));u_=(c1-a_)/l_;n_2=np.array([-u_[1],u_[0]]);ry_=math.atan2(-u_[1],u_[0]);s_=(4.4-L_%4.4)%4.4
            while s_<l_:
                e_=a_+u_*s_+n_2*.28
                if ok(e_): box('plain',e_[0],7.6,e_[1],.85,h-14.2,.62,ry=ry_,tint=ct,skip='y+y-z-')
                if st=='fac_st' and s_+4.4<l_+.1:
                    e_=a_+u_*(s_+2.2)+n_2*.12
                    if ok(e_): box('fac_kg',e_[0],10,e_[1],2.5,h-18.5,.3,ry=ry_,tint=(.42,.37,.32),skip='z-')
                s_+=4.4
            L_+=l_
            if l_>12 and ok((a_+c1)/2): entrance(P,q,b,ct)
        return
    D_=tuple(min(.80,x*1.05+.02) for x in((.62,.55,.43),(.60,.60,.58),(.20,.17,.15),(.42,.42,.41),(.40,.40,.38),(.62,.63,.63),(.46,.38,.28),(.56,.53,.48),(.27,.15,.09),(.68,.68,.66),(.60,.26,.06),(.13,.42,.42),(.24,.16,.12),(.13,.14,.15),(.70,.70,.68),(.64,.60,.53),(.13,.27,.18),(.70,.73,.76),(.70,.70,.68),(.30,.065,.055),(.24,.25,.25),(.36,.16,.08),(.62,.60,.55),(.60,.56,.47),(.72,.72,.71),(.10,.10,.11))[KN(st)]) if TXM(st) else tuple(min(.6,x*1.2+.04) for x in t)
    lo=4.2 if h>7 else 0
    if lo and DSIDE: bwall(gb,P,0,lo,t if gb!='fac_shop' else(.36,.35,.33),14,lambda p:ok(p) and DSIDE(p),[1.4]);bwall(st,P,0,lo,t,26,lambda p:ok(p) and not DSIDE(p));cornice(P,lo-.15,.42,.30,D_,ok)
    elif lo: bwall(gb,P,0,lo,t if gb!='fac_shop' else(.36,.35,.33),14,ok,[1.4]);cornice(P,lo-.15,.42,.30,D_,ok)
    bwall(st,P,lo,h,t,26,ok,YS);cornice(P,h-.1,.8 if h>12 else .5,.42,D_,ok);rooft(P,h+(.6 if h>12 else .35),(.42,.42,.43),cl)
    if TXM(st): relief(b,P,st,t,lo,h,ok,W_,own)
    if b['i'] in HERO: HERO[b['i']](b,P,h,ok)
    if TXM(st) and KN(st) in(9,17,13,15,24) and h>34 and own:      # белая рама-пергола на крыше
        p_=np.array(P);c_=p_.mean(0)
        for q in range(len(P)):
            a_,c1=np.array(P[q]),np.array(P[(q+1)%len(P)]);l_=np.linalg.norm(c1-a_)
            if l_<6: continue
            u_=(c1-a_)/l_;m_=(a_+c1)/2;box('plain',m_[0],h+3.0,m_[1],l_+.3,.45,.5,ry=math.atan2(-u_[1],u_[0]),tint=(.72,.73,.72))
            for e_ in np.arange(.2,l_,4.2): g_=a_+u_*e_;box('plain',g_[0],h+.4,g_[1],.35,2.7,.35,ry=math.atan2(-u_[1],u_[0]),tint=(.72,.73,.72),skip='y+y-')
    if h>14 and st[:5]=='fac_t':
        for y_ in([h*.55] if h<30 else[h*.4,h*.72]): cornice(P,y_,.34,.2,D_,ok)
    if b['use'] in('школа','тц','магазин','авто','больница','спорт') or b['use']=='офис' and h>12: civ(b,P,h,W_,ok)
    area('d')
    if own and a>60 and h>10:
        c=b['g'].representative_point();box('concrete',c.x,h+.3,c.y,rr(3,5),rr(2,3.2),rr(3,5),ry=rr(0,3),tint=(.5,.5,.5))
    for q in range(len(P)):
        c0,c1=np.array(P[q]),np.array(P[(q+1)%len(P)]);l=np.linalg.norm(c1-c0)
        if l<9: continue
        u=(c1-c0)/l;nn=np.array([-u[1],u[0]]);ry=math.atan2(nn[0],nn[1]);c=(c0+c1)/2
        if not ok(c): continue
        rd=min(W_.a1(W_.dr,*(c+nn*8)),W_.a1(W_.dp,*(c+nn*5))*1.5)
        if DSIDE and not DSIDE(c) or not DSIDE and rd>13: continue
        if lo and TXM(gb): entrance(P,q,b,D_);continue
        for e in range(min(3,max(1,int(l/26)))):
            f=c0+u*(l*(e+.5)/min(3,max(1,int(l/26))));g=f+nn*.05;box('dark',g[0],.12,g[1],1.9,2.6,.16,ry=ry);g=f+nn*.7;box('concrete',g[0],0,g[1],3.2,.16,1.4,ry=ry,tint=(.7,.7,.7));g=f+nn*.75;box('steel',g[0],2.95,g[1],3.0,.12,1.5,ry=ry,tint=(.32,.33,.35))
            if h>7 and l>16: g=f+nn*.42+u*5.2;id=SHOP[(e*5+q+b['i'])%8];boardb(id if id in signs.RECT else'azyk',g[0],3.4,g[1],ry,4.6,.62)
# ——— эстакада ЛРТ ———
PROF=[(-1.6,5.75),(1.6,5.75),(4.6,6.55),(4.6,6.95),(-4.6,6.95),(-4.6,6.55)];WC=(.92,.94,.96)
def beam(p,q,near,st):
    d=np.array(q)-p;l=np.linalg.norm(d);d/=l;n=np.array([-d[1],d[0]]);w=lambda s,u,y:(p[0]+d[0]*l*s+n[0]*u,y,p[1]+d[1]*l*s+n[1]*u);ry=math.atan2(-d[1],d[0])
    for k in range(6):
        a,b=PROF[k],PROF[(k+1)%6];v=[w(-.01,*a),w(1.01,*a),w(1.01,*b),w(-.01,*b)];nn=np.cross(np.array(v[1])-v[0],np.array(v[3])-v[0]);m=np.array(w(.5,(a[0]+b[0])/2,(a[1]+b[1])/2))-np.array(w(.5,0,6.4));quad('concrete',*(v if nn@m>0 else[v[1],v[0],v[3],v[2]]),tint=WC,sub=9 if near else 0)
    if not near: return
    for s in(-.75,.75): g=w(.5,s,0);box('rust',g[0],6.95,g[2],l+.02,.16,.09,ry=ry,tint=(.8,.6,.5))
    for e in np.arange(.3,l,1.5): g=w(e/l,0,0);box('concrete',g[0],6.93,g[2],.3,.08,2.4,ry=ry,tint=(.75,.75,.75))
    g=w(.5,-1.5,0);box('plain',g[0],7.05,g[2],l,.14,.1,ry=ry,tint=(.8,.48,.05))
    for s in(-1,1):
        if st and s<0: continue
        g=w(.5,s*4.45,0);[box('steel',g[0],y,g[2],l+.05,.07,.07,ry=ry,tint=(.85,.87,.9)) for y in(7.35,7.75,8.1)];box('concrete',g[0],6.95,g[2],l+.05,.28,.2,ry=ry,tint=WC);solid(g[0],g[2],l/2,.15,6.9,9.6,ry)
        for e in np.arange(.6,l,2.4): g=w(e/l,s*4.45,0);box('steel',g[0],6.95,g[2],.1,1.25,.16,ry=ry,tint=(.85,.87,.9))
def pier(p,a):
    pr=[(1.3,0),(1.15,3.2),(1.35,4.4),(2.3,5.6),(2.6,5.75)];M=R(0,a,0);w=lambda u,y,v:tuple((M@np.array([u,0,v]))+[p[0],y,p[1]])
    for i in range(4):
        (h0,y0),(h1,y1)=pr[i],pr[i+1];k=.75
        for v in([(-k,y0,h0),(k,y0,h0),(k,y1,h1),(-k,y1,h1)],[(k,y0,-h0),(-k,y0,-h0),(-k,y1,-h1),(k,y1,-h1)],[(k,y0,h0),(k,y0,-h0),(k,y1,-h1),(k,y1,h1)],[(-k,y0,-h0),(-k,y0,h0),(-k,y1,h1),(-k,y1,-h1)]): quad('concrete',*[w(*e) for e in v],tint=WC)
    solid(p[0],p[1],.75,1.3,0,5.7,a)
import lrt
SEG=[]  # (a,b,линия,s,у станции)
for L in lrt.LINES:
    Q=lrt.samples(L,16.)
    for e,(p,q) in enumerate(zip(Q,Q[1:])): m=((p[0]+q[0])/2,(p[1]+q[1])/2);SEG.append((np.array(p[:2]),np.array(q[:2]),e,any(math.hypot(m[0]-s['x'],m[1]-s['z'])<21 for s in lrt.ST)))
# ——— плитка ———
CC=[(.80,.80,.82),(.10,.11,.13),(.42,.43,.45),(.50,.12,.10),(.10,.14,.28),(.82,.82,.80),(.36,.30,.20),(.55,.56,.58),(.16,.24,.18)]
from props import EXT
from shapely.affinity import affine_transform
from shapely.geometry.polygon import orient as orient_poly
from mapbox_earcut import triangulate_float64 as _tri
def polyh(m,P,HO,y,t):
    V=np.concatenate([np.array(q,float) for q in [P]+HO]);T=_tri(V,np.cumsum([len(q) for q in [P]+HO]).astype(np.uint32)).reshape(-1,3);X=np.stack([V[:,0],np.full(len(V),y),V[:,1]],1);c=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]])[:,1];T=np.where((c<0)[:,None],T[:,::-1],T);mb.raw(m,X,np.tile([0,1.,0],(len(X),1)),V*.5,T,t)
def tile(i,j):
    x0,z0=i*TS,j*TS;x1,z1=x0+TS,z0+TS;cl=sbox(x0,z0,x1,z1);W_=Win(i,j);seed=(i+100)*1000+j+100;RN.seed(seed);np.random.seed(seed)
    mb.A.clear();mb.COL.clear();kit.PROPS.clear();kit.LIGHTS.clear();kit.GLOW.clear();kit.FIRES.clear();ok=lambda p:x0<=p[0]<x1 and z0<=p[1]<z1;near=[B[k] for k in BT.query(cl.buffer(1)) if B[k]['g'].intersects(cl)]
    for b in near: RN.seed(b['i']);house(b,W_,ok,cl,i,j)
    RN.seed(seed+7);area('n')
    for p,q,e,st in SEG:
        m=(p+q)/2
        if not ok(m): continue
        beam(p,q,True,st)
        if e%2==0 and W_.a1(W_.road,*p)<.9 and W_.a1(W_.bld,*p)<50 or e%6==0:
            d=q-p;pier(p,math.atan2(-d[1],d[0]))
    BRC=[land.bpt(s,q[0])[0] for q in land.BRS if q[0].distance(cl)<12 for s in np.arange(4,q[0].length,4.)];BRP=land.bridge(ok) if BRC else []
    # ——— улица по образцу Астаны: бордюр, плиточный тротуар, жёлтая двойная осевая, белые полосы, переходы ———
    area('d')
    def strip(m,A,B,n0,n1,o0,o1,y,t,up=True):
        """полоса вдоль дороги: от отступа o0 до o1"""
        a,b,c,d=A+n0*o0,B+n1*o0,B+n1*o1,A+n0*o1;q=[(a[0],y,a[1]),(b[0],y,b[1]),(c[0],y,c[1]),(d[0],y,d[1])];nn=np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0])[1]
        quad(m,*(q if nn>0 else q[::-1]),tint=t)
    ZB=[];DK_=lambda *c:tuple(v/.012 for v in c)      # краска на дороге: снег на ней не рисуем
    for k in RT.query(cl.buffer(6)):
        kd,l=RL[k]
        if kd not in('primary','secondary','tertiary','trunk','residential','unclassified') or l.length<7: continue
        w=HALF[kd];big=kd in('primary','secondary','trunk');n_=max(1,int(round(l.length/6.)));S_=np.array([l.interpolate(e/n_,normalized=True).coords[0] for e in range(n_+1)]);T_=np.gradient(S_,axis=0) if n_>0 else S_;T_/=np.linalg.norm(T_,axis=1)[:,None]+1e-9;N_=np.stack([-T_[:,1],T_[:,0]],1);L_=l.length/n_
        for e in range(n_):
            A,B_=S_[e],S_[e+1];c=(A+B_)/2
            if not ok(c) or PL.quiet(c[0],c[1],2): continue
            n0,n1=N_[e],N_[e+1];n=(n0+n1)/2;d_=lambda o:W_.a1(W_.dr,*(c+n*o));y=.028
            tt=T_[e];X_=[q for q in RT.query(Point(c[0],c[1]).buffer(15)) if q!=k and RL[q][0] in HALF and RL[q][0] not in('service','track','pedestrian')];clear=True;par=0
            for q in X_:
                lq=RL[q][1];dq=lq.distance(Point(c[0],c[1]))
                if dq<.4 and lq.length<1e9 and min(np.hypot(*(np.array(lq.coords[0])-c)),np.hypot(*(np.array(lq.coords[-1])-c)))<.4: continue
                s_=lq.project(Point(c[0],c[1]));pq=np.array(lq.interpolate(s_).coords[0]);tq=np.array(lq.interpolate(min(lq.length,s_+1)).coords[0])-np.array(lq.interpolate(max(0,s_-1)).coords[0]);cs=abs(tq@tt)/(np.linalg.norm(tq)+1e-9)
                if cs<.85 and dq<w+HALF[RL[q][0]]*.6+1.2: clear=False;break
                if cs>.94 and dq>3 and big and RL[q][0]==kd: par=1 if (pq-c)@n>0 else -1
            if clear:
                if big and par: strip('dark',A,B_,n0,n1,par*(w-.55),par*(w-.40),y,DK_(.60,.36,.05))
                elif big:
                    strip('dark',A,B_,n0,n1,-.27,-.10,y,DK_(.60,.36,.05));strip('dark',A,B_,n0,n1,.10,.27,y,DK_(.60,.36,.05))
                    for o in(-w*.52,w*.52): M_=A+(B_-A)*.42;strip('dark',A,M_,n0,n0,o-.10,o+.10,y,DK_(.62,.62,.60))
                elif w>2.6: M_=A+(B_-A)*.4;strip('dark',A,M_,n0,n0,-.06,.06,y,DK_(.58,.58,.56))
            for sg in(-1,1):
                g0=d_(sg*(w+.55));g1=d_(sg*(w+2.2))
                if g0<.22: continue
                strip('concrete',A,B_,n0,n1,sg*(w+.02),sg*(w+.24),.13,(.92,.90,.86));a_,b_=A+n0*sg*(w+.02),B_+n1*sg*(w+.02);q=[(a_[0],-.03,a_[1]),(b_[0],-.03,b_[1]),(b_[0],.13,b_[1]),(a_[0],.13,a_[1])];quad('concrete',*(q if sg<0 else q[::-1]),tint=(.80,.78,.74))
                if g1>1.5 and W_.a1(W_.db,*(c+n*sg*(w+2.0)))>1.2:
                    strip('pave',A,B_,n0,n1,sg*(w+.24),sg*(w+2.25),.105,(1.0,.93,.86) if big else (.92,.92,.92));strip('concrete',A,B_,n0,n1,sg*(w+2.25),sg*(w+2.37),.13,(.8,.78,.75))
            if big and clear and e%19==9 and l.length>60:   # пешеходный переход
                ZB.append((c,T_[e],n,w))
                for o in np.arange(-w+.5,w-.3,.95): u=T_[e]*1.5;strip('dark',c-u,c+u,n,n,o,o+.45,y+.004,DK_(.64,.64,.62))
    # валы снега по краям больших дорог: читается, где проезжая часть
    area('d')
    for k in RT.query(cl.buffer(4)):
        kd,l=RL[k]
        if kd not in('primary','secondary','tertiary','trunk','residential','unclassified'): continue
        w=HALF[kd];n_=max(2,int(l.length/3.6));S_=[np.array(l.interpolate(e/n_,normalized=True).coords[0]) for e in range(n_+1)]
        for sg in(-1,1):
            st_=[]
            for e in range(n_+1):
                t=S_[min(n_,e+1)]-S_[max(0,e-1)];t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]])*sg;p=S_[e];c=p+n*(w+1.1);d_=W_.a1(W_.dr,*c) if x0-30<c[0]<x1+30 and z0-30<c[1]<z1+30 else 0;v=float(noise(c[0],c[1],.16))
                g=.5<d_<3.2 and W_.a1(W_.db,*c)>2.4 and not PL.quiet(c[0],c[1],1) and v>.22
                st_.append((p,n,v,.16+.60*v*(.6 if w<4 else 1)) if g else None)
            RG=[]
            for e,q in enumerate(st_):
                if q is None: RG.append(None);continue
                p,n,v,h=q;end=e in(0,n_) or st_[e-1] is None or st_[e+1] is None;h*=.12 if end else 1;k_=.55 if end else 1;m_=w+1.2+.35*(float(noise(p[0]+9,p[1]-7,.5))-.5)
                RG.append(np.array([[*(p+n*(m_+(o-1.2)*k_)),y] for o,y in((.15,-.12),(.62,h*.72),(1.25,h),(1.95+v*.5,h*.5),(2.9+v,-.10))])[:,[0,2,1]])
            for e in range(n_):
                A,B_=RG[e],RG[e+1]
                if A is None or B_ is None or not ok(((A[2]+B_[2])/2)[[0,2]]): continue
                nr=[]
                for f_ in(e,e+1):
                    R_=RG[f_];a_=RG[f_-1] if f_>0 and RG[f_-1] is not None else R_;b_=RG[f_+1] if f_<n_ and RG[f_+1] is not None else R_;al=b_-a_;ac=np.gradient(R_,axis=0);nn=np.cross(ac,al);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;nn[nn[:,1]<0]*=-1;nr.append(nn)
                V_=np.concatenate([A,B_]);T_=[]
                for q in range(4): T_+=[(q,q+1,q+6),(q,q+6,q+5)]
                T_=np.array(T_);x_=np.cross(V_[T_[0][1]]-V_[T_[0][0]],V_[T_[0][2]]-V_[T_[0][0]])
                if (np.cross(V_[T_[:,1]]-V_[T_[:,0]],V_[T_[:,2]]-V_[T_[:,0]])[:,1]).sum()<0: T_=T_[:,::-1]
                mb.raw('snow',V_,np.concatenate(nr),V_[:,[0,2]]*.4,T_,(.62,.62,.61))
    # вода подо льдом
    area('n')
    for w in WP:
        g=w.intersection(cl)
        for q in(g.geoms if hasattr(g,'geoms') else[g]):
            if q.geom_type=='Polygon' and q.area>4: mb.poly('ice',orient(list(q.simplify(.8).exterior.coords)[:-1]),-.32,True,(.50,.72,.82))
    # ——— предметы ———
    PR=[];TR=[];IT=[];FI=[];ZN=[];SN=[];BZ=[]
    hot=PL.quiet
    def free(x,z,r,rd=0): return ok((x,z)) and W_.a1(W_.db,x,z)>r+.7 and W_.a1(W_.dw,x,z)<.5 and not hot(x,z,r) and all((x-a)**2+(z-b)**2>(r+c)**2 for a,b,c in BZ) and (rd==0 or W_.a1(W_.dr,x,z)>rd)
    gh=lambda x,z:round(W_.a1(W_.dkm,x,z)/20.,2) if W_.a1(W_.dkm,x,z)>0 else round(float(W_.height(np.array([x]),np.array([z]))[0]),2)
    def P(k,x,z,ry,s=1,c=(1,1,1),r=1.,col=True):
        if k not in('lamp','bench','drift') and PL.holy(x,z,4): return
        y=gh(x,z);PR.append([k,round(x,2),round(z,2),round(ry%6.2832,2),round(s,2),y,*[round(min(1.4,v),2) for v in c]]);BZ.append((x,z,r))
        if col and k in EXT: a,b,h=EXT[k];solid(x,z,a*s,b*s,y,y+h*s,ry)
    for p,q,e,st in SEG:
        if ok(p) and e%2==0: BZ.append((p[0],p[1],2.2))
    for p in BRC: BZ.append((p[0],p[1],7.6))
    for k,x,z,ry,sc,y,*c in BRP: PR.append([k,round(x,2),round(z,2),round(ry%6.2832,2),1,round(y,2),*[round(v,2) for v in c]]);solid(x,z,1.,2.2,y,y+1.4,ry)
    for s in lrt.ST:
        if abs(s['x']-x0-64)<120 and abs(s['z']-z0-64)<120: BZ.append((s['x'],s['z'],24))
    cr=[]
    for k in RT.query(cl):
        kd,l=RL[k];g=l.intersection(cl)
        if kd not in('primary','secondary','tertiary','trunk','residential','unclassified','service'): continue
        big=kd in('primary','secondary','trunk');w=HALF[kd]
        for q in(g.geoms if hasattr(g,'geoms') else[g]):
            if q.geom_type!='LineString' or q.length<6: continue
            L=q.length;at=lambda s:np.array(q.interpolate(s).coords[0]);sg=1
            for s in np.arange(rr(2,14),L,17. if big else 26.):
                
                if kd=='service': break
                p=at(s);t=at(min(L,s+1))-at(max(0,s-1));t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]]);sg=-sg;e=p+n*sg*(w+1.4)
                if W_.a1(W_.dr,*e)>.7 and free(e[0],e[1],.3) and all((e[0]-a[1])**2+(e[1]-a[2])**2>380 for a in PR if a[0]=='lamp'): P('lamp',e[0],e[1],math.atan2(-n[0]*sg,-n[1]*sg),1,r=.3)
            s=rr(0,16);n_=0
            while s<L:
                p=at(s);t=at(min(L,s+1))-at(max(0,s-1));t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]]);jam=float(noise(p[0],p[1],.0115))
                for _l in((-1,1) if big else(0,)):
                    if RN.random()>=(((.80 if jam>.56 else .30)) if big else (.42 if kd=='service' else .30)): continue
                    e=p+n*(_l*(w*.5+rr(-.7,.7)) if big else (w-1.2)*RN.choice((-1,1)));a=math.atan2(t[0],t[1])+rr(-.14,.14)+(math.pi if _l>0 and RN.random()<.8 else 0)+(rr(-.9,.9) if RN.random()<.12 else 0)
                    if free(e[0],e[1],1.7 if big else 1.1) and len([1 for a_ in PR if a_[0][:3]=='car'])<26:
                        u=RN.random();bn=u<.17
                        if big and u>.965: P('busA' if RN.random()<.5 else'busB',e[0],e[1],a,1,r=4)
                        else: P('car3' if bn else'car%d'%RN.choice((0,0,1,2)),e[0],e[1],a,1,(1,1,1) if bn else tj(RN.choice(CC),.8,1.1),r=2)
                s+=rr(6.2,8.4) if jam>.56 else rr(9,24)
            if kd!='service' and L>8:
                gold=math.hypot(x0+64,z0+64)<620;hf=hs(k,'fen');hc=hs(k,'cub')
                for sg2 in(-1,1):
                    for s2 in np.arange(1.6,L-1.5,3.02):
                        if not(big and (gold or hf<.45) and (sg2>0 or gold)) or RN.random()<.16 or len(PR)>78: continue
                        p=at(s2);t=at(min(L,s2+1))-at(max(0,s2-1));t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]])*sg2;e=p+n*(w+2.75)
                        if W_.a1(W_.dr,*e)>2.3 and W_.a1(W_.db,*e)>4 and W_.a1(W_.dp,*e)>1.3 and ok(e) and not hot(e[0],e[1],1): fl_=RN.random()<.07;P('fencb',e[0],e[1],math.atan2(-t[1],t[0])+(rr(-.5,.5) if fl_ else 0),1,r=.1)
                    for s2 in np.arange(3,L-2,4.2):
                        if not(big and hc<.6 and sg2<0 or kd=='tertiary' and hc<.35) or len(PR)>84: continue
                        p=at(s2);t=at(min(L,s2+1))-at(max(0,s2-1));t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]])*sg2;e=p+n*(w+4.0)
                        if W_.a1(W_.dr,*e)>3.4 and W_.a1(W_.db,*e)>3 and W_.a1(W_.dp,*e)>1. and free(e[0],e[1],.8) and RN.random()<.9: P('cubt',e[0],e[1],rr(-.1,.1),rr(.85,1.1),(1,1,1),r=.8)
                if kd in('residential','tertiary') and hs(k,'prf')<.05 and L>30:
                    for s2 in np.arange(5,min(L-4,42),6.0):
                        p=at(s2);t=at(min(L,s2+1))-at(max(0,s2-1));t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]]);e=p+n*(w+3.2)
                        if free(e[0],e[1],1.6): P('profn',e[0],e[1],math.atan2(-t[1],t[0]),1,r=1.5)
                if big and L>40 and hs(k,i,j,'bil')<.5:
                    p=at(L*.35);t=at(L*.35+1)-at(L*.35-1);t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]]);e=p+n*(w+5.2)
                    if free(e[0],e[1],2.2) and W_.a1(W_.dr,*e)>4: P('bilb',e[0],e[1],math.atan2(t[0],t[1])+.25,1,r=2)
            if big and L>50:   # остановка
                q_=L*rr(.2,.8);p=at(q_);t=at(min(L,q_+1))-at(max(0,q_-1));t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]])*RN.choice((-1,1));e=p+n*(w+3.4)
                if RN.random()<.85 and free(e[0],e[1],2.4) and W_.a1(W_.dr,*e)>1.6: P('stop',e[0],e[1],math.atan2(-n[0],-n[1]),1,r=2.6);u=e+t*3.1;P('urn',u[0],u[1],0,1,r=.3) if ok(u) else None
            if big and L>30: cr.append((at(L*rr(.3,.7)),at(min(L,L*.5+1))-at(L*.5-1)))
    for c,t,n,w in ZB:      # светофоры у переходов
        for sg in(-1,1):
            e=c+n*sg*(w+.75)+t*2.1*sg
            if ok(e) and free(e[0],e[1],.2): P('tlig',e[0],e[1],math.atan2(-n[0]*sg,-n[1]*sg)+math.pi/2*sg,1,r=.3)
    # блокпост или баррикада: следы борьбы за улицы
    h_=hs(i,j,'post')*(.72 if math.hypot(x0+64,z0+64)<1000 else 1.3)
    if cr and h_<.34 and not PL.holy(x0+64,z0+64,90):
        (px_,pz_),t=cr[int(hs(i,j,2)*len(cr))];gone=[q for q in PR if q[0][:3] in('car','bus') and math.hypot(q[1]-px_,q[2]-pz_)<13];hit=lambda x,z:any(abs(q[1]-x)<.02 and abs(q[2]-z)<.02 for q in gone)   # улицу перед постом расчистили
        PR[:]=[q for q in PR if q not in gone];BZ[:]=[q for q in BZ if not hit(q[0],q[1])];mb.COL[:]=[q for q in mb.COL if not hit(q[0],q[1])]
        a=math.atan2(t[0],t[1]);M=R(0,a,0);at=lambda u,v:(px_+(M@np.array([u,0,v]))[0],pz_+(M@np.array([u,0,v]))[2])
        if h_<.15:       # военный пост: бетон, мешки, бронемашина, палатка
            for u in(-7.6,-5,-2.4,2.6,5.2,7.8): x,z=at(u,rr(-.5,.5));free(x,z,.4) and P('jersey',x,z,a+rr(-.12,.12),1,r=.8)
            for u,v,k,r in((-4.5,3.2,'sandb',1.4),(4.8,3.4,'sandb',1.4),(6.5,9,'btrp',3.4),(-9,8,'tentA',2.6),(-6,6,'cratep',.8),(9,5,'barrelp',.6)): x,z=at(u,v);free(x,z,r) and P(k,x,z,a+(rr(-.2,.2) if k!='btrp' else .5),1,(1,1,1) if k!='tentA' else(.8,.9,.7),r=r)
            x,z=at(-6,6.2);IT.append(['ammo',round(x,2),round(gh(x,z)+.9,2),round(z,2)]);x,z=at(8,6);IT.append(['shells',round(x,2),round(gh(x,z)+.05,2),round(z,2)])
        else:            # баррикада жителей: шины, ящики, машины поперёк, тележки
            for u in np.arange(-8,8.5,2.1):
                if abs(u-1.4)<1.6: continue
                x,z=at(u,rr(-1.1,1.1));k=RN.choice(('tyrep','cratep','tyrep','rub','barrelp','jersey'));free(x,z,.6) and P(k,x,z,rr(0,6),1,(.8,.8,.8),r=.9)
            x,z=at(-5.5,-2.6);free(x,z,1.8) and P('car3',x,z,a+1.5,1,r=2)
            x,z=at(4.6,-2.4);IT.append(['med' if h_<.25 else'ammo',round(x,2),round(gh(x,z)+.06,2),round(z,2)])
    # деревья: газоны и парки, в аллеях вдоль дорог
    n=0;far_=lambda x,z:all((x-c[0])**2+(z-c[1])**2>49 for c in PC)
    PC=[p for p,q,e,st in SEG if abs(p[0]-x0-64)<90 and abs(p[1]-z0-64)<90]+BRC
    for k in RT.query(cl):
        kd,l=RL[k]
        if kd not in('primary','secondary','tertiary','trunk','residential'): continue
        w=HALF[kd];L=l.length;st_=9.5 if kd!='residential' else 13.
        for s in np.arange(4,L,st_):
            p=np.array(l.interpolate(s).coords[0]);t=np.array(l.interpolate(min(L,s+1)).coords[0])-np.array(l.interpolate(s-1).coords[0]);t/=np.linalg.norm(t)+1e-9
            for sg in(-1,1):
                e=p+np.array([-t[1],t[0]])*sg*(w+5.2)
                if n<22 and ok(e) and RN.random()<.62 and W_.a1(W_.dr,*e)>3.4 and W_.a1(W_.dp,*e)>1. and free(e[0],e[1],1.1) and far_(*e) and all((e[0]-a[1])**2+(e[1]-a[2])**2>30 for a in TR): TR.append(['birch' if hs(k)<.7 else'fir',round(e[0],2),round(e[1],2),round(rr(0,6.28),2),round(rr(.7,1.15),2),gh(*e)]);n+=1
    X=np.random.uniform(x0,x1,620);Z=np.random.uniform(z0,z1,620);Dl=W_.lawn(X,Z);F=fbm(X,Z,.018,3);G_=W_.at(GR,X,Z) if False else None
    for x,z,d,f in zip(X,Z,Dl,F):
        if d<1.4 or not isplay(x,z) and RN.random()<.6: continue
        pk=PL.park(x,z)
        if RN.random()>(.62 if pk else np.clip((f-.40)*1.7,.03,.34)) or not free(x,z,1.5) or not far_(x,z) or any((x-a[1])**2+(z-a[2])**2<14 for a in TR): continue
        TR.append(['fir' if f>.5 and RN.random()<.6 or RN.random()<.25 else'birch',round(x,2),round(z,2),round(rr(0,6.28),2),round(rr(.75,1.4),2),gh(x,z)]);n+=1
        if n>=(52 if pk else 32): break
    # сугробы у стен, хлам, контейнеры
    n=0
    for _ in range(130):
        x,z=rr(x0,x1),rr(z0,z1);b_=W_.a1(W_.db,x,z)
        if .9<b_<1.9 and W_.a1(W_.dr,x,z)>2 and ok((x,z)) and n<6 and all((x-a)**2+(z-b)**2>60 for a,b,c in BZ):
            g=np.array([W_.a1(W_.db,x+1,z)-W_.a1(W_.db,x-1,z),W_.a1(W_.db,x,z+1)-W_.a1(W_.db,x,z-1)])
            if np.linalg.norm(g)>.6 and not hot(x,z,2): P('drift',x,z,math.atan2(g[0],g[1]),rr(.8,1.5),r=2,col=False);n+=1
    for _ in range(16 if len(near)>1 else 4):
        x,z=rr(x0,x1),rr(z0,z1)
        if len(PR)<74 and isplay(x,z) and free(x,z,2.2) and W_.a1(W_.db,x,z)<20: k=RN.choice(('cont','cratep','rub','tyrep','cratep','barrelp','rub','bench','bench','kio','hedgp','hedgp'));P(k,x,z,rr(0,6),1,tj(RN.choice([(.26,.10,.07),(.10,.17,.25),(.25,.22,.12),(.13,.20,.15)]),.8,1.1) if k=='cont' else(.8,.8,.8),r=2.6)
    for k in DT_.query(cl.buffer(1)):
        if DECK[k]['g'].intersects(cl): deck(DECK[k],W_,ok,cl,P,TR,RN)
    area('d')
    # дворы и парки: площадки, беседки, лавочки
    for q in range(2 if PL.park(x0+64,z0+64) else 1):
        for _ in range(40):
            x,z=rr(x0+9,x1-9),rr(z0+9,z1-9);pk=PL.park(x,z);b_=W_.a1(W_.db,x,z)
            if not isplay(x,z) or not free(x,z,5.5) or W_.a1(W_.dr,x,z)<7 or not(pk or 6<b_<24) or not far_(x,z): continue
            if not pk and (hs(i,j,'dv')<.35 or not any(b['use']=='дом' and math.hypot(b['g'].centroid.x-x,b['g'].centroid.y-z)<60 for b in near)): break
            a=rr(0,6.28);M=R(0,a,0);TR[:]=[t for t in TR if (t[1]-x)**2+(t[2]-z)**2>60]
            for k,u,v,r in((('gazeb',0,0,2.6),('bench',5,1,1),('bench',-5,-1,1),('lamps',3.6,3.6,.3)) if pk and RN.random()<.6 else(('slide',-3.2,0,1.4),('swing',2.6,-2,1.8),('karus',1.6,3.,1.2),('bench',-1,5.4,1.),('bench',-6,-3,1.))):
                e=M@np.array([u,0,v]);p=(x+e[0],z+e[2])
                if ok(p) and W_.a1(W_.db,*p)>r+.8 and W_.a1(W_.dr,*p)>2: P(k,p[0],p[1],a+(math.pi if v>4 else 0),1,(.85,.85,.85),r=r)
            break
    # привал: бочка, которую можно зажечь, рядом припасы
    blt=len(near)>0;cx,cz=x0+64,z0+64
    for q in range((1 if hs(i,j,'q')<.62 else 0) if blt else 0):
        for _ in range(30):
            x,z=rr(x0+6,x1-6),rr(z0+6,z1-6)
            if isplay(x,z) and free(x,z,2.4) and W_.a1(W_.dr,x,z)>1.2 and W_.a1(W_.db,x,z)<14:
                if PL.holy(x,z,8): break
                if q==0 and hs(i,j,'f')<.5: FI.append([round(x,2),gh(x,z),round(z,2)]);P('barrelp',x,z,0,1,r=1.2)
                x+=1.5;P('cratep',x,z,rr(0,3),1,r=.9);IT.append([RN.choice(('med','ammo','ammo','shells')),round(x,2),round(gh(x,z)+.9,2),round(z,2)]);break
    # монстры и замёрзшие люди
    if blt and hs(i,j,'z')<.17 and not hot(cx,cz,60) and not PL.holy(cx,cz,70):
        for _ in range(20):
            x,z=rr(x0+12,x1-12),rr(z0+12,z1-12)
            if isplay(x,z) and not PL.holy(x,z,30) and free(x,z,1.5): wolf=PL.park(x,z) or hs(i,j,'w')<.22;ZN.append([round(x,1),round(z,1),*sum([['w' if wolf else'u',round(rr(-7,7),1),round(rr(-7,7),1)] for _ in range(RN.choice((1,2,2,3)))],[])]);break
    for _ in range(int(hs(i,j,'s')*3.2) if blt else 0):
        x,z=rr(x0+4,x1-4),rr(z0+4,z1-4)
        if isplay(x,z) and not PL.holy(x,z,12) and free(x,z,.8) and W_.a1(W_.db,x,z)<18: SN.append([round(x,2),round(z,2),round(rr(0,6.28),2),RN.randrange(3)])
    # ——— земля ———
    st=4.;g=np.arange(0,TS+.1,st);X,Z=np.meshgrid(x0+g,z0+g);H=W_.height(X,Z);nx=len(g);V=np.stack([X.ravel(),H.ravel(),Z.ravel()],1);J,I=np.nonzero(np.ones((nx-1,nx-1)));a=J*nx+I;HO=PL.holes(x0,z0,TS);cx_=X[:-1,:-1].ravel()+st/2;cz_=Z[:-1,:-1].ravel()+st/2;kp=np.ones(len(a),bool)
    for h0,h1,v0,v1 in HO: kp&=~((cx_>h0)&(cx_<h1)&(cz_>v0)&(cz_<v1))
    a=a[kp];T=np.concatenate([np.stack([a,a+nx,a+1],1),np.stack([a+1,a+nx,a+nx+1],1)]);e=2.;N=np.stack([W_.height(X-e,Z)-W_.height(X+e,Z),np.full(X.shape,2*e),W_.height(X,Z-e)-W_.height(X,Z+e)],-1).reshape(-1,3);N/=np.linalg.norm(N,axis=1)[:,None];area('g');meshM('ground',V,T,UV=np.stack([V[:,0],V[:,2]],1),N=N)
    # ——— свет неба ———
    m=128;hao.X0,hao.Z0,hao.NX,hao.NZ=x0-m,z0-m,TS+2*m,TS+2*m;aa,bb=x0-m-GX0,z0-m-GZ0;Hw=np.zeros((TS+2*m,TS+2*m),np.float32);s=HM[max(0,bb):bb+TS+2*m,max(0,aa):aa+TS+2*m];Hw[max(0,-bb):max(0,-bb)+s.shape[0],max(0,-aa):max(0,-aa)+s.shape[1]]=s;hao._H=np.ascontiguousarray(Hw)
    IT_={}
    for (ar,mt),d in mb.A.items():
        if not d['p']: continue
        p,n,u,c,t=[np.concatenate(d[k]) for k in'pnuct'];bn=~(np.linalg.norm(n,axis=1)>.4);n[bn]=[0,1,0];Bv=np.zeros((len(p),7),np.uint8)
        if mt!='ground': Bv[:,0]=np.round(np.clip(np.maximum(.20,hao.sky(p,n)**.78),0,1)*255)
        IT_[(ar,mt)]=dict(P=p,N=n,U=u,C=c,T=t,B=Bv)
    Pk=export.Pack();
    for (ar,mt),d in export.group(IT_).items(): Pk.mesh(ar,mt,d['P'],d['N'],d['U'],d['C'],d['B'],d['T'],None,d.get('R'),file='x')
    F=Pk.f.get('x',dict(m=[],b=[]))
    gx=np.arange(TS)+.5;X,Z=np.meshgrid(x0+gx,z0+gx);r_,sn=W_.mask(X,Z);X2,Z2=np.meshgrid(x0+np.arange(1,TS,2),z0+np.arange(1,TS,2));q=np.stack([X2.ravel(),np.full(X2.size,.1),Z2.ravel()],1);sk=hao.sky(q,np.tile([0,1.,0],(len(q),1)),0).reshape(X2.shape);sk=cv2.resize(cv2.GaussianBlur(sk,(0,0),.8),(TS,TS),interpolation=cv2.INTER_LINEAR);im=np.dstack([sn,np.clip(sk,0,1)**.9,r_]);wb=cv2.imencode('.webp',(im*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])[1].tobytes()
    gx2=np.arange(0,TS+.1,2.);X_,Z_=np.meshgrid(x0+gx2,z0+gx2);H2=W_.height(X_,Z_);J=dict(h=base64.b64encode(np.round(H2*100).clip(-127,127).astype(np.int8).tobytes()).decode(),c=[[round(float(v),2) for v in c[:7]] for c in mb.COL],p=PR,t=TR,i=IT,f=FI,z=ZN,s=SN,m=F['m'],w=len(wb))
    jb=json.dumps(J,separators=(',',':')).encode();o=gzip.compress(struct.pack('<I',len(jb))+jb+b''.join(F['b'])+wb,9,mtime=0);open(OUT+f'{i}_{j}.bin','wb').write(o)
    # ——— дальний вид ———
    mb.A.clear();RN.seed(1)
    for b in near:
        c=b['g'].centroid
        if not ok((c.x,c.y)) or b['h']<4 or b['g'].area<30 and b['h']<9: continue
        st,gb,t,cot=look(b);area('f%d_%d'%(i//2,j//2));b=dict(b,h=b['h']+b['dk']['h']) if b['dk'] else b
        if b['i'] in MESH and b['i'] in PL.MFAR: meshb(b,None);continue
        g=b['g'].simplify(1.0).buffer(-.35,join_style=2);g=g if g.geom_type=='Polygon' and not g.is_empty else b['g'];p=orient(list(g.exterior.coords)[:-1])
        if len(p)<3: continue
        bwall(st if st not in('metal','panel') else'fac_t4',p,b['y'],b['h']-.3,t,1e9,None);rooft(p,b['h']-.3,(.42,.42,.43),None)
    for p,q,e,s_ in SEG:
        if ok((p+q)/2) and e%2==0: area('f%d_%d'%(i//2,j//2));m2=q+(q-p);beam(p,m2,False,False);box('concrete',p[0],0,p[1],1.5,5.8,2.4,ry=math.atan2(-(q-p)[1],(q-p)[0]),tint=WC)
    if BRC: area('f%d_%d'%(i//2,j//2));land.bridge(ok,True)
    FR={}
    for (ar,mt),d in mb.A.items():
        if not d['p']: continue
        p,n,u,c,t=[np.concatenate(d[k]) for k in'pnuct'];bn=~(np.linalg.norm(n,axis=1)>.4);n[bn]=[0,1,0];Bv=np.zeros((len(p),7),np.uint8);Bv[:,0]=np.round(np.clip(np.maximum(.24,hao.sky(p,n)**.78),0,1)*255);FR[(ar,mt)]=dict(P=p.astype(np.float32),N=n.astype(np.float32),U=u.astype(np.float32),C=c.astype(np.float32),T=t.astype(np.int32),B=Bv)
    return (i,j),len(o),FR,dict(n=len(near),tri=sum(m['t'] for m in F['m'])//3,col=len(J['c']),pr=len(PR),tr=len(TR))
WP=[]
for w in D['water']:
    p=Polygon(w);p=p if p.is_valid else p.buffer(0);
    if p.area>60: WP.append(p)
def job(a):
    try: return tile(*a)
    except Exception as e:
        import traceback;traceback.print_exc();print('ОШИБКА',a);raise
if __name__=='__main__':
    T0=time.time();os.makedirs(OUT,exist_ok=True);A=[int(v) for v in sys.argv[1:]]
    if A: TL=[(A[k],A[k+1]) for k in range(0,len(A),2)]
    else:
        TL=[(i,j) for i in range(IX0,IX1) for j in range(IZ0,IZ1) if any(isplay(i*TS+a,j*TS+b) for a in(1,32,64,96,127) for b in(1,32,64,96,127))]
        [os.remove(OUT+f) for f in os.listdir(OUT) if f[0]!='L']
    print('плиток',len(TL),flush=True)
    if len(TL)>6:
        import multiprocessing as mp;random.Random(1).shuffle(TL)
        with mp.get_context('fork').Pool(2) as po: RS=[]; [RS.append(r) or (len(RS)%50==0 and print(len(RS),round(time.time()-T0),flush=True)) for r in po.imap_unordered(job,TL,4)]
    else: RS=[job(t) for t in TL]
    for r in RS[:12]: print(r[0],r[1],r[3])
    if not A:
        cells={}
        for (i,j),_,FR,_ in RS:
            C_=cells.setdefault((i//4,j//4),{})
            for k,e in FR.items():
                if k in C_: f=C_[k];n_=len(f['P']);C_[k]={q:np.concatenate([f[q],e[q]+(n_ if q=='T' else 0)]) for q in f}
                else: C_[k]=e
        fl=[]
        for (a,b),F in cells.items():
            if not F: continue
            P=export.Pack();export.STEP.update({k[0]:.05 for k in F})
            for (ar,mt),d in export.group(F).items(): P.mesh(ar,mt,d['P'],d['N'],d['U'],d['C'],d['B'],d['T'],None,d.get('R'),file='x')
            P.save(OUT+f'f{a}_{b}%s.bin') if 0 else None;f=P.f['x'];jb=json.dumps(f['m'],separators=(',',':')).encode();o=gzip.compress(struct.pack('<I',len(jb))+jb+b''.join(f['b']),9,mtime=0);open(OUT+f'f{a}_{b}.bin','wb').write(o);fl.append([a,b,len(o)])
        json.dump(dict(t=sorted([list(r[0]) for r in RS]),f=[f[:2] for f in fl],play=dict(x=GX0,z=GZ0,s=32,w=PLAY.shape[1],h=PLAY.shape[0],d=base64.b64encode(np.packbits(PLAY.ravel()).tobytes()).decode()),lrt=lrt.dump()),open('/home/claude/ayaz3/site/w/city.json','w'),separators=(',',':'),ensure_ascii=False)
        S=[r[1] for r in RS];print('плитки МБ',sum(S)/1e6,'средняя КБ',np.mean(S)/1e3,'макс',max(S)/1e3,'даль МБ',sum(f[2] for f in fl)/1e6,len(fl),'треугольников',np.mean([r[3]['tri'] for r in RS]),max(r[3]['tri'] for r in RS))
    print('время',round(time.time()-T0))
