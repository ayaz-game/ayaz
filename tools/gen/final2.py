"""Сборка города 1:1, часть вторая: центр с помещениями (сдвинут кусками на настоящие места), станция-образец, знаковые здания отдельными файлами, level.json"""
import sys,json,pickle,base64,os,time,math,random;sys.path.insert(0,'/home/claude/ayaz3/gen');T0=time.time()
import numpy as np,cv2,mb,export,city,kit,inner,places as PL,marks as MK,hao,town as TW,skyline as SK,syganak as SY,real as RL,lrt
from kit import *
from mb import *
W='/home/claude/ayaz3/site/w/';S1=2.0
enc=lambda x:np.round(np.sqrt(np.clip(x/S1,0,1))*255).astype(np.uint8);e8=lambda x:np.round(np.clip(x,0,1)*255).astype(np.uint8);cat=np.concatenate
mb.A.clear();mb.COL.clear();kit.PROPS.clear();kit.FIRES.clear();kit.GLOW.clear();kit.LIGHTS.clear()
# ——— земля: высота где угодно в новых координатах ———
_w={}
def gh(x,z):
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));o=np.zeros(x.shape)
    k=np.floor(x/RL.TS).astype(int)*1000+np.floor(z/RL.TS).astype(int)
    for u in np.unique(k):
        q=k==u;i,j=int(np.floor(x[q][0]/RL.TS)),int(np.floor(z[q][0]/RL.TS));w=_w.get((i,j)) or _w.setdefault((i,j),RL.Win(i,j));o[q]=w.height(x[q],z[q])
    return o
def win(x,z): i,j=int(math.floor(x/RL.TS)),int(math.floor(z/RL.TS));return _w.get((i,j)) or _w.setdefault((i,j),RL.Win(i,j))
def spot(x,z,r=2.,rd=1.):
    """ближайшее свободное место"""
    for q in range(400):
        a=q*2.4;d=.45*q**.72;u,v=x+math.cos(a)*d,z+math.sin(a)*d;w=win(u,v)
        if w.a1(w.db,u,v)>r and w.a1(w.dr,u,v)>rd and w.a1(w.dw,u,v)<.5: return u,v
    return x,z
# ——— старый центр ———
city.build(town=False);import props;props.templates();inner.build();[inner.lrt_extra(k) for k in'AB'];inner.train_extra()
data,LMK=pickle.load(open('/home/claude/ayaz3/build/data.pkl','rb'));R,rv,rs,PI,nPB=pickle.load(open('/home/claude/ayaz3/build/bake.pkl','rb'));lm=set(LMK)
for k in [k for k in data if k[0] in('far','cityd','city','cityg','lrtB')]: del data[k]
data.pop(('out','egg'),None)
def _box(p,x0,x1,z0,z1): return (p[:,0]>x0)&(p[:,0]<x1)&(p[:,2]>z0)&(p[:,2]<z1)
d=data[('out','glass')];q=_box(d['P'],-98.6,-79,33.5,60.5)[d['T']].all(1);tt=d['T'][q];i,j=np.unique(tt,return_inverse=True);d['T']=d['T'][~q];mb.area('cityd');mb.raw('dark',d['P'][i],d['N'][i],d['U'][i],j.reshape(-1,3),(1.6,1.9,2.2))
for k,d in data.items():
    if k[0]=='out' and k[1] in('lime','stone','conc2','concrete','granite'): q=_box(d['P'],-98.8,-78.5,33.2,60.8)&(d['P'][:,1]>1.4);d['C']=d['C'].copy();d['C'][q]*=1.75 if k[1]=='lime' else 1.
for (a,m),b in mb.A.items():
    if a[:2] in('t_','p_','xl','xt') and a!='xlrtB' or a in('city','cityd'):
        k=('cityd' if a=='city' else a,m);e=dict(P=cat(b['p']),N=cat(b['n']),U=cat(b['u']),C=cat(b['c']),T=cat(b['t']))
        if k in data: f=data[k];n_=len(f['P']);e={q:cat([f[q],e[q]+(n_ if q=='T' else 0)]) for q in e}
        data[k]=e
for m in('plain','carglass'):
    d=data.get(('train',m));q=d['P'][d['T']];c=q.mean(1);nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);o=c-[0,9.3,city.LZ];o[:,0]*=.3;bad=(np.abs(c[:,0])>13.42)&((nn*o).sum(1)<0);i=np.unique(d['T'][bad]);d['T']=d['T'].copy();d['T'][bad]=d['T'][bad][:,::-1];d['N']=d['N'].copy();d['N'][i]*=-1
LZ=city.LZ;XA=city.ST['A'];XL=[(XA+dx,y,68+LZ-76.,w) for dx,y,w in((11.2,6.9,1.0),(0,4.4,.7),(3,9.5,.35))]
hao.field({k:v for k,v in data.items() if k[0][:2]!='xt'})
IT={}
def sub(d,keep,shift=None):
    """оставить треугольники keep, вершины сдвинуть"""
    T=d['T'][keep]
    if not len(T): return None
    i,j=np.unique(T,return_inverse=True);o={k:(v[i] if k!='T' else j.reshape(-1,3)) for k,v in d.items() if v is not None}
    if shift is not None: o['P']=o['P']+np.array([shift[0],0,shift[1]])
    return o
def put(a,m,d):
    if d is None: return
    k=(a,m)
    if k in IT and ('L' in d)==('L' in IT[k]): e=IT[k];n=len(e['P']);IT[k]={q:cat([e[q],d[q]+(n if q=='T' else 0)]) for q in e}
    else: IT[k]=d
SHIFT={k:(-12,0) for k in('under','cafe','pharm','stair','flat','arch')}
for (a,m),d in data.items():
    if a=='pb': continue
    p,n,u,c,t=d['P'],d['N'].copy(),d.get('U'),d['C'],d['T'];bn=~(np.linalg.norm(n,axis=1)>.4);n[bn]=[0,1,0];B=np.zeros((len(p),7),np.uint8);uv1=None
    if a=='out' and m in('glass','dark','ice'):      # бело-синий дом у башни: стёкла синие, а не чёрные дыры, и без сосулек на этажах
        zn=(p[:,0]>-153)&(p[:,0]<-73)&(p[:,2]>-77)&(p[:,2]<-30)&(p[:,1]>4.4);hq=np.random.default_rng(3).random(len(p)//4+2)[np.arange(len(p))//4]
        if m=='glass': c=np.where(zn[:,None],c*np.array([1.9,2.3,2.7]),c)
        elif m=='dark': c=np.where((zn&(hq<.80))[:,None],np.array([.075,.21,.40])*(.8+.4*hq[:,None])/.012,c)
        else: t=t[~zn[t].any(1)]
    if (a,m) in lm: uv1=d['L']
    else:
        r=rv.get((a,m)) or rs.get((a,m));ob='v' if (a,m) in rv else's'
        if r: s=slice(*r);sk_=R['sky'+ob][s].mean(1);B[:,0]=e8(np.maximum(.17,np.clip(sk_,0,1)**.72) if a=='out' else sk_);B[:,1:4]=enc(R['a'+ob][s]);B[:,4:7]=enc(R['b'+ob][s])
        elif a=='cityd': B[:,0]=e8(np.maximum(.2,hao.sky(p,n)**.78))
        elif a.startswith('p_'): B[:,0]=e8(np.clip(.42+.30*n[:,1]+p[:,1]/5,.22,.95))
        elif a.startswith('t_'): B[:,0]=e8(np.clip(.35+p[:,1]/12+.10*np.hypot(p[:,0],p[:,2]),0,1))
        elif a in('train','tdl','tdr'):
            ins=(np.abs(p[:,2]-LZ)<1.44)&(p[:,1]>7.99)&(p[:,1]<10.52);k=np.clip(.45+.55*(p[:,1]-8)/2.5,0,1);B[:,0]=np.where(ins,60,72 if m=='carglass' else 200);B[:,1:4]=enc(np.where(ins,k*.17,0)[:,None]*np.array([.80,.92,1]))
        elif a[:4]=='xlrt':
            B[:,0]=44;l=np.zeros(len(p))
            for x_,y_,z_,w_ in XL: v=np.array([x_,y_,z_])-p;q=np.linalg.norm(v,axis=1);l+=w_*np.clip((v*n).sum(1)/q*.8+.2,0,1)*3.4/(q*q*.35+3)
            B[:,1:4]=enc(l[:,None]*np.array([.55,.68,.80])*.42)
        elif a=='xtrain': B[:,0]=np.where(p[:,1]<7.8,74,76)
        elif a=='lift': B[:,0]=70;B[:,4:7]=enc(np.full((len(p),3),.08)*[1,.9,.7]);B[:,1:4]=enc(np.full((len(p),3),.012)*[1,.4,.3])
        else: B[:,0]=170
        if m in('emit','emitp','emitb','emitr'): B[:,1:]=0;B[:,0]=90
    e=dict(P=p,N=n,U=u,C=c,T=t,B=B)
    if uv1 is not None: e['L']=uv1
    q=p[t];cx,cy,cz=q.mean(1).T;lo,hi=q.min(1),q.max(1)
    if a in('out','cityd'):
        # образец станции: своя система координат, начало — вход, путь вдоль x
        if a=='out':
            tr=(lo[:,2]>LZ-4.75)&(hi[:,2]<LZ+4.75)&(hi[:,1]<8.25)
            st=(cx>XA-8.6)&(cx<XA+28.6)&(cz>LZ-14.6)&(cz<LZ+6)&~tr&(m!='ground')&~((cz>LZ+2)&(cy<5));put('stn',m,sub(e,st,(-XA,-LZ)))
        for g0,g1,h0,h1,dx,dz in PL.PATCH:
            k=(cx>g0-dx)&(cx<g1-dx)&(cz>h0-dz)&(cz<h1-dz)&(cy<96)
            if m!='ground': k&=~((hi[:,1]>5)&(cz>62))&(np.array([PL.chunk(u,v) for u,v in zip(cx,cz)])==[dx,dz]).all(1)
            put('out' if m!='ground' else 'g%d%d'%(abs(dx),h0>0) ,m,sub(e,k,(dx,dz)))
    elif a in SHIFT: put(a,m,sub(e,np.ones(len(t),bool),SHIFT[a]))
    elif a in('lrtA','xlrtA'): put(a,m,sub(e,np.ones(len(t),bool),(-XA,-LZ)))
    elif a in('train','tdl','tdr','xtrain'): put(a,m,sub(e,np.ones(len(t),bool),(0,-LZ)))
    else: put(a,m,e)
# ——— ближний заслон на бульваре (за спиной игрока) ———
def lit(g,extra=None,lamps=None,fld=None):
    """свет неба для собранного куска"""
    src={('city',m):dict(P=d['P'],T=d['T']) for (a,m),d in g.items()};P=cat([d['P'] for d in g.values()]);c=(P.min(0)+P.max(0))/2;hao.X0,hao.Z0=int(c[0])-300,int(c[2])-300;hao.NX=hao.NZ=600;hao.field(src)
    A=[[*l[:7]] for l in(lamps or[])]
    for (a,m),d in g.items():
        n=d['N'];bn=~(np.linalg.norm(n,axis=1)>.4);n[bn]=[0,1,0];B=np.zeros((len(d['P']),7),np.uint8);s=hao.sky(d['P'],n)
        if extra: s=extra(d['P'],n,s,a,m)
        B[:,0]=e8(np.maximum(np.where(s<.21,.19,.30),s**.78) if extra else np.maximum(.30,s**.78))
        if A:
            o=np.zeros((len(n),3),np.float32);import ctypes;hao.L.lights(len(n),hao.fp(np.ascontiguousarray(d['P'],np.float32)),hao.fp(np.ascontiguousarray(n,np.float32)),len(A),hao.fp(np.ascontiguousarray(A,np.float32)),hao.fp(o));B[:,1:4]=enc(o)
        if m in('emit','emitp','emitb','emitr'): B[:,1:]=0;B[:,0]=90
        d['B']=B
    return g
COL=[];FI=[];GLW=[];PRP=[]
FACN=lambda m:m[:4]=='fac_'
def mv(o,c0,c1,s=(1,1,1),sel=None,col=True,y=0.,drop=('ground','leaf')):
    """перенос куска: центр c0 -> c1, масштаб s"""
    s=np.array(s,float);g={}
    for (a,m),d in o['g'].items():
        if m in drop: continue
        P,N,U,C,T=[d[k] for k in'pnuct'];k=np.ones(len(T),bool)
        if sel: q=P[T].mean(1);k=sel(q[:,0],q[:,2],q[:,1])
        if not k.any(): continue
        i,j=np.unique(T[k],return_inverse=True);p=(P[i]-[c0[0],0,c0[1]])*s+[c1[0],y,c1[1]];n=N[i]/s;n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;u=U[i].copy()
        if FACN(m): u=u*[(s[0]+s[2])/2,s[1]]
        e=dict(P=p,N=n,U=u,C=C[i],T=j.reshape(-1,3));kk=('city' if a in('out','city') else a,m)
        if kk in g: f=g[kk];L=len(f['P']);g[kk]={q:cat([f[q],e[q]+(L if q=='T' else 0)]) for q in f}
        else: g[kk]=e
    f=lambda x,z:((x-c0[0])*s[0]+c1[0],(z-c0[1])*s[2]+c1[1]);ok=lambda x,z:sel is None or bool(np.atleast_1d(sel(np.array([x]),np.array([z]),np.array([1.])))[0])
    r=dict(g=g,col=[[*f(c[0],c[1]),c[2]*s[0],c[3]*s[2],c[4],c[5]*s[1]+y,c[6]*s[1]+y,*c[7:]] for c in o['col'] if col and ok(c[0],c[1])],fires=[[*(lambda q:(q[0],v[1]+y,q[1]))(f(v[0],v[2])),*v[3:]] for v in o['fires'] if ok(v[0],v[2])],glow=[[*(lambda q:(q[0],v[1]*s[1]+y,q[1]))(f(v[0],v[2])),*v[3:]] for v in o['glow'] if ok(v[0],v[2])],lights=[[*(lambda q:(q[0],v[1]*s[1]+y,q[1]))(f(v[0],v[2])),*v[3:]] for v in o['lights'] if ok(v[0],v[2])],props=[[k,*f(x,z),r_,sc,yy+y,*cc] for k,x,z,r_,sc,yy,*cc in o['props'] if ok(x,z)]);return r
def join(*L):
    g={}
    for o in L:
        for k,e in o['g'].items():
            if k in g: f=g[k];n=len(f['P']);g[k]={q:cat([f[q],e[q]+(n if q=='T' else 0)]) for q in f}
            else: g[k]=e
    return dict(g=g,**{k:sum((o[k] for o in L),[]) for k in('col','fires','glow','lights','props')})
G=MK.grab
RN.seed(77);cor=G(SK.cordon);near=mv(cor,(0,0),(0,0),sel=lambda x,z,y:x<200);lit(near['g'],None,near['lights'])
for (a,m),d in near['g'].items(): put('out',m,d)
COL+=near['col'];FI+=near['fires'];GLW+=near['glow'];PRP+=near['props']
# ——— знаковые здания ———
MARK=[]
def mark(k,o,far=1300,extra=None,near_=None):
    P=cat([d['P'] for d in o['g'].values()]);a,b=P.min(0),P.max(0);c=(a+b)/2;lit(o['g'],extra,o['lights']);Pk=export.Pack()
    for (ar,m),d in export.group(o['g']).items(): 
        for i,T in export.split(d['P'],d['T'],150): Pk.mesh('d' if ar=='cityd' else'n',m,d['P'][i],d['N'][i],d['U'][i],d['C'][i],d['B'][i],T,None,d['R'][i] if 'R' in d else None,file='x')
    Pk.save(W+'t/L_'+k+'%s.bin');os.replace(W+'t/L_'+k+'x.bin',W+'t/L_'+k+'.bin');MARK.append([k,round(float(c[0]),1),round(float(c[2]),1),round(float(np.hypot(*(b-a)[[0,2]]))/2,1),far]);COL.extend(o['col']);FI.extend(o['fires']);GLW.extend(o['glow']);PRP.extend(o['props'])
    print(k,'x',a[0].round(),b[0].round(),'z',a[2].round(),b[2].round(),'h',b[1].round(),'КБ',os.path.getsize(W+'t/L_'+k+'.bin')//1000,flush=True);return o
def foot(ids,h=30):
    """стены по настоящему контуру"""
    import realmap as RM;o=[]
    for b in RM.load()['b']:
        if b['i'] in ids:
            P=b['p']
            for q in range(len(P)):
                a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=np.linalg.norm(c-a)
                if l<.3: continue
                u=(c-a)/l;m=(a+c)/2;ct=np.mean(P,0);n=np.array([-u[1],u[0]]);n=n if n@(m-ct)>0 else -n;m=m-n*.4;o.append([m[0],m[1],l/2,.4,math.atan2(-u[1],u[0]),0,h,0])
    return o
HULL=[]
from shapely.geometry import MultiPoint
def base(o,y=14):
    """пятна здания на земле: дома карты под ними убираем"""
    T=[d['P'][d['T']] for (a,m),d in o['g'].items() if a!='cityd' or m[:3]=='fac'];T=cat(T);T=T[T[:,:,1].min(1)<y][:,:,[0,2]];x0,z0=np.floor(T.reshape(-1,2).min(0))-8;w,h=(np.ceil(T.reshape(-1,2).max(0))-[x0,z0]).astype(int)+16;M=np.zeros((h,w),np.uint8)
    for t in T: cv2.fillPoly(M,[np.round((t-[x0,z0])*16).astype(np.int32)],255,cv2.LINE_8,4)
    M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8));C,_=cv2.findContours(M,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);return [[(float(p[0][0]+x0),float(p[0][1]+z0)) for p in cv2.approxPolyDP(c,1.2,True)] for c in C if cv2.contourArea(c)>25]
def boxes(o,cell=3.,h=30):
    """столкновения по фасадам здания"""
    S=set();c=[]
    for (a,m),d in o['g'].items():
        if not m.startswith('fac') and m not in('concrete','granite','plain'): continue
        A=d['P'][d['T']];lo,hi=A[:,:,1].min(1),A[:,:,1].max(1);nn=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
        for t,l_,h_,n in zip(A,lo,hi,nn):
            if l_>1.6 or h_<1.3 or abs(n[1])>.6: continue
            e=max(((t[i][[0,2]],t[(i+1)%3][[0,2]]) for i in range(3)),key=lambda q:np.hypot(*(q[1]-q[0])));u=e[1]-e[0];l=np.hypot(*u)
            if l<.4: continue
            u/=l;m_=(e[0]+e[1])/2-n[[0,2]]*.35;k=tuple(np.round([*m_,l],1))
            if k in S: continue
            S.add(k);c.append([m_[0],m_[1],l/2,.35,math.atan2(-u[1],u[0]),0,h,0])
    return c
def hand(k,f,T=(0,0),seed=1,far=1000,s=(1,1,1),c0=(0,0),col=None,extra=None,sel=None,hull=True):
    """здание прежнего дизайна на месте из карты"""
    RN.seed(seed);o=f if isinstance(f,dict) else G(f);o=mv(o,c0,(c0[0]+T[0],c0[1]+T[1]),s,sel)
    if col is None: o['col']=o['col']+boxes(o)
    mark(k,o,far,extra)
    for q in (base(o) if hull else []):
        if len(q)<3: continue
        HULL.append(q);M=np.zeros((260,260),np.uint8);p=np.array(q);m0=p.min(0);cv2.fillPoly(M,[np.round(p-m0).astype(np.int32)],1);z_,x_=np.nonzero(M);j=np.random.default_rng(1).choice(len(x_),min(200,len(x_)),False);r=np.mean([win(x,z).a1(win(x,z).road,x,z) for x,z in zip(x_[j]+m0[0],z_[j]+m0[1])]);print('   пятно',[round(v) for v in(*m0,*p.max(0))],'на дороге %.2f'%r)
    return o
import land
hand('lights',land.lights,(0,0),1)
hand('emerald',lambda:shifted(SK.emerald,30,-26),(0,0),2)
hand('arch_house',SK.arch_house,(-12,0),3)
hand('ktz',lambda:shifted(SK.rail,14,-23),(0,0),4)
hand('north',SK.north,(0,0),5,sel=lambda x,z,y:x>-130)
import land2
hand('gold',land2.goldplaza,(0,0),6,1300,col=None);hand('minhouse',land2.minhouse,(0,0),23,1300);hand('palyard',land2.palace_yard,(0,0),24,700,col=1,hull=False)
hand('triarch',land2.triarch,(0,0),25,700,col=1);hand('icearena',land2.icearena,(0,0),26,1200);hand('stadium',land2.stadium,(0,0),27,1200,col=1);hand('medyard',land2.medyards,(0,0),28,560,col=1,hull=False);hand('club',land2.club,(0,0),29,500)
hand('akorda',lambda:SK.akorda(502,0),(84,-3),7)
hand('cordon',cor,(84,-3),77,520,sel=lambda x,z,y:x>390,col=1,hull=False)
RN.seed(8);gal=TW.gallery;TW.gallery=lambda:None;tl=G(TW.talan);TW.gallery=gal;RN.seed(9);TG=(-52.,-1.);tg=join(mv(tl,(0,0),(0,0)),mv(G(TW.gallery),(0,0),(0,0)));gx0,gz0=140.7+TG[0],176+TG[1]
def exg(p,n,s,a,m): k=(p[:,0]>gx0+.3)&(p[:,0]<gx0+22.6)&(p[:,2]>gz0-.3)&(p[:,2]<gz0+18.3)&(p[:,1]<5.3);return np.where(k,np.minimum(s,.05+.20*np.clip((gx0+6.3-p[:,0])/6,0,1)),s)
o=mv(dict(tg,g={k:dict(p=d['P'],n=d['N'],u=d['U'],c=d['C'],t=d['T']) for k,d in tg['g'].items()}),(0,0),TG);HULL+=base(o);mark('talan',o,1000,exg)
hand('moscow',TW.moscow,(-50,-1),10,col=1)
hand('beijing',TW.beijing,(-42,4),11,col=1)
hand('gate',land.gate,(0,0),12,col=1);hand('triumf',land.triumf,(0,0),21,1500)
hand('library',land2.library,(0,0),23,900,col=1);hand('ministry',lambda:shifted(SY.ministry,SY.DM),(0,-28),13,700,col=1);hand('modyard',land.modyard,(0,0),22,520,col=1,hull=False)
KT=(31.,-2.);RN.seed(15);o=mv(G(TW.khan_in),(0,0),KT);kx,kz=-1026+KT[0],3+KT[1]
def exk(p,n,s,a,m):
    kh=np.hypot((p[:,0]-kx)/83,(p[:,2]-kz)/79);return np.where((kh<1)&(p[:,1]>5.5)&(p[:,1]<30)&(a=='cityd'),np.minimum(s,np.where((p[:,0]>kx+68.5)&(np.abs(p[:,2]-kz)<11.75),.30+.10*n[:,1]+.10*np.clip((p[:,0]-kx-69)/14,0,1),.19+.10*n[:,1])),s)
mark('khan',o,1200,exk);HULL.append([[kx+107*math.cos(a),kz+105*math.sin(a)] for a in np.linspace(0,6.28,25)[:-1]])
hand('adp',lambda:shifted(SY.far,190),(0,-4),16,1200)
hand('adpf',lambda:shifted(SY.adp_front,city.DS),(0,-4),17,420,col=1,hull=False)
def rows(): SK.resid(77,272,-44,-1,3);SK.resid(77,272,99,1,5);boardb('ad',152,40.5,-57,0,14,3.6);boardb('ad',178,40.5,114,math.pi,14,3.6)
hand('nursaya',rows,(0,0),18,900)
for i,(x,z,h_,a) in enumerate(((-240,-250,90,.6),(320,-240,80,2.4),(-330,240,96,.8))): hand('crane%d'%i,lambda:(mb.area('city'),city.crane(x,z,h_,a)),(0,0),19+i,1000,col=1,hull=False)
json.dump(HULL,open('/home/claude/ayaz3/build/real/hull.json','w'))
# ——— места на карте ———
POI=[('talan',81.2,185.5),('moscow',197,149.2),('beijing',165.5,230.6),('cordon',488,0.5),('adp',4,312),('lights',-271,92),('emerald',-296,-30.5),('kmg',-643,24),('khan',-954,14),('mfa',-4,191),('park',-2,-104),('keruen',-372,29.6)]
P_=[]
for k,x,z in POI:
    if k!='khan': x,z=spot(x,z,1.5,.5);y=float(gh(x,z)[0])
    else: y=6.
    P_.append([k,round(x,2),round(z,2),round(y,3)]);COL+=[[x,z,.42,.42,0,y,y+1,0],[x+1.7,z+.9,.1,.1,0,y,y+4,0]]
print('места',P_)
def brazier():
    x=z=y=0.;mb.area('p_poi')
    for a in(0,2.09,4.19): cyl('steel',(x+.55*math.cos(a),y,z+.55*math.sin(a)),(x+.16*math.cos(a),y+.95,z+.16*math.sin(a)),.03,.03,6,(.12,.12,.13))
    lathe('rust',[(.12,.80),(.42,.92),(.56,1.12),(.58,1.16),(.52,1.14),(.38,1.0),(0,.96)],x,y,z,16,(.42,.30,.22))
    for q in range(6): a=rr(0,6);cyl('bark',(x-.3*math.cos(a),y+1.04+q*.02,z-.3*math.sin(a)),(x+.32*math.cos(a),y+1.16+q*.02,z+.32*math.sin(a)),.045,.04,6,(.22,.17,.13))
    mx,mz=x+1.7,z+.9;cyl('steel',(mx,y,mz),(mx,y+6.4,mz),.045,.03,6,(.35,.36,.38));V=[];T=[]
    for u in range(7):
        for v in range(3): V.append((mx+u*.30,y+6.2-v*.42-.05*u*(v>0)-.03*u,mz+.16*math.sin(u*1.1+v*.5)))
    for u in range(6):
        for v in range(2): a=u*3+v;T+=[(a,a+1,a+3),(a+1,a+4,a+3)]
    T=np.array(T);meshM('cloth',V,T,tint=(.80,.34,.05));meshM('cloth',V,T[:,::-1],tint=(.68,.27,.04))
for (a,m),d in G(brazier)['g'].items(): p=d['p'];n=d['n'];B=np.zeros((len(p),7),np.uint8);B[:,0]=e8(np.clip(.5+.30*n[:,1]+p[:,1]/6,.3,.95));put(a,m,dict(P=p,N=n,U=d['u'],C=d['c'],T=d['t'],B=B))
# ——— запись геометрии ———
Pk=export.Pack()
def part(a): return 'a' if a in('out','stn') or a[:2] in('t_','p_','d_') or a[0]=='g' and a[1].isdigit() else'b'
for (a,m),d in export.group(IT).items():
    a=a[1:] if a[:2] in('xl','xt') else a
    for i,T in export.split(d['P'],d['T'],68 if a=='out' else 1e6): Pk.mesh(a,m,d['P'][i],d['N'][i],d['U'][i],d['C'][i],d['B'][i],T,d['L'][i] if 'L' in d else None,d['R'][i] if 'R' in d else None,file=part(a))
print('центр',Pk.save(W+'%s.bin'),round(time.time()-T0))
# ——— столкновения центра: старая сборка, как была, со сдвигом кусков ———
OL=json.load(open('/home/claude/ayaz3/build/site_v38/w/level.json'));STC=[]
for c in OL['col']:
    x,z=c[0],c[1]
    if XA+12<x<XA+30 and LZ-15<z<LZ-12.7: continue
    if XA-8.6<x<XA+28.6 and LZ-14.6<z<LZ+3 and not(abs(z-LZ)<3 and c[6]<8.25 and c[2]>6): STC.append([round(x-XA,3),round(z-LZ,3),*c[2:]]);continue
    if len(c)>7 and c[7] in(40,41): COL.append([x,z-LZ,*c[2:]]);continue
    if x>133: continue
    dx,dz=PL.chunk(x,z);nx,nz=x+dx,z+dz
    if any(a-1<nx<b+1 and e-1<nz<f+1 and (u,v)==(dx,dz) for a,b,e,f,u,v in PL.PATCH): COL.append([nx,nz,*c[2:]])
r2=lambda v:[round(float(q),3) if not isinstance(q,(str,int)) else q for q in v]
def inp(x,z,g=0):
    dx,dz=PL.chunk(x,z);nx,nz=x+dx,z+dz;return (nx,nz) if any(a-g<nx<b+g and e-g<nz<f+g and (u,v)==(dx,dz) for a,b,e,f,u,v in PL.PATCH) else None
PR=[];TR=[]
for p in OL['props']:
    q=inp(p[1],p[2])
    if q: PR.append([p[0],round(q[0],2),round(q[1],2),*p[3:]])
for k,x,z,r_,sc,y,*cc in PRP: PR.append([k,round(x,2),round(z,2),round(r_,2),round(sc,2),round(y,2),*[round(min(1.4,c),2) for c in cc]])
for k,x,z,y in P_: PR.append(['poi',x,z,0,1,y,1,1,1])
for p in OL['trees']:
    q=inp(p[1],p[2])
    if q: TR.append([p[0],round(q[0],2),round(q[1],2),*p[3:]])
sh=lambda L:[[q[0],v[1],q[1],*v[3:]] for v in L for q in[inp(v[0],v[2],3)] if q]
FI+=sh(OL['fires']);GLW+=[g for g in sh(OL['glow'])]
SG=[[round(v[0]-XA,3),v[1],round(v[2]-LZ,3),*v[3:]] for v in OL['glow'] if XA-8<v[0]<XA+28 and LZ-15<v[2]<LZ+3]
H=[]
for a,b,e,f,dx,dz in PL.PATCH: X,Z=np.meshgrid(np.arange(a,b+1.),np.arange(e,f+1.));h=np.round(city.h_ground(X-dx,Z-dz)*100).clip(-127,127).astype(np.int8);H.append(dict(x0=a,z0=e,nx=h.shape[1],nz=h.shape[0],d=base64.b64encode(h.tobytes()).decode()))
PI2={}
for k,v in PI.items():
    if k.startswith('lrtB'): continue
    v=dict(v);s=(-12,0) if k in('under','tech','cafe','pharm','flat','arch','egg') or k.startswith('stair') else(-XA,-LZ) if k.startswith('lrtA') else(0,0);v['x0']+=s[0];v['x1']+=s[0];v['z0']+=s[1];v['z1']+=s[1];PI2[k]=v
J=dict(poi=P_,props=PR,trees=TR,col=[r2(c) for c in COL],stc=[r2(c) for c in STC],sg=SG,holes=PL.HOLES,hp=H,fires=[r2(f) for f in FI],glow=[r2(g) for g in GLW],probes=dict(i=PI2,d=OL['probes']['d']),marks=MARK,talan=[round(v,3) for v in TG],khan=list(KT))
open(W+'level.json','w').write(json.dumps(J,separators=(',',':'),ensure_ascii=False));print('столкновений',len(COL),'станция',len(STC),'предметов',len(PR),'деревьев',len(TR),'огни',len(FI),round(time.time()-T0),{f:os.path.getsize(W+f) for f in('a.bin','b.bin','level.json')})
