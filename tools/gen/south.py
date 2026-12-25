"""Юг города: от Сыганака до ЭКСПО по карте. Лёгкие пустые дома, Ботанический сад, ЭКСПО, три здания на пешем пути.
Файлы: s.bin (город), g.bin (сад), e.bin (ЭКСПО), south.json (столкновения, высоты, предметы)"""
import sys,json,base64,math,os,time;sys.path.insert(0,'/home/claude/ayaz3/gen');T0=time.time()
import signs2,numpy as np,cv2,mb,kit,world as W,mapdata as MD,city,town,skyline,texts,export,hao,pickle
from kit import *
from town import wall,band,wcol,roof,grow,rr_,along,inside
from skyline import orient,rect
K=.52;SX0,SX1,SZ0,SZ1=-480,300,325,2640
def sxz(P):
    """метры карты -> игра. У Сыганака совпадает со старым кварталом, дальше на юг масштаб ровный"""
    P=np.asarray(P,float);z=P[...,1]*K;t=np.clip((z-330)/600,0,1);t=t*t*(3-2*t);return np.stack([MD.fx(P[...,0])*(1-t)+(P[...,0]*K+30)*t,z],-1)
_fx=MD.fx
R_=json.load(open('/home/claude/ayaz3/build/map/south.json'))
D=dict(b=[(h0,h1,i,sxz(p).tolist()) for h0,h1,i,p in R_['b']],roads=[[k,sxz(p).tolist()] for k,p in R_['roads']],paths=[[k,sxz(p).tolist()] for k,p in R_['paths']],water=[sxz(p).tolist() for p in R_['water']],green=[sxz(p).tolist() for p in R_['vegetation']+R_['forest']])
BD={i:(h1-h0,p) for h0,h1,i,p in D['b']}
MD.load=lambda:D;MD.fx=MD.fz=lambda a:np.asarray(a,float)
W.WX0,W.WX1,W.WZ0,W.WZ1=SX0,SX1,SZ0,SZ1;W.RX0,W.RZ0=-900,250;W.RW,W.RH=int(1500*2),int(2560*2);W.P_='/home/claude/ayaz3/build/map/raster_s.npz';W._c.clear()
hao.X0,hao.Z0,hao.NX,hao.NZ=-900,240,1600,2600
city.h_ground=lambda x,z:W.height(x,z)*.8
LZ_=dict(C=1632.,D=2590.);ST=dict(C=-184.,D=70.)
E0=np.array([78.,2316.]);GC=np.array([-170.,1362.])
RM=[]   # помещения: имя, x0,x1,z0,z1,y0,y1, доля неба
def room(k,x0,x1,z0,z1,y0,y1,s=.05,r=None): RM.append([k,x0,x1,z0,z1,y0,y1,s,r])
ITEMS=[];NPC=[];SPAWN=[]
def it(k,x,y,z): ITEMS.append([f's{len(ITEMS)}',k,round(float(x),2),round(float(y),2),round(float(z),2)])
def gy(x,z): return float(city.h_ground(np.array(float(x)),np.array(float(z))))
def near_poly(P,x,z,r): q=np.array(P);return q[:,0].min()-r<x<q[:,0].max()+r and q[:,1].min()-r<z<q[:,1].max()+r
# ——— дома ———
HANDB={63813,27676,14546,63970,63971,64278,63972,27667,27668,27669,14549,14582,14581,21974,14545,14548,13961,28633,28634,28632,62141,38447,61113,13965,38442}
PAL=[('fac_beige',(.70,.63,.51)),('fac_cream',(.72,.68,.60)),('fac_resd',(.68,.66,.61)),('fac_panel',(.62,.62,.60)),('fac_beige',(.64,.55,.44)),('fac_white',(.76,.76,.74)),('fac_dark',(.20,.26,.29)),('fac_cream',(.66,.60,.50))]
GONE=[]  # где стоят наши здания: пятна x,z,r
def houses():
    n=0
    for i,(H0,P) in BD.items():
        if i in HANDB: continue
        if math.hypot(np.mean(P,0)[0]-E0[0],np.mean(P,0)[1]-E0[1])<95: continue
        q=np.array(P);m=q.mean(0);w=q.max(0)-q.min(0)
        if not(SX0-330<m[0]<SX1+330 and 336<m[1]<SZ1+260) or min(w)<4 or m[1]<368 and abs(m[0])<130: continue
        if any(q[:,0].min()-b<x<q[:,0].max()+b and q[:,1].min()-b<z<q[:,1].max()+b for x,z,b in GONE): continue
        inn=SX0-6<m[0]<SX1+6 and m[1]<SZ1+6;H=max(3.2,H0*.72);k=(i*7+int(m[0]))%8;st,t=PAL[k]
        if H>40 and k<3: st,t='fac_blue',(.10,.17,.25)
        g=.86+(i%9)/36;t=tuple(a*g for a in t);n+=1;area('citys');gb='fac_shop';tb=tuple(a*.72 for a in t)
        if st!='fac_blue' and H>7: n_=town.KIND[k];st='fac_t%d'%n_;gb='fac_g%d'%town.ground_of(n_,i);t=tb=(.68*(.94+(i%5)*.03),.68*(.95+(i%7)*.016),.68*(.94+(i%4)*.03))
        if H>7: wall(gb,P,0,4.2,tb,14);wall(st,P,4.2,H,t,26)
        else: wall(st,P,0,H,t,26)
        band(P,H-.1,.6,.3,tuple(a*.6 for a in t));roof(P,H+.5)
        if inn:
            wcol(P,min(H,30));P2=orient(P);area('citysd')
            for j in range(len(P2)):     # подъезды и вывески у дороги
                a,b=np.array(P2[j]),np.array(P2[(j+1)%len(P2)]);l=np.linalg.norm(b-a)
                if l<10: continue
                u=(b-a)/l;nn=np.array([-u[1],u[0]]);ry=math.atan2(nn[0],nn[1]);c=(a+b)/2;rd=float(W.samp('dr',c[0]+nn[0]*7,c[1]+nn[1]*7))
                if rd>13: continue
                if gb!='fac_shop' and H>7: town.porches(P2,j,int(gb[-1]));continue
                f=c+nn*.05;box('dark',f[0],.1,f[1],1.9,2.6,.16,ry=ry);f=c+nn*.75;box('steel',f[0],2.9,f[1],3.0,.12,1.5,ry=ry,tint=(.32,.33,.35))
                if H>8 and l>15 and (i+j)%2==0: f=c+nn*.42+u*5.2;boardb(town.SHOP[(i+j)%7] if town.SHOP[(i+j)%7] in signs.RECT else'azyk',f[0],3.4,f[1],ry,4.6,.6)
    print('домов',n)
# ——— дороги: фонари, машины, автобусы ———
import props
P_=props.P;free=lambda x,z,r:props.free(x,z,r,core=False) and not any(math.hypot(x-a,z-b)<c+r for a,b,c in GONE)
def street():
    L_=[]
    for k,Q in D['roads']:
        k=k[6:]
        if k not in('primary','secondary','tertiary','trunk'): continue
        q=np.array(Q);d=np.hypot(*np.diff(q,axis=0).T);L=np.concatenate([[0],np.cumsum(d)])
        if L[-1]<8 or q[:,0].max()<SX0 or q[:,0].min()>SX1: continue
        at=lambda s:np.array([np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])]);w=W.HALF[k];sg=1
        for s in np.arange(rr(2,20),L[-1],34.):
            p=at(s);t=at(min(L[-1],s+1))-at(max(0,s-1));t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]]);sg=-sg;e=p+n*sg*(w+1.3)
            if W.samp('dr',e[0],e[1])>.6 and free(e[0],e[1],.3) and all((e[0]-a)**2+(e[1]-b)**2>480 for a,b in L_): P_('lamp',e[0],e[1],0,1,r=.3);L_.append(e)
        s=rr(0,20)
        while s<L[-1]:
            p=at(s);t=at(min(L[-1],s+1))-at(max(0,s-1));t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]]);jam=noise(p[0],p[1],.017)
            if RN.random()<(.62 if jam>.64 else .10):
                e=p+n*rr(-1,1)*(w-1.6);a=math.atan2(t[0],t[1])+rr(-.2,.2)+(math.pi if RN.random()<.2 else 0)
                if free(e[0],e[1],1.8):
                    u=RN.random();b=u<.14
                    if u>.95: P_('busA' if RN.random()<.5 else'busB',e[0],e[1],a,1,r=4)
                    else: P_('car3' if b else'car%d'%RN.choice((0,0,1,2)),e[0],e[1],a,1,(1,1,1) if b else tj(RN.choice(props.CC),.8,1.1),r=2)
            s+=rr(5.4,8) if jam>.64 else rr(11,26)
    r=np.random.default_rng(15);X=r.uniform(SX0,SX1,9000);Z=r.uniform(SZ0+20,SZ1,9000);F=fbm(X,Z,.021,3);Dl=W.lawn(X,Z);n=0
    for x,z,f,d in zip(X,Z,F,Dl):
        gard=-395<x<100 and 1115<z<1625;park=20<x<150 and 1900<z<2180
        if d<1.6 or gard or RN.random()>(.5 if park else np.clip((f-.42)*1.5,.02,.30)) or not free(x,z,1.4) or any((x-a[1])**2+(z-a[2])**2<9 for a in TREES[-300:]) or math.hypot(x-E0[0],z-E0[1])<62: continue
        TREES.append(['fir' if f>.5 and RN.random()<.7 or RN.random()<.3 else'birch',float(x),float(z),rr(0,6.28),rr(.7,1.3)])
        n+=1
    for _ in range(90):     # заносы, баррикады, хлам
        x,z=rr(SX0+20,SX1-20),rr(SZ0+30,SZ1-30)
        if free(x,z,3) and not(-395<x<100 and 1115<z<1625): P_(RN.choice(('jersey','cratep','barrelp','rub','tyrep','sandb')),x,z,rr(0,6),1,r=2)
# ——— станции: оболочка и путь; нутро берётся копией «Бәйтерек» ———
def station(k):
    d=LZ_[k]-city.LZ;city.ST[k]=ST[k];sg0=kit.sign
    ren={'lrt_syg':'lrt_bot' if k=='C' else'lrt_expo','tot_syg':'tot_bot' if k=='C' else'tot_expo'}
    city.sign=lambda id,*a,**q:sg0(ren.get(id,id),*a,**q);area('citys');kit.shifted(lambda:city.lrt_shell(k),d);city.sign=sg0
    c=(.92,.94,.96);z=LZ_[k];xp=ST[k];A,B=xp-90,xp+110;prof=[(-1.6,5.75),(1.6,5.75),(4.6,6.55),(4.6,6.95),(-4.6,6.95),(-4.6,6.55)]
    for x in np.arange(A,B,20.):
        for i in range(6): a,b=prof[i],prof[(i+1)%6];quad('concrete',(x,a[1],z+a[0]),(x+20,a[1],z+a[0]),(x+20,b[1],z+b[0]),(x,b[1],z+b[0]),tint=c,sub=7)
        for s in(-.75,.75): box('rust',x+10,6.95,z+s,20,.16,.09,tint=(.8,.6,.5))
        for q in np.arange(x,x+20,1.2): box('concrete',q,6.93,z,.3,.08,2.4,tint=(.75,.75,.75))
        box('plain',x+10,7.05,z-1.5,20,.14,.1,tint=(.8,.48,.05));st=xp-8<x+10<xp+30
        for s in(-1,1):
            if st and s<0: continue
            for y in(7.35,7.75,8.1): box('steel',x+10,y,z+s*4.45,20,.07,.07,tint=(.85,.87,.9))
            for q in np.arange(x,x+20,2.5): box('steel',q,6.95,z+s*4.45,.1,1.25,.16,tint=(.85,.87,.9))
        solid(x+10,z+4.5,10,.15,6.9,9.5);not st and solid(x+10,z-4.5,10,.15,6.9,9.5)
        if not(xp-5<x<xp+5): box('concrete',x,0,z,1.5,5.8,2.6,tint=c);box('concrete',x,4.6,z,1.5,1.2,4.6,tint=c);solid(x,z,.8,1.35,0,5.8)
    for x in(A,B): solid(x,z,.3,4.6,6.9,11);box('concrete',x,6.9,z,.5,1.5,9.0,tint=c)
    # земля под входом
    GONE.append((xp+8,z-4,26))
def line():
    """эстакада вдоль Мәңгілік Ел: видно, куда идёт поезд"""
    c=(.92,.94,.96);prof=[(-1.6,5.75),(1.6,5.75),(4.4,6.55),(4.4,7.4),(-4.4,7.4),(-4.4,6.55)];area('citys')
    x0=float(sxz([163,1500])[0]);Q=[(118,345)]+[(float(sxz([163,z/K])[0])+9,z) for z in range(380,1960,40)]+[(152,2030),(196,2110),(238,2195),(262,2290),(258,2380),(226,2465),(180,2535),(150,2582)]
    for i,((ax,az),(bx,bz)) in enumerate(zip(Q,Q[1:])):
        d=np.array([bx-ax,bz-az],float);l=np.linalg.norm(d);d/=l;n=np.array([-d[1],d[0]]);w=lambda s,u,y:(ax+d[0]*l*s+n[0]*u,y,az+d[1]*l*s+n[1]*u)
        for k in range(6):
            a,b=prof[k],prof[(k+1)%6];q=[w(0,*a),w(1,*a),w(1,*b),w(0,*b)];nn=np.cross(np.array(q[1])-q[0],np.array(q[3])-q[0]);m=np.array(w(.5,(a[0]+b[0])/2,(a[1]+b[1])/2))-np.array(w(.5,0,6.6));quad('concrete',*(q if nn@m>0 else[q[1],q[0],q[3],q[2]]),tint=c)
        if W.samp('road',ax,az)<128 or True: box('concrete',ax,0,az,1.4,5.8,2.2,ry=math.atan2(-d[1],d[0]),tint=c);solid(ax,az,1.1,1.1,0,5.8)
# ——— Ботанический сад ———
def garden():
    area('garden');gx,gz=GC;K1=(.72,.73,.74)
    # колоннада на западном входе: дуга из серых столбов
    ax,az=sxz([-735,2622]);n=13
    for i in range(n+1):
        a=-.95+1.9*i/n
        for r in(47,56):
            x,z=ax+r*math.cos(a),az+r*math.sin(a)
            if abs(a)<.10 and r==56: continue
            box('granite',x,0,z,1.7,8.6,1.7,ry=-a,tint=K1,col=True);box('granite',x,8.6,z,2.3,.6,2.3,ry=-a,tint=K1)
        if i<n:
            b=-.95+1.9*(i+1)/n
            for r in(47,56): p0,p1=(ax+r*math.cos(a),az+r*math.sin(a)),(ax+r*math.cos(b),az+r*math.sin(b));m=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);box('panel',m[0],9.2,m[1],1.6,1.5,math.hypot(p1[0]-p0[0],p1[1]-p0[1])+.5,ry=math.atan2(p1[0]-p0[0],p1[1]-p0[1]),tint=(.62,.66,.70))
        if i%2==0: x,z=ax+51.5*math.cos(a),az+51.5*math.sin(a);box('panel',x,9.3,z,9,1.2,1.2,ry=-a,tint=(.62,.66,.70))
    for id,a,w in(('bot3',0,13),('bot2',-.42,9),('bot1',.42,9)): x,z=ax+46.1*math.cos(a),az+46.1*math.sin(a);sign(id,x,9.95,z,-a-math.pi/2,w)
    box('conc2',ax,0,az,2.6,2.8,1.5,ry=.5,tint=(.5,.5,.5),bev=.3,col=True)
    # пирамида-оранжерея
    px,pz=sxz([37,2240]);B,H=15.5,19.;GL=(.18,.30,.34);y=.12
    slab('terrazzo',px-B,pz-B,px+B,pz+B,y,.4,(.9,.92,.9),sub=3);ap=(px,H,pz);C4=[(px-B,pz-B),(px+B,pz-B),(px+B,pz+B),(px-B,pz+B)]
    for i in range(4):
        (a0,b0),(a1,b1)=C4[i],C4[(i+1)%4];N=7
        L_=lambda u,v:tuple((np.array([a0,y,b0])*(1-u)+np.array([a1,y,b1])*u)*(1-v)+np.array(ap)*v)
        for j in range(N):
            for k in range(N):
                u0,u1,v0,v1=k/N,(k+1)/N,j/N,(j+1)/N
                door=i==2 and k==3 and j<2 or i==0 and k==3 and j<2
                if door or RN.random()<.20: continue
                quad('pane',L_(u0,v0),L_(u1,v0),L_(u1,v1),L_(u0,v1),tint=GL,two=True)
        for k in range(N+1): tube('steel',[L_(k/N,0),L_(k/N,1)],.055,4,(.82,.85,.88))
        for j in range(1,N): tube('steel',[L_(0,j/N),L_(1,j/N)],.05,4,(.82,.85,.88))
        tube('plain',[L_(0,0),L_(0,1)],.30,6,(.86,.88,.90))
    for i in range(4):
        (a0,b0),(a1,b1)=C4[i],C4[(i+1)%4]
        for s0,s1 in(((0,.43),(.57,1)) if i in(0,2) else((0,1),)):
            q0=np.array([a0,b0])*(1-s0)+np.array([a1,b1])*s0;q1=np.array([a0,b0])*(1-s1)+np.array([a1,b1])*s1;c=(q0+q1)/2;solid(c[0],c[1],abs(q1[0]-q0[0])/2+.15,abs(q1[1]-q0[1])/2+.15,0,6)
    room('pyr',px-B+1,px+B-1,pz-B+1,pz+B-1,-.2,14,.42)
    for sx in(-1,1):
        for q in(-9,-3,3,9): box('wood',px+sx*8.6,y,pz+q,6,.7,3.2,tint=(.5,.42,.34),col=True);box('bark',px+sx*8.6,y+.7,pz+q,5.7,.06,2.9,tint=(.10,.08,.06));[town.palm(px+sx*8.6+rr(-2,2),pz+q+rr(-.8,.8),y+.7,rr(1.2,4.2),rr(0,6)) for _ in range(2)]
    lathe('conc2',[(3.0,y),(3.0,y+.7),(2.6,y+.7),(2.6,y+.35),(0,y+.35)],px,0,pz,24,(.7,.7,.68));solid(px,pz,2.2,2.2,0,.7+y);poly('ice',[(px+2.6*math.cos(a),pz+2.6*math.sin(a)) for a in np.linspace(0,2*math.pi,21)[:-1]][::-1],y+.5,True,(.4,.7,.6));sphere('conc2',px,1.9,pz,.8,14,9,(.6,.62,.6));cyl('conc2',(px,.4,pz),(px,1.3,pz),.4,.3,10,(.6,.62,.6))
    it('note1',px+5.2,y+1.0,pz-3.0);it('quest_med',px-5.4,y+.9,pz+9.4);it('pack',px+3.4,y+.02,pz-10);it('med',px-3.6,y+.02,pz-11);it('shells',px+4,y+.02,pz+11.5);box('furn' if 0 else'plain',px-5.4,y,pz+9.4,1.3,.85,.7,tint=(.5,.52,.5),col=True)
    fire(px-1.0,y+.02,pz-9.2,1.,'barrel');barrel(px-1.0,pz-9.2,y);SPAWN.append(['m',px-3,pz+5,y,0]);sign('pe3',px+2.6,2.1,pz-B+.72,0,.9)
    # озеро и помосты
    for w in D['water']:
        q=np.array(w);m=q.mean(0)
        if -140<m[0]<80 and 1230<m[1]<1500: poly('ice',orient(w),.05,True,(.55,.8,.9));LK.append(w)
    for bx,bz in((-68,1326),(-66,1390)): slab('wood',bx-4,bz-14,bx+4,bz+14,.45,.45,(.55,.46,.38),sub=3);[box('wood',bx+3.6,.45,bz+q,.14,2.8,.14,tint=(.5,.42,.34)) for q in range(-13,14,4)];box('wood',bx,3.2,bz,8,.12,28,tint=(.42,.36,.30))
    it('ammo',-68,.47,1330);it('pack',-65,.47,1386)
    # центральный круг: сухой фонтан-часы, кольцо скамеек, арки для роз
    lathe('conc2',[(9,0),(9,.8),(8.3,.8),(8.3,.25),(0,.25)],gx,0,gz,40,(.72,.72,.70));[solid(gx+8.65*math.cos(a),gz+8.65*math.sin(a),1.4,.4,0,.85,-a-math.pi/2) for a in np.arange(0,6.28,.314)];poly('ice',[(gx+8.3*math.cos(a),gz+8.3*math.sin(a)) for a in np.linspace(0,2*math.pi,33)[:-1]][::-1],.55,True,(.55,.8,.9));cyl('conc2',(gx,.2,gz),(gx,5.2,gz),.7,.35,10,(.7,.7,.68));solid(gx,gz,.7,.7,0,5)
    for i in range(12): a=i/12*6.283+.13;P_('bench',gx+15*math.cos(a),gz+15*math.sin(a),-a+math.pi/2,1,r=1)
    for i in range(8):
        a=i/8*6.283
        for r in range(28,70,9):
            x,z=gx+r*math.cos(a),gz+r*math.sin(a);u=np.array([-math.sin(a),math.cos(a)])*2.4;tube('steel',[(x+u[0]*math.cos(t),max(0,3.4*math.sin(t)),z+u[1]*math.cos(t)) for t in np.linspace(0,math.pi,9)],.05,5,(.30,.34,.32))
            if RN.random()<.7: tube('bark',[(x+u[0]*math.cos(t)+rr(-.12,.12),3.4*math.sin(t)+rr(-.1,.1),z+u[1]*math.cos(t)+rr(-.12,.12)) for t in np.linspace(.1,math.pi-.1,12)],.05,3,(.24,.17,.12))
    # ряды деревьев звездой, как на плане
    for i in range(16):
        a0=i/16*6.283
        for r in range(74,190,9):
            for s in(-1,1):
                a=a0+s*(.05+.0012*(r-70));x,z=gx+r*math.cos(a)*1.12,gz+r*math.sin(a)*1.02
                if -395<x<95 and 1120<z<1618 and not wet(x,z) and W.samp('dp',x,z)>1.4 and free(x,z,1.2): TREES.append(['birch' if i%2 else'fir',x,z,rr(0,6.28),rr(.7,1.05)])
    for _ in range(420):
        x,z=rr(-395,95),rr(1120,1618)
        if math.hypot((x-gx)/1.12,z-gz)>195 and not wet(x,z) and W.samp('dp',x,z)>1.2 and free(x,z,1.3): TREES.append(['fir' if RN.random()<.5 else'birch',x,z,rr(0,6.28),rr(.8,1.3)])
    for x,z in((-120,1290),(-230,1430),(-110,1480),(-260,1290),(-20,1450)): GONE.append((x,z,7));[rubble(x+rr(-3,3),z+rr(-3,3),7,.7,gy(x,z),'bark',(.3,.22,.16),1.4) for _ in range(3)]
    for x,z in((gx+22,gz-14),(-90,1250),(-250,1380),(-60,1520),(-300,1300)): bag(x,z,rr(0,6),gy(x,z)+.02);SPAWN.append(['m',x+rr(-9,9),z+rr(-9,9),0,rr(0,6)])
    SPAWN.append(['f',gx,gz,0,0]);it('shells',gx+22.6,gy(gx+22,gz-14)+.05,gz-13);it('med',-250,gy(-250,1381)+.05,1381);it('pack',-90,gy(-90,1251)+.05,1251);it('note2',-59.4,gy(-60,1521)+.05,1521)
    for x,z,r in((-184,1607,0),(-172,1121,math.pi)): box('plain',x-5,gy(x,z),z,4.4,2.2,.12,tint=(.35,.36,.37),ry=r);sign('g_zver',x-5,1.4,z+(.08 if r==0 else-.08),r,4.0)
LK=[]
def wet(x,z): return any(near_poly(w,x,z,2) and cv2.pointPolygonTest(np.array(w,np.float32),(float(x),float(z)),True)>-2.5 for w in LK)
# ——— ЭКСПО ———
def leafb(i,H,t,m,rt=(.52,.55,.58),lift=1.0):
    P=[tuple(p) for p in BD[i][1]];P=orient(P);wall('fac_shop',P,0,.6,(.2,.2,.2),20);wall(m,P,.6,H,t,8);band(P,H,1.3,1.4,(.62,.65,.68));Q=grow(P,1.2);c=np.mean(Q,0)
    for k,(s,y) in enumerate(((1,1.3),(.86,2.1),(.6,2.7))):
        A=[tuple(c+(np.array(p)-c)*s) for p in Q];B=[tuple(c+(np.array(p)-c)*(.86,.6,.25)[k]) for p in Q];y1=(2.1,2.7,2.95)[k]
        for j in range(len(A)): a,b,d,e=A[j],A[(j+1)%len(A)],B[(j+1)%len(A)],B[j];quad('steel',(a[0],H+y*lift,a[1]),(b[0],H+y*lift,b[1]),(d[0],H+y1*lift,d[1]),(e[0],H+y1*lift,e[1]),tint=rt)
    poly('steel',orient([tuple(c+(np.array(p)-c)*.25) for p in Q]),H+2.95*lift,True,rt)
    u=np.array(P[len(P)//3])-c;u/=np.linalg.norm(u);v=np.array([-u[1],u[0]])
    for s in range(-3,4):
        g=c+v*s*7
        if inside(P,g+u*8) and inside(P,g-u*8): box('carglass',g[0],H+2.45*lift,g[1],3.0,.5,16,ry=math.atan2(u[0],u[1]),tint=(.05,.10,.14))
    wcol(P,H+2)
from shapely.geometry import Polygon as SPoly
def ring_(P,step,r=3.):
    g=SPoly(P).buffer(-r).buffer(r,quad_segs=10)
    if g.geom_type!='Polygon': g=max(g.geoms,key=lambda q:q.area)
    e=g.exterior;n=max(12,int(e.length/step));q=np.array([e.interpolate(k/n,normalized=True).coords[0] for k in range(n)]);q=np.array(orient([tuple(p) for p in q]));t=np.roll(q,-1,0)-np.roll(q,1,0);nr=np.stack([t[:,1],-t[:,0]],1);nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9
    if ((q-q.mean(0))*nr).sum()<0: nr=-nr
    return q,nr,e.length
def glassb(i,H,lean=1.35,ex=78.,ez=2316.,near=True):
    """павильон как на фото: наклонное стекло наружу, стальной пояс, ребристая кровля"""
    P=orient([tuple(p) for p in BD[i][1]]);q,nr,L=ring_(P,2.4);n=len(q);c=q.mean(0)
    d=np.hypot(q[:,0]-ex,q[:,1]-ez);h=H*(1-(.24*np.exp(-((d-36)/13)**2) if near else 0));u=np.arange(n+1)*L/n
    def strip(mat,A,B,tint,uv=True,flip=False):
        for j in range(n):
            k=(j+1)%n;a,b,e,f=A[j],A[k],B[k],B[j];nn=np.cross(b-a,f-a);o=np.array([nr[j][0],.0,nr[j][1]])+(np.array([0,1.2,0]) if B[j][1]-A[j][1]<np.linalg.norm((B[j]-A[j])[[0,2]]) else 0)
            sw=nn@o<0;w=lambda p,t:(t,p[1]);la=float(np.linalg.norm(f-a));Q=[a,b,e,f];V=[(u[j],a[1],0),(u[j+1],b[1],0),(u[j+1],e[1],0),(u[j],f[1],0)] if B[j][1]-A[j][1]>.6*la else [(u[j],0,0),(u[j+1],0,0),(u[j+1],la,0),(u[j],la,0)]
            if sw: Q=[b,a,f,e];V=[V[1],V[0],V[3],V[2]]
            quad(mat,*Q,tint=tint,uv=[v[:2] for v in V])
    at=lambda o,y:np.stack([q[:,0]+nr[:,0]*o,np.broadcast_to(y,(n,)),q[:,1]+nr[:,1]*o],1)
    sc=lambda k,y:np.stack([c[0]+(q[:,0]+nr[:,0]*(lean+.5)-c[0])*k,np.broadcast_to(y,(n,)),c[1]+(q[:,1]+nr[:,1]*(lean+.5)-c[1])*k],1)
    strip('fac_shop' if 0 else 'conc2',at(.12,0.),at(.12,.55),(.42,.43,.44));strip('conc2',at(.12,.55),at(-.5,.55),(.5,.5,.5))
    strip('fac_exg',at(-.35,.5),at(lean,h),(1,1,1))
    strip('steel',at(lean,h),at(lean+.45,h+.15),(.55,.58,.60));strip('steel',at(lean+.45,h+.15),at(lean+.5,h+1.0),(.60,.63,.66))
    R_=[(1,1.0),(.88,2.1),(.70,3.0),(.45,3.7),(.18,4.0)]
    for (a,ya),(b,yb) in zip(R_,R_[1:]): strip('fac_exr',sc(a,h+ya),sc(b,h+yb),(.62,.65,.67))
    poly('steel',orient([(p[0],p[2]) for p in sc(.18,0)]),float(h.mean())+4.0,True,(.5,.53,.55));wcol(P,H+2);return q,h
def canopy(A,B,ex,ez):
    """навес главного входа: решётка балок между двумя павильонами"""
    (qa,ha),(qb,hb)=A,B;z0,z1=ez+33.6,ez+60.;Y=lambda z:7.5+.7*math.sin((z-z0)/(z1-z0)*2.4)
    def lim(q,z,s): k=np.abs(q[:,1]-z)<2.6;k&=np.abs(q[:,0]-ex-2)<24;return (q[k,0].max() if s<0 else q[k,0].min()) if k.any() else None
    Z=np.arange(z0,z1,1.15);E=[]
    for z in Z:
        a,b=lim(qa,z,-1),lim(qb,z,1);a=ex-9.5 if a is None else a-1;b=ex+13.5 if b is None else b+1
        if b-a<4 or b-a>40: continue
        E.append((a,b,z));box('steel',(a+b)/2,Y(z)-.13,z,b-a,.26,.16,tint=(.30,.33,.35));box('plain',(a+b)/2,Y(z)+.14,z,b-a,.05,.62,tint=(.42,.46,.49),rx=.35)
    for x in(ex-5.8,ex+2.4,ex+10.6): tube('steel',[(x,Y(z)-.32,z) for a,b,z in E if a<x<b],.12,5,(.26,.29,.31))
    a,b,z=E[-1];tube('steel',[(a+(b-a)*t,Y(z)+.05,z+.5+1.4*math.sin(t*math.pi)) for t in np.linspace(0,1,13)],.17,6,(.62,.65,.68))
    for t0,t1 in zip(np.linspace(0,1,13),np.linspace(0,1,13)[1:]): quad('plain',(a+(b-a)*t0,Y(z)+.06,z),(a+(b-a)*t1,Y(z)+.06,z),(a+(b-a)*t1,Y(z)+.06,z+.5+1.4*math.sin(t1*math.pi)),(a+(b-a)*t0,Y(z)+.06,z+.5+1.4*math.sin(t0*math.pi)),tint=(.5,.54,.57),two=True)
    for k in(2,9,16):
        if k<len(E):
            a,b,z=E[k]
            for x in(ex-5.8,ex+10.6): 
                if a+.6<x<b-.6: cyl('steel',(x,0,z),(x,Y(z)-.3,z),.13,.11,8,(.42,.45,.47));solid(x,z,.15,.15,0,7);[tube('steel',[(x,Y(z)-1.7,z),(x+s*1.5,Y(z)-.35,z)],.06,4,(.42,.45,.47)) for s in(-1,1)]
def mast(x,z,s):
    """наклонный фонарь с двумя прожекторами"""
    tube('steel',[(x,0,z),(x+.05*s,2.4,z),(x+.28*s,4.6,z),(x+.75*s,6.4,z),(x+1.5*s,7.0,z)],.085,6,(.22,.24,.26));solid(x,z,.12,.12,0,4)
    for t,y in((1.6,6.95),(.75,6.0)): cyl('steel',(x+t*s,y,z),(x+(t+.55)*s,y-.32,z+.25),.17,.21,8,(.30,.33,.35))
def expo():
    ex,ez=E0;area('expo')
    PV={i:glassb(i,h_) for i,h_ in((63970,12.6),(63971,12.6),(64278,12.6),(63972,12.6),(27667,9.5),(27668,9.5),(27669,9.5))}
    fr=sorted([v for v in PV.values() if 2330<v[0][:,1].mean()<2380 and abs(v[0][:,0].mean()-ex)<50],key=lambda v:v[0][:,0].mean());print('у входа',[(round(v[0][:,0].mean()),round(v[0][:,1].mean())) for v in fr])
    if len(fr)==2: canopy(fr[0],fr[1],ex,ez)
    for x,z,s in((68,2384,1),(94,2384,-1),(64,2400,1),(97,2400,-1),(72,2366,1),(90,2366,-1)): mast(x,z,s)
    leafb(14549,15,(.20,.27,.32),'fac_adp',(.50,.53,.57),1.6);leafb(14545,7,(.16,.24,.30),'fac_adp');leafb(14548,7,(.16,.24,.30),'fac_adp');leafb(13961,12,(.10,.16,.18),'fac_kmg');leafb(14581,9,(.3,.3,.3),'fac_kmg')
    # отель волной
    hx,hz=sxz([-328,4395]);
    for k in range(9): t=k/8-.5;x,z=hx+18*t*t*4-6,hz+62*t;y=25+7*math.sin((t+.5)*2.6);b_=rect(x,z,13,8.2,0);wall('fac_adp',b_,0,y,(.34,.32,.28),14);box('carglass',x,y,z,19,.7,8.4,tint=(.06,.10,.15),rx=.10*math.cos((t+.5)*2.6));wcol(b_,30)
    # торговый центр: строится целиком в civic.py (mega)
    P=[tuple(p) for p in BD[21974][1]];q=np.array(P);sx=q[:,0].max();cz=q[:,1].mean();cone=[(sx+12,cz+8)]
    # игла в парке
    ox,oz=sxz([82,3975]);lathe('plain',[(6,0),(6,.5),(3.4,.6),(3.2,1.3),(1.5,1.6),(.95,14),(.05,44)],ox,0,oz,14,(.80,.82,.84));solid(ox,oz,3.2,3.2,0,30)
    sphere_(ex,ez)
    # площадь: часовые посты, прожекторы, палатки
    for s in(-1,1): 
        P_('btrp',ex+s*11,ez+52,.3*s+(math.pi if s>0 else 0),1,r=4);[P_('jersey',ex+s*(5.5+k*2.6),ez+58,0,1,r=1.3) for k in range(5)];sandbags(ex+s*8,ez+46,0,6,4,0)
        lamp_(ex+s*7,ez+44,7)
    boardb('nur',ex+7.8,3.2,ez+59.2,0,6.6,1.05);cyl('steel',(ex+5.2,0,ez+59),(ex+5.2,3.2,ez+59),.07,.07,6,(.4,.4,.42));cyl('steel',(ex+10.4,0,ez+59),(ex+10.4,3.2,ez+59),.07,.07,6,(.4,.4,.42))
    fire(ex-6.4,.02,ez+42,1.2,'barrel');barrel(ex-6.4,ez+42)
def lamp_(x,z,h): cyl('steel',(x,0,z),(x,h,z),.07,.05,6,(.4,.42,.44));box('emit',x,h-.1,z,.7,.12,.3,tint=(1.5,1.25,.8));light(x,h-.3,z,(1,.74,.40),240,.2,0,1.4);solid(x,z,.12,.12,0,h)
def rad(a): return 31+3.2*math.sin(3*a+.6)+1.4*math.sin(5*a)
def hgt(a): return 7.4+1.5*math.sin(2*a+1.1)
CU=np.array([-.13,.84,.53]);CU/=np.linalg.norm(CU);CT=math.radians(26.5);CR2=12.4
def dent_c(R): return math.cos(CT)*R+math.sqrt(CR2**2-(R*math.sin(CT))**2)   # центр вычитаемого шара по оси выреза
def globe(ex,cy,ez,R):
    """стеклянный шар: сверху к площади обращён вогнутый вырез, внизу шар открыт в зал"""
    C=np.array([ex,cy,ez]);U=CU;A=np.cross(U,[0,0,1.]);A/=np.linalg.norm(A);B_=np.cross(U,A);D=dent_c(R);n2=72;yb=9.6
    def pt(th,az,r): return C+r*(math.cos(th)*U+math.sin(th)*(math.cos(az)*A+math.sin(az)*B_))
    def low(p,r):
        if p[1]>=yb: return p
        v=p-C;k=math.sqrt(max(.01,r*r-(yb-cy)**2))/max(1e-6,math.hypot(v[0],v[2]));return np.array([C[0]+v[0]*k,yb,C[2]+v[2]*k])
    TH=np.concatenate([np.linspace(CT,.62,4)[:-1],np.linspace(.62,math.pi,34)]);az=np.arange(n2+1)/n2*2*math.pi
    for r,mat,tint,sg in((R,'fac_exs',(1,1,1),1),(R-.5,'plain',(.030,.055,.065),-1)):
        V=[];N=[];T=[]
        for t in TH:
            for a in az: p0=pt(t,a,r);V.append(low(p0,r));N.append((V[-1]-C)/r*sg)
        raw_=np.array([[pt(t,a,r)[1] for a in az] for t in TH])
        for i in range(len(TH)-1):
            for j in range(n2):
                a,b,c,d=i*(n2+1)+j,i*(n2+1)+j+1,(i+1)*(n2+1)+j+1,(i+1)*(n2+1)+j
                if max(raw_[i,j],raw_[i,j+1],raw_[i+1,j],raw_[i+1,j+1])<yb: continue
                T+=[(a,b,c),(a,c,d)]
        V=np.array(V);N=np.array(N);T=np.array(T);nn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);f=(nn*N[T].mean(1)).sum(1)<0;T[f]=T[f][:,::-1];T=T[np.linalg.norm(nn,axis=1)>1e-5];raw(mat,V,N,np.zeros((len(V),2)),T,tint)
    # вогнутая чаша выреза: снаружи ребристое стекло, изнутри тёмная обшивка
    ph=math.asin(R*math.sin(CT)/CR2);C2=C+U*D
    def bw(f,a,r): t=ph*f;return C2+r*(-math.cos(t)*U+math.sin(t)*(math.cos(a)*A+math.sin(a)*B_))
    F=np.linspace(0,1,9)
    for r,mat,tint,sg in((CR2,'fac_exs',(1.5,1.55,1.6),-1),(CR2+.45,'plain',(.030,.055,.065),1)):
        V=[];N=[];T=[]
        for f in F:
            for a in az: V.append(bw(f,a,r));N.append((V[-1]-C2)/r*sg)
        for i in range(len(F)-1):
            for j in range(n2): a,b,c,d=i*(n2+1)+j,i*(n2+1)+j+1,(i+1)*(n2+1)+j+1,(i+1)*(n2+1)+j;T+=[(a,b,c),(a,c,d)]
        V=np.array(V);N=np.array(N);T=np.array(T);nn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);f=(nn*N[T].mean(1)).sum(1)<0;T[f]=T[f][:,::-1];T=T[np.linalg.norm(nn,axis=1)>1e-5];raw(mat,V,N,np.ones((len(V),2)),T,tint)
    tube('steel',[tuple(pt(CT,a,R+.06)) for a in az[:-1]],.24,6,(.62,.66,.69),closed=True)
    for f in(.35,.7): tube('steel',[tuple(bw(f,a,CR2-.08)) for a in az[:-1:2]],.09,4,(.55,.60,.63),closed=True)
    for a in az[:-1:4]: tube('steel',[tuple(bw(f,a,CR2-.08)) for f in(.35,.6,.85,1)],.08,4,(.55,.60,.63))
    # ветряк в чаше: на нём держится свет убежища
    b=bw(0,0,CR2);h=b+np.array([0,5.2,1.2]);cyl('plain',tuple(b),tuple(h),.26,.16,8,(.75,.78,.80));sphere('plain',*h,.42,8,6,tint=(.80,.82,.84))
    for k in range(3):
        a=k*2.0944+.5;e=h+np.array([math.cos(a)*3.5,math.sin(a)*3.5,.55]);p=np.array([-math.sin(a),math.cos(a),0]);g=h+np.array([math.cos(a)*.9,math.sin(a)*.9,.5]);quad('plain',tuple(g-p*.34),tuple(e-p*.10),tuple(e+p*.10),tuple(g+p*.30),tint=(.82,.84,.86),two=True)
    # стальная сетка изнутри зала
    for t in np.linspace(.62,2.62,9): tube('steel',[tuple(low(pt(t,a,R-.7),R-.7)) for a in az[:-1:2]],.12,4,(.42,.46,.48),closed=True) if t<2.2 else None
    for a in az[:-1:6]: 
        L=[pt(t,a,R-.7) for t in np.linspace(CT+.05,math.pi-.05,16)];L=[tuple(p) for p in L if p[1]>yb+.3]
        if len(L)>2: tube('steel',L,.12,4,(.42,.46,.48))
def bags(x,z,ry,n,k,y=.12):   # стенка из мешков с песком: n в длину, k в высоту
    c,s_=math.cos(ry),math.sin(ry)
    for w in range(k):
        for i in range(n): a=(i-(n-1)/2+(.25 if w%2 else -.25))*.62;box('cloth',x+a*c,y+w*.21,z-a*s_,.66,.23,.40,ry=ry+rr(-.07,.07),tint=tuple(v*rr(.82,1.1) for v in(.42,.36,.26)),bev=.07)
    solid(x,z,n*.31+.1,.24,y,y+k*.21,ry)
def lock_(ex,ez,y):
    """входы в шар: двое ворот, между ними шлюз из контейнеров, пост, прожектор"""
    HZ_=lambda x,z,w,ry,yy:[box('plain',x+(i+.5-w/.25/2)*.25*math.cos(ry),yy,z-(i+.5-w/.25/2)*.25*math.sin(ry),.25,.14,.012,ry=ry,tint=(.62,.44,.05) if i%2 else(.03,.03,.03)) for i in range(int(w/.25))]
    for s in(1,-1):
        Z=lambda r:ez+s*r;fr=0 if s>0 else math.pi
        for q in(-1,1):     # стены шлюза: морские контейнеры
            x=ex+q*3.05;t=((.33,.15,.09),(.12,.22,.27))[(q+s)//2%2];box('metal',x,y,Z(27.0),2.3,2.65,6.0,tint=t,sub=.6);solid(x,Z(27.0),1.15,3.0,0,3.0)
            for k in range(19): box('metal',x-q*1.16,y+.12,Z(24.1)+s*(k*.32),.05,2.42,.13,tint=tuple(v*.86 for v in t))
            for k in range(3): box('metal',ex+q*4.9,y,Z(29.1-.0*k),1.5,3.4-.0*k,.08,tint=(.26,.22,.17)) if k==0 else None
            solid(ex+q*4.9,Z(29.1),.8,.2,0,3.2)
        box('metal',ex,2.92,Z(27.0),4.4,.08,6.2,tint=(.22,.23,.23));box('metal',ex,2.90,Z(27.0),4.3,.02,6.1,tint=(.20,.21,.21))
        for r,id,sd in((29.7,'lk1',1),(24.0,'lk2',-1)):      # ворота: рама, рельс, створка отодвинута
            for q in(-1,1): box('steel',ex+q*1.72,y,Z(r),.24,2.95,.34,tint=(.17,.18,.18));solid(ex+q*1.72,Z(r),.13,.2,0,3)
            box('steel',ex,y+2.75,Z(r),3.7,.34,.36,tint=(.17,.18,.18));box('steel',ex+sd*1.2,y+2.62,Z(r-.27 if r<26 else r+.27),6.0,.09,.09,tint=(.34,.33,.30));HZ_(ex,Z(r)+s*(.19 if r>26 else -.19),3.4,0,y+2.84)
            X=ex+sd*2.75;zz=Z(r+.27 if r>26 else r-.27);box('metal',X,y+.05,zz,2.4,2.62,.14,tint=(.19,.22,.21));solid(X,zz,1.2,.09,0,2.8)
            for h in(.45,1.35,2.2): box('steel',X,y+h,zz,2.36,.12,.22,tint=(.13,.14,.14))
            for h in(.05,2.5): HZ_(X,zz+s*(.09 if r>26 else -.09),2.25,0,y+h)
            boardb(id,ex,3.62,Z(r)+s*(.26 if r>26 else -.26),fr if r>26 else fr+math.pi,3.6)
            lx=ex-1.72;cyl('steel',(lx,y+3.1,Z(r)),(lx,y+3.2,Z(r)),.13,.13,10,(.15,.15,.15));sphere('emit',lx,y+3.28,Z(r),.10,8,6,tint=(2.0,.16,.06));light(lx,y+3.2,Z(r+(.7 if r>26 else -.7)),(1,.13,.05),26,.25,0,.8)
        # в шлюзе: душ для снега, щётки, бак, лавка, комбинезоны
        for z_ in(25.6,26.6,27.6): tube('steel',[(ex-1.8,.2,Z(z_)),(ex-1.8,2.6,Z(z_)),(ex+1.8,2.6,Z(z_)),(ex+1.8,.2,Z(z_))],.035,6,(.40,.40,.38));[cyl('steel',(ex+q,2.6,Z(z_)),(ex+q,2.48,Z(z_)),.02,.05,7,(.5,.5,.48)) for q in(-1,0,1)]
        cyl('plain',(ex-1.55,y,Z(28.7)),(ex-1.55,y+.9,Z(28.7)),.30,.30,16,(.10,.24,.40));solid(ex-1.55,Z(28.7),.28,.28,0,1.0);tube('wood',[(ex-1.35,y+.3,Z(28.5)),(ex-1.62,y+1.5,Z(28.9))],.018,5,(.5,.38,.24))
        for k,z_ in enumerate((25.1,25.7,28.2)): box('cloth',ex+1.78,y+.75,Z(z_),.16,1.15,.44,tint=((.38,.33,.12),(.16,.19,.17),(.30,.30,.28))[k],bev=.05);box('steel',ex+1.80,y+2.0,Z(z_),.08,.04,.04,tint=(.5,.5,.5))
        box('emit',ex,2.84,Z(26.8),.9,.05,.14,tint=(1.0,1.15,1.1));light(ex,2.55,Z(26.8),(.80,.95,.90),44,.2,0,.7)
        for z_ in(24.9,26.9,28.6): box('cloth',ex,y+.002,Z(z_),3.2,.014,.9,ry=rr(-.05,.05),tint=(.16,.145,.12))
        # изнутри: пост у вторых ворот
        px=ex+s*5.0;bags(px,Z(20.4),0,6,5);bags(px+s*1.75,Z(21.5),math.pi/2,4,5);box('wood',px,y+.74,Z(21.6),1.5,.06,.7,tint=(.42,.32,.22));[box('wood',px+a,y,Z(21.6),.07,.74,.6,tint=(.36,.27,.19)) for a in(-.65,.65)];solid(px,Z(21.6),.75,.35,0,.95)
        box('plain',px-.35,y+.80,Z(21.6),.34,.20,.24,tint=(.10,.12,.10));cyl('steel',(px+.35,y+.80,Z(21.65)),(px+.35,y+1.12,Z(21.65)),.03,.03,8,(.3,.3,.3));cyl('emit',(px+.35,y+1.05,Z(21.65)),(px+.35,y+1.13,Z(21.65)),.10,.05,10,(1.5,.95,.5));light(px+.35,y+1.3,Z(21.3),(1,.72,.42),34,.2,0,.7)
        boardb('insp' if s>0 else'noc',ex-s*3.05,2.15,Z(23.86),fr+math.pi,1.9)
        # прожектор на треноге смотрит на ворота
        qx=ex-s*4.2;[tube('steel',[(qx,1.9,Z(19.6)),(qx+.55*math.cos(t),y,Z(19.6)+.55*math.sin(t))],.022,5,(.25,.26,.26)) for t in(0,2.1,4.2)];cyl('steel',(qx,2.0,Z(19.5)),(qx+s*.12,1.97,Z(19.85)),.20,.26,14,(.16,.17,.17));cyl('emit',(qx+s*.12,1.97,Z(19.85)),(qx+s*.125,1.97,Z(19.87)),.23,.23,14,(1.9,1.7,1.35));light(qx+s*.4,2.0,Z(21.2),(1,.90,.72),95,.2,0,.9);solid(qx,Z(19.6),.4,.4,0,2)
        # снаружи: мешки, ежи, колючка
        for q in(-1,1):
            bags(ex+q*6.4,Z(34.2),q*.25,7,4,0.);X=ex+q*5.2
            for k in range(3): hx,hz=ex+q*(9.5+k*2.6),Z(36.5+k*.5);[tube('rust',[(hx-.75*math.cos(t),.02,hz-.75*math.sin(t)),(hx+.75*math.cos(t),1.25,hz+.75*math.sin(t))],.06,5,(.24,.17,.12)) for t in(0,2.09,4.19)];solid(hx,hz,.6,.6,0,1.2)
            tube('steel',[(ex+q*(8.2+k*.09),.38+.30*math.sin(k*1.1),Z(35.6)+.30*math.cos(k*1.1)) for k in range(80)],.010,3,(.35,.33,.31))
def bunkrow(x,z,ry,n,y):
    c,s=math.cos(ry),math.sin(ry);R=lambda a,b:(x+a*c+b*s,z-a*s+b*c)
    for i in range(n):
        for k in(-1,1):       # изголовьями друг к другу
            b=k*1.06;a=(i-(n-1)/2)*1.55
            for h in(.42,1.42): p=R(a,b);box('steel',p[0],y+h,p[1],.86,.05,1.92,ry=ry,tint=(.25,.27,.27));box('cloth',p[0],y+h+.05,p[1],.82,.13,1.86,ry=ry,tint=RN.choice(((.24,.25,.19),(.19,.22,.27),(.30,.22,.16),(.28,.27,.24))),bev=.04);q=R(a,b-k*.72);box('cloth',q[0],y+h+.17,q[1],.5,.10,.32,ry=ry+rr(-.1,.1),tint=(.50,.48,.42),bev=.03);w=R(a+rr(-.05,.05),b+k*.25);RN.random()<.7 and box('cloth',w[0],y+h+.17,w[1],.80,.10,1.15,ry=ry+rr(-.05,.05),tint=RN.choice(((.30,.13,.11),(.17,.24,.20),(.36,.32,.24),(.16,.19,.27))),bev=.045)
            for u in(-.42,.42):
                for v in(-.94,.94): p=R(a+u,b+v);box('steel',p[0],y,p[1],.045,2.1,.045,ry=ry,tint=(.25,.27,.27))
            p=R(a,b);solid(p[0],p[1],.45,.98,0,2.1,ry)
            if (i+k)%2: p=R(a-.45,b);box('cloth',p[0],y+.60,p[1],.02,1.5,1.85,ry=ry,tint=RN.choice(((.33,.31,.26),(.22,.25,.27),(.35,.24,.17))))
            p=R(a+.70,b+k*.55);box('wood',p[0],y,p[1],.42,.40,.36,ry=ry+rr(-.2,.2),tint=(.42,.32,.22));cyl('metal',(p[0],y+.40,p[1]),(p[0],y+.50,p[1]),.045,.045,8,RN.choice(((.5,.12,.08),(.5,.5,.46),(.14,.24,.36))))
def life_(ex,ez,y):
    P=lambda a,r:(ex+r*math.cos(a),ez+r*math.sin(a))
    for a in(2.36,-2.36): x,z=P(a,16.6);bunkrow(x,z,-a+math.pi/2,4,y)
    # вода: кубовые баки в решётке, бочки, кран
    x0,z0=P(.62,18.6);t=-.62+math.pi/2;boardb('wat',*(lambda q:(q[0],2.75,q[1]))(P(.62,20.2)),-.62-math.pi/2,2.6)
    for i in(-1,0,1):
        x,z=x0+i*1.35*math.cos(t),z0-i*1.35*math.sin(t);box('plain',x,y+.16,z,1.05,1.0,1.05,ry=t,tint=(.55,.60,.60),bev=.04);box('plain',x,y+.16,z,1.06,.35+.2*(i+1),1.06,ry=t,tint=(.22,.33,.38),bev=.04);box('wood',x,y,z,1.2,.14,1.2,ry=t,tint=(.40,.31,.22));solid(x,z,.6,.6,0,1.3,t)
        for h in(.4,.75,1.10): box('steel',x,y+h,z,1.12,.03,1.12,ry=t,tint=(.42,.43,.43),skip='y+y-')
    for i in range(5): x,z=P(.98+i*.052,17.4+(i%2)*.6);cyl('metal',(x,y,z),(x,y+.88,z),.29,.29,14,((.10,.22,.34),(.34,.20,.10),(.13,.24,.18))[i%3]);solid(x,z,.27,.27,0,1)
    # печки-буржуйки из бочек с трубами: у них сидят и сушат обувь
    for a,r in((1.30,12.4),(-1.72,12.2),(3.02,12.6)):
        x,z=P(a,r);cyl('rust',(x,y+.14,z),(x,y+.98,z),.34,.34,16,(.36,.26,.21));box('steel',x,y,z,.6,.14,.6,tint=(.2,.2,.2));tube('rust',[(x,y+.98,z),(x,6.2,z),(x+1.2*math.cos(a),7.4,z+1.2*math.sin(a))],.075,7,(.28,.23,.20));q=P(a,r-.345);box('emit',q[0],y+.36,q[1],.24,.17,.03,ry=-a-math.pi/2,tint=(2.0,.75,.18));q=P(a,r-.9);light(q[0],y+.6,q[1],(1,.46,.15),62,.25,0,1.);solid(x,z,.34,.34,0,1.1)
        for k in(-1,0,1): q=P(a+k*.13,r-1.75);k and crate(q[0],q[1],.42,rr(0,3),y)
        cyl('steel',(x,y+.98,z),(x,y+1.18,z),.15,.13,12,(.12,.12,.12))
    # мастерская: верстак, генератор с бочкой солярки, провода
    x,z=P(-1.02,13.6);t=1.02+math.pi/2;c,s=math.cos(t),math.sin(t);R=lambda a,b:(x+a*c+b*s,z-a*s+b*c);box('wood',x,y+.82,z,3.0,.09,.85,ry=t,tint=(.38,.29,.20));solid(x,z,1.5,.43,0,1,t)
    for u in(-1.35,0,1.35): p=R(u,0);box('steel',p[0],y,p[1],.08,.82,.7,ry=t,tint=(.24,.25,.25))
    for k in range(9): p=R(rr(-1.35,1.35),rr(-.28,.28));box(('steel','plain','metal')[k%3],p[0],y+.91,p[1],rr(.10,.32),rr(.04,.18),rr(.08,.22),ry=rr(0,3),tint=RN.choice(((.30,.30,.30),(.36,.14,.08),(.12,.20,.28),(.40,.36,.20))))
    p=R(2.6,.1);box('plain',p[0],y+.12,p[1],1.15,.72,.66,ry=t,tint=(.34,.26,.06),bev=.03);box('dark',p[0],y+.84,p[1],.7,.12,.4,ry=t,tint=(.05,.05,.05));solid(p[0],p[1],.6,.35,0,1,t);tube('dark',[(p[0],y+.2,p[1]),(p[0]-.9,y+.02,p[1]+.8),(ex+3,y+.02,ez-6.5),(ex+1,y+.02,ez-5)],.02,4,(.03,.03,.03));p=R(3.5,.1);cyl('metal',(p[0],y,p[1]),(p[0],y+.88,p[1]),.29,.29,14,(.30,.10,.07));solid(p[0],p[1],.28,.28,0,1)
    # оружейная клетка: сетка, стойка, ящики
    x,z=P(-.10,14.2);t=.10+math.pi/2;c,s=math.cos(t),math.sin(t);R2=lambda a,b:(x+a*c+b*s,z-a*s+b*c);solid(x,z,1.45,1.0,0,2.3,t);boardb('arms',*(lambda q:(q[0],2.62,q[1]))(R2(0,-1.02)),t+math.pi,2.5)
    for u in np.linspace(-1.4,1.4,15):
        for b in(-1,1): p=R2(u,b);cyl('steel',(p[0],y,p[1]),(p[0],y+2.2,p[1]),.014,.014,4,(.38,.38,.36),caps=False)
    for h in(.05,1.1,2.2): p=R2(0,0);box('steel',p[0],y+h,p[1],2.84,.04,2.04,ry=t,tint=(.30,.30,.29),skip='y+y-')
    for u in(-1.0,-.7,-.4): p=R2(u,.55);q=R2(u,.80);tube('dark',[(p[0],y+.05,p[1]),(q[0],y+1.12,q[1])],.022,5,(.06,.055,.05));q2=R2(u,.60);box('wood',q2[0],y+.08,q2[1],.05,.34,.09,ry=t,tint=(.30,.19,.11))
    for u,k in((.35,0),(1.0,0),(.6,1)): p=R2(u,.45);box('wood',p[0],y+k*.34,p[1],.60,.32,.42,ry=t+rr(-.06,.06),tint=(.24,.27,.18))
    # карантин за плёнкой: койка, капельница, ведро
    x,z=P(math.pi-.42,17.2);boardb('karan',x,2.55,z-2.12,math.pi,2.3)
    for u,w,q in((-1.5,0,1),(1.5,0,1),(0,-2,0)):
        L=[(x+u,y,z-2),(x+u,y,z+2),(x+u,2.3,z+2),(x+u,2.3,z-2)] if q else[(x-1.5,y,z+w),(x+1.5,y,z+w),(x+1.5,2.3,z+w),(x-1.5,2.3,z+w)];quad('pane',*L,tint=(.46,.50,.50),two=True);solid(x+u,z+w,.06 if q else 1.5,2.0 if q else .06,0,2.3)
    for u in(-1.5,1.5):
        for v_ in(-2,2): box('steel',x+u,y,z+v_,.05,2.3,.05,tint=(.4,.41,.41))
    box('steel',x,y+.45,z-.6,.86,.06,1.95,tint=(.55,.57,.58));box('cloth',x,y+.51,z-.6,.82,.12,1.9,tint=(.50,.53,.52),bev=.04);solid(x,z-.6,.43,.98,0,.7);cyl('steel',(x+.66,y,z-1.2),(x+.66,1.95,z-1.2),.014,.014,5,(.6,.6,.6));box('plain',x+.62,1.62,z-1.2,.10,.20,.04,tint=(.62,.64,.60))
    # перегородки: где кончается жильё и начинается общий двор
    for a,w in((1.95,4.2),(-1.98,4.2),(2.80,3.2)): x,z=P(a,20.6);t=-a+math.pi/2;box('metal',x,y,z,w,2.3,.07,ry=t,tint=(.27,.25,.21));solid(x,z,w/2,.08,0,2.4,t);[box('steel',x+u*math.cos(t),y,z-u*math.sin(t),.08,2.5,.14,ry=t,tint=(.18,.19,.19)) for u in(-w/2,0,w/2)]
    # ведра под капелью, лужи, мусор по углам
    for _ in range(9): a,r=rr(0,6.28),rr(9.5,23);x,z=P(a,r);cyl('metal',(x,y,z),(x,y+.28,z),.12,.16,12,(.42,.44,.44))
def sphere_(ex,ez):
    y=.12;R=25.;cy=R+5.0;seg=60;DO=(math.pi/2,-math.pi/2);n=48
    slab('terrazzo',ex-36,ez-36,ex+36,ez+36,y,.3,(.95,.97,.98),sub=3) if 0 else None
    # пол зала кольцами
    for r0,r1 in((0,6),(6,12),(12,18),(18,24),(24,None)):
        for i in range(n):
            a,b=i/n*6.2832,(i+1)/n*6.2832;A=lambda r,t:(ex+(r if r is not None else rad(t))*math.cos(t),y,ez+(r if r is not None else rad(t))*math.sin(t));q=[A(r0,b),A(r1,b),A(r1,a),A(r0,a)]
            if r0==0: q=[(ex,y,ez),A(r1,b),A(r1,(a+b)/2),A(r1,a)]
            nn=np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0]);g_=(.40 if 6<=r0<18 else .52)*rr(.82,1.08);quad('terrazzo',*(q if nn[1]>0 else q[::-1]),tint=(g_*.86,g_*.92,g_))
    solid(ex,ez,22,22,-.6,y);solid(ex,ez,22,22,-.6,y,math.pi/4);solid(ex,ez,31,13,-.6,y);solid(ex,ez,13,31,-.6,y)
    isdoor=lambda a:any(abs((a-d+math.pi)%(2*math.pi)-math.pi)<.105 for d in DO)
    # волнистая стеклянная юбка: рамы, стекло, крыша к шару
    for i in range(seg):
        a,b=i/seg*2*math.pi,(i+1)/seg*2*math.pi;m=(a+b)/2;ra,rb=rad(a),rad(b);ha,hb=hgt(a),hgt(b);T=lambda r,t,h:(ex+r*math.cos(t),h,ez+r*math.sin(t));d=isdoor(m);k=.90
        rows=[(0,.34),(.34,.67),(.67,1)]
        for u,v in rows:
            if d and u==0: continue
            L=lambda t,r,h,w:T(r*(1-(1-k)*w),t,y+h*w);q=[L(a,ra,ha,u),L(b,rb,hb,u),L(b,rb,hb,v),L(a,ra,ha,v)]
            br=RN.random();mat='pane' if br>.12 else None
            if mat: quad('pane',*q,tint=(.30,.26,.16),two=True)
            else: M_=[tuple(np.array(p)) for p in q];quad('metal',*M_,tint=(.42,.44,.46),two=True)
        dr_=any(abs((a-d_+math.pi)%(2*math.pi)-math.pi)<.02 for d_ in DO);tube('steel',([T(ra*.955,a,y+ha*.52),T(ra*k,a,y+ha)] if dr_ else [T(ra,a,y),T(ra*.95,a,y+ha*.5),T(ra*k,a,y+ha)]),.09,4,(.30,.33,.35))
        if not d:   # стекло заложено изнутри листами, досками и мешками; наверху оставлены щели
            c_=T((ra+rb)/2-.62,m,0);W_=(ra+rb)/2*2*math.pi/seg;hh=rr(2.6,3.5);kn=RN.random()
            if kn<.62: [box('metal',c_[0]+math.sin(m)*q_*W_/2*.98,y,c_[2]-math.cos(m)*q_*W_/2*.98,W_/2,hh+rr(-.25,.2),.05,ry=-m+math.pi/2,rz=rr(-.02,.02),tint=RN.choice(((.30,.20,.13),(.24,.26,.26),(.34,.27,.17),(.17,.22,.24)))) for q_ in(-.5,.5)]
            elif kn<.90: [box('wood',c_[0]+rr(-.04,.04),y+.15+q_*.42,c_[2],W_*1.02,.30,.05,ry=-m+math.pi/2,rz=rr(-.05,.05),tint=(.42*rr(.7,1.1),.32,.22)) for q_ in range(int(hh/.42))]
            else: [box('cloth',T((ra+rb)/2-.8,m+(q_-.5+.5*(w_%2))*.036,0)[0],y+w_*.24,T((ra+rb)/2-.8,m+(q_-.5+.5*(w_%2))*.036,0)[2],.98,.25,.46,ry=-m+math.pi/2+rr(-.05,.05),tint=(.40*rr(.8,1.1),.35,.25),bev=.07) for w_ in range(8) for q_ in(-1,0,1)]
            if i%2==0: tube('rust',[T(ra-5.2,a,y),T(ra*.955,a,y+ha*.46)],.07,6,(.30,.20,.14))
        for w in(.34,.67,1): tube('steel',[T(ra*(1-(1-k)*w),a,y+ha*w),T(rb*(1-(1-k)*w),b,y+hb*w)],.07,4,(.30,.33,.35))
        # крыша
        r2=12.5;q=[T(ra*k+.9,a,y+ha+.1),T(rb*k+.9,b,y+hb+.1),T(r2,b,9.6),T(r2,a,9.6)];nn=np.cross(np.array(q[1])-q[0],np.array(q[3])-q[0]);q=q if nn[1]>0 else[q[1],q[0],q[3],q[2]];quad('plain',*q,tint=(.62,.65,.67));q2=[(p[0],p[1]-.16,p[2]) for p in(q[1],q[0],q[3],q[2])]
        for f0,f1 in((0,.5),(.5,1)):
            q3=[tuple(np.array(q2[0])*(1-f0)+np.array(q2[3])*f0),tuple(np.array(q2[1])*(1-f0)+np.array(q2[2])*f0),tuple(np.array(q2[1])*(1-f1)+np.array(q2[2])*f1),tuple(np.array(q2[0])*(1-f1)+np.array(q2[3])*f1)];quad('plasterw',*q3,tint=tuple(v*rr(.86,1.05) for v in(.40,.40,.37)))
        if not d: x,z=ex+(ra+rb)/2*math.cos(m),ez+(ra+rb)/2*math.sin(m);solid(x,z,.35,(ra+rb)/2*math.pi/seg+.3,0,7,-m)
    for dd in DO:
        for s in(-1,1): a=dd+s*.115;x,z=ex+rad(a)*math.cos(a),ez+rad(a)*math.sin(a);box('plain',x,0,z,.6,3.4,.6,tint=(.75,.78,.8))
    # шар: тёмное стекло с окнами, где горит свет; снизу открыт в зал
    globe(ex,cy,ez,R)
    # этажи внутри шара: галереи с огоньками, между ними пустота до самого верха
    for f,h in enumerate((14,20,26,32,38,44)):
        ro=math.sqrt(max(4,R*R-(h-cy)**2))-.9;ri=min(ro-3.4,9.5+(f%2)*1.4);N=40
        for i in range(N):
            a,b=i/N*6.2832,(i+1)/N*6.2832;T=lambda r,t,yy:(ex+r*math.cos(t),yy,ez+r*math.sin(t))
            if min(np.linalg.norm(np.array(T(r_,(a+b)/2,h+1))-(np.array([ex,cy,ez])+CU*dent_c(R))) for r_ in(ri,(ri+ro)/2,ro))<CR2+1.2: continue
            quad('plasterw',T(ri,a,h-.35),T(ro,a,h-.35),T(ro,b,h-.35),T(ri,b,h-.35),tint=(.55,.55,.52));quad('plain',T(ri,b,h-.35),T(ri,b,h),T(ri,a,h),T(ri,a,h-.35),tint=(.6,.62,.6),two=True)
            if i%2==0: cyl('steel',T(ri,a,h),T(ri,a,h+1.0),.03,.03,4,(.6,.62,.64),caps=False)
            if RN.random()<.10: g=T(ri+.05,a,h-.45);sphere('emit',*g,.07,5,4,tint=(1.0,.62,.28))
            if f<3 and RN.random()<.4: g=T(ri+.9,a,h);box('plain',g[0],h,g[2],.8,.5,.5,ry=-a,tint=(.35,.28,.2));[cyl('cloth',(g[0]+rr(-.3,.3),h+.5,g[2]+rr(-.2,.2)),(g[0]+rr(-.6,.6),h+rr(.9,1.5),g[2]+rr(-.5,.5)),.06,.02,3,(.10,.34,.10),caps=False) for _ in range(4)]
        if h<44: tube('steel',[(ex+ri*math.cos(a),h+1.0,ez+ri*math.sin(a)) for a in np.linspace(0,6.2832,41)[:-1]],.04,4,(.75,.6,.35),closed=True)
        for a in np.arange(f*.5,6.28,1.57): light(ex+(ri+1)*math.cos(a),h-1.2,ez+(ri+1)*math.sin(a),(1,.66,.36),46 if f<2 else 26,.2,0,0)
    # огород под лампами в центре
    lathe('wood',[(5.2,y),(5.2,y+.8),(4.8,y+.8),(4.8,y+.6),(0,y+.6)],ex,0,ez,24,(.52,.42,.32));solid(ex,ez,4.6,4.6,0,y+.8);solid(ex,ez,4.6,4.6,0,y+.8,math.pi/4)
    for _ in range(170):
        a,r=rr(0,6.28),4.5*math.sqrt(rr(.02,1));x,z=ex+r*math.cos(a),ez+r*math.sin(a);h=rr(.3,1.1);c=RN.choice(((.12,.40,.10),(.20,.46,.12),(.08,.30,.12)))
        for q in range(3): b=q*2.09+a;cyl('cloth',(x,y+.6,z),(x+.22*math.cos(b),y+.6+h,z+.22*math.sin(b)),.05,.015,3,c,caps=False)
        if RN.random()<.2: sphere('plain',x,y+.6+h*.7,z,.07,5,4,(.75,.10,.05))
    cyl('steel',(ex,y+.6,ez),(ex,6.0,ez),.07,.07,8,(.30,.31,.31));[tube('steel',[(ex,5.98,ez),(ex+3.4*math.cos(q),5.95,ez+3.4*math.sin(q))],.035,5,(.30,.31,.31)) for q in(0,1.57,3.14,4.71)];cyl('plain',(ex+.9,y+.6,ez-.5),(ex+.9,y+1.7,ez-.5),.42,.42,14,(.10,.24,.38))
    for a in(0,1.57,3.14,4.71): x,z=ex+3.4*math.cos(a),ez+3.4*math.sin(a);cyl('dark',(x,6.0,z),(x,9.5,z),.02,.02,3);box('emit',x,5.9,z,1.6,.08,.4,ry=-a,tint=(1.0,.55,1.1));light(x,5.7,z,(.85,.50,.95),60,.2,0,.8)
    # уголки: медпункт (запад), столовая (восток), радио, спальные места
    def corner(a,r=22): return ex+r*math.cos(a),ez+r*math.sin(a),-a-math.pi/2
    W1=lambda a,r,ang:(ex+r*math.cos(a+ang),ez+r*math.sin(a+ang))
    mx,mz,mr=corner(math.pi,23);boardb('med',mx-2.6,3.0,mz,math.pi/2,4.2)
    for s in(-1,1): cyl('steel',(mx-2.6,0,mz+s*1.8),(mx-2.6,2.8,mz+s*1.8),.05,.05,5,(.5,.52,.54))
    for q in(-6.4,-3.6,3.6,6.4): box('plain',mx-1,y,mz+q,2.0,.5,.95,tint=(.75,.77,.78),col=True);box('cloth',mx-1,y+.5,mz+q,2.0,.14,.92,tint=(.55,.62,.66));box('cloth',mx-1.8,y+.6,mz+q,.4,.12,.7,tint=(.8,.8,.8))
    box('plain',mx+.6,y,mz-1.8,.7,.9,1.6,tint=(.8,.82,.83),col=True);[box('plain',mx+.6,y+.9,mz-2.3+k*.32,.12,.22,.12,tint=RN.choice(((.7,.1,.08),(.85,.85,.85),(.2,.4,.6)))) for k in range(4)]
    light(mx,3.4,mz,(.85,.95,1),70,.2,0,.8);box('emit',mx,3.55,mz,1.5,.06,.2,tint=(1.2,1.3,1.4))
    kx,kz,kr=corner(0,23);boardb('kitch',kx+2.6,3.0,kz,-math.pi/2,4.4);cyl('rust',(kx+1.5,y,kz-3.6),(kx+1.5,1.1,kz-3.6),.55,.55,14,(.5,.42,.38));solid(kx+1.5,kz-3.6,.5,.5,0,1.2);box('emit',kx+.93,.35,kz-3.6,.05,.34,.4,tint=(2.2,.9,.25));tube('rust',[(kx+1.5,1.1,kz-3.6),(kx+1.5,5.4,kz-3.6),(kx+5,6.4,kz-4.4)],.11,7,(.3,.27,.25));cyl('steel',(kx+1.5,1.1,kz-3.6),(kx+1.5,1.55,kz-3.6),.4,.42,12,(.35,.36,.38));light(kx+.6,.8,kz-3.6,(1,.50,.16),90,.2,0,1.2)
    for q in(0,3.4): box('wood',kx-1.6,.72,kz+q,1.0,.07,2.6,tint=(.62,.5,.38));solid(kx-1.6,kz+q,.5,1.3,0,.8);[box('wood',kx-1.6+s*.95,.42,kz+q,.34,.06,2.5,tint=(.55,.44,.34)) for s in(-1,1)];[cyl('plain',(kx-1.6+rr(-.3,.3),.79,kz+q+t),(kx-1.6+rr(-.3,.3),.87,kz+q+t),.09,.10,8,(.8,.78,.72)) for t in(-.9,-.3,.4,1.0)];light(kx-1.6,2.6,kz+q,(1,.66,.32),46,.2,0,.8);sphere('emit',kx-1.6,2.75,kz+q,.10,6,5,tint=(1.6,1.0,.5))
    rx,rz,_=corner(-math.pi/4,23);box('wood',rx,.74,rz,2.4,.07,1.0,ry=math.pi/4,tint=(.55,.45,.35));solid(rx,rz,1.2,.5,0,.85,math.pi/4);[box('plain',rx+k*.55,.81,rz+k*.55*-1*-1,.5,.34,.36,ry=math.pi/4,tint=(.14,.15,.16)) for k in(-1,0,1)];box('emit',rx-.1,1.0,rz+.25,.3,.05,.02,ry=math.pi/4,tint=(.3,1.6,.6));boardb('radio',rx+1.6,2.9,rz-1.6,-math.pi*.25+math.pi if 0 else math.pi*1.75,3.6);cyl('steel',(rx+1,0,rz-1),(rx+1,8.8,rz-1),.05,.03,5,(.5,.5,.52));light(rx-.6,2.2,rz+.6,(1,.72,.40),40,.2,0,.7)
    for i,a in enumerate((2.05,2.36,2.67,-2.05,-2.36,-2.67,.95)): x,z,r=corner(a,24);tent(x,z,3.4,3.4,y,RN.choice([(.24,.25,.18),(.20,.24,.25),(.33,.29,.21),(.27,.19,.14)]),1.6,1.1,r);light(x-1.8*math.cos(a),1.2,z-1.8*math.sin(a),(1,.62,.28),26,.2,0,.5)
    for a,id in((2.9,'rules'),(.35,'pe1'),(-.4,'pe2')): x,z,r=corner(a,27.4);sign(id,x,2.2,z,r,1.5)
    # аварийный свет: редкие лампы в решётках на кабеле, половина не горит
    for i in range(14):
        a=i/14*6.2832+.2;p0=(ex+20*math.cos(a),6.7,ez+20*math.sin(a));b_=a+6.2832/14;p1=(ex+20*math.cos(b_),6.7,ez+20*math.sin(b_));tube('dark',[p0,((p0[0]+p1[0])/2,6.35,(p0[2]+p1[2])/2),p1],.018,4,(.04,.04,.04))
        cyl('steel',(p0[0],6.7,p0[2]),(p0[0],8.4,p0[2]),.012,.012,4,(.2,.2,.2));cyl('steel',(p0[0],6.42,p0[2]),(p0[0],6.62,p0[2]),.20,.05,10,(.20,.22,.22));on=i%2==0
        sphere('emit' if on else'plain',p0[0],6.38,p0[2],.085,7,5,tint=(1.5,.98,.55) if on else(.10,.10,.10))
        if on: light(p0[0],6.1,p0[2],(1,.74,.46),92,.2,0,.8)
    lock_(ex,ez,y);life_(ex,ez,y)
    # ножки столов, ковры, ящики, полки, велосипед-генератор, скамьи вокруг огорода
    for q in(0,3.4):
        for t in(-1.1,1.1): box('wood',kx-1.6,y,kz+q+t,.7,.6,.08,tint=(.45,.36,.28));[box('wood',kx-1.6+s*.95,y,kz+q+t,.3,.30,.08,tint=(.45,.36,.28)) for s in(-1,1)]
    for t in(-1,1): box('wood',rx+t*.8*.7,y,rz-t*.8*.7*-1*-1,.08,.62,.7,ry=math.pi/4,tint=(.4,.32,.25))
    for a in(.5,1.05,2.1,2.62,-.55,-1.1,-2.1,-2.62):
        for k in range(3): x,z=ex+(26-k*.9)*math.cos(a+k*.035),ez+(26-k*.9)*math.sin(a+k*.035);crate(x,z,rr(.6,.9),rr(0,3),y);k==1 and crate(x,z,.5,rr(0,3),y+.75)
    for i in range(8):
        a=i/8*6.283+.39;x,z=ex+7.4*math.cos(a),ez+7.4*math.sin(a);box('wood',x,y+.40,z,2.6,.07,.42,ry=-a+math.pi/2,tint=(.58,.46,.34));solid(x,z,1.3,.22,0,y+.48,-a+math.pi/2);[box('wood',x+t*math.sin(a),y,z-t*math.cos(a),.09,.4,.36,ry=-a+math.pi/2,tint=(.44,.35,.27)) for t in(-1,1)]
    for a in(1.25,-1.25,1.85,-1.9): x,z=ex+21*math.cos(a),ez+21*math.sin(a);box('metal',x,y,z,3.2,2.0,.6,ry=-a+math.pi/2,tint=(.36,.42,.42));solid(x,z,1.6,.3,0,2.1,-a+math.pi/2);[box('plain',x+rr(-1.3,1.3)*math.sin(a),y+h,z-rr(-1.3,1.3)*math.cos(a)*0-0,.26,.26,.26,ry=rr(0,3),tint=RN.choice(((.6,.2,.1),(.2,.36,.5),(.7,.6,.3),(.8,.8,.76)))) for h in(2.0,2.0,2.0)]
    for a in(.75,-.75,2.35): 
        x0,z0,x1,z1=ex+24*math.cos(a),ez+24*math.sin(a),ex+24*math.cos(a+.26),ez+24*math.sin(a+.26);tube('dark',[(x0,3.3,z0),((x0+x1)/2,2.95,(z0+z1)/2),(x1,3.3,z1)],.015,3);[box('cloth',x0+(x1-x0)*t,2.2,z0+(z1-z0)*t,.7,.85,.03,ry=-a+math.pi/2,tint=RN.choice(((.5,.12,.1),(.16,.28,.42),(.62,.56,.44),(.24,.34,.2)))) for t in(.22,.42,.62,.8)];[cyl('steel',(x,0,z),(x,3.3,z),.03,.03,4,(.4,.4,.42)) for x,z in((x0,z0),(x1,z1))]
    room('nur',ex-34,ex+34,ez-34,ez+34,-.3,60,.10,31)
    NPC.extend([['zhanna',mx+2.0,y,mz+.6,1.3],['timur',rx-1.0,y,rz+1.0,2.3],['saken',kx-3.4,y,kz-3.4,1.2],['aigerim',ex-5.9,y,ez+1.5,1.7],['erlan',ex+2.9,.0,ez+38.5,0.3]])
    it('note3',rx+.5,.83,rz+.4);it('pack',kx-1.6,.81,kz+2.4);it('med',mx+.6,1.12,mz-1.2)
# ——— три здания на пешем пути ———
def shop_(x,z,ry_=0):
    """АЗС с магазином: навес, колонки, печка внутри"""
    GONE.append((x,z,17));area('citysd');y=.14;TW=(.86,.88,.86);x0,x1,z0,z1=x-7,x+7,z-4.5,z+4.5
    slab('tile',x0,z0,x1,z1,y,.3,(.8,.82,.82),sub=2.2);slab('plasterw',x0-.4,z0-.4,x1+.4,z1+.4,3.9,.3,(.8,.8,.78),sub=2.5)
    wallx('plasterw',x0,x1,z0,y,3.6,.25,tint=TW,sub=2.2);wallz('plasterw',z0,z1,x1,y,3.6,.25,tint=TW,sub=2.2);wallz('plasterw',z0,z1,x0,y,3.6,.25,((z-1,z+1,y,2.6),),TW,2.2);wallx('plasterw',x0,x1,z1,y,3.6,.25,((x0+1,x-1.6,.9,3.0),(x-1,x+1,y,2.6),(x+1.6,x1-1,.9,3.0)),TW,2.2)
    for a,b in((x0+1,x-1.6),(x+1.6,x1-1)): [box('wood',(a+b)/2,h,z1+.16,b-a+.3,.26,.05,rz=rr(-.05,.05),tint=(.6,.5,.4)) for h in(1.0,1.6,2.3)]
    boardb('shop24',x,3.35,z1+.2,0,7.0);room('gas',x0,x1,z0,z1,-.2,3.8,.06)
    for q in(-1.6,1.4): box('metal',x-3.2,y,z+q,3.8,1.7,.6,tint=(.55,.57,.58),col=True);[box('plain',x-5+k*.5,y+rr(.5,1.72),z+q+rr(-.2,.2),.2,.24,.16,tint=RN.choice(((.7,.2,.1),(.2,.4,.6),(.8,.7,.3)))) for k in range(8)]
    box('wood',x+4.4,y,z-1,.8,1.05,4.4,tint=(.5,.4,.32),col=True);cyl('rust',(x+2.2,y,z-3.4),(x+2.2,1.2,z-3.4),.42,.42,12,(.45,.38,.34));solid(x+2.2,z-3.4,.4,.4,0,1.3);tube('rust',[(x+2.2,1.2,z-3.4),(x+2.2,3.7,z-3.4)],.09,6,(.3,.26,.24));fire(x+2.2,y+.5,z-2.9,.6,'stove')
    for sx in(-5,5): box('steel',x+sx,0,z+14,.4,5,.4,tint=(.7,.72,.74),col=True);box('metal',x+sx*.5,0,z+14,.7,1.7,1.1,tint=(.65,.67,.66),col=True)
    box('panel',x,5,z+14,16,.7,8,tint=(.85,.88,.88));boardb('fuel',x,5.35,z+18.06,0,8.0,.66,d=.05)
    it('pack',x+4.4,y+1.08,z+.4);it('pack',x-3.2,y+1.73,z+1.4);it('med',x+4.4,y+1.08,z-2.4);it('ammo',x-5.6,y+.02,z-3.4);it('note4',x+4.4,y+1.08,z-.8);P_('car2',x+2,z+17,1.2,1,(.5,.12,.1),r=2)
def clinic(x,z):
    """поликлиника: коридор, регистратура, два кабинета"""
    GONE.append((x,z,17));area('citysd');y=.14;TW=(.80,.86,.84);x0,x1,z0,z1=x-11,x+11,z-6,z+6
    slab('tile',x0,z0,x1,z1,y,.3,(.74,.80,.80),sub=2.2);slab('plasterw',x0-.4,z0-.4,x1+.4,z1+.4,3.8,.3,(.78,.8,.8),sub=2.5)
    W3=((x0+1.5,x0+4.5,1.0,2.8),(x-1.1,x+1.1,y,2.6),(x1-4.5,x1-1.5,1.0,2.8))
    wallx('plasterw',x0,x1,z1,y,3.5,.25,W3,TW,2.2);wallx('plasterw',x0,x1,z0,y,3.5,.25,((x0+2,x0+5,1.0,2.8),(x1-3.2,x1-1.4,y,2.6)),TW,2.2);wallz('plasterw',z0,z1,x0,y,3.5,.25,tint=TW,sub=2.2);wallz('plasterw',z0,z1,x1,y,3.5,.25,tint=TW,sub=2.2)
    wallz('plasterw',z0,z+1,x-3.5,y,3.5,.15,((z-3.4,z-2,y,2.5),),TW,2.2);wallz('plasterw',z0,z+1,x+4,y,3.5,.15,((z-1.4,z,y,2.5),),TW,2.2);wallx('plasterw',x0,x-3.5,z+1,y,3.5,.15,tint=TW,sub=2.2);wallx('plasterw',x+4,x1,z+1,y,3.5,.15,((x+7,x+8.4,y,2.5),),TW,2.2)
    boardb('emh',x,3.3,z1+.2,0,6.6);boardb('apt',x-6.5,3.2,z1+.2,0,3.8);room('cln',x0,x1,z0,z1,-.2,3.7,.05)
    box('wood',x,y,z+.4,4.6,1.05,.6,tint=(.55,.46,.36),col=True)
    for a,b in((x-8,z-3.4),(x+8.6,z-3)): box('plain',a,y,b,2.0,.6,.9,tint=(.7,.72,.74),col=True);box('cloth',a,y+.6,b,2.0,.1,.88,tint=(.4,.55,.5))
    box('metal',x-10.3,y,z-1.6,.6,1.8,2.4,tint=(.8,.82,.82),col=True);box('metal',x+10.3,y,z+3,.6,1.8,2.0,tint=(.8,.82,.82),col=True);light(x-1,3.2,z+3.4,(.75,.95,1),40,.2,0,.6);box('emit',x-1,3.4,z+3.4,1.4,.05,.18,tint=(1,1.2,1.25));rubble(x+2,z-3,9,.4,y,'plaster',(.7,.7,.7),1.4)
    it('med',x-10.3,y+1.83,z-1.2);it('med',x-8,y+.72,z-3.6);it('pack',x+8.6,y+.72,z-3);it('note5',x+.6,y+1.08,z+.4);it('shells',x+10.3,y+1.83,z+3.2);bag(x-2,z+3,.6,y);SPAWN.append(['u',x+6.4,z-3.6,y,1]);fire(x+1.6,y+.02,z-4.6,.9,'barrel');barrel(x+1.6,z-4.6,y)
def uni():
    """университет искусств с концертным залом: колонны, фойе, сцена"""
    i=[k for k,(h,p) in BD.items() if abs(np.mean(p,0)[0]-float(sxz([50,3300])[0]))<14 and 1660<np.mean(p,0)[1]<1790];print('университет',i);[HANDB.add(k) for k in i]
    x,z=float(sxz([50,3300])[0]),1716.;GONE.append((x,z,46));area('citysd');y=.9;CR=(.80,.74,.62);x0,x1,z0,z1=x-17,x+17,z-34,z+30
    body=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
    for k in range(5): box('conc2',x,0,z0-3.6-k*.45+.9,26-k*0,.18*(5-k),.45+.01,tint=(.75,.74,.72)) if 0 else None
    st=[(.18*(k+1),z0-8.2+k*.5) for k in range(5)]
    for h,q in st: box('conc2',x,0,(q+z0)/2,28,h,z0-q,tint=(.72,.71,.68),skip='y-');solid(x,(q+z0)/2,14,(z0-q)/2,0,h)
    slab('terrazzo',x0,z0,x1,z1,y,.9,(.95,.92,.86),sub=3)
    for k in range(8): q=x-12.25+k*3.5;lathe('conc2',[(.75,y),(.75,y+.3),(.55,y+.5),(.48,8.2),(.72,8.7),(.72,8.9)],q,0,z0-4.6,14,(.85,.82,.76)) if abs(q-x)>.1 else None;solid(q,z0-4.6,.5,.5,0,9)
    box('plain',x,8.9,z0-3.0,30,1.6,6.6,tint=CR);sign('univ',x,9.75,z0-6.36,math.pi,15)
    wallx('plaster',x0,x1,z0,y,11,.4,((x-1.7,x+1.7,y,4.2),(x-9,x-6,y+.6,4.6),(x+6,x+9,y+.6,4.6)),CR,3);wallz('plaster',z0,z1,x0,y,11,.4,((z-3,z-.8,y,3.4),),CR,3);wallz('plaster',z0,z1,x1,y,11,.4,tint=CR,sub=3);wallx('plaster',x0,x1,z1,y,11,.4,((x+9,x+11,y,3.4),),CR,3);box('roof',x,11,(z0+z1)/2,35.4,.5,z1-z0+1.4,tint=(.4,.4,.42))
    quad('plasterw',(x0,10.9,z0),(x1,10.9,z0),(x1,10.9,z1),(x0,10.9,z1),tint=(.7,.66,.6),sub=4)
    # фойе / зал
    wallx('plaster',x0,x1,z-18,y,10.9,.3,((x-7.4,x-5,y,3.6),(x+5,x+7.4,y,3.6)),(.62,.30,.24),2.6);boardb('hall',x,5.0,z-18.22,math.pi,7.0);room('uni',x0,x1,z0,z1,.5,10.9,.035)
    for s in(-1,1): box('wood',x+s*11.5,y,z-24,1.0,1.05,6,tint=(.45,.33,.24),col=True);sign('pe2',x+s*4.2,3.0,z-18.2,math.pi,1.3)
    for r in range(9):
        for s in(-1,1):
            for q in range(5):
                if RN.random()<.12: continue
                a=x+s*(3+q*1.25);zz=z-12+r*2.1;up=RN.random()<.35;box('cloth',a,y+(.42 if not up else .40),zz-(0 if not up else .14),.54,.12 if not up else .46,.50 if not up else .11,tint=(.36,.05,.06),bev=.02);box('cloth',a,y+.40,zz-.27,.55,.62,.10,tint=(.40,.06,.07),bev=.03,rx=-.10);[box('wood',a+w_,y,zz-.12,.07,.66,.46,tint=(.40,.29,.20),skip='y-') for w_ in(-.31,.31)];box('dark',a,y,zz-.16,.40,.40,.10,skip='y-');box('wood',a,y+.12,zz-.335,.56,.80,.03,tint=(.34,.24,.17),rx=-.10)
            solid(x+s*5.5,z-12+r*2.1,3.2,.3,y,y+1.05)
    box('wood',x,y,z+20.5,26,1.1,13,tint=(.42,.30,.22),sub=2.5);solid(x,z+20.5,13,6.5,0,y+1.1);[(box('wood',x+s*10.5,y,z+13.82-k*.36,2.4,1.1-.22*(k+1)+.0,.36,tint=(.4,.3,.22)),solid(x+s*10.5,z+13.82-k*.36,1.2,.18,0,y+1.1-.22*(k+1))) for s in(-1,1) for k in range(4)]
    for s in(-1,1): 
        for k in range(5): box('cloth',x+s*(8.4+k*.9),y+1.1,z+15.2+.25*(k%2),.95,8.4,.22,tint=(.36,.05,.06))
    # рояль и лампа на сцене
    box('plain',x-1.6,y+1.8,z+19,1.6,.34,2.4,tint=(.03,.03,.032),bev=.05);solid(x-1.6,z+19,.8,1.2,y,y+2.3);[cyl('plain',(x-1.6+a,y+1.1,z+19+b),(x-1.6+a,y+1.8,z+19+b),.05,.05,6,(.03,.03,.03)) for a,b in((-.6,-.9),(.6,-.9),(0,.9))];box('plain',x-1.6,y+2.1,z+19.2,1.6,.04,2.0,rz=.6,tint=(.03,.03,.032))
    light(x,7.5,z+18,(1,.80,.52),420,.2,0,1.6);sphere('emit',x,7.7,z+18,.14,8,6,tint=(1.8,1.4,.9));cyl('dark',(x,7.8,z+18),(x,10.9,z+18),.02,.02,4);light(x,4.6,z-25,(.72,.9,1),50,.2,0,.6);box('emit',x,4.8,z-25,1.6,.06,.2,tint=(1,1.15,1.2));fire(x+10,y+.02,z-28.5,1.,'barrel');barrel(x+10,z-28.5,y)
    it('quest_radio',x+.6,y+1.12,z+20);it('note6',x-1.0,y+2.18,z+18.2);it('pack',x+11.5,y+1.08,z-23);it('med',x-11.5,y+1.08,z-25);it('ammo',x-11.4,y+1.08,z-22.4);it('shells',x+5,y+1.12,z+24);SPAWN.extend([['u',x+8,z+8,y,2.4],['u',x-9,z+3,y,.6]])
def marks():
    """подсказки на пути и привалы у бочек: грелка каждые двести метров"""
    area('citysd');xs=lambda z:float(sxz([128,z/K])[0]);k=0
    for z in range(400,2500,150):
        for dx in(0,-3,3,-6,6,-9,-13):
            x=xs(z)+dx-6
            if free(x,z,1.6) and W.samp('dr',x,z)>1.2: break
        else: print('нет места',z);continue
        g=gy(x,z);k+=1;barrel(x,z,g);FIRE_OFF.append([round(x,2),round(g,2),round(z,2)]);crate(x+1.5,z+.5,.7,rr(0,2),g);it('pack' if k%2 else'med',x+1.5,g+.72,z+.5);k%3==0 and it('ammo' if k%2 else'shells',x+.7,g+.03,z-1.0);PLACED_.append((x,z))
        if k%2: box('metal',x-2.4,g,z,.08,2.0,3.0,tint=(.42,.43,.44));sign(('g_arrow','g_expo','g_light')[(k//2)%3],x-2.34,g+1.35,z,math.pi/2,2.7)
FIRE_OFF=[];PLACED_=[]
SPOI=[['bot',-150,1340],['expo',62,2372]]
def braziers():
    town.POI=[list(p) for p in SPOI];town.pois()
def ground():
    st=5.;xs=np.arange(SX0,SX1+.1,st);zs=np.arange(SZ0,SZ1+.1,st);far=[10,24,50,110,220,440,900];X0=np.concatenate([[xs[0]-f for f in far[::-1]],xs,[xs[-1]+f for f in far]]);Z0=np.concatenate([zs,[zs[-1]+f for f in far]]);X,Z=np.meshgrid(X0,Z0);H=city.h_ground(X,Z);P=np.stack([X.ravel(),H.ravel(),Z.ravel()],1);nx=len(X0);J,I=np.nonzero(np.ones((len(Z0)-1,nx-1)));a=J*nx+I;T=np.concatenate([np.stack([a,a+nx,a+1],1),np.stack([a+1,a+nx,a+nx+1],1)]);area('citysg');meshM('ground',P,T,UV=np.stack([P[:,0],P[:,2]],1),N=city.nrm(P,2.))
    HX,HZ=np.meshgrid(xs,zs);return np.round(city.h_ground(HX,HZ)*100).clip(-127,127).astype(np.int8),xs,zs
if __name__=='__main__':
    r0=W.height;KEEP=W.KEEP;KEEP+=[(E0[0],E0[1],40,64),(ST['C']+8,LZ_['C']-8,24,14),(ST['D']+8,LZ_['D']-8,24,14)]
    RN.seed(501);[station(k) for k in'CD'];RN.seed(502);uni();shop_(float(sxz([128,1180])[0])-26,620.) if 0 else None
    # места для АЗС и поликлиники: свободный пятачок у проспекта
    def spot(z0,z1,w,d):
        B_=None
        for z in np.arange(z0,z1,4.):
            for x in np.arange(20,125,3.):
                xs_,zs_=np.meshgrid(np.arange(x-w,x+w+1,3.),np.arange(z-d,z+d+1,3.));a,b=float(W.samp('db',xs_,zs_).min()),float(W.samp('dr',xs_,zs_).min());s=min(a,3)+min(b,2.5)-float(W.samp('dr',x,z))*.02
                if B_ is None or s>B_[0]: B_=(s,x,z)
        return B_
    a=spot(470,900,10,20);b=spot(900,1090,13,9);print('АЗС',a,'поликлиника',b)
    KEEP+=[(a[1],a[2]+6,12,18),(b[1],b[2],14,10)];RN.seed(503);shop_(a[1],a[2]);RN.seed(504);clinic(b[1],b[2])
    RN.seed(511);braziers();RN.seed(505);line();RN.seed(506);garden();RN.seed(507);expo();RN.seed(508);marks();RN.seed(509);houses();RN.seed(510);street();H,xs,zs=ground();area('out');print('построено',time.time()-T0)
    # знаки станций поверх копии
    dat=pickle.load(open('/home/claude/ayaz3/build/data.pkl','rb'))[0];import importlib;import inner
    data={}
    for (a_,m) in [k for k in mb.A if k[0]=='cityd']:
        bb=mb.A.pop((a_,m));t=mb.A.get(('citysd',m))
        if t is None: mb.A[('citysd',m)]=bb;continue
        off=sum(len(p) for p in t['p']);[t[q].extend(bb[q]) for q in('p','n','u','c')];t['t'].extend([x+off for x in bb['t']])
    for (a_,m),bb in mb.A.items():
        if a_ in('citys','citysd','citysg','garden','expo','cityd') and bb['p']: data[(a_,m)]=dict(P=np.concatenate(bb['p']),N=np.concatenate(bb['n']),U=np.concatenate(bb['u']),C=np.concatenate(bb['c']),T=np.concatenate(bb['t']))
    hao.field({('city',m):d for (a_,m),d in data.items() if a_!='citysd'});print('поле',time.time()-T0)
    def lit(a_,m,d):
        p,n=d['P'],d['N'];bn=~(np.linalg.norm(n,axis=1)>.4);n[bn]=[0,1,0];B=np.zeros((len(p),7),np.uint8);sk=hao.sky(p,n);sk=np.maximum(.20,sk**.78)
        for k,x0,x1,z0,z1,y0,y1,s,r in RM:
            i=(p[:,0]>x0-.3)&(p[:,0]<x1+.3)&(p[:,2]>z0-.3)&(p[:,2]<z1+.3)&(p[:,1]>y0)&(p[:,1]<y1)
            if r: q=np.hypot(p[:,0]-E0[0],p[:,2]-E0[1]);v=np.stack([p[:,0]-E0[0],p[:,2]-E0[1]],1);inw=(v*n[:,[0,2]]).sum(1)/(q+1e-6);sp=np.sqrt(q*q+(p[:,1]-30)**2);i=i&((q<28.5)&(p[:,1]<9.7)|(sp<24.62))
            else:
                # наружные грани стен остаются на улице
                cx,cz=(x0+x1)/2,(z0+z1)/2;ed=np.minimum(np.minimum(p[:,0]-x0,x1-p[:,0]),np.minimum(p[:,2]-z0,z1-p[:,2]));out=(ed<.35)&(((p[:,0]-cx)/(x1-x0)*n[:,0]+(p[:,2]-cz)/(z1-z0)*n[:,2])>.05)|(p[:,1]>y1-.2)&(n[:,1]>.3);i=i&~out
            sk=np.where(i,s+.05*np.clip(n[:,1],0,1),sk)
        B[:,0]=np.round(np.clip(sk,0,1)*255);B[:,1:4]=np.round(np.sqrt(np.clip(hao.lamps(p,n)/2.,0,1))*255)
        if m=='emit': B[:,1:]=0;B[:,0]=90
        if m=='ground': B[:]=0
        return B
    O={}
    for (a_,m),d in data.items():
        d['B']=lit(a_,m,d);m2={'sign':'sign2','signe':'signe2','fence':'fence2','wire':'sign2'}.get(m,m);O[(a_,m2)]={q:d[q] for q in('P','N','U','C','T','B')} if (a_,m2) not in O else O[(a_,m2)]
    # таблички станций: старые места, новые названия
    def quads(k,src,xp0):
        dx,dz=ST[k]-xp0,LZ_[k]-city.LZ
        for key,d in src:
            U=d['U'];p=d['P']+[dx,0,dz];B=np.zeros((len(p),7),np.uint8);B[:,0]=60;B[:,1:4]=[120,135,145];T=d['T'];nm=np.zeros(len(p),int)-1
            for ji,(o,nw) in enumerate((('lrt_bai','lrt_bot' if k=='C' else'lrt_expo'),('tot_bai','tot_bot' if k=='C' else'tot_expo'))):
                a=signs2.OLD[o];b=signs.RECT[nw];u0,u1,v0,v1=a[0]/signs2.OLD_SZ[0]-1e-4,(a[0]+a[2])/signs2.OLD_SZ[0]+1e-4,a[1]/signs2.OLD_SZ[1]-1e-4,(a[1]+a[3])/signs2.OLD_SZ[1]+1e-4;i=(U[:,0]>u0)&(U[:,0]<u1)&(U[:,1]>v0)&(U[:,1]<v1);nm[i]=ji
                if ji==0: U=U.copy()
                U[i]=np.stack([(b[0]+(U[i,0]*signs2.OLD_SZ[0]-a[0]))/signs.SZ[0] if a[2]==b[2] else (b[0]+(U[i,0]*signs2.OLD_SZ[0]-a[0])*b[2]/a[2])/signs.SZ[0],(b[1]+(U[i,1]*signs2.OLD_SZ[1]-a[1])*b[3]/a[3])/signs.SZ[1]],1)
            for s_,mt in((nm[T[:,0]]>=0,'sign2'),(nm[T[:,0]]<0,key)):
                t=T[s_]
                if len(t): i,inv=np.unique(t,return_inverse=True);yield mt,dict(P=p[i],N=d['N'][i],U=U[i],C=d['C'][i],T=inv.reshape(-1,3),B=B[i])
    city.ST=dict(A=city.ST['A'],B=city.ST['B']);mb.A.clear();RN.seed(1);rc,sz_=signs.RECT,signs.SZ;signs.RECT,signs.SZ=signs2.OLD,signs2.OLD_SZ;inner.lrt_extra('A');signs.RECT,signs.SZ=rc,sz_
    xt=mb.A[('xlrtA','sign')];xt=dict(P=np.concatenate(xt['p']),N=np.concatenate(xt['n']),U=np.concatenate(xt['u']),C=np.concatenate(xt['c']),T=np.concatenate(xt['t']));ZS={}
    for k in'CD':
        for mt,d in quads(k,[(m,dat[('lrtA',m)]) for m in('sign','signe') if ('lrtA',m) in dat]+[('sign',xt)],city.ST['A']): ZS.setdefault(('lrt'+k,mt),[]).append(d)
    for key,L in ZS.items():
        off=np.cumsum([0]+[len(e['P']) for e in L[:-1]]);O[key]={q:np.concatenate([e[q] for e in L]) for q in('P','N','U','C','B')};O[key]['T']=np.concatenate([e['T']+f for e,f in zip(L,off)])
    P=export.Pack();FN={'citys':'s','citysd':'s','citysg':'s','garden':'g','expo':'e','lrtC':'s','lrtD':'s'};export.STEP.update(citys=.02,citysg=.02,citysd=.005,garden=.006,expo=.006);cnt={}
    for (a_,m),d in export.group(O).items():
        for i,T in export.split(d['P'],d['T'],{'citysg':240,'citys':210,'citysd':110,'garden':130,'expo':1e6,'lrtC':1e6,'lrtD':1e6}[a_]): P.mesh(a_,m,d['P'][i],d['N'][i],d['U'][i],d['C'][i],d['B'][i],T,None,d['R'][i] if 'R' in d else None,file=FN[a_]);cnt[a_]=cnt.get(a_,0)+len(T)
    WD='/home/claude/ayaz3/site/w/';print(P.save(WD+'%s.bin'),cnt)
    # знаки в копиях станции: берём готовые места у «Бәйтерек»
    r2=lambda v:[round(float(q),3) if not isinstance(q,(str,int,type(None))) else q for q in v];y_=lambda x,z:round(gy(x,z),2)
    J=dict(rect=[SX0,SX1,SZ0,SZ1],col=[r2(c) for c in mb.COL],h=dict(x0=SX0,z0=SZ0,nx=len(xs),nz=len(zs),st=5,d=base64.b64encode(H.tobytes()).decode()),trees=[[k,round(x,2),round(z,2),round(r,2),round(s,2),y_(x,z)] for k,x,z,r,s in TREES],props=[[k,round(x,2),round(z,2),round(r,2),round(s,2),round(y,2),*[round(min(1.4,c),2) for c in cc]] for k,x,z,r,s,y,*cc in kit.PROPS],fires=[r2(f) for f in kit.FIRES],off=FIRE_OFF,glow=[r2(g) for g in kit.GLOW],items=ITEMS,npc=[r2(n) for n in NPC],spawn=[r2(s) for s in SPAWN],rooms=[r2(r) for r in RM],poi=[r2(p) for p in town.POI],st=dict(C=[ST['C'],LZ_['C']],D=[ST['D'],LZ_['D']]),e=E0.tolist(),g=GC.tolist())
    open(WD+'south.json','w').write(json.dumps(J,separators=(',',':'),ensure_ascii=False));print({k:len(json.dumps(v)) for k,v in J.items() if len(json.dumps(v))>3000},len(TREES),len(kit.PROPS))
    # покрытие земли и свет
    GX,GZ,GW,GH=-560,300,940,2380;X,Z=np.meshgrid(np.arange(GW)+GX+.5,np.arange(GH)+GZ+.5);r,g,s=W.mask(X,Z)
    ice=np.zeros((GH,GW),np.float32);cv2.imwrite(WD+'mask3.webp',(np.dstack([np.clip(s+(city.fbm(X,Z,.9,3)-.5)*.16,0,1),g,r])*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82])
    X,Z=np.meshgrid(np.arange(0,GW,2)+GX+1.,np.arange(0,GH,2)+GZ+1.);p=np.stack([X.ravel(),W.height(X,Z).ravel()+.05,Z.ravel()],1);n=np.tile([0,1.,0],(len(p),1));sk=hao.sky(p,n,0).reshape(X.shape);la=hao.lamps(p,n).max(1).reshape(X.shape);enc=lambda x:np.round(np.sqrt(np.clip(x/2.,0,1))*255).astype(np.uint8);cv2.imwrite(WD+'gl3.webp',np.dstack([np.zeros_like(sk,np.uint8),enc(la),np.round(np.clip(sk,0,1)**.9*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,86])
    print({f:os.path.getsize(WD+f) for f in('mask3.webp','gl3.webp','south.json')},time.time()-T0)
