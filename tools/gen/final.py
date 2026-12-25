import sys,json,pickle,base64;sys.path.insert(0,'/home/claude/ayaz3/gen')
import time;T0=time.time()
import numpy as np,cv2,mb,export,city,kit,inner
city.build();inner.build();[inner.lrt_extra(k) for k in'AB'];inner.train_extra();import hao,world as WD,town
PV=len(sys.argv)>1
if PV: data,LMK={},[];rv=rs={};R={}
else: data,LMK=pickle.load(open('/home/claude/ayaz3/build/data.pkl','rb'));R,rv,rs,PI,nPB=pickle.load(open('/home/claude/ayaz3/build/bake.pkl','rb'))
W='/home/claude/ayaz3/site/w/';lm=set(LMK)
S1=2.0 # максимум яркости карт света
enc=lambda x:np.round(np.sqrt(np.clip(x/S1,0,1))*255).astype(np.uint8);e8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8)
for k in [k for k in data if k[0] in('far','cityd','city','cityg')]: del data[k]
# корпус архива: белые окна-зеркала заменяем тёмными, стены светлее, как на фото
def _box(p,x0,x1,z0,z1): return (p[:,0]>x0)&(p[:,0]<x1)&(p[:,2]>z0)&(p[:,2]<z1)
if ('out','glass') in data:
    d=data[('out','glass')];q=_box(d['P'],-98.6,-79,33.5,60.5)[d['T']].all(1);tt=d['T'][q];i,j=np.unique(tt,return_inverse=True)
    print('окна архива',len(tt));d['T']=d['T'][~q];mb.area('cityd')
    if len(tt): mb.raw('dark',d['P'][i],d['N'][i],d['U'][i],j.reshape(-1,3),(1.6,1.9,2.2));print(mb.A.keys().__len__())
for k,d in data.items():
    if k[0]=='out' and k[1] in('lime','stone','conc2','concrete','granite'):
        q=_box(d['P'],-98.8,-78.5,33.2,60.8)&(d['P'][:,1]>1.4);print('архив',k,int(q.sum()));d['C']=d['C'].copy();d['C'][q]*=1.75 if k[1]=='lime' else 1.
data.pop(('out','egg'),None)   # старая рваная оболочка архива осталась в кэше запекания
for (a,m),b in mb.A.items():
    if a[:2] in('t_','p_','xl','xt') or a in('far','city','cityd','cityg') or PV: data[(a,m)]=dict(P=np.concatenate(b['p']),N=np.concatenate(b['n']),U=np.concatenate(b['u']),C=np.concatenate(b['c']),T=np.concatenate(b['t']))
# нос вагона был вывернут наизнанку: разворачиваем грани наружу
for m in('plain','carglass'):
    d=data.get(('train',m))
    if d is None: continue
    q=d['P'][d['T']];c=q.mean(1);nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);o=c-[0,9.3,city.LZ];o[:,0]*=.3;bad=(np.abs(c[:,0])>13.42)&((nn*o).sum(1)<0);i=np.unique(d['T'][bad]);d['T']=d['T'].copy();d['T'][bad]=d['T'][bad][:,::-1];d['N']=d['N'].copy();d['N'][i]*=-1;print('нос вагона',m,int(bad.sum()))
XL={('A' if s>0 else'B'):[(city.ST['A' if s>0 else'B']+dx,y,68+city.LZ-76.,w) for dx,y,w in((11.2,6.9,1.0),(0,4.4,.7),(3,9.5,.35))] for s in(1,-1)}
hao.field({k:v for k,v in data.items() if k[0][:2]!='xt'});print('карта высот',hao._H.max(),time.time()-T0)
P=export.Pack();INT={k[0] for k in LMK};st={};IT={}
for (a,m),d in data.items():
    if a=='pb': continue
    p,n,u,c,t=d['P'],d['N'],d.get('U'),d['C'],d['T'];bn=~(np.linalg.norm(n,axis=1)>.4);bn.any() and(print('нулевые нормали',a,m,int(bn.sum())),n.__setitem__(bn,[0,1,0]));B=np.zeros((len(p),7),np.uint8);uv1=None
    if (a,m) in lm: uv1=d['L']
    else:
        r=rv.get((a,m)) or rs.get((a,m));ob='v' if (a,m) in rv else's'
        if r: s=slice(*r);sk_=R['sky'+ob][s].mean(1);B[:,0]=e8(np.maximum(.17,np.clip(sk_,0,1)**.72) if a=='out' else sk_);B[:,1:4]=enc(R['a'+ob][s]);B[:,4:7]=enc(R['b'+ob][s])
        elif a in('city','cityd') or PV and a=='out':
            sk_=hao.sky(p,n);sk_=np.where((p[:,0]>140.8)&(p[:,0]<163.4)&(p[:,2]>175.8)&(p[:,2]<194.2)&(p[:,1]<5.3),np.minimum(sk_,.05+.20*np.clip((147-p[:,0])/6,0,1)),sk_);kh=np.hypot((p[:,0]+1026)/83,(p[:,2]-3)/69);sk_=np.where((kh<1)&(p[:,1]>5.5)&(p[:,1]<30)&(a=='cityd'),np.minimum(sk_,np.where((p[:,0]>-957.5)&(np.abs(p[:,2]-3)<11.75),.30+.10*n[:,1]+.10*np.clip((p[:,0]+957)/14,0,1),.19+.10*n[:,1])),sk_);B[:,0]=e8(np.maximum(.20,sk_**.78)*np.where(((p[:,0]>140.8)&(p[:,0]<163.4)&(p[:,2]>175.8)&(p[:,2]<194.2)&(p[:,1]<5.3)),.6,1));B[:,1:4]=enc(hao.lamps(p,n))
        elif a.startswith('p_'): B[:,0]=e8(np.clip(.42+.30*n[:,1]+p[:,1]/5,.22,.95))
        elif a.startswith('t_'):
            B[:,0]=e8(np.clip(.35+p[:,1]/12+.10*np.hypot(p[:,0],p[:,2]),0,1))
        elif a in('train','tdl','tdr'):
            ins=(np.abs(p[:,2]-city.LZ)<1.44)&(p[:,1]>7.99)&(p[:,1]<10.52);k=np.clip(.45+.55*(p[:,1]-8)/2.5,0,1);B[:,0]=np.where(ins,60,72 if m=='carglass' else 200);B[:,1:4]=enc(np.where(ins,k*.17,0)[:,None]*np.array([.80,.92,1]))
        elif a[:4]=='xlrt':
            B[:,0]=44;l=np.zeros(len(p))
            for x_,y_,z_,w_ in XL[a[4]]: v=np.array([x_,y_,z_])-p;q=np.linalg.norm(v,axis=1);l+=w_*np.clip((v*n).sum(1)/q*.8+.2,0,1)*3.4/(q*q*.35+3)
            B[:,1:4]=enc(l[:,None]*np.array([.55,.68,.80])*.42)
        elif a=='xtrain': B[:,0]=np.where(p[:,1]<7.8,74,76)
        elif a=='lift': B[:,0]=70;B[:,4:7]=enc(np.full((len(p),3),.08)*[1,.9,.7]);B[:,1:4]=enc(np.full((len(p),3),.012)*[1,.4,.3])
        else: B[:,0]=255 if a=='far' else 170
        if m in('emit','emitp','emitb','emitr'): B[:,1:]=0;B[:,0]=90
    d['B']=B;IT[(a,m)]={q:d[q] for q in('P','N','U','C','T','B') if d.get(q) is not None}
    if uv1 is not None: IT[(a,m)]['L']=uv1
def part(a,p):
    # a — улица у старта, b — помещения и поезд, c — дальние кварталы
    if a in('city','cityd','cityg'):
        x,z=p[:,0].mean(),p[:,2].mean();return 'c' if x<-330 or a!='city' and np.hypot(max(0,x-118,-150-x),max(0,z-130,-62-z))>110 else 'a'
    return 'a' if a in('out','far') or a[:2] in('t_','p_','d_') else 'b'
for (a,m),d in export.group(IT).items():
    a=a[1:] if a[:2] in('xl','xt') else a
    for i,T in export.split(d['P'],d['T'],68 if a=='out' else 210 if a=='cityg' else 150 if a[:4]=='city' else 420 if a=='far' else 1e6): P.mesh(a,m,d['P'][i],d['N'][i],d['U'][i],d['C'][i],d['B'][i],T,d['L'][i] if 'L' in d else None,d['R'][i] if 'R' in d else None,file=part(a,d['P'][i]));st[a]=st.get(a,0)+len(T)
print('world',P.save(W+'%s.bin'),st)
# карты света помещений
def dn(im,s=5,k=.12):
    x=np.sqrt(np.clip(im,0,4)).astype(np.float32);x=cv2.medianBlur(x,3);return cv2.bilateralFilter(x,s,k,2.2)**2
def sv(n,im,q=90): cv2.imwrite(W+n+'.webp',im[::-1][...,::-1] if im.ndim==3 else im[::-1],[cv2.IMWRITE_WEBP_QUALITY,q])
PV or sv('lm_a',enc(dn(R['alm'])));PV or sv('lm_b',enc(dn(R['blm'])));s=None if PV else e8(dn(R['skylm']));PV or sv('lm_s',s)
if not PV: g=np.dstack([e8(np.clip(cv2.bilateralFilter(R['skyground'].mean(2).astype(np.float32),7,.15,3),0,1)**.8),enc(cv2.GaussianBlur(R['aground'].max(2),(0,0),1.2)),enc(cv2.GaussianBlur(R['bground'].max(2),(0,0),1.2))]);sv('gl',g,88)
xs=np.arange(-150,118,.25)+.125;zs=np.arange(-62,130,.25)+.125;X,Z=np.meshgrid(xs,zs);r,gg,s=city.mask_ground(X,Z);s=s+(city.fbm(X,Z,.9,3)-.5)*.18;im=np.dstack([np.clip(s,0,1),gg,r]);cv2.imwrite(W+'mask.webp',(im*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
# пробы
def pr(k): v=R[k+'p'].reshape(nPB,6,3,3).mean(2);return v.mean(1)

if PV: OJ=json.load(open('/home/claude/ayaz3/build/site_v33/w/level.json'));PI=OJ['probes']['i'];pb=base64.b64decode(OJ['probes']['d'])
else: sk=pr('sky').mean(1);a=pr('a');b=pr('b');pb=np.concatenate([e8(sk)[:,None],enc(a),enc(b)],1).tobytes()
# вся карта: покрытие и свет земли
GX0,GZ0,GW,GH=-1125,-190,1600,540;X,Z=np.meshgrid(np.arange(GW)+GX0+.5,np.arange(GH)+GZ0+.5);y=city.h_ground(X,Z);p=np.stack([X.ravel(),y.ravel()+.05,Z.ravel()],1);n=np.tile([0,1.,0],(len(p),1));sk_=hao.sky(p,n,0).reshape(GH,GW);la=hao.lamps(p,n).max(1).reshape(GH,GW);sk_=cv2.GaussianBlur(sk_,(0,0),.8);cv2.imwrite(W+'gl2.webp',np.dstack([np.zeros_like(sk_,np.uint8),enc(la),e8(np.clip(sk_,0,1)**.9)]),[cv2.IMWRITE_WEBP_QUALITY,88])
st_=2/3;X,Z=np.meshgrid(np.arange(GX0,GX0+GW,st_)+st_/2,np.arange(GZ0,GZ0+GH,st_)+st_/2);r,gg,s=city.mask_ground(X,Z);s=s+(city.fbm(X,Z,.9,3)-.5)*.16;cv2.imwrite(W+'mask2.webp',(np.dstack([np.clip(s,0,1),gg,r])*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]);print('карты',time.time()-T0)
hx=np.arange(WD.WX0-2,WD.WX1+3,1.);hz=np.arange(WD.WZ0-2,WD.WZ1+3,1.);HX,HZ=np.meshgrid(hx,hz);H=np.round(city.h_ground(HX,HZ)*100).clip(-127,127).astype(np.int8)
import autocol;autocol.fix();print('столкновения',len(mb.COL),time.time()-T0)
r2=lambda v:[round(float(q),3) if not isinstance(q,(str,int)) else q for q in v]
from city import TREES
TR=[]
for k,x,z,r,s in TREES: TR.append([k,round(x,2),round(z,2),round(r,2),round(s,2),round(float(city.h_ground(x,z)),2)])
PR=[[k,round(x,2),round(z,2),round(r,2),round(sc,2),round(y,2),*[round(min(1.4,c),2) for c in cc]] for k,x,z,r,sc,y,*cc in kit.PROPS]
J=dict(world=[WD.WX0,WD.WX1,WD.WZ0,WD.WZ1],poi=town.POI,props=PR,trees=TR,col=[r2(c) for c in mb.COL],holes=city.HOLES,h=dict(x0=WD.WX0-2,z0=WD.WZ0-2,nx=len(hx),nz=len(hz),d=base64.b64encode(H.tobytes()).decode()),fires=[r2(f) for f in kit.FIRES],glow=[r2(g) for g in kit.GLOW],probes=dict(i=PI,d=base64.b64encode(pb).decode()),st=city.ST,lz=city.LZ)
open(W+'level.json','w').write(json.dumps(J,separators=(',',':'),ensure_ascii=False));import os;[os.remove(W+f) for f in ['mask.png'] if os.path.exists(W+f)];print({f:os.path.getsize(W+f) for f in os.listdir(W)})
for f in('world.json','world.bin'): os.path.exists(W+f) and os.remove(W+f)
