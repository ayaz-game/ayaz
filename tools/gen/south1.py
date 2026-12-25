"""Сад, ЭКСПО, АЗС, поликлиника и университет на настоящих местах карты 1:1. Файлы: w/t/L_garden*.bin, L_expo.bin, L_uni.bin …, south.json"""
import sys,json,os,math,time;sys.path.insert(0,'/home/claude/ayaz3/gen');T0=time.time()
FULL='tiles' in sys.argv
src=open('/home/claude/ayaz3/gen/south.py').read().split("if __name__=='__main__':")[0]
import numpy as np
SO_={'__name__':'south_old'};exec(compile(src,'south_old','exec'),SO_)      # старая система координат: сад
import kit,mb,city,town,props,hao,export,signs
from kit import *
import marks as MK
RN.seed(511);o_g=None
def old():
    RN.seed(506);g=MK.grab(SO_['garden']);return g
import world as WO
SO_hg=lambda x,z:WO.height(np.array(float(x)),np.array(float(z)))*.8
TX=-28.                                  # прежний юг собран в том же масштабе, только сдвинут по x
S=SO_;props_free=props.free
gar=old();RN.seed(507);exp=MK.grab(S['expo'])
import real as RL,places as PL
_w={}
def win(x,z): i,j=int(math.floor(x/RL.TS)),int(math.floor(z/RL.TS));return _w.get((i,j)) or _w.setdefault((i,j),RL.Win(i,j))
def gh(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);sh=np.broadcast(x,z).shape;x,z=np.broadcast_to(x,sh).ravel(),np.broadcast_to(z,sh).ravel();o=np.array([float(win(u,v).height(np.array([u]),np.array([v]))[0]) for u,v in zip(x,z)]);return o.reshape(sh)
oldgy=S['gy'];SOLD=lambda x,z:float(SO_hg(x,z));n_it=len(S['ITEMS']);n_sp=len(S['SPAWN']);n_rm=len(S['RM'])
def spot(cx,cz,w,d,R=110):
    """свободный прямоугольник рядом с точкой, поближе к дороге"""
    B_=None
    for x in np.arange(cx-R,cx+R,4.):
        for z in np.arange(cz-R,cz+R,4.):
            X,Z=np.meshgrid(np.arange(x-w,x+w+1,3.),np.arange(z-d,z+d+1,3.));a=min(win(u,v).a1(win(u,v).db,u,v) for u,v in zip(X.ravel(),Z.ravel()));b=min(win(u,v).a1(win(u,v).dr,u,v) for u,v in zip(X.ravel(),Z.ravel()));s=min(a,3)+min(b,2.)-win(x,z).a1(win(x,z).dr,x,z)*.04-math.hypot(x-cx,z-cz)*.006
            if B_ is None or s>B_[0]: B_=(s,x,z)
    return B_
a=spot(60,620,9,17);b=spot(60,1000,12,8);print('АЗС',a,'поликлиника',b)
city.h_ground=lambda x,z:np.zeros(np.shape(x))
RN.seed(503);gas=MK.grab(lambda:S['shop_'](a[1]-TX,a[2]));RN.seed(504);cln=MK.grab(lambda:S['clinic'](b[1]-TX,b[2]));RN.seed(502);uni=MK.grab(S['uni'])
import final2_kit as FK
mvx=lambda o:FK.mv(o,(0,0),(TX,0))
# пятна зданий: дома карты под ними убираем
from final2_base import base
PAV=mvx(exp);HU=base(PAV)+base(mvx(uni))+base(mvx(gas))+base(mvx(cln));json.dump(HU,open('/home/claude/ayaz3/build/real/hull2.json','w'));print('пятен',len(HU))
E0N=(78+TX,2316.);GN=(-170+TX,1362.);QT=[(a[1],a[2]+6,17),(b[1],b[2],14),(56+TX,1716.,38),(*E0N,36),(E0N[0],E0N[1]+46,18)]
json.dump(dict(ids=[],quiet=QT),open('/home/claude/ayaz3/build/real/gone.json','w'))
gm=mvx(gar)
for (a_,m),d in gm['g'].items():
    if m=='ice': d['P'][:,1]=np.where(d['P'][:,1]<.12,-.12,d['P'][:,1])
IT=[];SPW=[];RMS=[]
for q,(id_,k,x,y,z) in enumerate(S['ITEMS']):
    X=x+TX
    if q<n_it and y<.6 and not k.startswith('note1'): y=round(float(gh(X,z))+max(.03,y-SOLD(x,z)),2)
    IT.append([k,round(X,2),y,z])
for k,x,z,y,r in S['SPAWN']: SPW.append([k,round(x+TX,2),z,y,r])
for k,x0,x1,z0,z1,y0,y1,s_,r in S['RM']: RMS.append([k,x0+TX,x1+TX,z0,z1,y0,y1,s_,r])
NPCN=[[n[0],n[1]+TX,*n[2:]] for n in S['NPC']];it=[[f's{i}',*q] for i,q in enumerate(IT)];E1=E0N
# ——— свет и запись ———
MARK=[];COL=[];FI=[];GL=[];PR=[]
def lit(o,rooms):
    P=np.concatenate([d['P'] for d in o['g'].values()]);c=(P.min(0)+P.max(0))/2;w=int(max(P.max(0)[0]-P.min(0)[0],P.max(0)[2]-P.min(0)[2]))+260;hao.X0,hao.Z0,hao.NX,hao.NZ=int(c[0]-w/2),int(c[2]-w/2),w,w;hao.field({('city',m):dict(P=d['P'],T=d['T']) for (a_,m),d in o['g'].items() if a_!='citysd'});kit.LIGHTS[:]=o['lights']
    for (a_,m),d in o['g'].items():
        p,n=d['P'],d['N'];bn=~(np.linalg.norm(n,axis=1)>.4);n[bn]=[0,1,0];B=np.zeros((len(p),7),np.uint8);sk=np.maximum(.20,hao.sky(p,n)**.78)
        for k,x0,x1,z0,z1,y0,y1,s,r in rooms:
            i=(p[:,0]>x0-.3)&(p[:,0]<x1+.3)&(p[:,2]>z0-.3)&(p[:,2]<z1+.3)&(p[:,1]>y0)&(p[:,1]<y1)
            if r: q=np.hypot(p[:,0]-E1[0],p[:,2]-E1[1]);sp=np.sqrt(q*q+(p[:,1]-30)**2);i=(q<28.5)&(p[:,1]<9.7)|(sp<24.62)
            else: cx,cz=(x0+x1)/2,(z0+z1)/2;ed=np.minimum(np.minimum(p[:,0]-x0,x1-p[:,0]),np.minimum(p[:,2]-z0,z1-p[:,2]));out=(ed<.35)&(((p[:,0]-cx)/(x1-x0)*n[:,0]+(p[:,2]-cz)/(z1-z0)*n[:,2])>.05)|(p[:,1]>y1-.2)&(n[:,1]>.3);i=i&~out
            sk=np.where(i,s+.05*np.clip(n[:,1],0,1),sk)
        B[:,0]=np.round(np.clip(sk,0,1)*255);B[:,1:4]=np.round(np.sqrt(np.clip(hao.lamps(p,n)/2.,0,1))*255)
        if m=='emit': B[:,1:]=0;B[:,0]=90
        d['B']=B
def save(k,o,far,cell=1e6,name=None):
    lit(o,RMS);Pk=export.Pack();P=np.concatenate([d['P'] for d in o['g'].values()]);a,b=P.min(0),P.max(0);G={}
    for (a_,m),d in o['g'].items(): G[(name or'n',{'sign':'sign2','signe':'signe2','fence':'fence2','wire':'sign2'}.get(m,m))]=d
    for (ar,m),d in export.group(G).items():
        for i,T in export.split(d['P'],d['T'],cell): Pk.mesh(ar,m,d['P'][i],d['N'][i],d['U'][i],d['C'][i],d['B'][i],T,None,d['R'][i] if 'R' in d else None,file='x')
    f=RL.OUT+'L_'+k+'.bin';Pk.save(RL.OUT+'L_'+k+'%s.bin');os.replace(RL.OUT+'L_'+k+'x.bin',f);MARK.append([k,round(float((a+b)[0]/2),1),round(float((a+b)[2]/2),1),round(float(np.hypot(*(b-a)[[0,2]]))/2,1),far]);COL.extend(o['col']);FI.extend(o['fires']);GL.extend(o['glow']);PR.extend(o['props']);print(k,[round(float(v)) for v in(a[0],b[0],a[2],b[2],b[1])],'КБ',os.path.getsize(f)//1000,flush=True)
# в одной клетке не может быть двух областей: сливаем
def flat_(o):
    g={}
    for (a_,m),d in o['g'].items():
        e=dict(P=d['p'],N=d['n'],U=d['u'],C=d['c'],T=d['t']) if 'p' in d else d;k=('n',m)
        if m=='ground': continue
        if k in g: f=g[k];L=len(f['P']);g[k]={q:np.concatenate([f[q],e[q]+(L if q=='T' else 0)]) for q in f}
        else: g[k]=e
    return dict(o,g=g)
save('garden',flat_(gm),300,130);save('expo',flat_(PAV),1100,300);save('uni',flat_(mvx(uni)),520);save('gas',flat_(mvx(gas)),420);save('clinic',flat_(mvx(cln)),420)
SPOI=[['bot',-150+TX,1340],['expo',62+TX,2372]];poi=[]
for k,x,z in SPOI: y=float(gh(x,z));poi.append([k,round(x,2),round(z,2),round(y,3)]);PR.append(['poi',x,z,0,1,y,1,1,1]);COL+=[[x,z,.42,.42,0,y,y+1,0],[x+1.7,z+.9,.1,.1,0,y,y+4,0]]
r2=lambda v:[round(float(q),3) if not isinstance(q,(str,int,type(None))) else q for q in v]
J=dict(col=[r2(c) for c in COL],props=[[k,round(x,2),round(z,2),round(r,2),round(s,2),round(y,2),*[round(min(1.4,c),2) for c in cc]] for k,x,z,r,s,y,*cc in PR],fires=[r2(f) for f in FI],glow=[r2(g) for g in GL],items=it,npc=[r2(n) for n in NPCN],spawn=[r2(s) for s in SPW],rooms=[r2(r) for r in RMS],poi=poi,marks=MARK,e=list(E1),g=list(GN),gas=[a[1],a[2]],cln=[b[1],b[2]])
open('/home/claude/ayaz3/site/w/south.json','w').write(json.dumps(J,separators=(',',':'),ensure_ascii=False));print('юг готов',len(COL),len(it),round(time.time()-T0))
