# Улица: площадь Байтерека, аллея, фонтан, дорога, бульвар, фасады, эстакада, даль
from kit import *
import json,world
DS=190.                                 # улица Сыганак и ЛРТ стоят на своём месте по карте
X0,X1,Z0,Z1=-150,118,-62,130           # игровая зона
HOLES=[(-42,-32,10,14),(-82,-72,10,14)] # лестницы перехода
W=(.86,.88,.9)
def h_ground(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float);c=h_core(x,z);w=world.height(x,z);d=np.maximum(np.maximum(-148-x,x-110),np.maximum(-60-z,z-59));t=np.clip(d/4,0,1);rd=(np.abs(x+57)<11)&(np.abs(z)<62)
    return np.where(rd,c,c*(1-t)+w*t)
def h_core(x,z):
    """высота земли (numpy)"""
    x=np.asarray(x,float);z=np.asarray(z,float);h=np.zeros_like(x)
    road=(x>-68)&(x<-46);h=np.where(road,-.14,h)
    # газоны под снегом
    def lawn(x0,x1,z0,z1,b=.30,d=.55):
        nonlocal h
        m=(x>x0)&(x<x1)&(z>z0)&(z<z1);e=np.minimum(np.minimum(x-x0,x1-x),np.minimum(z-z0,z1-z));t=np.clip(e/3,0,1);h=np.where(m,b+t*(fbm(x,z,.09)-.25)*d*1.6,h)
    for s in(-1,1): lawn(37,86,*( (14.4,40) if s>0 else(-40,-14.4)))
    lawn(37,88,-4.2,4.2,.28,.12)
    for a in((-150,-72,16,31),(-150,-72,-31,-16)): lawn(*a)
    lawn(-44,36,33,60,.12,.5);lawn(-44,36,-60,-33,.12,.5)
    r=np.hypot(x,z);h=np.where((r<34)&(np.abs(x)<50)&(x>-44),0,h)
    # наметённые сугробы у границ и в стороне от дорожек
    dr=np.clip((fbm(x+40,z-30,.13,3)-.52)*2.2,0,1)
    path=((np.abs(z)<13.5)&(x>34))|((np.abs(np.abs(z)-9)<4.5))|(np.hypot(x,z)<24)|((x>-68)&(x<-46))|((np.abs(z)<10)&(x<-70))|((z>-36)&(z<-31.5)&(x<-70))|((x>-73)&(x<-68))|((x>-46)&(x<-28)&(np.abs(z-12)<5))|((x>-88)&(x<-68)&(np.abs(z-12)<5))|((x>-80)&(x<-68)&(z>30))
    h=h+np.where(path,dr*.05,dr*.30)*(~((np.abs(x+46)<.8)|(np.abs(x+68)<.8)))
    # валы за границей
    return h
def mask_ground(x,z):
    a=mask_core(x,z);b=world.mask(x,z);d=np.maximum(np.maximum(-148-x,x-110),np.maximum(-60-z,z-59));t=np.clip(d/3+.5,0,1);rd=(np.abs(x+57)<11);t=np.where(rd,np.clip((np.abs(z)-60)/3,0,1),t);return tuple(p*(1-t)+q*t for p,q in zip(a,b))
def mask_core(x,z):
    """R — асфальт, G — газон, B — снег 0..1"""
    road=((x>-68)&(x<-46))
    lawn=((x>37)&(x<86)&(np.abs(z)>14.4)&(np.abs(z)<40))|((x>37)&(x<88)&(np.abs(z)<4.2))|((x<-72)&(np.abs(z)>16)&(np.abs(z)<31))|((x>-44)&(x<36)&(np.abs(z)>33)&(np.hypot(x,z)>34))
    sn=.52+.55*(fbm(x,z,.11,4)-.5)*2;sn=np.where(lawn,1.2,sn);sn=np.where(road,sn-.05,sn)
    # протоптанные тропы
    for (ax,az,bx,bz,w) in[(110,-3,90,9,2.6),(90,9,38,9,2.6),(38,9,18,4,3),(90,-9,38,-9,2),(18,4,-30,12,2.6),(-84,12,-100,2,3),(-100,2,-96,-33,2.6),(-100,2,-134,0,3),(-120,-33,-88,-33,2.4),(-75,16,-75,60,2.6),(62,30,60,10,2),(62,30,62,60,3),(-100,2,-76,40,2.2)]:
        dx,dz=bx-ax,bz-az;t=np.clip(((x-ax)*dx+(z-az)*dz)/(dx*dx+dz*dz),0,1);d=np.hypot(x-ax-t*dx,z-az-t*dz);sn=sn-.34*np.exp(-(d/w)**2)
    return road*1.,lawn*1.,np.clip(sn,0,1)
def ground():
    xs=np.arange(X0,X1+.5,1.);zs=np.arange(Z0,Z1+.5,1.);X,Z=np.meshgrid(xs,zs);H=h_ground(X,Z);P=np.stack([X.ravel(),H.ravel(),Z.ravel()],1);nx=len(xs);T=[]
    for j in range(len(zs)-1):
        for i in range(nx-1):
            cx=(xs[i]+xs[i+1])/2;cz=(zs[j]+zs[j+1])/2
            if any(a<cx<b and c<cz<d for a,b,c,d in HOLES): continue
            if (cx+116)**2+(cz-47)**2<12.4**2 or(-104<cx<-80 and 45<cz<49) or(-97.9<cx<-80.1 and 38<cz<56): continue
            a=j*nx+i;T+=[(a,a+nx,a+1),(a+1,a+nx,a+nx+1)]
    # юбка по краю, чтобы между сетками не было щелей
    nz=len(zs);E=[list(range(nx)),[j*nx+nx-1 for j in range(nz)],[(nz-1)*nx+i for i in range(nx)][::-1],[j*nx for j in range(nz)][::-1]];Q=[P];n=len(P)
    for e in E:
        q=P[e].copy();q[:,1]-=.5;Q.append(q)
        for k in range(len(e)-1): a,b=e[k],e[k+1];c,d=n+k,n+k+1;T+=[(a,b,c),(b,d,c)]
        n+=len(e)
    P=np.concatenate(Q);meshM('ground',P,np.array(T),UV=np.stack([P[:,0],P[:,2]],1),N=np.concatenate([nrm(P[:nx*nz]),np.tile([0,1.,0],(len(P)-nx*nz,1))]))
def nrm(P,e=.5):
    x,z=P[:,0],P[:,2];n=np.stack([h_ground(x-e,z)-h_ground(x+e,z),np.full(len(P),2*e),h_ground(x,z-e)-h_ground(x,z+e)],1);return n/np.linalg.norm(n,axis=1)[:,None]
def ground_far():
    """земля остального города"""
    W=world;st=3.
    def ax(a,b,c0,c1):
        i=np.arange(c0,a-9,-st)[::-1];m=np.linspace(c0,c1,round((c1-c0)/st)+1)[1:-1];k=np.arange(c1,b+9,st);return np.concatenate([[i[0]-900,i[0]-400,i[0]-200,i[0]-100,i[0]-50,i[0]-24,i[0]-10],i,m,k,[k[-1]+10,k[-1]+24,k[-1]+50,k[-1]+100,k[-1]+200,k[-1]+400,k[-1]+900]])
    xs=ax(W.WX0,W.WX1,X0,X1);zs=ax(W.WZ0,W.WZ1,Z0,Z1);X,Z=np.meshgrid(xs,zs);H=h_ground(X,Z);P=np.stack([X.ravel(),H.ravel(),Z.ravel()],1);nx=len(xs);cx=(xs[1:]+xs[:-1])/2;cz=(zs[1:]+zs[:-1])/2;CX,CZ=np.meshgrid(cx,cz);k=~((CX>X0)&(CX<X1)&(CZ>Z0)&(CZ<Z1))&(CZ<326);J,I=np.nonzero(k);a=J*nx+I;T=np.concatenate([np.stack([a,a+nx,a+1],1),np.stack([a+1,a+nx,a+nx+1],1)]);u,inv=np.unique(T,return_inverse=True);P=P[u];area('cityg');meshM('ground',P,inv.reshape(-1,3),UV=np.stack([P[:,0],P[:,2]],1),N=nrm(P));area('out')
def parapet(x0,z0,x1,z1,h=.5,w=.42):
    L=math.hypot(x1-x0,z1-z0);ry=math.atan2(-(z1-z0),x1-x0);n=max(1,round(L/2.4))
    for i in range(n):
        t=(i+.5)/n;x=x0+(x1-x0)*t;z=z0+(z1-z0)*t
        if RN.random()<.04: rubble(x,z,5,.4,0,'granite',(.9,.9,.9),.9);continue
        box('granite',x,0,z,L/n-.015,h-.1,w,ry=ry,tint=tj((1,1,1),.9,1.1));box('granite',x,h-.1,z,L/n-.01,.1,w+.1,ry=ry,tint=(1.15,1.15,1.15),bev=.015)
    solid((x0+x1)/2,(z0+z1)/2,L/2,w/2+.05,0,h,ry)
# ————————————————— Байтерек —————————————————
BR=[(0.9,10.6),(6,9.8),(12,9.0),(20,8.0),(30,7.1),(40,6.55),(50,6.4),(57,6.7),(62,7.4),(66,8.3),(70,9.5),(75,11.4),(80,13.3),(86,15.4),(92,17.4),(97,19.0)]
def br(y): return float(np.interp(y,[a for a,_ in BR],[b for _,b in BR]))
def baiterek():
    wh=(.82,.85,.88);N=20
    # подиум
    for i,(r,y) in enumerate(((15.6,.15),(15.2,.3),(14.8,.45),(14.4,.6),(14.0,.75),(13.6,.9))): lathe('granite',[(r,y-.17),(r,y-.02),(r-.02,y),(r-.45,y)],0,0,0,56,(1.1,1.1,1.1));solid(0,0,r*.924,r*.383,0,y);solid(0,0,r*.383,r*.924,0,y);solid(0,0,r*.707,r*.707,0,y);[solid(0,0,r*math.cos(t),r*math.sin(t),0,y) for t in(.196,.589,.982,1.374)]
    lathe('pave',[(13.2,.9),(8.5,.9)],0,0,0,56,(1,1,1))
    A=[(k+.5)/N*2*math.pi for k in range(N)]
    for k,a in enumerate(A):
        c,s=math.cos(a),math.sin(a);ry=-a
        # нижние белые пилоны, сужаются кверху и образуют стрельчатые щели
        ys=np.concatenate([np.linspace(.9,22,12),np.linspace(26,60,9)]);P=[];n=len(ys)
        for y in ys:
            r=br(y);g=2*math.pi*r/N;w=g*(.16+.34*min(1,((y-.9)/20)**1.7))*(1 if y<24 else max(.36,1-.018*(y-22)))/1;d=.55 if y<30 else .35
            for u,v in((-w,d/2),(w,d/2),(w,-d/2),(-w,-d/2)): P.append(((r+v)*c-u*s,y,(r+v)*s+u*c))
        T=[]
        for i in range(n-1):
            for q in range(4): a0=i*4+q;a1=i*4+(q+1)%4;T+=[(a0,a0+4,a1),(a1,a0+4,a1+4)]
        P=np.array(P)
        for q in range(4):  # плоские грани
            I=[i*4+j for i in range(n) for j in(q,(q+1)%4)];TT=[]
            for i in range(n-1): b=i*2;TT+=[(b,b+2,b+1),(b+1,b+2,b+3)]
            meshM('steel',P[I],np.array(TT),tint=wh)
        # крона: каждая ветвь раздваивается
        base=(br(58)*c,58,br(58)*s)
        for f in(-1,1):
            pts=[]
            for y in(58,63,68,73,78,84,90,rr(93,99)):
                t=(y-58)/40;aa=a+f*(t**1.1)*math.pi/N*.98;r=br(y);pts.append((r*math.cos(aa),y,r*math.sin(aa)))
            tube('steel',pts,.17,6,wh,r1=.07)
            p0=pts[-1];cyl('steel',p0,(p0[0]*1.03,p0[1]+1.8,p0[2]*1.03),.06,.02,5,wh)
    # кольца решётки
    for y in np.arange(20.5,60,1.75):
        r=br(y)+.05;tube('steel',[(r*math.cos(t),y,r*math.sin(t)) for t in np.linspace(0,2*math.pi,41)[:-1]],.11,4,wh,closed=True)
    for y in(62,66,71,77): r=br(y)*.985;tube('steel',[(r*math.cos(t),y,r*math.sin(t)) for t in np.linspace(0,2*math.pi,41)[:-1]],.09,4,wh,closed=True)
    # раскосы кроны
    for k in range(N):
        a=A[k];b=A[(k+1)%N]
        for y0,y1 in((62,66),(66,71),(71,77)):
            p=lambda an,y:(br(y)*.985*math.cos(an),y,br(y)*.985*math.sin(an));cyl('steel',p(a,y0),p((a+(b if b>a else b+2*math.pi))/2,y1),.055,.055,4,wh,caps=False)
    # внутренняя шахта
    for k in range(10):
        a=k/10*2*math.pi+.3;cyl('steel',(2.9*math.cos(a),5.2,2.9*math.sin(a)),(2.9*math.cos(a),78,2.9*math.sin(a)),.14,.14,5,(.42,.45,.48),caps=False)
    for y in np.arange(8,78,3.5): tube('steel',[(2.9*math.cos(t),y,2.9*math.sin(t)) for t in np.linspace(0,2*math.pi,21)[:-1]],.09,4,(.4,.43,.46),closed=True)
    # площадка под шаром
    lathe('steel',[(3,77.6),(7.2,78.6),(7.6,79.2),(7.2,79.5),(3,79.5)],0,0,0,30,(.55,.58,.6))
    for k in range(20): a=A[k];cyl('steel',(7.3*math.cos(a),79.2,7.3*math.sin(a)),(br(80)*math.cos(a),80,br(80)*math.sin(a)),.07,.07,4,wh,caps=False)
    # золотой шар: панели, часть выбита
    Rb=11.;cy=88.;nm,nr=28,16
    for j in range(nr):
        t0=math.pi*j/nr;t1=math.pi*(j+1)/nr
        for k in range(nm):
            a0=k/nm*2*math.pi;a1=(k+1)/nm*2*math.pi;p=lambda t,a:np.array([Rb*math.sin(t)*math.cos(a),cy+Rb*math.cos(t),Rb*math.sin(t)*math.sin(a)])
            Q=[p(t1,a1),p(t1,a0),p(t0,a0),p(t0,a1)];brk=(RN.random()<.05) or(k in(5,6) and j in(5,6,7))
            if brk: continue
            g=rr(.82,1.12);tt=(.95*g,.70*g,.28*g) if j<nr*.55 else(.62*g,.44*g,.18*g);C=sum(Q)/4
            if j==0: q=[Q[0],Q[1],Q[2]];n=np.cross(q[1]-q[0],q[2]-q[0]);raw('gold',q,np.tile(n/np.linalg.norm(n),(3,1)),None,[0,1,2],tt)
            elif j==nr-1: q=[Q[0],Q[2],Q[3]];n=np.cross(q[1]-q[0],q[2]-q[0]);raw('gold',q,np.tile(n/np.linalg.norm(n),(3,1)),None,[0,1,2],tt)
            else: quad('gold',*Q,tint=tt)
    for k in range(0,nm,2): a=k/nm*2*math.pi;tube('steel',[((Rb+.04)*math.sin(t)*math.cos(a),cy+(Rb+.04)*math.cos(t),(Rb+.04)*math.sin(t)*math.sin(a)) for t in np.linspace(.12,math.pi-.3,18)],.07,4,(.5,.4,.22))
    for j in range(2,nr-1,2): t=math.pi*j/nr;tube('steel',[((Rb+.04)*math.sin(t)*math.cos(a),cy+(Rb+.04)*math.cos(t),(Rb+.04)*math.sin(t)*math.sin(a)) for a in np.linspace(0,2*math.pi,41)[:-1]],.06,4,(.5,.4,.22),closed=True)
    cyl('steel',(0,98.8,0),(0,106,0),.16,.03,6,(.7,.72,.74))
    # вход: козырёк и вывеска на восток
    box('steel',10.2,4.0,0,5.6,.28,4.6,tint=(.3,.32,.35));boardb('bai',13.1,4.6,0,math.pi/2,4.6)
    for z in(-1.9,1.9): cyl('steel',(12.6,.9,z),(12.6,4,z),.09,.09,8,(.3,.32,.35));solid(12.6,z,.12,.12,.9,4)
# ————————————————— фонтан, аллея —————————————————
def east():
    # замёрзший фонтан
    x0,x1,z0,z1=91,109,-13,13;
    for a in((x0,z0,x1,z0),(x0,z1,x1,z1),(x0,z0,x0,z1),(x1,z0,x1,z1)): parapet(*a,h=.62,w=.5)
    n=18;m=26;Xs=np.linspace(x0+.2,x1-.2,n+1);Zs=np.linspace(z0+.2,z1-.2,m+1);X,Z=np.meshgrid(Xs,Zs);P=np.stack([X.ravel(),.34+.05*(fbm(X.ravel(),Z.ravel(),.5)-.5),Z.ravel()],1);T=[]
    for j in range(m):
        for i in range(n): a=j*(n+1)+i;T+=[(a,a+n+1,a+1),(a+1,a+n+1,a+n+2)]
    meshM('ice',P,np.array(T),tint=(.75,.85,.95));solid(100,0,8.7,12.7,0,.35)
    def jet(x,z,h,r=.42):
        pr=[];k=9
        for i in range(k+1): t=i/k;pr.append((r*(1-t)**.65*(1+.22*math.sin(i*2.3+x))*(.55 if i==k else 1)+.02*(i==k),.3+h*t))
        pr.append((0,.3+h*1.02));lathe('ice',pr,x,0,z,9,(1.15,1.2,1.25))
        for i in range(7):
            a=rr(0,6.28);q=r*rr(.8,1.5);hh=h*rr(.2,.62);lathe('ice',[(rr(.10,.2),0),(rr(.08,.13),hh*.5),(0,hh)],x+math.cos(a)*q,.3,z+math.sin(a)*q,6,(1.1,1.16,1.22))
        solid(x,z,r,r,0,h)
    for z in(-9.5,-6,-2.5,2.5,6,9.5): jet(97.5,z,rr(2.4,3.6))
    for z in(-8,-4,4,8): jet(103,z,rr(2,3))
    jet(100.5,0,7.2,.75)
    for s in(-1,1): jet(100.5,s*1.7,5,.5)
    # клумба с сухими стеблями
    for s in(-1,1): parapet(37,s*4.4,88,s*4.4,h=.4,w=.3)
    parapet(37,-4.4,37,4.4,.4,.3);parapet(88,-4.4,88,4.4,.4,.3)
    for i in range(130): x=rr(38.5,86.5);z=rr(-3.6,3.6);h=rr(.25,.6);cyl('plain',(x,.35,z),(x+rr(-.1,.1),.4+h,z+rr(-.1,.1)),.012,.006,3,(.16,.11,.07),caps=False);sphere('plain',x,.42+h,z,.045,5,4,(.13,.08,.05))
    for i in range(10):
        for s in(-1,1): 
            if (i,s) in((3,1),(7,-1)): cyl('plain',(40+i*5,.12,s*5.6),(42.6+i*5,.16,s*6.6),.11,.14,8,(.09,.09,.1));continue
            pillar(40+i*5,s*5.6,i*2+(s>0))
    for s in(-1,1):
        parapet(37,s*14,86,s*14,h=.55);parapet(86,s*14,86,s*40,h=.55);parapet(37,s*14,37,s*28,h=.55)
        for i in range(6): bench(43+i*8,s*12.6,0 if s>0 else math.pi)
        disclamp(35,s*15.5);disclamp(88.5,s*16)
        for i in range(3): leaflamp(50+i*14,s*13.2,0,rr(0,6))
    # блокпост на аллее
    jersey(66,-7.6,.15);jersey(66.2,-10.6,-.1);sandbags(64.6,8.2,math.pi/2,4,4);sandbags(63.7,10.6,.2,4,3);tent(57,19.5,5,5,ry=math.pi,y=.25);tent(66,20.5,4,5,ry=math.pi,y=.25);boardb('evak',57,3.1,16.7,0,3.2)
    roadsign('kara',71,-12,math.pi/2+.2,1.8,H=1.9)
    for i,(x,z,r) in enumerate(((52.5,18,.3),(53.8,17.9,.2),(61.5,17,1.5),(62,18.6,1.45),(60.9,20,1.6))): bag(x,z,r,.3)
    barrel(61,6.8);barrel(47,-8.4);crate(68.4,17.4,.8,.2,.3);crate(69.3,17.1,.6,.5,.3);crate(68.5,17.3,.55,.1,1.1)
    # дорога у фонтана и машины
    car(0,115.5,14,.1,(.75,.75,.77),0,open_=('L',));car(3,116.4,24,-.25,(.12,.13,.15));car(2,115,-30,2.9,(.8,.8,.78),noglass=.5);car(1,117,-38,.4,(.35,.36,.38))
    for z in np.arange(-60,62,2.6): 
        if not -12<z<12: jersey(120.2,z,math.pi/2+rr(-.06,.06))
    coil(120.6,-60,120.6,62,.8,.8)
# ————————————————— парк вокруг башни —————————————————
def park():
    for s in(-1,1):
        for x in range(-40,36,9): 
            for k in range(3):
                z=s*rr(38,57)
                if s>0 and -34<x<34 or s<0: TREES.append(['birch' if RN.random()<.6 else 'fir',x+rr(-3,3),z,rr(0,6.28),rr(.8,1.25)])
    for a in np.linspace(0,2*math.pi,17)[:-1]:
        x,z=26*math.cos(a),26*math.sin(a)
        if abs(z)<7: continue
        bench(x,z,-a+math.pi/2)
    for a in(.6,2.5,3.8,5.7): disclamp(31*math.cos(a),31*math.sin(a),14)
    for a in(1.1,1.9,4.3,5.1): TREES.append(['fir',37*math.cos(a),37*math.sin(a),rr(0,6),1.1])
    for x,z in((22,-20),(-20,22),(18,24)): bin_(x,z)
    # брошенная техника: БТР
    btr(23,-17,2.4)
    car(5,-18,-24,.9,(.5,.5,.48));tent(-14,24,6,6,ry=2.6);tent(-22,17,5,5,ry=2.2)
    snowpile(-9,30,4,3,1.1);snowpile(30,24,4,3,1.0,.4)
    for i in range(6): bag(-17+i*1.1,20+rr(-.3,.3),rr(1.2,1.8))
    # кордон у дороги: стена карантина
    for z in np.arange(-60.5,61,2.5):
        if 8.5<z<15.5 or -9.5<z<-4.5 or 36<z<50 or -48<z<-36: continue
        jersey(-44.6,z,math.pi/2+rr(-.05,.05))
    for a,b in((-61,-47.6),(-36.6,-9.5),(-4.5,8.6),(15.4,36.2),(49.6,61)): coil(-44.6,a,-44.6,b,.8,.9);sheet_wall(-45.4,a,b)
    # ворота КПП
    for z in(-9.6,-4.4): box('steel',-45,0,z,.3,3.4,.3,tint=(.25,.26,.27),col=True)
    box('steel',-45,3.4,-7,.3,.25,5.5,tint=(.25,.26,.27));boardb('kara',-44.7,2.9,-1.2,math.pi/2,3);boardb('kara',-44.7,2.9,24,math.pi/2,3)
    disclamp(-42,-14,12);disclamp(-42,24,12)
def sheet_wall(x,z0,z1,h=2.6):
    n=max(1,round((z1-z0)/1.5));d=(z1-z0)/n
    for i in range(n):
        z=z0+d*(i+.5);k=rr(-.05,.05);hh=h*rr(.95,1.04);m='metal' if RN.random()<.6 else'rust';t=tj((.62,.64,.66),.7,1)
        box(m,x+k,0,z,.05,hh,d*1.02,rx=rr(-.02,.02),tint=t)
        if i%2==0: box('steel',x-.12,0,z-d/2,.08,h,.08,tint=(.3,.3,.3))
    solid(x,(z0+z1)/2,.15,(z1-z0)/2,0,h)
def btr(x,z,ry):
    M=R(0,ry,0);g=(.17,.19,.13);p=lambda a,b,c:M@np.array([a,b,c],float)+[x,0,z]
    pr=[(-3.6,.75),(-3.3,1.75),(-1.2,2.05),(1.9,2.0),(3.2,1.35),(3.7,1.0),(3.0,.55),(-3.2,.55)]
    for s in(-1,1):
        w0,w1=1.05,1.4
        pts=[p(s*(w1 if .8<b<1.6 else w0),b,a) for a,b in pr];c=p(s*1.42,1.15,0)
        for i in range(len(pts)):
            a,b=pts[i],pts[(i+1)%len(pts)];q=[c,a,b];n=np.cross(q[1]-q[0],q[2]-q[0]);
            if n@(M@np.array([s,0,0.]))<0: q=[c,b,a];n=-n
            raw('rust',q,np.tile(n/np.linalg.norm(n),(3,1)),None,[0,1,2],(.5,.56,.36))
    for i in range(len(pr)):
        a,b=pr[i],pr[(i+1)%len(pr)];wa=1.4 if .8<a[1]<1.6 else 1.05;wb=1.4 if .8<b[1]<1.6 else 1.05;q=[p(-wa,a[1],a[0]),p(wa,a[1],a[0]),p(wb,b[1],b[0]),p(-wb,b[1],b[0])];n=np.cross(q[1]-q[0],q[3]-q[0]);
        mid=sum(q)/4-p(0,1.2,0)
        if n@mid<0: q=q[::-1]
        quad('rust',*q,tint=(.5,.56,.36))
    for s in(-1,1):
        for a in(-2.5,-.95,.75,2.3): lathe('plain',[(0,-.2),(.4,-.2),(.56,-.14),(.56,.14),(.4,.2),(0,.2)],*p(s*1.25,.56,a),seg=16,tint=(.04,.04,.042),M=M@R(0,0,math.pi/2))
    lathe('rust',[(.75,0),(.7,.35),(.45,.5),(0,.52)],*p(0,2.0,.2),seg=14,tint=(.5,.56,.36));cyl('steel',p(0,2.25,.7),p(0,2.42,2.6),.05,.045,8,(.15,.16,.14));solid(x,z,1.4,3.6,0,2.1,ry)
# ————————————————— улица —————————————————
def street():
    ye=(.75,.5,.1);wt=(.7,.7,.68)
    for z in np.arange(-61,61,3.0):
        if RN.random()<.12: continue
        for d in(-.12,.12): quad('paint',(-57+d-.06,-.125,z+3),(-57+d+.06,-.125,z+3),(-57+d+.06,-.125,z),(-57+d-.06,-.125,z),tint=ye)
    for x in(-62.3,-51.7):
        for z in np.arange(-61,58,6.): quad('paint',(x-.06,-.125,z+2.4),(x+.06,-.125,z+2.4),(x+.06,-.125,z),(x-.06,-.125,z),tint=wt)
    for i in range(9): x=-67+i*2.4;quad('paint',(x,-.125,4),(x+1.1,-.125,4),(x+1.1,-.125,-1),(x,-.125,-1),tint=wt)
    for s,x in((1,-46),(-1,-68)):
        for z in np.arange(-61,60,3.): box('granite',x,-.16,z+1.5,.22,.19,2.98,tint=(.85,.85,.85))
    # затор: машины, автобус, застывшие
    L=[(0,-48.4,-22,.05,(.8,.8,.82),0),(3,-52.6,-14.5,.12,(.10,.13,.28),0),(1,-49.6,-33,-.1,(.42,.43,.45),0),(4,-54.2,-36,.1,(.85,.86,.86),0),(3,-60,-24,3.3,(.78,.78,.8),.5),(5,-65,-12,3.0,(.08,.08,.09),0),(0,-60.6,-9,3.5,(.16,.42,.12),0),(2,-65.5,-30,3.14,(.8,.8,.78),0),(3,-52,27,-.2,(.82,.82,.84),0),(0,-49,34.5,.1,(.5,.12,.1),0),(1,-64.4,29,3.2,(.75,.76,.78),.5),(5,-60,36,2.8,(.83,.83,.82),0),(3,-65,45,3.1,(.2,.2,.22),0),(4,-53,44,.3,(.82,.82,.8),1),(0,-60,52,3.0,(.7,.7,.72),0),(3,-51,-47,.2,(.8,.8,.82),0),(1,-61,-44,3.3,(.3,.05,.05),0)]
    for n,x,z,ry,t,g in L: car(n,x,z,ry,t,-.14,noglass=g,open_=('L',) if RN.random()<.3 else())
    car(3,-57.5,13,1.2,(1,1,1),-.14,burnt=True);car(1,-52.8,9.5,2.2,(1,1,1),-.14,burnt=True,rz=.03);fire(-56.2,.35,12.2,1.1,'wreck')
    pass
    # автобус поперёк — северная граница; южная — баррикада
    bus(-60,-57,math.pi/2+.5,(.07,.25,.15),burnt=False);jersey(-49,-60,.1);snowpile(-48,-62,4,2,1.0)
    trafficlight(-69.5,-20,0);trafficlight(-44,-20,math.pi) ;trafficlight(-69.5,30,0)
    roadsign('zebra',-69.4,6,math.pi/2,.7);roadsign('street',-69.6,33,math.pi/2,1.5,H=3);boardb('street',-69.6,4.4,-20,math.pi/2,2.2)
    busstop(-70.6,-24,math.pi/2)
    for i,(x,z,a,r) in enumerate(((-71.5,-5,.4,0),(-71.2,-6.2,.9,1.45),(-71.8,-7.4,.2,0))): scooter(x,z,a,r)
def bus(x,z,ry,c,burnt=False,y=-.14):
    M=R(0,ry,0);p=lambda a,b,d:M@np.array([a,b,d],float)+[x,y,z];L,Wd,H=11.6,2.5,3.0
    def q4(m,a,b,c_,d,t): quad(m,p(*a),p(*b),p(*c_),p(*d),tint=t)
    for s in(-1,1):
        w=s*Wd/2;o=lambda P:P if s>0 else P[::-1]
        for (z0,z1,y0,y1,m,t) in((-L/2,L/2,.35,1.15,'plain',c),(-L/2,L/2,2.45,H,'plain',c),(-L/2,-L/2+.25,1.15,2.45,'plain',c),(L/2-.2,L/2,1.15,2.45,'plain',c)): q4(m,*o([(w,y0,z1),(w,y0,z0),(w,y1,z0),(w,y1,z1)]),t)
        n=8;d=(L-.45)/n
        for i in range(n):
            a=-L/2+.25+i*d
            if RN.random()<.3: q4('dark',*o([(w*.97,1.15,a+d),(w*.97,1.15,a),(w*.97,2.45,a),(w*.97,2.45,a+d)]),(1,1,1))
            else: q4('carglass',*o([(w*.985,1.15,a+d-.05),(w*.985,1.15,a+.05),(w*.985,2.45,a+.05),(w*.985,2.45,a+d-.05)]),(.12,.15,.17))
            q4('plain',*o([(w,1.15,a+.05),(w,1.15,a-.05),(w,2.45,a-.05),(w,2.45,a+.05)]),(.05,.05,.055))
        for a in(-3.6,3.4): lathe('plain',[(0,-.16),(.3,-.16),(.48,-.1),(.48,.1),(0,.12)],*p(s*1.12,.46,a),seg=16,tint=(.04,.04,.042),M=M@R(0,0,-s*math.pi/2))
    for e in(-1,1):
        o=lambda P:P if e>0 else P[::-1];zz=e*L/2;w=Wd/2
        q4('plain',*o([(-w,.35,zz),(w,.35,zz),(w,1.1,zz),(-w,1.1,zz)]),c);q4('carglass',*o([(-w+.08,1.1,zz),(w-.08,1.1,zz),(w-.12,2.5,zz-.1*e),(-w+.12,2.5,zz-.1*e)]),(.12,.15,.17));q4('plain',*o([(-w,2.5,zz-.1*e),(w,2.5,zz-.1*e),(w,H,zz-.15*e),(-w,H,zz-.15*e)]),c)
        for sx in(-1,1): q4('plain',*o([(sx*.95-.2,.62,zz+.01*e),(sx*.95+.2,.62,zz+.01*e),(sx*.95+.2,.8,zz+.01*e),(sx*.95-.2,.8,zz+.01*e)]),(.5,.5,.45) if e>0 else(.3,.04,.03))
    q4('plain',(-Wd/2,H,L/2-.15),(Wd/2,H,L/2-.15),(Wd/2,H,-L/2+.15),(-Wd/2,H,-L/2+.15),c)
    c0=p(0,2.75,L/2+.0);sign('bus',c0[0],c0[1],c0[2],ry,2.0,off=.0);c1=p(Wd/2,2.72,0);sign('bus',c1[0],c1[1],c1[2],ry+math.pi/2,2.6,off=.01)
    solid(x,z,Wd/2,L/2,y,y+H,ry)
def busstop(x,z,ry):
    M=R(0,ry,0);p=lambda a,b,c:M@np.array([a,b,c],float)+[x,0,z]
    for a in(-2,0,2): cyl('steel',p(a,0,-.7),p(a,2.5,-.7),.05,.05,6,(.3,.31,.33))
    q=p(0,2.5,-.1);box('steel',q[0],2.5,q[2],4.4,.12,1.7,ry=ry,tint=(.4,.41,.43))
    for a in(-1,1):
        if a<0: P=[p(-2,.4,-.7),p(0,.4,-.7),p(0,2.3,-.7),p(-2,2.3,-.7)];quad('pane',*P,tint=(.5,.6,.6),two=True)
    q=p(0,.42,-.42);box('wood',q[0],.42,q[2],3,.06,.42,ry=ry,tint=(.6,.5,.4));q=p(0,2.85,.1);boardb('stopname',q[0],2.8,q[2],ry,2.4);q=p(1.0,1.45,-.66);sign('p1',q[0],q[1],q[2],ry,.9);q=p(2.1,1.4,0);sign('p4',q[0],q[1],q[2],ry-math.pi/2,.9,two=True);c=p(0,0,-.7);solid(c[0],c[2],2.1,.08,0,2.4,ry);c=p(0,0,-.42);solid(c[0],c[2],1.5,.2,0,.5,ry)
# ————————————————— бульвар —————————————————
def arch_garden(x,z,ry,w=2.6,h=3.0):
    g=(.10,.17,.10);M=R(0,ry,0);p=lambda a,b,c:tuple(M@np.array([a,b,c],float)+[x,0,z])
    for d in(-.45,.45):
        for r in(w/2,w/2-.32): tube('plain',[p(-r,0,d)]+[p(r*math.cos(t),h-w/2+r*math.sin(t)*1.0,d) for t in np.linspace(math.pi,0,13)]+[p(r,0,d)],.022,5,g)
        for i in range(15):
            t=i/14;L=h-w/2
            for s in(-1,1):
                if i<9: y=i/9*L;tube('plain',[p(s*(w/2),y,d),p(s*(w/2-.32),y+L/9,d)],.012,4,g);
            a=math.pi*t;tube('plain',[p(w/2*math.cos(a),L+w/2*math.sin(a),d),p((w/2-.32)*math.cos(a+.12),L+(w/2-.32)*math.sin(a+.12),d)],.012,4,g)
        for s in(-1,1):
            q=[p(s*(w/2-.02)+s*(-.55+.0)*0+s*.0+ .22*math.cos(u)*(1-u/9)*s+s*-.05,h+.15+.22*math.sin(u)*(1-u/9),d) for u in np.linspace(0,7,20)];tube('plain',q,.016,4,g)
    for i in range(9):
        a=math.pi*i/8;tube('plain',[p(w/2*math.cos(a),h-w/2+w/2*math.sin(a),-.45),p(w/2*math.cos(a),h-w/2+w/2*math.sin(a),.45)],.014,4,g)
    for s in(-1,1): q=p(s*(w/2-.16),0,0);box('concrete',q[0],0,q[2],.6,.22,1.3,ry=ry,tint=(1,1,1),bev=.03);solid(q[0],q[2],.3,.62,0,h*.8,ry)
def icecream(x,z,ry):
    M=R(0,ry,0);p=lambda a,b,c:M@np.array([a,b,c],float)+[x,0,z]
    box('panel',x,0,z,3.6,2.5,2.4,ry=ry,tint=(1,1,1),col=True,bev=.04);q=p(0,0,1.22);quad('dark',p(-1.3,1.05,1.215),p(1.3,1.05,1.215),p(1.3,2.0,1.215),p(-1.3,2.0,1.215));q=p(0,1.0,1.4);box('steel',q[0],.98,q[2],2.9,.06,.45,ry=ry,tint=(.7,.7,.7));q=p(0,2.28,1.24);sign('ice',q[0],q[1],q[2],ry,1.7);q=p(-1.4,1.4,1.23);sign('p3',q[0],1.5,q[2],ry,.55)
    q=p(0,2.5,0);lathe('plain',[(.0,0),(.12,.05),(.62,1.9),(.66,1.95),(.6,2.0)],q[0],2.45,q[2],14,(.55,.33,.14))
    for k,(r,y) in enumerate(((.74,2.05),(.62,2.5),(.44,2.95))): lathe('plain',[(0,-.25),(r*.8,-.22),(r,0),(r*.82,.22),(r*.3,.4),(0,.44)],q[0]+.04*k,2.45+y,q[2],14,(.88,.86,.82))
def kiosk(x,z,ry,id,c=(.2,.35,.5)):
    M=R(0,ry,0);p=lambda a,b,d:M@np.array([a,b,d],float)+[x,0,z];box('panel',x,0,z,2.8,2.5,2.0,ry=ry,tint=c,col=True,bev=.03);box('steel',x,2.5,z,3.1,.14,2.3,ry=ry,tint=(.3,.3,.32));quad('dark',p(-1.1,1.0,1.01),p(1.1,1.0,1.01),p(1.1,2.0,1.01),p(-1.1,2.0,1.01));q=p(0,2.28,1.03);sign(id,q[0],q[1],q[2],ry,2.5)
    for i in range(3): q=p(-.8+i*.8,.5,1.03);sign(RN.choice(['p1','p3','p2']),q[0],.52,q[2],ry,.5)
def heli(x,z,ry):
    M=R(-.10,ry,.34);p=lambda a,b,c:M@np.array([a,b,c],float)+[x,1.0,z];g=(.26,.29,.22);o=(.09,.08,.07)
    n=14;pr=[(0,-3.4),(.6,-3.2),(1.05,-2.4),(1.25,-1.2),(1.3,.4),(1.2,1.8),(.8,3.0),(.45,4.2),(.34,6),(.26,8.6),(.2,9.6),(0,9.7)];MM=M@R(math.pi/2,0,0)
    lathe('rust',pr,*p(0,.55,0),seg=n,tint=(.55,.6,.45),M=MM);sphere('carglass',*p(0,.75,-2.55),1.02,12,8,(.1,.13,.14))
    for s in(-1,1): quad('dark',*[p(s*1.27,b,a) for a,b in((-.6,0),(1.0,0),(1.0,1.25),(-.6,1.25))][::(1 if s<0 else -1)])
    box('rust',*(p(0,1.7,.6)-[0,0,0]),1.1,.7,2.6,ry=ry,rz=.34,tint=(.5,.55,.42));cyl('steel',p(0,2.2,.5),p(0,2.9,.5),.16,.14,8,(.2,.2,.2))
    for a,L in((.4,6.2),(2.0,7.0),(3.6,2.6),(5.0,6.8)):
        e=p(0,2.85,.5);d=M@np.array([math.cos(a),-.10,math.sin(a)]);tip=e+d*L;tip[1]=max(.15,tip[1]);mid=(e+tip)/2+[0,.35,0];tube('steel',[e,mid,tip],.09,5,(.12,.12,.12))
    quad('rust',p(-.05,.8,8.6),p(-.05,.6,9.9),p(-.05,2.9,10.4),p(-.05,2.9,9.6),tint=(.5,.55,.42),two=True)
    for a in(0,1.57,3.14,4.71): e=p(.25,2.5,10);cyl('steel',e,e+M@np.array([0,math.sin(a)*1.1,math.cos(a)*1.1]),.05,.04,4,(.12,.12,.12))
    for s in(-1,1): box('steel',*p(s*1.5,-.25,0),.12,.12,2.6,ry=ry,rz=.34,tint=(.15,.15,.15))
    solid(x+M[0,2]*1.6,z+M[2,2]*1.6,1.3,4.6,0,2.5,ry);solid(x+M[0,2]*7,z+M[2,2]*7,.45,3,0,2,ry)
def boulevard():
    for s in(-1,1):
        parapet(-150,s*15.4,-71.5,s*15.4,h=.55);parapet(-71.5,s*15.4,-71.5,s*31,h=.55);parapet(-126,s*31.2,-84,s*31.2,h=.4)
        for i in range(9): TREES.append(['fir',-146+i*8.6+rr(-1.5,1.5),s*rr(19,28),rr(0,6),rr(.75,1.2)])
        for i in range(7): TREES.append(['birch',-142+i*10.5+rr(-2,2),s*rr(19,29),rr(0,6),rr(.8,1.1)])
        fence(-69.6,s*15 if s>0 else -35,-69.6,s*31 if s>0 else -15.4)
        for i in range(5): bench(-142+i*13,s*12.6,0 if s>0 else math.pi)
        disclamp(-73,s*13.6,14);disclamp(-104,s*14,14);disclamp(-135,s*13.8,14)
        for i in range(4): leaflamp(-84-i*15,s*14.3,0,rr(0,6))
    fence(-69.6,-4,-69.6,8.5);fence(-69.6,-15,-69.6,-10)
    roadsign('tokta',-70.4,-9.2,math.pi/2,1.0,H=2.2);roadsign('noent',-70.6,16.8,math.pi/2,.65);roadsign('yield',-70.8,-33.6,math.pi/2,.7)
    for a,z in((-79,-3.5),(-82.5,-3.5),(-86,-3.5)): arch_garden(a,z,math.pi/2)
    icecream(-98,8.6,2.8);kiosk(-109,-9.6,0,'gul',(.55,.2,.35));kiosk(-90,-10.4,.1,'phone',(.55,.55,.56));box('plain',-94,0,-5,.6,2.0,.18,ry=.5,tint=(.04,.04,.045),col=True);sign('p2',-94,1.25,-5,.5,.52,off=.1)
    heli(-126,1.5,2.3);fire(-128.2,1.3,3.2,1.6,'wreck');fire(-124.8,.9,-.8,1.0,'wreck')
    car(4,-112,6,1.9,(.8,.8,.8));car(0,-139,-6,.5,(.62,.45,.1));barrel(-84,6.4);barrel(-104,-3);barrel(-118,-31.8+3)
    # западная граница: баррикада и автобус
    bus(-151,7.5,.22,(.55,.57,.6),y=0);bus(-152.5,-12.5,-.3,(.07,.25,.15),y=0)
    for i in range(4): snowpile(rr(-148,-140),rr(16,28)*RN.choice((-1,1)),rr(2,4),rr(1.5,3),rr(.5,.9))
    crate(-88,-29.6,.8,.3);crate(-87,-30.2,.6,.1);bin_(-101,-29.8);bin_(-117,11);hedge(-71.0,33,-71.0,40);hedge(-71,54,-71,60)
# ————————————————— бело-синий дом с магазинами —————————————————
FH=3.6
def striped():
    zf=-36.2
    # цоколь: витрины
    B=[(-150,-141,'gul',0),(-141,-131.5,'phone',1),(-131.5,-122.5,'obmen',2),(-122.5,-115,'entr',3),(-115,-101.5,'dari',4),(-101.5,-88,'damhana',5),(-88,-76,'azyk',6)]
    for x0,x1,id,k in B:
        for x in(x0,): box('lime',x,0,zf+.02,.7,3.75,.5,tint=(.8,.84,.9),col=True)
        y0=3.0;w=min(x1-x0-1.0,8*(.7 if id=='entr' else 1) if id!='entr' else 3.0);boardb(id,(x0+x1)/2 if id!='entr' else -118.6,3.38,zf+.42,0,w,.78 if id!='entr' else .7)
        n=max(2,round((x1-x0-.7)/1.9));d=(x1-x0-.7)/n
        for i in range(n):
            a=x0+.35+i*d;b=a+d;c=(a+b)/2;door=(k==3 and abs(c+118.6)<1.1) or(k==4 and abs(c+108.2)<1.0) or(k==5 and abs(c+98)<1.0)
            if door: continue
            if k==3 and True:
                box('lime',c,0,zf,d,3.0,.3,tint=(.8,.84,.9),col=True);continue
            solid(c,zf,d/2,.12,0,3)
            box('steel',a,0,zf,.08,3.0,.14,tint=(.7,.72,.74));box('panel',c,0,zf,d,.35,.2,tint=(.6,.62,.66))
            u=RN.random()
            if k==1: 
                for q in range(9): box('metal',c,.35+q*.29,zf+.05,d-.1,.26,.06,rx=.25,tint=(.5,.52,.55))
            elif k==5 or(k==4 and u<.45) or(k==0 and u<.6):
                for q in range(6): box('wood',c+rr(-.05,.05),.42+q*.42,zf+.07,d+rr(-.1,.25),.33,.045,rz=rr(-.06,.06),tint=tj((.75,.68,.6),.55,.95))
            elif k in(4,) and u<.75: pass
            elif u<.55: quad('pane',(a+.05,.35,zf),(b-.05,.35,zf),(b-.05,3,zf),(a+.05,3,zf),tint=(.3,.36,.38));quad('dark',(a,.35,zf-1.2),(b,.35,zf-1.2),(b,3,zf-1.2),(a,3,zf-1.2))
            else: quad('dark',(a,.3,zf-.5),(b,.3,zf-.5),(b,3,zf-.5),(a,3,zf-.5))
        box('steel',(x0+x1)/2,2.96,zf+.25,x1-x0,.08,1.4,tint=(.5,.52,.55))
    box('lime',-76,0,zf+.02,.7,3.75,.5,tint=(.8,.84,.9),col=True)
    box('panel',-113,3.72,zf+.35,74.6,.2,1.2,tint=(1,1,1))
    solid(-136.4,-38,14.6,1.4,0,8);solid(-82,-38,6,1.4,0,8)
    # этажи: белые пояса + синее стекло
    def band(poly,k,pieces,hole=None):
        y=.15+FH*k
        for i in range(len(poly)-1):
            a=np.array(poly[i]);b=np.array(poly[i+1]);L=np.linalg.norm(b-a);n=np.array([-(b-a)[1],(b-a)[0]])/L
            if n[1]<0 and False: n=-n
            n=-n if n@(np.array([-113,-60])-a)>0 else n
            t=(b-a)/L;ry=math.atan2(-t[1],t[0]);c=(a+b)/2+n*.12;dam=RN.random()<.05
            box('panel',c[0],y-.45,c[1],L+.12,1.25,.42,ry=ry,tint=(1,1,1) if not dam else(.35,.33,.32))
            m=max(1,round(L/1.5));d=L/m
            for q in range(m):
                p=a+t*(d*(q+.5));
                if hole and hole[0]<p[0]<hole[1] and k==hole[2]: continue
                p0=a+t*(d*q);p1=a+t*(d*(q+1));Q=[(p0[0],y+.8,p0[1]),(p1[0],y+.8,p1[1]),(p1[0],y+3.15,p1[1]),(p0[0],y+3.15,p0[1])];nn=np.cross(np.array(Q[1])-Q[0],np.array(Q[3])-Q[0])
                if nn@np.array([n[0],0,n[1]])<0: Q=[Q[1],Q[0],Q[3],Q[2]]
                u=RN.random()
                if u<.17 or dam: quad('dark',*[(e[0]-n[0]*.3,e[1],e[2]-n[1]*.3) for e in Q])
                elif u<.20: quad('emitw',*Q,tint=(.75,.42,.16)) if False else quad('glass',*Q,tint=(.07,.17,.26))
                else: g=rr(.8,1.15);quad('glass',*Q,tint=(.055*g,.145*g,.235*g))
                if u<.10: 
                    for _ in range(2): o=rr(0,d*.8);cyl('ice',(p0[0]+t[0]*o+n[0]*.3,y-.4,p0[1]+t[1]*o+n[1]*.3),(p0[0]+t[0]*o+n[0]*.3,y-.4-rr(.4,1.3),p0[1]+t[1]*o+n[1]*.3),.07,.005,5,(1.2,1.2,1.2),caps=False)
                box('steel',p1[0],y+.8,p1[1],.06,2.35,.1,ry=ry,tint=(.8,.82,.85))
    def arcp(x0,x1,z,b,n): return [(x0+(x1-x0)*i/n,z+b*math.sin(math.pi*i/n)) for i in range(n+1)]
    # А: выпуклая часть, уступы вверх
    for k in range(1,10):
        s=max(0,k-4)*1.5;band([(-101.2,-44)]+arcp(-101,-76.5-s*1.3,-39-s*.9,3.4,8)+[(-76.5-s*1.3,-58)],k,8)
    for k in(5,6,7,8,9,10):
        s=max(0,k-5)*1.5;P=[(-101,-40-s*.9)]+arcp(-101,-76.5-s*1.3,-39-s*.9,3.2,8)+[(-76.5-s*1.3,-58),(-101,-58)];poly('concrete',P,.15+FH*k-.3 if k<10 else .15+FH*10-.4,True,(.8,.8,.8))
    # Б: прямая башня с белыми пилонами
    for k in range(1,13):
        s=0 if k<9 else(k-8)*1.2;band([(-126+s,-58),(-126+s,-37-s*.4),(-101.2-s,-37-s*.4),(-101.2-s,-58)],k,10,hole=(-111.8,-104.6,2))
    for x in(-126,-121.8,-115.3,-101.4): box('panel',x,3.7,-36.9,1.1,FH*11.6+rr(0,3),1.5,tint=(1,1,1),sub=6)
    poly('concrete',[(-121,-38),(-106,-38),(-106,-58),(-121,-58)],.15+FH*13-.3)
    # В: западное крыло
    for k in range(1,10):
        s=max(0,k-3)*1.8;band([(-150+s*1.5,-58)]+[(-150+s*1.5,-46)]+[(-146+s*1.5,-40.5),(-140+s,-38.2),(-132,-37.6),(-126,-37.6)],k,8)
        poly('concrete',[(-150+s*1.5,-46),(-146+s*1.5,-40.5),(-140+s,-38.2),(-126,-37.6),(-126,-58),(-150+s*1.5,-58)],.15+FH*(k+1)-.42)
    for x,h in((-133,34),(-139,28)): box('panel',x,3.7,-37.3,1.0,h,1.3,tint=(1,1,1),sub=6)
    # простой объём позади
    for a,b,h in((-150,-126,30),(-126,-101,44),(-101,-77,33)): prism('fac_strip','concrete',[(a,-58),(b,-58),(b,-74),(a,-74)],0,h)
    icicles(-150,-35.7,-76,-35.7,3.72,70,.8)
    snowpile(-145,-34,3,1.6,.9);snowpile(-128,-34.5,2.4,1.4,.7);snowpile(-81,-34.4,3,1.5,1)
    sign('g_stand',-79,1.6,zf+.12,0,3.6)
# ————————————————— архив с «яйцом» —————————————————
def archive():
    L='lime';t=(1.08,1.08,1.08);x=-79.6
    # восточный портал: лестница, колонны, герб-шанырак
    for i in range(10): 
        w=22-i*.0;box('granite',-73.3-i*.42,0,47,.42,.15*(i+1),w,tint=(1.1,1.1,1.1),skip='y-');solid(-73.3-i*.42,47,.21,11,0,.15*(i+1))
    slab('granite',-79.6,36,-77.2,58,1.5,1.5,(1.1,1.1,1.1))
    for z in(41,53):
        for i in range(10): cyl('steel',(-73.4-i*.42,.15*(i+1),z),(-73.4-i*.42,.15*(i+1)+.95,z),.02,.02,4,(.6,.6,.62),caps=False) if i%3==0 else None
        cyl('steel',(-73.2,1.1,z),(-77.4,2.5,z),.035,.035,6,(.65,.65,.67))
    H=15
    def seg(z0,z1,y0,y1): box(L,x,y0,(z0+z1)/2,.6,y1-y0,z1-z0,tint=t,sub=3)
    # фасад с окнами
    cols=[34,37.2,40.4,43.4,50.6,53.6,56.8,60]
    for i in range(len(cols)-1):
        a,b=cols[i],cols[i+1];mid=i==3
        box(L,x+.25,1.5,a,.7,H-1.5,.8,tint=t,sub=3)
        if mid: continue
        for y0,y1 in((1.5,2.3),(6.1,7.2),(10.6,H)): seg(a,b,y0,y1)
        for y0,y1 in((2.3,6.1),(7.2,10.6)):
            n=2
            for q in range(n):
                za=a+.4+(b-a-.8)*q/n;zb=a+.4+(b-a-.8)*(q+1)/n
                quad('dark' if RN.random()<.3 else'glass',(x+.05,y0,zb),(x+.05,y0,za),(x+.05,y1,za),(x+.05,y1,zb),tint=(.10,.13,.16));box('steel',x+.12,y0,zb,.1,y1-y0,.09,tint=(.25,.22,.18))
    box(L,x+.25,1.5,60,.7,H-1.5,.8,tint=t,sub=3)
    # портал: выступающая рама
    for z in(43.2,50.8): box(L,x+.9,1.5,z,2.2,12.5,1.3,tint=(1.15,1.15,1.15),sub=3,col=True)
    box(L,x+.9,9.4,47,2.2,4.6,8.9,tint=(1.15,1.15,1.15),sub=2);box(L,x+.9,13.9,47,2.6,.7,9.6,tint=(1.2,1.2,1.2))
    sign('arch',x+2.02,9.9,47,math.pi/2,7.4)
    M=R(0,0,-math.pi/2);lathe('plain',[(0,.12),(.9,.12),(1.05,.05),(1.05,0)],x+2.02,11.9,47,24,(.42,.30,.12),M=M)
    for k in range(12): a=k/12*2*math.pi;c,s=math.cos(a),math.sin(a);cyl('plain',(x+2.16,11.9+s*.35,47+c*.35),(x+2.16,11.9+s*1.0,47+c*1.0),.05,.03,5,(.5,.37,.15))
    tube('plain',[(x+2.18,11.9+.36*math.sin(a),47+.36*math.cos(a)) for a in np.linspace(0,6.28,17)[:-1]],.05,5,(.5,.37,.15),closed=True)
    # витраж портала с проёмом двери
    for z0,z1 in((43.8,45.7),(48.3,50.2)): quad('pane',(x+.1,1.5,z1),(x+.1,1.5,z0),(x+.1,9.4,z0),(x+.1,9.4,z1),tint=(.2,.25,.26));solid(x,(z0+z1)/2,.15,(z1-z0)/2,1.5,9)
    quad('pane',(x+.1,4.4,48.3),(x+.1,4.4,45.7),(x+.1,9.4,45.7),(x+.1,9.4,48.3),tint=(.2,.25,.26))
    for z in(43.8,45.7,47,48.3,50.2): box('steel',x+.12,1.5 if z!=47 else 4.4,z,.1,7.9 if z!=47 else 5,.1,tint=(.25,.22,.18))
    for y in(4.3,6.9): box('steel',x+.12,y,47,.12,.12,6.4,tint=(.25,.22,.18))
    # остальные стены крыла
    P=[(-79.9,34),(-98,34),(-98,60),(-79.9,60)]
    for a,b in(((-79.9,34),(-98,34)),((-98,60),(-79.9,60)),((-98,34),(-98,60))):
        a=np.array(a);b=np.array(b);LL=np.linalg.norm(b-a);tt=(b-a)/LL;n=np.array([tt[1],-tt[0]]);c0=np.array([-89,47]);n=n if n@(a-c0)>0 else -n;ry=math.atan2(-tt[1],tt[0]);c=(a+b)/2
        box(L,c[0],0,c[1],LL,H,.5,ry=ry,tint=t,sub=3,col=True) if not(a[0]==-98 and b[0]==-98) else [box(L,-98,0,(z0+z1)/2,.5,H,z1-z0,tint=t,sub=3,col=True) for z0,z1 in((34,45),(49,60))]+[box(L,-98,5.2,47,.5,H-5.2,4,tint=t)]
        m=max(1,int(LL//4.2))
        for i in range(m):
            for y0,y1 in((2.6,5.4),(7.4,10.2),(11.4,13)):
                p=a+tt*(LL*(i+.5)/m)+n*.27;e=tt*1.0
                if a[0]==b[0] and abs(p[1]-47)<4: continue
                Q=[(p[0]-e[0],y0,p[1]-e[1]),(p[0]+e[0],y0,p[1]+e[1]),(p[0]+e[0],y1,p[1]+e[1]),(p[0]-e[0],y1,p[1]-e[1])];nn=np.cross(np.array(Q[1])-Q[0],np.array(Q[3])-Q[0]);Q=Q if nn@np.array([n[0],0,n[1]])>0 else[Q[1],Q[0],Q[3],Q[2]];quad('dark' if RN.random()<.35 else'glass',*Q,tint=(.1,.13,.16))
    solid(-79.9,38.9,.5,4.8,0,15);solid(-79.9,55.3,.5,4.8,0,15)
    poly('concrete',P,H-.6);
    for a,b in(((-79.6,34),(-98.2,34)),((-98.2,34),(-98.2,60)),((-98.2,60),(-79.6,60)),((-79.6,60),(-79.6,34))): c=((a[0]+b[0])/2,(a[1]+b[1])/2);box(L,c[0],H-.1,c[1],abs(a[0]-b[0])+.7,.5,abs(a[1]-b[1])+.7,tint=(1.2,1.2,1.2))
    # яйцо: металлическая чешуя, верх пробит
    cx,cz=-116,47;R0=13.6;Hh=22.;cy=9.5;nm=44;ys=[]
    prof=[]
    for i in range(27):
        tq=i/26*math.pi*.80;y=cy+ (Hh if tq<math.pi/2 else 14)*math.cos(tq);r=R0*math.sin(tq)**.92;prof.append((r,y))
    for i in range(26):
        for k in range(nm):
            a0=k/nm*2*math.pi;a1=(k+1)/nm*2*math.pi;(r0,y0),(r1,y1)=prof[i],prof[i+1]
            hole=(i<3) or(3<=i<8 and abs(((k-34)+22)%44-22)<(5-abs(i-5))) ;am=(a0+a1)/2
            door=y1<6 and abs(am)<.17 or y1<6 and abs(am-2*math.pi)<.17
            if not(hole or door): rr(.86,1.06)   # прежний расход случайных чисел: город вокруг не меняется
    # целая оболочка: гладкий металл с мелкими швами, внизу аркада (рисует шейдер fac_egg)
    area('city');n1,n2=40,96;Tq=np.linspace(0,math.pi*.80,n1+1);V=[];N_=[];UV_=[];L_=0;pv=None
    rp=lambda t:(R0*math.sin(t)**.92 if t>1e-6 else 0,cy+(Hh if t<math.pi/2 else 14)*math.cos(t))
    for tt_ in Tq:
        r,y=rp(tt_);a_,b_=rp(max(0,tt_-.01)),rp(min(math.pi*.8,tt_+.01));dr,dy=b_[0]-a_[0],b_[1]-a_[1];l=math.hypot(dr,dy);nr,ny=(-dy/l,dr/l) if tt_>.02 else (0,1)
        if pv: L_+=math.hypot(r-pv[0],y-pv[1])
        pv=(r,y)
        for k in range(n2+1): a=k/n2*2*math.pi;V.append((cx+r*math.cos(a),y,cz+r*math.sin(a)));N_.append((nr*math.cos(a),ny,nr*math.sin(a)));UV_.append((k,L_))
    T_=[]
    for i in range(n1):
        for k in range(n2):
            a=i*(n2+1)+k;am=(k+.5)/n2*2*math.pi
            if V[a+n2+1][1]<6 and (am<.17 or am>2*math.pi-.17): continue
            T_+=[(a,a+1,a+n2+2),(a,a+n2+2,a+n2+1)]
    V=np.array(V);N_=np.array(N_);T_=np.array(T_);nn=np.cross(V[T_[:,1]]-V[T_[:,0]],V[T_[:,2]]-V[T_[:,0]]);f=(nn*N_[T_].mean(1)).sum(1)<0;T_[f]=T_[f][:,::-1];T_=T_[np.linalg.norm(nn,axis=1)>1e-6];raw('fac_egg',V,N_,np.array(UV_,float),T_,(.325,.355,.335))
    lathe('stone',[(13.32,5.35),(13.75,5.45),(13.75,5.8),(13.45,5.95)],cx,0,cz,64,(.52,.55,.52));area('out')
    lathe('granite',[(13.4,0),(13.4,1.4),(12.9,1.5)],cx,0,cz,48,(1,1,1))
    for k in range(24):
        a=k/24*2*math.pi+.13
        if abs(math.sin(a))<.2 and math.cos(a)>0: continue
        solid(cx+12.9*math.cos(a),cz+12.9*math.sin(a),.35,1.75,0,20,-a)
    # переход к яйцу
    for z in(44.8,49.2): box(L,-101,0,z,6.2,5.4,.4,tint=t,col=True)
    box(L,-101,5.2,47,6.2,.4,4.8,tint=t)
    hedge(-99,31.9,-128,31.9,1.1);hedge(-79,33,-79,34);car(3,-75.5,30.5,.3,(.12,.12,.13))
    solid(-124,31.9,26,.4,0,1.5)
# ————————————————— вход в переход —————————————————
def under_entry():
    for x0,x1,s in((-42,-32,1),(-82,-72,-1)):
        for z in(9.8,14.2): box('granite',(x0+x1)/2,-.3,z,x1-x0+.5,1.35,.4,tint=(1.1,1.1,1.1),col=True)
        e=x0 if s>0 else x1;box('granite',e-.2*s,-.3,12,.4,1.35,4.8,tint=(1.1,1.1,1.1),col=True)
        # стеклянный навес на стальных рёбрах
        for i in range(6):
            x=x0+(x1-x0)*i/5;P=[(x,1.0,9.8)]+[(x,2.2+1.15*math.sin(t),12-2.35*math.cos(t)) for t in np.linspace(.2,math.pi-.2,9)]+[(x,1.0,14.2)];tube('steel',P,.05,6,(.75,.77,.8))
        for i in range(5):
            if RN.random()<.25: continue
            xa=x0+(x1-x0)*i/5+.05;xb=x0+(x1-x0)*(i+1)/5-.05;ts=np.linspace(.2,math.pi-.2,9)
            for j in range(8):
                if RN.random()<.18: continue
                a,b=ts[j],ts[j+1];q=lambda x,t:(x,2.2+1.15*math.sin(t),12-2.35*math.cos(t));quad('pane',q(xb,a),q(xa,a),q(xa,b),q(xb,b),tint=(.45,.55,.58),two=True)
        f=x1 if s>0 else x0;boardb('under',f+.15*s,3.0,12,math.pi/2*s,3.7,.42)
# ————————————————— эстакада ЛРТ —————————————————
LZ=110.+DS;LY=7.0
ST=dict(A=62.,B=-520.)
VX0=-560.
def viaduct():
    c=(.92,.94,.96)
    for x in np.arange(VX0-6,900,24.):
        x=x+6
        near=VX0-1<x<170;seg=1;area('out' if -130<x<150 or ST['B']-40<x<ST['B']+40 else'cityd')
        # опора-бокал
        if not(any(abs(x-q)<9 for q in(-57,-225,-505,123,345))): 
            pr=[(1.3,0),(1.15,3.2),(1.35,4.4),(2.3,5.6),(2.6,5.75)]
            for i in range(4):
                (a,y0),(b,y1)=pr[i],pr[i+1];k0,k1=.75,.75
                for s in(-1,1):
                    quad('concrete',*( [(x-k0,y0,LZ+a),(x+k0,y0,LZ+a),(x+k1,y1,LZ+b),(x-k1,y1,LZ+b)] if s>0 else[(x+k0,y0,LZ-a),(x-k0,y0,LZ-a),(x-k1,y1,LZ-b),(x+k1,y1,LZ-b)]),tint=c);quad('concrete',*([(x+k0,y0,LZ+a),(x+k0,y0,LZ-a),(x+k1,y1,LZ-b),(x+k1,y1,LZ+b)] if s>0 else[(x-k0,y0,LZ-a),(x-k0,y0,LZ+a),(x-k1,y1,LZ+b),(x-k1,y1,LZ-b)]),tint=c)
            if near: solid(x,LZ,.75,1.3,0,5.7)
        x2=x+24
        # балка
        P=[(-1.6,5.75),(1.6,5.75),(4.6,6.55),(4.6,6.95),(-4.6,6.95),(-4.6,6.55)]
        for i in range(6):
            a,b=P[i],P[(i+1)%6];quad('concrete',(x,a[1],LZ+a[0]),(x2,a[1],LZ+a[0]),(x2,b[1],LZ+b[0]),(x,b[1],LZ+b[0]),tint=c,sub=6 if near else 0)
        for z in(-.75,.75): box('rust',x+12,6.95,LZ+z,24,.16,.09,tint=(.8,.6,.5))
        if near:
            for q in np.arange(x,x2,1.2): box('concrete',q,6.93,LZ,.3,.08,2.4,tint=(.75,.75,.75))
            box('plain',x+12,7.05,LZ-1.5,24,.14,.1,tint=(.8,.48,.05))
        st=any(ST[k]-8<x+12<ST[k]+30 for k in ST)
        for s in(-1,1):
            z=LZ+s*4.45
            for y in(7.35,7.75,8.1): 
                if near or y>8: box('steel',x+12,y,z,24,.07,.07,tint=(.85,.87,.9)) if not(st and s<0) else None
            for q in np.arange(x,x2,1.5 if near else 6): box('steel',q,6.95,z,.1,1.25,.16,tint=(.85,.87,.9)) if not(st and s<0) else None
            box('concrete',x+12,6.95,z,24,.28,.2,tint=c)
    area('out')
def viaduct_turn():
    """с Сыганака линия поворачивает на юг, на проспект Кабанбай батыра"""
    c=(.92,.94,.96);R_=44;P=[(VX0-R_*math.sin(t),LZ+R_-R_*math.cos(t)) for t in np.linspace(0,math.pi/2,9)]+[(VX0-R_+d*.06,LZ+R_+d) for d in range(30,700,48)]
    for i,((x0,z0),(x1,z1)) in enumerate(zip(P,P[1:])):
        d=np.array([x1-x0,z1-z0]);L=np.linalg.norm(d);d/=L;n=np.array([-d[1],d[0]]);w=lambda s,u,y:(x0+d[0]*L*s+n[0]*u,y,z0+d[1]*L*s+n[1]*u);S=[(-1.6,5.75),(1.6,5.75),(4.6,6.55),(4.6,6.95),(-4.6,6.95),(-4.6,6.55)]
        for k in range(6):
            a,b=S[k],S[(k+1)%6];q=[w(0,*a),w(1,*a),w(1,*b),w(0,*b)];nn=np.cross(np.array(q[1])-q[0],np.array(q[3])-q[0]);m=np.array(w(.5,(a[0]+b[0])/2,(a[1]+b[1])/2))-np.array(w(.5,0,6.4));quad('concrete',*(q if nn@m>0 else[q[1],q[0],q[3],q[2]]),tint=c)
        ry=math.atan2(-d[1],d[0]);cx,_,cz=w(.5,0,0)
        for s in(-1,1): g=w(.5,s*4.45,0);[box('steel',g[0],y,g[2],L+.1,.09,.09,ry=ry,tint=(.85,.87,.9)) for y in(7.4,8.1)];box('concrete',g[0],6.95,g[2],L+.1,.28,.2,ry=ry,tint=c)
        for u in(-.75,.75): g=w(.5,u,0);box('rust',g[0],6.95,g[2],L,.16,.09,ry=ry,tint=(.8,.6,.5))
        if i%2==0 or i>8: box('concrete',x1,0,z1,1.5,5.8,2.6,ry=ry,tint=c);box('concrete',x1,4.6,z1,1.5,1.2,4.6,ry=ry,tint=c)
def lrt_shell(k):
    """белая оболочка станции; внутренности — в inner.lrt"""
    xp=ST[k];x0,x1=xp-7,xp+27;W_=(.93,.95,.97)
    # поперечный профиль: асимметричная арка
    zc=LZ-2.6;n=18;A=np.linspace(-.12,math.pi+.12,n+1);f=lambda t:(zc-7.4*math.cos(t)*1.0,6.7+6.2*max(0,math.sin(t))**.85+min(0,math.sin(t))*3)
    m=17
    for i in range(m):
        xa=x0+(x1-x0)*i/m;xb=x0+(x1-x0)*(i+1)/m
        for j in range(n):
            (z0,y0),(z1,y1)=f(A[j]),f(A[j+1]);gl=(2<=j<=6) or(11<=j<=14);broken=RN.random()<.2
            Q=[(xb,y0,z0),(xa,y0,z0),(xa,y1,z1),(xb,y1,z1)];nn=np.cross(np.array(Q[1])-Q[0],np.array(Q[3])-Q[0]);o=np.array([0,(y0+y1)/2-7,(z0+z1)/2-zc]);Q=Q if nn@o>0 else[Q[1],Q[0],Q[3],Q[2]]
            if gl:
                if not broken: quad('pane',*Q,tint=(.35,.5,.52),two=True)
            else: quad('panel',*Q,tint=(1.05,1.05,1.05));quad('panel',*[(q[0],q[1]-.12*(o[1]>0),q[2]-.12*np.sign(o[2])) for q in(Q[1],Q[0],Q[3],Q[2])],tint=(.9,.9,.9))
        tube('panel',[(xa,f(t)[1]-.2,f(t)[0]+(.16 if t<1.57 else -.16)) for t in A],.13,6,(1.0,1.03,1.06))
    # торцевые белые рамы
    for x in(x0,x1): tube('panel',[(x,f(t)[1],f(t)[0]) for t in A],.42,8,(1.05,1.05,1.05))
    # низ станции и колонны
    for x in np.arange(x0+2,x1,6.4):
        if xp-3.5<x<xp+3.5: continue
        cyl('concrete',(x,0,LZ-10.2),(x,7.2,LZ-10.2),.35,.35,12,(1,1,1));solid(x,LZ-10.2,.35,.35,0,6)
    # входной портал-подкова на север
    zf=LZ-12.6
    def horse(s,z,w=5.0,h=5.9):
        P=[]
        for t in np.linspace(-.55,math.pi+.55,19): P.append((xp+w*s*math.cos(t)*(1+.0),h*.42+h*.58*s*math.sin(t) if t>=0 and t<=math.pi else h*.42+h*.62*math.sin(t)*1.0,z))
        return [(x,max(0,y),z) for x,y,z in P]
    O=horse(1.14,zf);I=horse(1,zf);O2=horse(1.10,LZ-9.3);I2=horse(1,LZ-9.3);k_=len(O)
    for i in range(k_-1):
        quad('panel',O[i],I[i],I[i+1],O[i+1],tint=(1.1,1.1,1.1));quad('panel',O[i],O[i+1],O2[i+1],O2[i],tint=(1.05,1.05,1.05))
        quad('panel',I[i+1],I[i],I2[i],I2[i+1],tint=(.95,.95,.95))
    for s in(-1,1): solid(xp+s*5.35,(zf+LZ-9.3)/2,.55,1.75,0,5)
    # стеклянный фронт с дверями
    zg=zf+.7
    ar_=lambda u:5.9*.42+5.9*.58*math.sqrt(max(0,1-(u/5.0)**2))
    for i in range(10):
        a=xp-5.0+i;b=a+1.0;top=min(ar_(a-xp),ar_(b-xp))-.04
        door=i in(4,5);y0=2.4 if door else 0
        if RN.random()>.16 or door:
            q=[(b,y0,zg),(a,y0,zg),(a,ar_(a-xp)-.04,zg),(b,ar_(b-xp)-.04,zg)];quad('pane',*q,tint=(.10,.16,.18),two=True)
        elif RN.random()<.6: box('wood',(a+b)/2,.3,zg-.06,1.05,.3,.05,rz=.06,tint=(.7,.62,.52));box('wood',(a+b)/2,1.2,zg-.06,1.05,.3,.05,rz=-.05,tint=(.6,.54,.46))
        if not door: solid((a+b)/2,zg,.5,.08,0,3)
    for i in range(11):
        u=-5.0+i;y0=2.4 if i==5 else 0;t=ar_(u) if abs(u)<5 else 2.6;box('steel',xp+u,y0,zg,.08,max(.2,t-y0),.13,tint=(.80,.83,.86))
    for y in(2.38,3.05,4.1): w=2*5.0*math.sqrt(max(0,1-((y-5.9*.42)/(5.9*.58))**2)) if y>5.9*.42 else 10.0;box('steel',xp,y,zg,w-.1,.09,.13,tint=(.80,.83,.86))
    sign('lrt_bai' if k=='A' else'lrt_syg',xp-.2,3.6,zg-.14,math.pi,3.9)
    # стела
    TT='tot_bai' if k=='A' else'tot_syg';box('plain',xp-6.9,0,zf-1.0,.95,4.3,.18,tint=(.12,.13,.14),col=True);sign(TT,xp-6.9,2.2,zf-1.10,math.pi,.92,3.68);sign(TT,xp-6.9,2.2,zf-.90,0,.92,3.68)
    light(xp,3.0,zf+1.6,(.75,.92,1),60,.2,0)
def south_edge():
    """ограды у площади с проходами в парк"""
    fence(-150,63,-122,63);fence(-104,63,-82,63);fence(86,40,86,58);fence(36,46,36,60);hedge(38,41,54,41);hedge(70,41,85,41)
    fence(37,-41,60,-41);fence(72,-41,104,-41)
    # здания, у которых стена сложной формы
    solid(-113,-61,37.6,12.6,0,30);solid(-136.6,-42.6,14.8,5.8,0,30);solid(-82,-43,6.3,5.6,0,30)
    fence(-98.4,31.6,-98.4,34.2);solid(-98.4,32.9,.3,1.5,0,3)
def sheet_wall_x(x0,x1,z,h=2.6):
    n=max(1,round((x1-x0)/1.5));d=(x1-x0)/n
    for i in range(n): box('metal',x0+d*(i+.5),0,z+rr(-.04,.04),d*1.02,h,.05,tint=tj((.62,.64,.66),.7,1))
    solid((x0+x1)/2,z,(x1-x0)/2,.15,0,h)
# ————————————————— даль —————————————————
def facb(m,x,z,w,d,h,t,ry=0,roof=None,y0=0):
    M=R(0,ry,0);c=[(-w/2,d/2),(w/2,d/2),(w/2,-d/2),(-w/2,-d/2)];P=[M@np.array([a,0,b])+[x,0,z] for a,b in c];L=0
    for i in range(4):
        a,b=P[i],P[(i+1)%4];l=np.linalg.norm(b-a);quad(m,(a[0],y0,a[2]),(b[0],y0,b[2]),(b[0],h,b[2]),(a[0],h,a[2]),tint=t,uv=[(L,y0),(L+l,y0),(L+l,h),(L,h)]);L+=l
    if roof:
        q=[(p[0],h,p[2]) for p in P];k=min(w,d)*.3;r=[(p[0]+(x-p[0])*2*k/w,h+3.2,p[2]+(z-p[2])*2*k/d) for p in P]
        for i in range(4): quad('plain',q[i],q[(i+1)%4],r[(i+1)%4],r[i],tint=roof)
        poly('plain',[(e[0],e[2]) for e in r],h+3.2,True,roof)
    else: poly('roof',[(p[0],p[2]) for p in P],h,True,(.5,.5,.5))
def twist(x,z,h,w,a0,t):
    n=14;d=w*.8
    for i in range(n):
        y0,y1=h*i/n,h*(i+1)/n
        def ring(y): u=y/h;s=.86+.18*math.cos(u*math.pi*1.1);a=a0+.10*math.sin(u*3);M=R(0,a,0);return [M@np.array([p*w/2*s,0,q*d/2*s])+[x,y,z] for p,q in((-1,1),(1,1),(1,-1),(-1,-1))]
        A_,B_=ring(y0),ring(y1);L=0
        for k in range(4): k2=(k+1)%4;l=w if k%2==0 else d;quad('fac_green',A_[k],A_[k2],B_[k2],B_[k],tint=t,uv=[(L,y0),(L+l,y0),(L+l,y1),(L,y1)]);L+=l
    r=ring(h);poly('roof',[(p[0],p[2]) for p in r],h,True,(.5,.5,.5))
def crane(x,z,h,a):
    c=(.55,.42,.1);M=R(0,a,0)
    for i in range(int(h/4)):
        for s in range(4): u=[(-1,-1),(1,-1),(1,1),(-1,1)];p,q=u[s],u[(s+1)%4];cyl('plain',(x+p[0],i*4,z+p[1]),(x+p[0],i*4+4,z+p[1]),.16,.16,3,c,caps=False);cyl('plain',(x+p[0],i*4,z+p[1]),(x+q[0],i*4+4,z+q[1]),.1,.1,3,c,caps=False)
    e=lambda d,y=0:M@np.array([d,0,0.])+[x,h+y,z]
    for y in(0,2): cyl('plain',e(-14,y*.5),e(44,y*.4),.2,.2,3,c,caps=False)
    for i in range(14): cyl('plain',e(-14+i*4),e(-12+i*4,1.6),.1,.1,3,c,caps=False)
    cyl('plain',e(0,9),e(36,1),.1,.1,3,c,caps=False);cyl('plain',e(0,9),e(-13,1),.1,.1,3,c,caps=False);cyl('plain',e(0),e(0,9),.3,.2,4,c);q=e(-12,-2);box('concrete',q[0],q[1],q[2],3,3,2,ry=a)
def trees():
    """шаблоны деревьев в отдельных зонах"""
    global RN
    area('t_fir');r=random.Random(5);H=8.5;cyl('bark',(0,0,0),(0,H*.92,0),.17,.03,7,(.30,.22,.17));n=22
    for i in range(n):
        t=i/(n-1);y=.55+t**.92*(H-.75);L=(1-t)**.85*2.55+.22;k=max(4,int(11-5*t));a0=r.uniform(0,6)
        for q in range(k):
            a=a0+q/k*6.283+r.uniform(-.15,.15);dr=-.30-.18*(1-t)+r.uniform(-.06,.06);d=np.array([math.cos(a)*math.cos(dr),math.sin(dr)+.22,math.sin(a)*math.cos(dr)]);s=np.array([-math.sin(a),0,math.cos(a)]);b=np.array([0,y,0.]);w=L*.48;e=b+d*L*r.uniform(.88,1.08);U=[(0,.25+.24),(.5,.25+.24),(.5,.01),(0,.01)];up=np.array([0,1,0])*.0
            P=np.array([b-s*w,e-s*w,e+s*w,b+s*w]);m=(b+e)/2;N=(P-[0,y-1.0,0]);N/=np.linalg.norm(N,axis=1)[:,None];N=N*.6+[0,.6,0];N/=np.linalg.norm(N,axis=1)[:,None];sh=.45+.55*np.array([.2,1,1,.2]);raw('leaf',P,N,[(0,.495),(.5,.495),(.5,.005),(0,.005)],[0,1,2,0,2,3],C=np.stack([sh*.95,sh*1.0,sh*1.02],1))
    for v in range(2):
        area('t_birch%d'%v);r=random.Random(20+v)
        def br_(p,d,L,rad,dep):
            n=4;pts=[p];
            for i in range(n): d=d+np.array([r.uniform(-.12,.12),r.uniform(-.03,.09),r.uniform(-.12,.12)]);d/=np.linalg.norm(d);p=p+d*L/n;pts.append(p)
            tube('birch' if rad>.035 else'bark',pts,rad,7 if dep==0 else 4,(1,1,1) if rad>.035 else(.16,.12,.10),r1=rad*(.35 if dep==0 else.3))
            return pts,d
        T,_=br_(np.array([0,0,0.]),np.array([.02,1,.02]),8.6,.15,0);H=8.6
        for i in range(15):
            t=.26+.72*i/14;q=t*4;j=min(3,int(q));p=T[j]+(T[j+1]-T[j])*(q-j);a=i*2.4+r.uniform(-.4,.4);el=.75+.25*t;d=np.array([math.cos(a)*math.cos(el),math.sin(el),math.sin(a)*math.cos(el)]);L=2.6*(1-t*.72);pp,dd=br_(p,d,L,.045*(1.15-t),1)
            for f in(1.0,.6,.35):
                e=pp[-1] if f==1 else pp[int(f*4)];a2=r.uniform(0,3.14);s=np.array([math.cos(a2),0,math.sin(a2)]);w=1.0*(1.1-t*.4);h=1.9*(1.15-t*.5)
                for ss in(s,np.cross(s,[0,1,0])): P=[e-ss*w+[0,-h+.25,0],e+ss*w+[0,-h+.25,0],e+ss*w+[0,.25,0],e-ss*w+[0,.25,0]];raw('leaf',P,np.tile([0,1,0],(4,1)),[(.505,.495),(.995,.495),(.995,.005),(.505,.005)],[0,1,2,0,2,3],(1,1,1))
    area('out')
SEED=[100]
def step(f,*a,**k): SEED[0]+=1;RN.seed(SEED[0]);area(k.pop('ar','out'));f(*a);area('out')
def core():
    """всё, для чего свет просчитан в Blender"""
    SEED[0]=100
    for f in(ground,baiterek,east,park,street,boulevard,striped,archive,under_entry,viaduct): step(f)
    step(lrt_shell,'A');step(lrt_shell,'B');step(south_edge);import syganak,decay,eggs;step(syganak.build);step(decay.build);step(eggs.build);step(trees)
def build(town=True):
    core();step(ground_far)
    if town:
        import skyline,syganak,town as TW
        step(viaduct_turn,ar='far');step(skyline.far,ar='far');step(TW.build)
