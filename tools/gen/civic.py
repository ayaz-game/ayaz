"""Торговые центры и мечети. Запускать после south1.py: пишет w/t/L_*.bin, hull3.json и дописывает south.json"""
import sys,json,os,math,time;sys.path.insert(0,'/home/claude/ayaz3/gen');T0=time.time()
import numpy as np,kit,mb,hao,export,signs,texts,real as RL,realmap as RM
from kit import *
from props import bench,car
import marks as MK
from skyline import orient
BY={b['i']:b for b in RM.load()['b']};PB=lambda i:orient([tuple(p) for p in BY[i]['p']])
bw=lambda m,P,y0,y1,t,ys=None:RL.bwall(m,P,y0,y1,t,24,None,ys or [y for y in(1.4,4.2,9,18,30,46) if y0<y<y1])
grow=RL.grow
def cn(P,y,h,d,t,m='plain'): RL.cornice(P,y,h,d,t,None,m)
def roofp(P,y,t=(.40,.40,.41)): poly('roof',orient(P),y,True,t)
def wallcol(P,h):
    for q in range(len(P)):
        a,b=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=np.linalg.norm(b-a)
        if l<.3: continue
        u=(b-a)/l;n=np.array([-u[1],u[0]]);m=(a+b)/2-n*.35;solid(m[0],m[1],l/2,.35,0,min(h,30),math.atan2(-u[1],u[0]))
def ring(m,x,z,pr,tint,seg=28,a0=0,a1=6.2832):
    """стенка вращения с развёрткой в метрах: pr — (радиус, высота)"""
    A=np.linspace(a0,a1,seg+1);rm=max(p[0] for p in pr)
    for (r0,y0),(r1,y1) in zip(pr,pr[1:]):
        for i in range(seg):
            c0,s0,c1,s1=math.cos(A[i]),math.sin(A[i]),math.cos(A[i+1]),math.sin(A[i+1])
            quad(m,(x+r0*c1,y0,z+r0*s1),(x+r0*c0,y0,z+r0*s0),(x+r1*c0,y1,z+r1*s0),(x+r1*c1,y1,z+r1*s1),tint=tint,uv=[(A[i+1]*rm,y0),(A[i]*rm,y0),(A[i]*rm,y1),(A[i+1]*rm,y1)])
def disc(m,x,z,r,y,up,tint,seg=28): poly(m,[(x+r*math.cos(a),z+r*math.sin(a)) for a in np.linspace(0,6.2832,seg+1)[:-1]],y,up,tint)
def cylf(x,z,r,y0,y1,t,m='plain',seg=14): ring(m,x,z,[(r,y0),(r,y1)],t,seg);disc(m,x,z,r,y1,True,t,seg)
def word(s,x,y,z,nx,nz,size,tint,mat='plain',depth=.3): texts.put(s,x,y,z,math.atan2(nx,nz),size,depth,mat,tint)
def edge(P,i): a,b=np.array(P[i],float),np.array(P[(i+1)%len(P)],float);l=np.linalg.norm(b-a);u=(b-a)/l;return a,u,np.array([-u[1],u[0]]),l
def longest(P,k=0): return sorted(range(len(P)),key=lambda i:-edge(P,i)[3])[k]
def facing(P,d):
    """самая длинная стена, что смотрит в сторону d"""
    d=np.array(d,float)/np.linalg.norm(d);return max(range(len(P)),key=lambda i:edge(P,i)[3]*max(0,edge(P,i)[2]@d-.55))
def onw(P,i,s,y,w,h,f,d=.12):
    a,u,n,l=edge(P,i);c=a+u*s+n*d;f(c[0],y,c[1],math.atan2(n[0],n[1]),w,h)
def shopfront(P,h=4.2,t=(.30,.30,.30)): bw('fac_shop',P,0,h,t);cn(P,h-.1,.35,.5,(.30,.31,.32))
def ads(P,i,y,h,n,seed=3):
    r=random.Random(seed);a,u,nn,l=edge(P,i);K=['ad','azyk','dari','obmen','phone','gul','damhana','shash'];w=l/n
    for k in range(n):
        s=(k+.5)*w;onw(P,i,s,y,w*.78,h,lambda x,y_,z,ry,w_,h_:box('plain',x,y_,z,w_,h_,.16,ry=ry,tint=r.choice([(.55,.10,.08),(.08,.18,.40),(.60,.42,.06),(.12,.32,.16),(.45,.45,.44),(.30,.08,.28),(.62,.30,.08)])))
def entr(x,z,nx,nz,w=6.,h=3.4,t=(.10,.11,.12)):
    ry=math.atan2(nx,nz);u=np.array([nz,-nx]);box('dark',x+nx*.12,.05,z+nz*.12,w,h,.24,ry=ry)
    for k in range(5): q=u*(k/4-.5)*w;box('steel',x+nx*.3+q[0],0,z+nz*.3+q[1],.12,h,.12,ry=ry,tint=t)
    for k in(0,2,3): q=u*((k+.5)/4-.5)*w;box('carglass',x+nx*.26+q[0],.1,z+nz*.26+q[1],w/4-.2,h-.3,.04,ry=ry,tint=(.10,.13,.15))
    box('steel',x+nx*1.6,h+.05,z+nz*1.6,w+1.6,.22,3.2,ry=ry,tint=(.40,.42,.44));box('snow',x+nx*1.6,h+.27,z+nz*1.6,w+1.5,.14,3.1,ry=ry,tint=(.62,.62,.61))
def units(P,y,n,seed=1):
    r=random.Random(seed);p=np.array(P);lo,hi=p.min(0)+4,p.max(0)-4
    from shapely.geometry import Polygon,Point
    g=Polygon(P).buffer(-4)
    for _ in range(n*6):
        if n<=0: break
        x,z=r.uniform(lo[0],hi[0]),r.uniform(lo[1],hi[1])
        if not g.contains(Point(x,z)): continue
        n-=1;box('metal',x,y,z,r.uniform(2,4),r.uniform(1.2,2.2),r.uniform(1.8,3),ry=0,tint=(.55,.56,.58))
# ——— ТЦ со стеклянной ротондой ———
def asia():
    P=PB(30);H=14.;t=(.52,.205,.085);bw('panel',P,0,H,t);bw('fac_shop',grow(P,.06),0,3.9,(.36,.18,.10));cn(P,3.8,.3,.9,(.55,.55,.54));cn(P,H-.4,1.0,.35,(.66,.66,.65));roofp(P,H+.6);wallcol(P,14)
    p=np.array(P);c=p.mean(0);q=np.array([-625.5,164.6]);r=8.6;d=np.array([.55,-.83]);d/=np.linalg.norm(d)
    ring('fac_dark',q[0],q[1],[(r*.80,0),(r*.84,5)],(.10,.14,.18),30);disc('plain',q[0],q[1],r*1.12,5,False,(.5,.5,.5),30);ring('fac_blue',q[0],q[1],[(r*1.12,5),(r*1.42,17)],(.07,.09,.16),34);ring('plain',q[0],q[1],[(r*1.12,4.7),(r*1.13,5.1)],(.6,.6,.6),34)
    for k,(a,b) in enumerate(((r*1.44,17.),(r*1.62,17.3),(r*1.66,17.9),(r*1.58,18.5))): pass
    ring('plain',q[0],q[1],[(r*1.42,16.9),(r*1.66,17.4),(r*1.68,18.1),(r*1.55,18.7)],(.74,.74,.72),36);disc('roof',q[0],q[1],r*1.55,18.7,True,(.5,.5,.5),36)
    for k in range(9): a=math.atan2(d[1],d[0])+(k-4)*.32;x,z=q[0]+r*1.22*math.cos(a),q[1]+r*1.22*math.sin(a);cylf(x,z,.32,0,5.1,(.74,.74,.73),seg=10);solid(x,z,.3,.3,0,5)
    f=q+d*r*1.3
    word('altai park',f[0],19.6,f[1],d[0],d[1],4.6,(.05,.26,.06),depth=.5);s=np.array([d[1],-d[0]])
    for u,y,c_ in((-2.2,12.6,(.05,.22,.60)),(-.3,11.8,(.62,.62,.60)),(1.5,13.6,(.70,.45,.05)),(1.6,12.0,(.60,.06,.05)),(-1.0,10.4,(.06,.35,.10)),(-2.4,10.7,(.60,.10,.06)),(.8,10.3,(.05,.22,.60))): w=q+d*r*1.36+s*u;sphere('paint',w[0],y,w[1],.85,12,8,c_)
    e=q+d*r*.86;entr(e[0],e[1],d[0],d[1],6.4,3.6);siege(q[0]+d[0]*r*1.3,q[1]+d[1]*r*1.3,d[0],d[1],8)
    i=facing(P,(0,-1));ads(P,i,6.2,4.2,7,5);a,u,n,l=edge(P,i);g=a+u*l*.86;box('plain',g[0]+n[0]*.8,0,g[1]+n[1]*.8,13,16.5,2.4,ry=math.atan2(n[0],n[1]),tint=(.48,.06,.05));box('fac_dark',g[0]+n[0]*2.05,4.5,g[1]+n[1]*2.05,9,10,.2,ry=math.atan2(n[0],n[1]),tint=(.1,.12,.14));entr(g[0]+n[0]*2.1,g[1]+n[1]*2.1,n[0],n[1],7,3.6)
    i=facing(P,(1,0));ads(P,i,6.2,3.6,3,9)
    for x,z,R_ in((-668,176,4.2),(-655,181,3.4),(-645,172,3.8)): cylf(x,z,R_,H,H+4.5,(.55,.50,.45));cylf(x,z,R_*.7,H+4.5,H+5.6,(.6,.6,.6))
    units(P,H+.6,9)
# ——— ТЦ на бульваре: стекло, плоская крыша на тонких колоннах, купол ———
def keruen():
    x0,x1,z0,z1=-204.4,-148.8,86.4,108.4;P=orient([(x0,z0),(x1,z0),(x1,z1),(x0,z1)]);H=16.5;gl=(.30,.46,.47)
    A=[(x0,z0),(x0+17,z0),(x0+17,z0+4.5),(x1-17,z0+4.5),(x1-17,z0),(x1,z0),(x1,z1),(x0,z1)];A=orient(A);[bw('fac_adp' if n[1]<-.5 or abs(n[0])>.5 and (a+u*l/2)[1]<z0+4.4 else 'panel',[a,a+u*l],3.8,H,gl if n[1]<-.5 else(.76,.77,.77)) if 0 else None for a,u,n,l in(edge(A,q) for q in range(len(A)))]
    for q in range(len(A)):
        a,u,n,l=edge(A,q);g=n[1]<-.5;c0,c1=a,a+u*l;t=gl if g else(.76,.77,.77)
        for k in range(max(1,int(l/8))): k_=max(1,int(l/8));p_,q_=c0+(c1-c0)*k/k_,c0+(c1-c0)*(k+1)/k_;quad('fac_adp' if g else'panel',(p_[0],3.8,p_[1]),(q_[0],3.8,q_[1]),(q_[0],H,q_[1]),(p_[0],H,p_[1]),tint=t,uv=[(l*k/k_,3.8),(l*(k+1)/k_,3.8),(l*(k+1)/k_,H),(l*k/k_,H)])
        if n[1]>.5:
            for y in np.arange(5.2,H,1.6): m=a+u*l/2+n*.03;box('plain',m[0],y,m[1],l,.05,.06,ry=math.atan2(n[0],n[1]),tint=(.42,.43,.44),skip='z-')
            m=a+u*l/2+n*.5;box('fac_blue',m[0],0,m[1],12,H+2.8,1.1,tint=(.12,.18,.22));box('plain',m[0],H+2.8,m[1],13,.6,1.8,tint=(.72,.73,.73));cyl('plain',(m[0],H+1.2,m[1]+.56),(m[0],H+1.2,m[1]+.66),1.5,1.5,24,(.05,.30,.14));cyl('plain',(m[0],H+1.2,m[1]+.6),(m[0],H+1.2,m[1]+.72),1.15,1.15,24,(.72,.73,.72));entr(m[0],m[1]+.6,0,1,7,3.4)
            for k,cc in enumerate(((.55,.42,.08),(.12,.40,.42),(.10,.38,.14),(.55,.42,.08),(.60,.60,.58),(.50,.10,.08))): 
                for sg in(-1,1): g_=a+u*(l/2+sg*(9+k*3.0))+n*.08;box('plain',g_[0],1.0,g_[1],2.7,2.3,.12,ry=math.atan2(n[0],n[1]),tint=cc,skip='z-')
    bw('fac_dark',A,0,3.8,(.12,.15,.16));cn(A,3.7,.35,.7,(.66,.67,.67));wallcol(A,17)
    R_=grow(P,4.2);bw('plain',R_,H,H+.9,(.76,.77,.77));poly('plain',orient(R_),H,False,(.60,.61,.62));poly('roof',orient(R_),H+.9,True,(.52,.53,.54))
    for x in np.linspace(x0-3,x1+3,17): cylf(x,z0-3.3,.19,0,H,(.70,.72,.73),seg=8);solid(x,z0-3.3,.2,.2,0,6)
    for z in np.linspace(z0+1,z1,7):
        for x in(x0-3.3,x1+3.3): cylf(x,z,.19,0,H,(.70,.72,.73),seg=8);solid(x,z,.2,.2,0,6)
    for x in np.linspace(x0+19,x1-19,6): cylf(x,z0+2.2,.28,0,H,(.72,.73,.74),seg=8);solid(x,z0+2.2,.3,.3,0,6)
    cx,cz=(x0+x1)/2,(z0+z1)/2+1;S=16
    for k in range(S):      # вытянутый стеклянный купол с рёбрами
        for j in range(5):
            a,b=k/S*6.2832,(k+1)/S*6.2832;q=lambda a,j:(cx+19*math.cos(a)*math.cos(j*.314),H+.9+4.6*math.sin(j*.314),cz+8.4*math.sin(a)*math.cos(j*.314));quad('glass',q(b,j),q(a,j),q(a,j+1),q(b,j+1),tint=(.24,.29,.32) if (k+j)%2 else(.20,.25,.28))
        a=k/S*6.2832;tube('steel',[(cx+19.1*math.cos(a)*math.cos(j*.314),H+1+4.65*math.sin(j*.314),cz+8.5*math.sin(a)*math.cos(j*.314)) for j in range(6)],.12,4,(.62,.64,.66))
    word('Сапар',cx,H+2.8,z0-3.9,0,-1,3.6,(.03,.24,.10),depth=.4);entr(cx,z0+4.4,0,-1,9,3.6);siege(cx,z0+4.2,0,-1,9);entr(x1,cz,1,0,6,3.4)
    for s in(-1,1): t=cx+s*19.5;box('cloth',t,0,z0-1.2,6,2.7,2.6,tint=(.62,.62,.58));
# ——— ТЦ у реки: оранжевые кассеты в стальной раме ———
def sary():
    P=PB(8023);H=16.;t=(.60,.235,.055);i=longest(P,0);bw('panel',P,4.4,H,t);bw('fac_shop',P,0,4.4,(.34,.20,.12));cn(P,4.3,.4,.8,(.50,.51,.52));roofp(P,H);wallcol(P,16)
    Q=grow(P,.9)
    for q in range(len(P)):
        a,u,n,l=edge(P,q)
        if l<7: continue
        k=max(1,int(l/7.4));ry=math.atan2(n[0],n[1])
        for e in range(k+1): c=a+u*(l*e/k)+n*.75;box('steel',c[0],0,c[1],.42,H+2.6,.42,ry=ry,tint=(.56,.58,.60))
        c=a+u*l/2+n*.75
        for y in(H+2.2,9.8): box('steel',c[0],y,c[1],l+.4,.36,.36,ry=ry,tint=(.56,.58,.60))
    a,u,n,l=edge(P,i);c=a+u*l*.42+n*.5;ry=math.atan2(n[0],n[1]);box('plain',c[0],5.4,c[1],20,9.4,.8,ry=ry,tint=(.10,.035,.035));c2=c+n*.5;word('КӨКТЕМ',c2[0],10.2,c2[1],n[0],n[1],3.0,(.62,.46,.20),depth=.25);entr(*(a+u*l*.42+n*.1),n[0],n[1],11,3.8);g=a+u*l*.42+n*.6;siege(g[0],g[1],n[0],n[1],11,sign='loot');g=a+u*l*.8+n*.5;soot(g[0],g[1],n[0],n[1],13.6,12,2.4)
    c=a+u*l*.80+n*.35;box('fac_adp',c[0],5.4,c[1],14,8.2,.5,ry=ry,tint=(.34,.44,.48))
    for k in(longest(P,1),longest(P,2)): ads(P,k,5.6,6.4,5,k)
    units(P,H,10,4)
# ——— круглый ТЦ: стеклянный барабан ———
def kcity():
    p=np.array(PB(7500));c=(p.min(0)+p.max(0))/2;r=17.6;x,z=c
    ring('fac_shop',x,z,[(r,0),(r,4.6)],(.34,.35,.36),40);H=19.5
    for k in range(3): y=4.6+k*5;ring('fac_adp',x,z,[(r+.2,y+.9),(r+.2,y+5)],(.20,.32,.36),40);ring('plain',x,z,[(r+.2,y-.1),(r+.8,y),(r+.8,y+.9),(r+.2,y+1.)],(.74,.74,.72),40)
    ring('plain',x,z,[(r+.2,H),(r+1.6,H+.3),(r+1.6,H+1.2),(r,H+1.3)],(.74,.74,.72),40);disc('roof',x,z,r+.4,H+1.3,True,(.5,.5,.5),40);ring('glass',x,z,[(7.5,H+1.3),(7,H+3.4),(4,H+5),(0,H+5.6)],(.22,.28,.31),20)
    for k in range(16): a=k/16*6.2832;box('steel',x+(r+.9)*math.cos(a),4.4,z+(r+.9)*math.sin(a),.3,H-3.6,.3,ry=-a,tint=(.60,.62,.64))
    for k in range(20): a=k/20*6.2832;solid(x+(r-.5)*math.cos(a),z+(r-.5)*math.sin(a),2.9,.5,0,20,-a-math.pi/2)
    for d in((0,-1),(.8,.6)): word('Sapar City',x+d[0]*(r+1.7),H+1.4,z+d[1]*(r+1.7),d[0],d[1],2.6,(.03,.24,.10),depth=.35);entr(x+d[0]*r,z+d[1]*r,d[0],d[1],8,3.6);siege(x+d[0]*r,z+d[1]*r,d[0],d[1],8,d[1]<0)
# ——— мятные складки, терракотовый пояс, рёбра ———
def saur():
    P=PB(7572);H=17.;bw('granite',P,0,5,(.42,.41,.40));bw('fac_shop',grow(P,.05),.6,3.8,(.36,.36,.36));cn(P,4.6,1.7,1.3,(.52,.17,.075));roofp(P,H);wallcol(P,17)
    for q in range(len(P)):
        a,u,n,l=edge(P,q);k=max(1,round(l/3.2));ry=math.atan2(n[0],n[1])
        for e in range(k):   # складки стены
            c0,c1=a+u*l*e/k,a+u*l*(e+1)/k;m=(c0+c1)/2+n*.9;tt=(.62,.70,.58) if (e+q)%3 else (.36,.50,.30)
            for s_,t_ in((c0,m),(m,c1)): quad('plain',(s_[0],6.2,s_[1]),(t_[0],6.2,t_[1]),(t_[0],H,t_[1]),(s_[0],H,s_[1]),tint=tt if s_ is c0 else [v*.93 for v in tt])
        poly('plain',orient([tuple(a),tuple(a+u*l),tuple(a+u*l+n*.9),tuple(a+n*.9)]),H,True,(.6,.62,.58))
    i=longest(P,0);a,u,n,l=edge(P,i);ry=math.atan2(n[0],n[1]);c=a+u*l*.5+n*1.2;box('plain',c[0],6.2,c[1],20,H-4.4,.9,ry=ry,tint=(.40,.09,.05))
    for e in range(17): q=c+u*(e/16-.5)*19.4+n*.6;box('plain',q[0],6.2,q[1],.35,H-4.4,.5,ry=ry,tint=(.52,.13,.07))
    q=c+n*1.;word('otyrar',q[0],12.2,q[1],n[0],n[1],4.,(.66,.58,.36),depth=.35);entr(*(a+u*l*.5+n*.1),n[0],n[1],9,3.8);g=a+u*l*.5+n*.2;siege(g[0],g[1],n[0],n[1],9);units(P,H,5,6)
# ——— длинный ТЦ ———
def fest():
    P=PB(7449);H=10.;bw('fac_shop',P,0,4.2,(.34,.33,.32));bw('panel',P,4.2,H,(.62,.60,.55));cn(P,4.1,.5,.9,(.55,.30,.05));cn(P,H-.3,.7,.4,(.55,.30,.05));roofp(P,H+.4);wallcol(P,10)
    for k in range(3): i=longest(P,k);ads(P,i,5.0,3.8,6 if k<2 else 3,20+k)
    
    for i in(longest(P,0),longest(P,1)): a,u,n,l=edge(P,i);c=a+u*l*.5+n*.5;word('Мереке',c[0],H+1.6,c[1],n[0],n[1],2.6,(.62,.24,.04));entr(*(a+u*l*.5),n[0],n[1],8,3.6);siege(*(a+u*l*.5),n[0],n[1],8)
    pass;units(P,H,5,8)
# ——— навес на косых рёбрах между башнями нового квартала ———
def green():
    x0,x1,z1=-1477.,-1445.5,245.6;H=8.7;cx=(x0+x1)/2;P=orient([(x0,232),(x1,232),(x1,z1),(x0,z1)]);bw('fac_dark',P,0,H,(.17,.24,.28));wallcol(P,9)
    R_=orient([(x0-2.5,231),(x1+2.5,231),(x1+2.5,z1+5.2),(x0-2.5,z1+5.2)]);bw('plain',R_,H,H+.9,(.70,.71,.70));poly('plain',orient(R_),H,False,(.50,.50,.49));poly('roof',orient(R_),H+.9,True,(.50,.51,.51));bw('plain',grow(R_,.12),H+.62,H+.95,(.36,.37,.38))
    for k,x in enumerate(np.linspace(x0-1.2,x1+1.2,15)):     # пары колонн: терракота и серый металл
        if abs(x-cx)<6.2: continue
        c=(.36,.115,.045) if k%2 else(.42,.44,.45);box('plain',x,0,z1+4.0,.30,H,.95,tint=c,skip='y+y-');solid(x,z1+4.0,.2,.5,0,9)
        if k%2: box('plain',x+.75,0,z1+3.4,.22,H,.6,tint=(.40,.13,.05),skip='y+y-')
    w=5.8;y0,y1=3.7,H+1.1      # гармошка над входом: белые складки, внизу шире
    for r_ in range(3):
        ya,yb=y0+(y1-y0)*r_/3,y0+(y1-y0)*(r_+1)/3;n=18
        for e in range(n):
            a,b=cx-w+2*w*e/n,cx-w+2*w*(e+1)/n;m=(a+b)/2;za,zb=z1+4.9+(.55 if r_%2 else 0),z1+4.9+(0 if r_%2 else .55);t=(.74,.73,.68)
            quad('plain',(a,ya,za),(m,ya,za+.42),(m,yb,zb+.42),(a,yb,zb),tint=t);quad('plain',(m,ya,za+.42),(b,ya,za),(b,yb,zb),(m,yb,zb+.42),tint=[v*.80 for v in t])
    box('plain',cx,y0-.3,z1+2.6,2*w,.35,5.2,tint=(.30,.31,.32));solid(cx,z1+5,w,.4,3.4,10)
    word('JASYL MALL',cx,H+1.5,z1+5.0,0,1,1.95,(.80,.80,.78),depth=.35);word('ФИТНЕС',cx-11.5,H+1.0,z1+5.3,0,1,1.25,(.78,.78,.76),depth=.25);word('АСХАНА',cx+11.6,H+1.0,z1+5.3,0,1,1.25,(.10,.40,.46),depth=.25)
    entr(cx,z1+.1,0,1,9,3.3);siege(cx,z1+.6,0,1,9)
    for x in(cx-7,cx,cx+7): box('pave',x,.0,z1+10.5,6.6,.10,9.5,tint=(.92,.50,.38),skip='y-')
    for x in(cx-10.6,cx+10.6,cx-3.6,cx+3.6): box('granite',x,0,z1+10.5,.9,.5,7.5,tint=(.60,.58,.55),skip='y-');box('plain',x,.4,z1+10.5,.7,.65,7.2,tint=(.06,.05,.035));solid(x,z1+10.5,.45,3.75,0,1.)
    gx,gz=x1+8.5,z1+7;cylf(gx,gz,3.2,0,.7,(.10,.065,.06),seg=20);solid(gx,gz,3,3,0,4);r=random.Random(4)      # металлический шар
    for a in np.linspace(0,math.pi,7)[:-1]: tube('steel',[(gx+2.6*math.cos(t)*math.cos(a),3.4+2.6*math.sin(t),gz+2.6*math.cos(t)*math.sin(a)) for t in np.linspace(0,6.2832,19)],.045,4,(.55,.57,.60))
    for y in(-1.7,-.85,0,.85,1.7): q=math.sqrt(2.6**2-y*y);tube('steel',[(gx+q*math.cos(t),3.4+y,gz+q*math.sin(t)) for t in np.linspace(0,6.2832,19)],.045,4,(.55,.57,.60))
    for _ in range(60): a,b=r.uniform(0,6.28),r.uniform(-1.2,1.2);box('steel',gx+2.6*math.cos(b)*math.cos(a),3.4+2.6*math.sin(b)-.3,gz+2.6*math.cos(b)*math.sin(a),r.uniform(.5,1.1),.6,.06,ry=math.pi/2-a,tint=(.66,.68,.72))
# ——— деловой центр за башнями: овальная синяя башня с пёстрым стеклом на тёмном подиуме ———
def petr():
    P=PB(8021);H=15.5;bw('fac_dark',P,4.4,H,(.13,.19,.25));bw('fac_shop',P,0,4.4,(.30,.31,.33));cn(P,4.2,.7,1.3,(.13,.14,.16));cn(P,H-.5,1.1,.35,(.62,.64,.66));roofp(P,H+.3);wallcol(P,16)
    for y in(8.,11.6): cn(P,y,.35,.12,(.60,.62,.64))
    cx,cz,a,b,HT=242.,156.,9.6,8.6,86.;S=40;r=random.Random(8);F=3.3
    for f in range(int(HT/F)+2):
        for e in range(S):
            t0,t1=e/S*6.2832,(e+1)/S*6.2832;tp=lambda t:HT-7*math.sin(t+.6);y0,y1=f*F,min((f+1)*F,max(tp(t0),tp(t1)))
            if y0>=min(tp(t0),tp(t1)): continue
            q=lambda t,y:(cx+a*math.cos(t),min(y,tp(t)),cz+b*math.sin(t));v=r.random();c=(.012,.085,.36) if v<.50 else(.03,.16,.52) if v<.74 else(.008,.03,.11) if v<.88 else(.16,.32,.50) if v<.955 else(.42,.28,.05) if v<.98 else(.004,.004,.005)
            quad('carglass' if v<.98 else 'dark',q(t1,y0),q(t0,y0),q(t0,y1),q(t1,y1),tint=c)
        if f and f%2==0: ring_=[(cx+(a+.05)*math.cos(t),f*F,cz+(b+.05)*math.sin(t)) for t in np.linspace(0,6.2832,33)];tube('steel',ring_,.05,3,(.40,.44,.50))
    for e in range(0,S,2): t=e/S*6.2832;box('steel',cx+(a+.04)*math.cos(t),4,cz+(b+.04)*math.sin(t),.08,HT-7*math.sin(t+.6)-4,.08,ry=-t,tint=(.40,.44,.50),skip='y+y-')
    poly('roof',orient([(cx+a*.97*math.cos(t),cz+b*.97*math.sin(t)) for t in np.linspace(0,6.2832,25)[:-1]]),HT-9,True,(.3,.31,.33));ring('plain',cx,cz,[(9.9,0),(9.9,4.6),(10.6,4.8),(10.6,5.4)],(.10,.11,.13),30);disc('plain',cx,cz,10.6,5.4,True,(.3,.3,.31),30)
    for e in range(12): t=e/12*6.2832;solid(cx+9*math.cos(t),cz+9*math.sin(t),2.6,.6,0,30,-t-math.pi/2)
    entr(cx+1.5,cz-10.6,0,-1,7,3.5);siege(cx+1.5,cz-10.8,0,-1,8,False);units(P,H+.3,6,3)
# ——— большой молл по фото: волнистый белый парапет, синие ленты стекла, каменный низ, лепестки-козырьки над стеклянными входами ———
MEGAP=[(-137.1,2439.7),(-133.5,2415.9),(-145.3,2416.0),(-146.5,2414.3),(-131.6,2410.0),(-134.3,2403.2),(-127.5,2401.2),(-133.7,2385.4),(-139.9,2387.3),(-141.3,2380.1),(-150.2,2383.7),(-144.0,2374.4),(-138.5,2354.4),(-169.9,2362.5),(-207.9,2367.0),(-213.7,2363.4),(-219.2,2362.2),(-225.1,2361.7),(-231.8,2362.5),(-236.9,2364.2),(-241.4,2367.7),(-301.2,2369.5),(-317.6,2366.3),(-331.9,2370.5),(-375.1,2371.8),(-368.7,2397.8),(-384.9,2407.1),(-386.8,2409.4),(-386.8,2413.5),(-384.3,2416.4),(-368.2,2424.4),(-373.8,2450.1),(-351.7,2449.4),(-345.0,2447.8),(-332.5,2441.9),(-327.1,2440.7),(-321.8,2440.5),(-317.1,2441.6),(-302.8,2447.1),(-290.3,2448.6),(-280.7,2447.5),(-263.7,2440.2),(-253.5,2438.5),(-244.9,2440.0),(-237.4,2443.2),(-207.6,2450.0),(-185.0,2449.2),(-162.7,2446.4)]
def mega():
    WT=(.80,.81,.80);WS=(.66,.67,.67);TN=(.50,.40,.29);BR=(.23,.165,.12);GL=(.13,.27,.46);r=random.Random(12)
    # торцы под входами спрямлены: на их месте стеклянные «носы»
    P=orient([p for p in MEGAP if not(p[0]>-151 and 2379<p[1]<2417) and not(p[0]<-368 and 2395<p[1]<2426)]);H=9.6
    wallcol(P,14);n=len(P);L=[edge(P,i) for i in range(n)];S=[0]
    for q in L: S.append(S[-1]+q[3])
    top=lambda s:12.3+.75*math.sin(s*.052)+.35*math.sin(s*.021+1)
    nn_=[]                                   # нормали в вершинах, чтобы волна шла без щелей
    for i in range(n): m=L[i-1][2]+L[i][2];m=m/max(.35,np.linalg.norm(m));m=m/max(.6,float(m@L[i][2]));nn_.append(m)
    qf=lambda m,a,b,c,d,**kw:quad(m,b,a,d,c,**kw)
    for i in range(n):
        a,u,nv,l=L[i];b=a+u*l;K=max(1,int(round(l/8.5)));ry=math.atan2(nv[0],nv[1]);na,nb=nn_[i],nn_[(i+1)%n]
        at=lambda k,d:(a+u*l*k/K)+(na+(nb-na)*k/K)*d
        for k in range(K):
            p,q=at(k,0),at(k+1,0);s0,s1=S[i]+l*k/K,S[i]+l*(k+1)/K;w=l/K;id_=int(s0//8.5);kind=(id_*7+id_//5)%9;big=w>5.5
            Q=lambda m,d0,y0,d1,y1,t,uv=None:(lambda A,B,C,D:quad(m,(A[0],y0,A[1]),(B[0],y0,B[1]),(C[0],y1,C[1]),(D[0],y1,D[1]),tint=t,uv=uv or [(s0,y0),(s1,y0),(s1,y1),(s0,y1)]))(at(k,d0),at(k+1,d0),at(k+1,d1),at(k,d1))
            # низ: полосы песочного и бурого камня, витрины
            shop=big and kind not in(2,6)
            for e in range(4): Q('stone',.02+.05*(e%2),e*1.02,.02+.05*(e%2),e*1.02+1.02,TN if e%2 else BR)
            if shop: c=(p+q)/2+nv*.16;box('fac_shop',c[0],.35,c[1],w-1.1,3.35,.12,ry=ry,tint=(.20,.25,.28),skip='z-');box('plain',c[0]+nv[0]*.5,3.75,c[1]+nv[1]*.5,w-.6,.28,1.2,ry=ry,tint=(.30,.31,.32))
            # белый пояс, лента синего стекла в раме, глухие панели с выцветшими плакатами
            Q('plain',.20,4.08,.20,5.1,WT);Q('plain',.02,4.08,.20,4.08,WS)
            if big and kind in(2,6):
                Q('panel',.20,5.1,.20,H,(.70,.71,.71));c=(p+q)/2+nv*.30
                if kind==2:
                    t=r.choice([(.42,.10,.09),(.08,.22,.36),(.46,.32,.07),(.12,.30,.20)]);box('plain',c[0],5.5,c[1],w*.62,3.5,.10,ry=ry,tint=t,skip='z-')
                    for e in range(3): o=c+u*w*(-.17+.17*e)+nv*.07;box('plain',o[0],5.9+.5*e,o[1],w*.12,1.0+.45*e,.05,ry=ry,tint=[min(.8,v*1.9) for v in t],skip='z-')
                else:
                    for e in range(5): o=c+u*w*(-.34+.17*e);box('fac_blue',o[0],5.3,o[1],w*.055,4.0,.08,ry=ry,tint=(.16,.42,.46),skip='z-')
            else:
                Q('fac_blue',.04,5.1,.04,H,GL);Q('plain',.20,5.1,.04,5.1,WS);Q('plain',.04,H,.20,H,WS)
                for e,wd in((0,.34),(.5,.10)): o=at(k+e,.12);box('plain',o[0],5.1,o[1],wd,H-5.1,.18,ry=ry,tint=WT if e==0 else (.22,.25,.28),skip='y+y-z-')
                if r.random()<.30: o=at(k+r.uniform(.2,.8),.06);box('dark',o[0],5.6+r.random()*1.2,o[1],r.uniform(.9,1.9),r.uniform(1.1,2.0),.05,ry=ry,skip='z-')
            # узорная полоса и волна парапета с наклоном наружу
            Q('panel',.20,H,.20,H+1.0,(.74,.74,.72));t0,t1=top(s0),top(s1)
            A,B,C,D=at(k,.20),at(k+1,.20),at(k+1,1.15),at(k,1.15);qf('plain',(B[0],H+1.,B[1]),(A[0],H+1.,A[1]),(D[0],H+1.35,D[1]),(C[0],H+1.35,C[1]),tint=(.44,.45,.45))
            E,F=at(k+1,1.45),at(k,1.45);qf('plain',(C[0],H+1.35,C[1]),(D[0],H+1.35,D[1]),(F[0],t0,F[1]),(E[0],t1,E[1]),tint=WT)
            G,I=at(k+1,.35),at(k,.35);qf('snow',(E[0],t1,E[1]),(F[0],t0,F[1]),(I[0],t0+.05,I[1]),(G[0],t1+.05,G[1]),tint=(.62,.62,.61));qf('plain',(I[0],H+1.2,I[1]),(G[0],H+1.2,G[1]),(G[0],t1,G[1]),(I[0],t0,I[1]),tint=WS)
    poly('roof',P,H+1.3,True,(.36,.36,.37));units(P,H+1.3,16,4)
    # гребень с зенитными окнами вдоль всего здания
    Y=H+1.4;zc=lambda x:2406+3*math.sin((x+128)*.02);pr=lambda x:13+5.5*math.cos((x+128)*.049);X=np.linspace(-372,-140,40);SG=9
    def pt(x,j): w=pr(x);v=j/SG*2-1;return (x,Y+6.2*(1-v*v)**.72*(.8+.2*math.cos((x+128)*.049)),zc(x)+v*w)
    for k in range(len(X)-1):
        for j in range(SG):
            g=j in(2,6) and k%7!=5;quad('glass' if g else 'plain',pt(X[k],j),pt(X[k],j+1),pt(X[k+1],j+1),pt(X[k+1],j),tint=((.16,.22,.27) if k%2 else(.5,.53,.56)) if g else ((.40,.41,.42) if (j+k)%2 else (.44,.45,.46)))
    # входы-лепестки
    for ex,d,tree in((-137,1,1),(-373,-1,0)):
        z=zc(ex)+(0 if d>0 else 3);x0=ex-d*13;LN=34.;w=lambda t:18+9*math.sin(t*1.25);hc=lambda t:16.6+5.6*t*t;yb=lambda t:11.6+.5*t
        def sh(v,t,off=0.,iw=0.): q=1-abs(v)**2.3;return (x0+d*LN*t*(.70+.30*(1-v*v)),yb(t)+(hc(t)-yb(t))*q+off,z+v*(w(t)-iw))
        N,M=18,8;V=[2*i/N-1 for i in range(N+1)];F_=lambda a,b,c,e:(a,b,c,e) if d>0 else(b,a,e,c)
        for j in range(M):
            for i in range(N):
                t0,t1=j/M,(j+1)/M;a,b,c,e=sh(V[i],t0),sh(V[i+1],t0),sh(V[i+1],t1),sh(V[i],t1);quad('plain',*F_(a,b,c,e),tint=(.72,.73,.73) if (i+j)%2 else(.76,.77,.77))
                a,b,c,e=[sh(V[i+o],t,-1.25,.9) for o,t in((0,t0),(1,t0),(1,t1),(0,t1))];quad('plain',*F_(b,a,e,c),tint=(.52,.35,.10) if i%2 else(.47,.31,.085))
        for i in range(N): a,b=sh(V[i],1),sh(V[i+1],1);c,e=sh(V[i+1],1,-1.25,.9),sh(V[i],1,-1.25,.9);quad('plain',*F_(e,c,b,a),tint=(.84,.85,.84))
        for v in(-1,1):
            for j in range(M): a,b=sh(v,j/M),sh(v,(j+1)/M);c,e=sh(v,(j+1)/M,-1.25,.9),sh(v,j/M,-1.25,.9);quad('plain',a,b,c,e,tint=(.80,.81,.80),two=True)
        # наклонный стеклянный барабан, верх упирается в козырёк
        cx=ex-d*4;K=26;RY=[(0,12.6),(4.4,12.9),(4.8,13.4),(8.5,14.8),(12.5,16.4),(16.5,18.0),(20.5,19.4)]
        def ceil(px,pz): v=max(-.97,min(.97,(pz-z)/20));t=max(0,min(1,(px-x0)*d/(LN*(.70+.30*(1-v*v)))));return sh(v,t,-1.2,.9)[1]
        for e in range(K):
            a0,a1=[-1.62+3.24*q/K for q in(e,e+1)]
            for (y0,r0),(y1,r1) in zip(RY,RY[1:]):
                def pp(a,y,rr): px,pz=cx+d*rr*math.cos(a),z+rr*math.sin(a)*1.05;return (px,min(y,ceil(px,pz)),pz)
                a,b,c,f=pp(a0,y0,r0),pp(a1,y0,r0),pp(a1,y1,r1),pp(a0,y1,r1)
                if c[1]-b[1]<.05 and f[1]-a[1]<.05: continue
                m,t=('plain',(.78,.79,.78)) if y0==4.4 else('fac_adp',(.16,.25,.30) if r.random()<.86 else(.05,.06,.07));quad(m,*(F_(b,a,f,c)),tint=t,uv=[(a1*14,b[1]),(a0*14,a[1]),(a0*14,f[1]),(a1*14,c[1])] if d>0 else [(a0*14,a[1]),(a1*14,b[1]),(a1*14,c[1]),(a0*14,f[1])])
            if e%2==0:
                q=[(cx+d*(rr+.07)*math.cos(a0),y,z+(rr+.07)*math.sin(a0)*1.05) for y,rr in RY];q=[(x_,min(y,ceil(x_,z_)),z_) for x_,y,z_ in q];tube('steel',q,.07,4,(.55,.57,.59))
        for y,rr in RY[3:6]: q=[(cx+d*(rr+.06)*math.cos(a),y,z+(rr+.06)*math.sin(a)*1.05) for a in np.linspace(-1.62,1.62,25)];tube('steel',[v for v in q if v[1]<ceil(v[0],v[2])],.05,4,(.55,.57,.59))
        for a in np.linspace(-1.4,1.4,9): solid(cx+d*11.6*math.cos(a),z+12.2*math.sin(a),.9,2.3,0,12,math.atan2(-math.sin(a)*d,math.cos(a))) if abs(a)>.3 else None
        solid(cx+d*11.9,z,.5,4,3.4,14);word('АЛЫП',cx+d*17.6,8.6,z,d,0,3.4,(.62,.07,.05),depth=.4)
        # навес над дверями, вход, следы драки
        box('plain',cx+d*15.6,4.35,z,7.5,.30,17,tint=(.80,.81,.80));box('snow',cx+d*15.6,4.65,z,7.3,.16,16.8,tint=(.62,.62,.61))
        for s in(-7,-3.6,3.6,7): box('plain',cx+d*14.6,0,z+s,.55,4.4,.55,tint=(.84,.85,.84),bev=.05);solid(cx+d*14.6,z+s,.3,.3,0,4.4)
        entr(cx+d*13.0,z,d,0,9,3.4);siege(cx+d*13.6,z,d,0,9,sign='ration')
        if tree:                              # белые колонны-деревья
            for s in(-15.5,15.5):
                bx,bz=x0+d*28,z+s;cyl('plain',(bx,0,bz),(bx,7,bz),.62,.5,10,(.80,.81,.80));solid(bx,bz,.6,.6,0,12)
                for dx,dz in((-7,-3.5),(-6,4),(4.5,-4),(5,3)): px,pz=bx+dx*d,bz+dz;v=max(-.96,min(.96,(pz-z)/25));yy=max(9,ceil(px,pz)-.2);cyl('plain',(bx,6.4,bz),(px,yy,pz),.40,.20,8,(.80,.81,.80))
    # козырьки-линзы над боковыми входами
    for x,z,nz in((-225,2361.4,-1),(-318,2365.8,-1),(-323,2440.8,1),(-253,2438.9,1)):
        A=[(x+17*math.cos(a),z+nz*(10.5*math.sin(a)**1.0-.6)) for a in np.linspace(0,math.pi,17)];Q=orient(A);poly('plain',Q,9.0,True,WT);poly('plain',Q,8.55,False,(.62,.63,.63));bw('plain',Q,8.5,9.05,(.84,.85,.84))
        for s in(-1,1): cyl('plain',(x+s*4.5,0,z+nz*6.8),(x+s*9.5,8.6,z+nz*4.6),.30,.24,8,(.80,.81,.80));solid(x+s*5,z+nz*6.7,.5,.5,0,8)
        box('fac_adp',x,0,z+nz*.55,17,8.2,.5,tint=(.12,.20,.27));entr(x,z+nz*.8,0,nz,7,3.3);siege(x,z+nz*1.2,0,nz,8,False)
    # конус-маяк с рестораном наверху, пилоны с афишами, фонари стоянки
    lathe('plain',[(4.2,0),(3.0,9),(1.8,20),(.9,31),(.2,42)],-119,0,2444,14,(.84,.86,.88));solid(-119,2444,3.4,3.4,0,30);lathe('gold',[(1.9,17.4),(6.4,18.2),(6.9,19.4),(6.2,20.4),(1.7,21)],-119,0,2444,24,(.42,.25,.10))
    for x,z,c in((-104,2384,(.42,.08,.06)),(-398,2392,(.08,.22,.38)),(-398,2424,(.46,.32,.06))):
        box('plain',x,0,z,.9,9.5,3.4,tint=(.16,.17,.18));[box('plain',x,1.4+e*1.6,z,.98,1.25,3.0,tint=(.70,.71,.70) if e%2 else c) for e in range(5)];solid(x,z,.6,1.8,0,9)
    for x in range(-360,-150,42):
        for z in(2470,): cyl('steel',(x,0,z),(x,8.5,z),.10,.07,6,(.42,.44,.46));box('steel',x,8.4,z,2.6,.12,.3,tint=(.42,.44,.46));solid(x,z,.15,.15,0,8)
# ——— мечети: стоят целыми, свет тёплый ———
WH=(.86,.85,.82);ST=(.74,.69,.60)
def arcade(a,b,h,n,ah,aw,dp,t,m='plain',back=True):
    """стена с арками: столбы, дуги, свод; a->b, лицевая сторона слева от направления"""
    a,b=np.array(a,float),np.array(b,float);l=np.linalg.norm(b-a);u=(b-a)/l;nn=np.array([-u[1],u[0]]);w=l/n;V=lambda s,y,d=0:(a[0]+u[0]*s-nn[0]*d,y,a[1]+u[1]*s-nn[1]*d);r=aw/2;ys=ah-r;K=8
    for k in range(n):
        s0=k*w;c=s0+w/2;quad(m,V(s0,0),V(c-r,0),V(c-r,h),V(s0,h),tint=t);quad(m,V(c+r,0),V(s0+w,0),V(s0+w,h),V(c+r,h),tint=t);A=[(c-r*math.cos(q),ys+r*math.sin(q)) for q in np.linspace(0,math.pi,K+1)]
        for (x0,y0),(x1,y1) in zip(A,A[1:]): quad(m,V(x0,y0),V(x1,y1),V(x1,h),V(x0,h),tint=t);quad(m,V(x0,y0),V(x0,y0,dp),V(x1,y1,dp),V(x1,y1),tint=[v*.86 for v in t])
        quad(m,V(c-r,0),V(c-r,0,dp),V(c-r,ys,dp),V(c-r,ys),tint=[v*.86 for v in t]);quad(m,V(c+r,0,dp),V(c+r,0),V(c+r,ys),V(c+r,ys,dp),tint=[v*.86 for v in t])
        for s in(c-r-.3,): cylf(*[V(s0,0,-.12)[q] for q in(0,2)],.34,0,h*.86,t,m,8)
        if back:
            quad(m,V(s0,0,dp),V(s0+w,0,dp),V(s0+w,h,dp),V(s0,h,dp),tint=[v*.80 for v in t]);q=V(c,1.4,dp-.06);ry=math.atan2(nn[0],nn[1]);box('emit',q[0],1.6,q[2],aw*.34,ys*.62,.06,ry=ry,tint=(.34,.19,.07))
    quad(m,V(0,h),V(l,h),V(l,h,dp),V(0,h,dp),tint=t);mm=(a+b)/2-nn*.4;solid(mm[0],mm[1],l/2,.4,0,h,math.atan2(-u[1],u[0]))
def minaret(x,z,H,r,t,cap,sq=True):
    y=H*.30
    if sq: box('plain',x,0,z,r*3.6,H*.12,r*3.6,tint=t);box('plain',x,H*.12,z,r*3.9,.5,r*3.9,tint=t);ring('plain',x,z,[(r*1.95,H*.12+.5),(r*1.95,H*.19),(r*1.35,H*.225)],t,8,.3927,6.6759);solid(x,z,r*1.8,r*1.8,0,20)
    lathe('plain',[(r*1.35,H*.12),(r*1.1,H*.36),(r*1.7,H*.375),(r*1.75,H*.40),(r*.98,H*.405),(r*.86,H*.66),(r*1.45,H*.675),(r*1.5,H*.70),(r*.74,H*.705),(r*.66,H*.90),(r*.95,H*.905),(r*.95,H*.92)],x,0,z,14,t);lathe(cap[0],[(r*.86,H*.92),(r*.92,H*.94),(r*.6,H*.965),(r*.12,H*.985),(.05,H*1.02)],x,0,z,14,cap[1])
    for y_ in(.405,.705): 
        for k in range(8): a=k/8*6.283;box('emit',x+r*1.02*math.cos(a),H*y_+.5,z+r*1.02*math.sin(a),.22,.5,.22,tint=(.40,.24,.10))
def dome(x,z,r,y,cap,rib=0,h=1.0,drum=0,t=WH,seg=28):
    if drum: ring('plain',x,z,[(r*1.02,y),(r*1.02,y+drum),(r*1.08,y+drum+.2),(r*1.0,y+drum+.5)],t,seg);[box('emit',x+r*1.03*math.cos(a),y+drum*.25,z+r*1.03*math.sin(a),r*.10,drum*.5,.1,ry=math.pi/2-a,tint=(.36,.20,.08)) for a in np.linspace(0,6.2832,17)[:-1]];y+=drum+.4
    pr=[(r*math.cos(q)*(1+.05*math.sin(2*q)),r*h*math.sin(q)+(r*.16*max(0,(q-1.2)/.37)**2)) for q in np.linspace(0,1.5707,11)];lathe(cap[0],pr,x,y,z,seg,cap[1]);tip=y+pr[-1][1];cyl('gold',(x,tip-.1,z),(x,tip+r*.22,z),max(.05,r*.018),.02,6,(.7,.5,.15))
    for k in range(rib): a=k/rib*6.2832;tube('plain',[(x+q[0]*1.004*math.cos(a),y+q[1]*1.004,z+q[0]*1.004*math.sin(a)) for q in pr[:-1]],r*.012,4,[min(.9,v*2.2) for v in cap[1]])
def nur():
    nur_sq()      # белая аркада, золотой купол, четыре минарета; фасад на -z
    G_=('gold',(.80,.52,.12));w=31;arcade((w,-20),(-w,-20),10.5,13,8.6,3.4,3.2,WH);arcade((-w,-20),(-w,-14),10.5,1,8.6,3.4,3,WH);arcade((w,-14),(w,-20),10.5,1,8.6,3.4,3,WH)
    P=orient([(-20,-17),(20,-17),(20,22),(-20,22)]);bw('plain',P,0,13.5,WH);roofp(P,13.5,(.72,.72,.70));wallcol(P,14);cn(P,12.9,.7,.4,WH)
    for s in(-1,1): arcade((s*20,-15) if s<0 else (20,21),(s*20,21) if s<0 else (20,-15),11,6,8.4,3.4,.8,WH)
    arcade((20.2,22.2),(-20.2,22.2),11,7,8.4,3.4,.8,WH);arcade((5.2,-22.5),(-5.2,-22.5),15,1,12.4,7.4,4,WH);box('plain',0,13.5,-18.6,10.4,1.6,7.8,tint=WH)
    P2=orient([(-13,-11),(13,-11),(13,15),(-13,15)]);bw('plain',P2,13.5,18,WH);roofp(P2,18,(.72,.72,.70));dome(0,2,8.6,18,G_,0,1.05,3.0)
    for x,z in((-15.5,-12.5),(15.5,-12.5),(-15.5,17),(15.5,17)): dome(x,z,2.6,13.5,('plain',WH),0,.9,.8,seg=16)
    for x in(-26,-20.5,-10,10,20.5,26): dome(x,-18.3,1.6,10.5,('plain',WH),0,.9,.4,seg=14)
    for x,z,H in((-w-2.4,-18.5,50),(w+2.4,-18.5,50),(-15,10,40),(15,10,40)): minaret(x,z,H,1.75 if H>45 else 1.25,WH,G_,H>45)
    for x in(-24,-12,12,24): light(x,3,-23.5,(1,.62,.30),306,.5)
    light(0,5,-26,(1,.62,.30),510,.5);[light(x,16,z,(1,.66,.34),306,.5) for x,z in((-12,-13),(12,-13),(0,-14))];box('granite',0,.0,-24.5,13,.18,5,tint=(.6,.6,.6))
def nur_sq():   # площадь перед мечетью: розовая плитка, фонари, ели в клумбах (местные координаты: фасад на -z)
    t=(1.0,.70,.62)
    for x0,x1,z0,z1 in((-46,46,-88,-25),): poly('pave',orient([(x0,z0),(x1,z0),(x1,z1),(x0,z1)]),.035,True,t)
    for z in(-80,-52): poly('concrete',orient([(-46,z),(46,z),(46,z+2.6),(-46,z+2.6)]),.05,True,(.72,.72,.72));[poly('concrete',orient([(-46,q),(46,q),(46,q+.16),(-46,q+.16)]),.065,True,(1.,.98,.94)) for q in(z-.1,z+2.55)]
    for x in(-30,-10,10,30):
        for z in(-72,-44,-30):
            box('dark',x,0,z,.34,.5,.34);cyl('dark',(x,.5,z),(x,3.6,z),.07,.05,7);solid(x,z,.15,.15,0,3)
            for k,(u,y) in enumerate(((0,3.75),(-.55,3.2),(.55,3.2))): cyl('emit',(x+u,y,z),(x+u,y+.42,z),.10,.17,6,(.62,.40,.17));cyl('dark',(x+u,y+.42,z),(x+u,y+.62,z),.21,.03,6);box('dark',x+u/2,3.12,z,abs(u)+.05,.05,.05)
            light(x,3.4,z,(1,.66,.34),150,.3)
    r=random.Random(5)
    for cx,cz in((-20,-62),(20,-62),(-38,-38),(38,-38)):
        for e in range(18): a=e/18*6.2832;box('granite',cx+5.4*math.cos(a),0,cz+5.4*math.sin(a),1.95,.34,.3,ry=-a-math.pi/2,tint=(.66,.62,.57),skip='y-')
        poly('snow',orient([(cx+5.2*math.cos(a),cz+5.2*math.sin(a)) for a in np.linspace(0,6.2832,19)[:-1]]),.26,True,(.60,.60,.59))
        for e in range(4):
            a=e*1.57+.4;x,z=cx+2.7*math.cos(a),cz+2.7*math.sin(a);h=r.uniform(5.5,8.5);cyl('bark',(x,0,z),(x,1.2,z),.16,.15,6,(.5,.4,.3));solid(x,z,.35,.35,0,4)
            for i in range(6): f=i/6;lathe('plain',[(1.75*(1-f)+.28,0),(.28,h*.24),(.02,h*.26)],x,.8+f*(h-1.5),z,9,(.028,.085,.045));lathe('snow',[(1.45*(1-f)+.2,h*.05),(.22,h*.245),(.02,h*.27)],x,.82+f*(h-1.5),z,9,(.50,.52,.52)) if i%2 else None
    for x,z,ry in((-10,-58,1.57),(10,-58,1.57),(-10,-38,1.57),(10,-38,1.57)): bench(x,z,ry)
def grand():    # двор с галереями, синие купола, минареты; ось x: вход -> зал
    B_=('dome',(.045,.17,.46));t=(.80,.76,.68);w=30
    arcade((-66,-w),(-6,-w),11,14,8.6,3.0,3,t);arcade((-6,w),(-66,w),11,14,8.6,3.0,3,t)
    arcade((-66,w),(-66,-w),11,14,8.6,3.0,3,t);arcade((-6.2,-w+4),(-6.2,w-4),12,12,9,3.0,.8,t)
    for a,b in(((-6,-w+5),(-62,-w+5)),((-62,w-5),(-6,w-5)),((-61,-w+5),(-61,w-5))): arcade(a,b,10.4,10,8.2,3.8,3,t)
    for x in np.linspace(-62,-10,14):
        for s in(-1,1): dome(x,s*(w-2.6),1.75,11,('plain',t),0,.95,.3,seg=12)
    for z in np.linspace(-24,24,12): dome(-63.4,z,1.75,11,('plain',t),0,.95,.3,seg=12)
    arcade((-69.5,7),(-69.5,-7),18,1,15,9.4,6,t);box('plain',-66,18,0,8,1.4,14.6,tint=t);dome(-66,0,4.6,19.4,B_,12,.95,1.6)
    for z in(-20,20): dome(-63.5,z,3.6,12,B_,12,.95,1.4)
    X0,X1=-5,61;P=orient([(X0,-34),(X1,-34),(X1,34),(X0,34)]);bw('plain',P,0,21,t);roofp(P,21,(.66,.64,.6));wallcol(P,21);cn(P,20.2,1.0,.6,t)
    arcade((X0,-34.2),(X1,-34.2),17,9,14.4,4.8,1.0,t);arcade((X1,34.2),(X0,34.2),17,9,14.4,4.8,1.0,t);arcade((X1+.2,-34),(X1+.2,34),17,9,14.4,4.8,1.0,t)
    c=28;O=lambda r:orient([(c+r*math.cos(a+.3927),r*math.sin(a+.3927)) for a in np.linspace(0,6.2832,9)[:-1]])
    bw('plain',O(27),21,29,t);roofp(O(27),29,(.66,.64,.6));cn(O(27),28.4,.8,.5,t);bw('plain',O(23.5),29,34,t);roofp(O(23.5),34,(.66,.64,.6));cn(O(23.5),33.4,.8,.5,t);dome(c,0,19.5,34,B_,32,.98,5.0,t,40)
    for x,z in((2.5,-26),(2.5,26),(53,-26),(53,26)): dome(x,z,6.4,21,B_,16,.98,2.4,t,22)
    for x,z in((-66,-w-1),(-66,w+1),(-3,-w-7),(-3,w+7)): minaret(x,z,96,2.6,t,B_)
    for x in np.linspace(-58,-12,5):
        for s in(-1,1): light(x,3,s*(w+3.5),(1,.62,.30),374,.6)
    [light(-73,4,z,(1,.62,.30),510,.6) for z in(-12,0,12)];[light(c+30*math.cos(a),24,30*math.sin(a),(1,.66,.34),544,.6) for a in np.linspace(0,6.28,9)[:-1]];[light(x,4,s*39,(1,.62,.30),442,.6) for x in(6,28,50) for s in(-1,1)]
import decay
def siege(x,z,nx,nz,w=9,fire=True,sign='food1'):
    """вход, за который дрались: мешки, тележки, доски, шины, бочка с огнём, пустая касса с табличкой"""
    n=np.array([nx,nz],float);n/=np.linalg.norm(n);u=np.array([n[1],-n[0]]);ry=math.atan2(n[0],n[1]);at=lambda a,b:np.array([x,z])+u*a+n*b;r=RN
    for a in np.arange(-w*.5,w*.5,1.3):      # забитые досками двери
        if abs(a)<1.: continue
        for y in(.4,1.05,1.7,2.3): c=at(a+.6,.42);box('wood',c[0],y,c[1],1.5,.2,.05,ry=ry,rz=r.uniform(-.13,.13),tint=(.75,.6,.42))
    for a,b in((-w*.62,4.6),(w*.55,5.2)): c=at(a,b);sandbags(c[0],c[1],ry+r.uniform(-.2,.2),4,4)
    for k in range(5):                       # тележки
        c=at(r.uniform(-w*.7,w*.7),r.uniform(5,9));t=r.uniform(0,6.28);q=.0 if r.random()<.6 else .28
        for y,W_,D_ in((.42,.5,.8),(.95,.6,.95)): box('steel',c[0],y-q,c[1],W_,.035,D_,ry=t,tint=(.55,.57,.6))
        for sx in(-.25,.25):
            for sz in(-.4,.4): v=np.array([sx*math.cos(t)+sz*math.sin(t),-sx*math.sin(t)+sz*math.cos(t)]);box('steel',c[0]+v[0],.05,c[1]+v[1],.03,.95-q,.03,ry=t,tint=(.5,.52,.55))
        for sx in(-.28,.28): v=np.array([sx*math.cos(t),-sx*math.sin(t)]);box('steel',c[0]+v[0],.62-q,c[1]+v[1],.02,.3,.85,ry=t,tint=(.5,.52,.55))
    for k in range(4): c=at(w*.75+r.uniform(-.8,.8),3+r.uniform(-.8,.8));decay.tyre(c[0],c[1],.2*(k%2))
    c=at(-w*.8,2.2);crate(c[0],c[1],.8,.3);c=at(-w*.8+.8,2.6);crate(c[0],c[1],.6,.9)
    c=at(-w*.25,7.6)
    barrel(c[0],c[1])
    if fire: kit.FIRES.append([round(float(c[0]),2),0,round(float(c[1]),2)]) if 0 else None;box('emit',c[0],.88,c[1],.42,.05,.42,tint=(1.,.42,.08));light(c[0],1.5,c[1],(1,.5,.16),120,.2)
    c=at(0,1.9)
    try: boardb(sign,c[0]+u[0]*w*.33,1.5,c[1]+u[1]*w*.33,ry,1.6,.8)
    except Exception as e: print('табличка',e)
    c=at(w*.2,4);rubble(float(c[0]),float(c[1]),9,.5,0,'concrete',(.7,.7,.7),1.6)
def soot(x,z,nx,nz,y0,w,h):
    """копоть над окнами: был пожар"""
    n=np.array([nx,nz],float);n/=np.linalg.norm(n);u=np.array([n[1],-n[0]]);r=RN
    for k in range(5):
        a=(k-2)*w/5+r.uniform(-.4,.4);W_=w/5*r.uniform(.7,1.2);H_=h*r.uniform(.5,1.);p=np.array([x,z])+u*a+n*.14;q0,q1=p-u*W_/2,p+u*W_/2;m=p+u*r.uniform(-.3,.3)
        quad('dark',(q0[0],y0,q0[1]),(q1[0],y0,q1[1]),(m[0]+u[0]*W_*.2,y0+H_,m[1]+u[1]*W_*.2),(m[0]-u[0]*W_*.2,y0+H_,m[1]-u[1]*W_*.2),tint=(.02,.018,.016))
# ——— жилой дом охристого цвета: целый, окна горят ———
YL=(.60,.37,.085);TR_=(.43,.115,.035);BRW=(.10,.055,.045);WHT=(.74,.75,.75)
def gwin(a,u,n,s,y,w,h,k,lit,pr=.07):
    """окно с белой рамой: a — угол стены, s — середина вдоль стены"""
    ry=math.atan2(n[0],n[1]);c=a+u*s+n*pr*.5;box('plain',c[0],y,c[1],w,h,pr,ry=ry,tint=WHT,skip='z-');c=a+u*s+n*(pr+.012);box('snow',c[0],y-.05,c[1],w+.16,.07,.16,ry=ry,tint=(.62,.62,.61),skip='z-')
    p=w/k
    for e in range(k):
        m=a+u*(s-w/2+p*(e+.5))+n*(pr+.012);q0,q1=m-u*(p/2-.055),m+u*(p/2-.055);y0,y1=y+.07,y+h-.07
        quad('emit' if lit else 'carglass',(q0[0],y0,q0[1]),(q1[0],y0,q1[1]),(q1[0],y1,q1[1]),(q0[0],y1,q0[1]),tint=lit or (.06,.075,.09))
def rail(a,u,n,s,y,w,d):
    """балкон: плита, решётка с трёх сторон"""
    ry=math.atan2(n[0],n[1]);c=a+u*s+n*d/2;box('plain',c[0],y-.14,c[1],w,.14,d,ry=ry,tint=(.55,.36,.12));P=[a+u*(s-w/2+.04),a+u*(s-w/2+.04)+n*(d-.05),a+u*(s+w/2-.04)+n*(d-.05),a+u*(s+w/2-.04)]
    for p,q in zip(P,P[1:]):
        l=np.linalg.norm(q-p);v=(q-p)/l;r_=math.atan2(-v[1],v[0]);m=(p+q)/2
        for yy in(.06,.5,1.0): box('steel',m[0],y+yy,m[1],l,.045,.045,ry=r_,tint=(.62,.60,.56))
        for e in np.arange(.2,l,.40): g=p+v*e;box('steel',g[0],y+.06,g[1],.025,.95,.025,ry=r_,tint=(.62,.60,.56),skip='y+y-')
def zigzag():
    global ZIGP
    r=random.Random(12);F=3.15;LT=lambda p=.55:None if r.random()>p*.62 else r.choice(((.27,.145,.05),(.31,.18,.07),(.24,.12,.04),(.28,.19,.10),(.20,.13,.075)))
    C=[(-1672.7,466.0),(-1669.8,466.2),(-1654.7,480.1),(-1670.1,497.6),(-1666.7,505.5),(-1653.7,515.0),(-1655.2,517.8),(-1649.9,522.4),(-1644.0,513.1),(-1660.7,499.2),(-1642.4,478.4),(-1669.9,453.9),(-1677.6,462.1)]
    ZIGP=C;v=lambda *p:np.array(p,float);uA=v(27.5,24.5);uA/=np.linalg.norm(uA);nA=v(-uA[1],uA[0])
    # три объёма: башня у парка, средняя часть, дальняя башня
    a0,a1=v(-1669.9,453.9),v(-1677.6,462.1);T1=orient([tuple(p) for p in(a0,a0+uA*15.5,a1+uA*15.5,a1)])
    M=orient([tuple(p) for p in(a0+uA*15.5,v(-1642.4,478.4),v(-1660.7,499.2),v(-1655.3,503.7),v(-1663.2,511.2),v(-1669.2,504.6),v(-1670.1,497.6),v(-1654.7,480.1),a1+uA*15.5)])
    b1,b0=v(-1644.0,513.1),v(-1649.9,522.4);uC=v(-1655.3,503.7)-b1;uC/=np.linalg.norm(uC);LC=np.linalg.norm(v(-1655.3,503.7)-b1);T2=orient([tuple(p) for p in(b1,b1+uC*LC,b0+uC*LC*.98,b0)])
    def wing(P,fl,tower,ends,seed):
        r.seed(seed);H=3.0+fl*F;top=H+(2.3 if tower else 1.3);bw('plain',P,0,3.0,BRW);cn(P,2.9,.16,.12,(.36,.24,.12));bw('plain',P,3.0,top,YL,[H]);roofp(P,top,(.46,.46,.46));wallcol(P,30);cn(P,top-.18,.24,.14,(.50,.33,.10))
        for q in range(len(P)):
            a,u,n,l=edge(P,q);m=a+u*l/2
            if l<3.2 or any(np.linalg.norm(m-e)<1.2 for e in SEAM): continue
            ry=math.atan2(n[0],n[1]);en=[e for e in ends if np.linalg.norm(m-e)<1.5]
            if en:      # торец башни: закруглённые лоджии, терракотовая ниша с балконами, охристый выступ
                f=1 if (a1+a0)[0]/2==en[0][0] else -1;S=lambda t:t if f>0 else l-t;R_=1.7;k=l/11.2
                c=a+u*S(R_*.9);A0=math.atan2(n[1],n[0]);sg=-f
                for i in range(fl+1):
                    y=3.0+i*F
                    if i==fl: ring('plain',c[0],c[1],[(R_,y),(R_,top)],YL,18,A0-2.2,A0+2.2);disc('roof',c[0],c[1],R_,top,True,(.46,.46,.46),18);break
                    ring('plain',c[0],c[1],[(R_,y),(R_,y+1.05)],YL,18,A0-2.2,A0+2.2);ring('plain',c[0],c[1],[(R_,y+2.6),(R_,y+F)],YL,18,A0-2.2,A0+2.2);lt=LT(.5)
                    ring('emit' if lt else'carglass',c[0],c[1],[(R_-.07,y+1.05),(R_-.07,y+2.6)],lt or(.07,.09,.10),18,A0-2.2,A0+2.2)
                    for e in range(12): t=A0-2.1+e*4.2/11;box('plain',c[0]+(R_-.02)*math.cos(t),y+1.05,c[1]+(R_-.02)*math.sin(t),.07,1.55,.07,ry=-t,tint=WHT,skip='y+y-')
                ring('plain',c[0],c[1],[(R_+.05,0),(R_+.05,3.0)],BRW,18,A0-2.2,A0+2.2)
                s0,s1=3.3*k,7.3*k;mm=a+u*S((s0+s1)/2)+n*.05;box('plain',mm[0],3.0,mm[1],s1-s0+.9,H-3.0,.10,ry=ry,tint=TR_,skip='z-')
                w1=l-s1-.45;c2=a+u*S(s1+.45+w1/2)+n*.55;box('plain',c2[0],0,c2[1],w1,3.0,1.1,ry=ry,tint=BRW,skip='z-');box('plain',c2[0],3.0,c2[1],w1,top-2.98,1.1,ry=ry,tint=YL,skip='z-')
                a_=a+n*1.1
                for i in range(fl):
                    y=3.0+i*F
                    gwin(a_,u,n,S(s1+.45+w1*.32),y+.95,1.75,1.6,3,LT());gwin(a_,u,n,S(s1+.45+w1*.78),y+1.0,1.15,1.5,2,LT())
                    for t in(5.05,6.35): gwin(a+n*.1,u,n,S(t*k),y+1.05,.72 if t<6 else .9,1.45,1 if t<6 else 2,LT())
                    rail(a+n*.1,u,n,S(3.75*k),y+.1,1.25,1.0);gwin(a+n*.1,u,n,S(3.95*k),y+.12,.8,2.3,1,LT(.3));rail(a+n*.1,u,n,S(7.35*k),y+.1,.75,.85)
                for t in(.2,.5,.8): g=a_+u*S(s1+.45+w1*t)+n*.01;box('dark',g[0],H+1.0,g[1],.3,.3,.05,ry=ry)
                for t in(4.2,6.2): gwin(a+n*.1,u,n,S(t*k),1.7,.8,.5,1,LT(.4))
                continue
            # длинные стены: лоджии с терракотовыми поясами, окна, открытые балконы
            K=max(1,round(l/2.75));w=l/K;pat='LWBWL' if not tower else'WLWBW'
            for e in range(K):
                p_=pat[(e+(5-K%5)//2)%5];s=w*(e+.5)
                if p_=='L': c=a+u*s+n*.2;box('plain',c[0],3.0,c[1],2.3,H-3.0,.4,ry=ry,tint=TR_,skip='z-')
                if p_=='B': c=a+u*s+n*.02;box('plain',c[0],3.0,c[1],2.0,H-3.2,.04,ry=ry,tint=(.50,.33,.10))
                if e and e%5==0: pass
                for i in range(fl):
                    y=3.0+i*F
                    if p_=='L': gwin(a+n*.4,u,n,s,y+1.05,2.2,1.55,4,LT(.5))
                    elif p_=='W': gwin(a,u,n,s,y+1.0,1.25,1.5,2,LT())
                    else: gwin(a,u,n,s-.3,y+.1,.8,2.2,1,LT(.4));rail(a,u,n,s,y+.08,1.95,.95)
                if p_=='B' and rdoor(a+u*s+n*4):
                    c=a+u*s+n*.12;box('steel',c[0],.15,c[1],1.5,2.4,.12,ry=ry,tint=(.30,.18,.12));c=a+u*s+n*1.;box('plain',c[0],2.75,c[1],2.6,.18,2.,ry=ry,tint=(.50,.33,.10));box('snow',c[0],2.93,c[1],2.5,.12,1.9,ry=ry,tint=(.62,.62,.61));box('concrete',c[0],0,c[1],2.6,.16,2.,ry=ry,tint=(.7,.7,.7));c=a+u*s+n*.35;box('emit',c[0],2.55,c[1],.35,.12,.2,ry=ry,tint=(.9,.62,.3));light(c[0]+n[0]*.8,2.4,c[1]+n[1]*.8,(1,.66,.34),60,.2)
                elif e%2==0: gwin(a,u,n,s,1.75,.9,.5,1,LT(.4))
            if tower:   # козырёк-надстройка наверху
                c=a+u*l*.5+n*.55;box('plain',c[0],top-5.2,c[1],l*.62,5.3,1.1,ry=ry,tint=YL,skip='z-')
        c=np.mean(P,0);box('plain',c[0],top,c[1],5,2.4,3.6,ry=.7,tint=YL);box('snow',c[0],top+2.4,c[1],5.1,.18,3.7,ry=.7,tint=(.62,.62,.61))
        return top
    rdoor=lambda p:p[0]<-1652 and p[1]>470
    SEAM=[(np.array(T1[i])+T1[(i+1)%4])/2 for i in range(4) if np.linalg.norm((np.array(T1[i])+T1[(i+1)%4])/2-(a0+a1)/2-uA*15.5)<1]+[(np.array(T2[i])+T2[(i+1)%4])/2 for i in range(4) if np.linalg.norm((np.array(T2[i])+T2[(i+1)%4])/2-(v(-1655.3,503.7)+b0+uC*LC*.98)/2)<1]
    wing(M,9,False,[],3);wing(T1,14,True,[(a0+a1)/2],5);wing(T2,11,True,[(b0+b1)/2],8)
    # ——— двор ———
    for pts in([(-1704,470),(-1690,478),(-1678,488)],[(-1704,512),(-1690,502),(-1678,488)],[(-1690,478),(-1690,502)],[(-1678,488),(-1671,497)]):
        for p,q in zip(pts,pts[1:]):
            p,q=v(*p),v(*q);l=np.linalg.norm(q-p);d=(q-p)/l;m=(p+q)/2;box('concrete',m[0],.02,m[1],l+1.6,.10,2.0,ry=math.atan2(-d[1],d[0]),tint=(1.0,.80,.70),skip='y-')
    gx,gz=-1684,496.5;box('concrete',gx,0,gz,5.4,.16,5.4,tint=(.8,.75,.7))      # беседка с шатровой крышей
    for sx in(-1,1):
        for sz in(-1,1): box('wood',gx+sx*2.3,.1,gz+sz*2.3,.2,2.7,.2,tint=(.75,.5,.3));solid(gx+sx*2.3,gz+sz*2.3,.12,.12,0,3)
    for sx,sz,w,d in((0,-2.3,4.6,.1),(2.3,0,.1,4.6),(0,2.3,4.6,.1)): box('wood',gx+sx,.15,gz+sz,w,.95,d,tint=(.7,.45,.25));solid(gx+sx,gz+sz,w/2,d/2,0,1)
    for i in range(4): t=i*math.pi/2+math.pi/4;t2=t+math.pi/2;p=(gx+4.5*math.cos(t),2.75,gz+4.5*math.sin(t));q=(gx+4.5*math.cos(t2),2.75,gz+4.5*math.sin(t2));quad('snow',q,p,(gx,4.5,gz),(gx,4.5,gz),tint=(.62,.62,.61));quad('wood',p,q,(gx,4.4,gz),(gx,4.4,gz),tint=(.6,.4,.25))
    box('wood',gx,.75,gz,1.6,.08,.9,tint=(.8,.55,.35));box('wood',gx,.1,gz,.2,.66,.2,tint=(.6,.4,.3));cyl('emit',(gx,2.2,gz),(gx,2.42,gz),.14,.10,8,(1.0,.66,.30));light(gx,2.2,gz,(1,.62,.3),93,.3)
    for x,z,ry in((-1693,474,.5),(-1682,484.5,.9),(-1692,489,1.57),(-1695,507,-.6),(-1682,503,.3),(-1687.6,481.5,.5)): bench(x,z,ry)
    for x,z in((-1700,471),(-1687.6,476.5),(-1692,495),(-1698,510),(-1676,487),(-1674,506)):   # шары-фонари, горят тёплым
        cyl('steel',(x,0,z),(x,3.3,z),.06,.045,8,(.55,.56,.57));sphere('emit',x,3.5,z,.24,12,8,(1.0,.70,.38));solid(x,z,.08,.08,0,3);light(x,3.3,z,(1,.66,.34),122,.3)
    # детская площадка: горка, качели, снеговик
    x,z=-1698,490;box('plain',x,1.5,z,1.3,.12,1.3,tint=(.60,.30,.05))
    for a in(-.6,.6):
        for b in(-.6,.6): box('plain',x+a,0,z+b,.12,3.0,.12,tint=(.08,.26,.52));
    solid(x,z,.7,.7,0,3);hipq=[(x-.9,2.95,z-.9),(x+.9,2.95,z-.9),(x+.9,2.95,z+.9),(x-.9,2.95,z+.9)]
    for i in range(4): p,q=hipq[i],hipq[(i+1)%4];quad('plain',q,p,(x,3.8,z),(x,3.8,z),tint=(.60,.07,.05))
    quad('plain',(x-.45,1.6,z+.65),(x+.45,1.6,z+.65),(x+.45,.12,z+3.4),(x-.45,.12,z+3.4),tint=(.62,.42,.05));quad('plain',(x+.45,1.6,z+.65),(x-.45,1.6,z+.65),(x-.45,.12,z+3.4),(x+.45,.12,z+3.4),tint=(.62,.42,.05))
    for i in range(5): box('plain',x,.25+i*.28,z-.75-(4-i)*.2,.8,.08,.2,tint=(.08,.26,.52))
    x,z=-1700,498
    for s in(-1.6,1.6): tube('plain',[(x+s,0,z-.8),(x+s,2.3,z),(x+s,0,z+.8)],.05,6,(.06,.36,.16));solid(x+s,z,.1,.5,0,2)
    tube('plain',[(x-1.6,2.3,z),(x+1.6,2.3,z)],.05,6,(.06,.36,.16))
    for s in(-.7,.7): box('plain',x+s,.55,z,.5,.05,.25,tint=(.60,.07,.05));[box('steel',x+s+t,.58,z,.02,1.7,.02,tint=(.6,.6,.6)) for t in(-.22,.22)]
    x,z=-1689,508;sphere('snow',x,.5,z,.62,14,10,(.66,.66,.65));sphere('snow',x,1.35,z,.43,12,9,(.66,.66,.65));sphere('snow',x,1.98,z,.29,12,8,(.66,.66,.65));cyl('plain',(x,2.0,z-.26),(x,1.98,z-.62),.05,.01,6,(.70,.25,.02));[sphere('dark',x+s,2.07,z-.25,.035,6,4) for s in(-.1,.1)];cyl('plain',(x,1.66,z),(x,1.78,z),.34,.33,10,(.55,.06,.05));solid(x,z,.5,.5,0,1.6)
    # ёлка с гирляндой
    x,z=-1684,488.5
    for i in range(6): y=.7+i*.95;lathe('plain',[(2.3-i*.34,0),(.35,1.35),(.02,1.45)],x,y,z,11,(.035,.13,.055));lathe('snow',[(1.9-i*.30,.30),(.30,1.38),(.02,1.48)],x,y+.02,z,11,(.50,.52,.52)) if i%2 else None
    cyl('bark',(x,0,z),(x,1.,z),.22,.2,8,(.5,.4,.3));solid(x,z,.9,.9,0,5)
    for i in range(70): t=i*.62;f=i/70;y=1.0+f*5.2;R_=2.25*(1-f)+.12;sphere('emit',x+R_*math.cos(t),y,z+R_*math.sin(t),.055,5,4,((1.,.55,.15),(1.,.20,.12),(.25,.75,1.),(.3,1.,.35),(1.,.8,.4))[i%5])
    light(x,2.5,z,(1,.70,.42),151,.3)
    # гирлянды между фонарями
    for p,q in(((-1687.6,476.5),(-1692,495)),((-1692,495),(-1698,510)),((-1687.6,476.5),(-1676,487)),((-1700,471),(-1687.6,476.5))):
        L_=[(p[0]+(q[0]-p[0])*t,3.35-1.0*4*t*(1-t)*.5,p[1]+(q[1]-p[1])*t) for t in np.linspace(0,1,15)];tube('dark',L_,.012,3,(.05,.05,.05))
        for k,e in enumerate(L_[1:-1]): sphere("emit",e[0],e[1]-.06,e[2],.065,5,3,(1.0,.66,.28))
    for k,(x,z,ry) in enumerate(((-1706.5,480,.05),(-1706.4,487,.03),(-1706.3,500,-.04))): car(0,x,z,ry,((.50,.05,.04),(.62,.63,.64),(.06,.14,.30))[k],0)
# ——— запись ———
def turn(o,x,z,a):
    """поворот вокруг нуля и перенос: местная ось x -> (cos a, sin a) на карте"""
    c,s=math.cos(a),math.sin(a);M=np.array([[c,0,-s],[0,1,0],[s,0,c]]);xz=lambda u,v:(u*c-v*s+x,u*s+v*c+z)
    for d in o['g'].values():
        p,n=('p','n') if 'p' in d else('P','N');d[p]=np.asarray(d[p])@M.T+[x,0,z];d[n]=np.asarray(d[n])@M.T
    o['col']=[[*xz(q[0],q[1]),q[2],q[3],q[4]-a,*q[5:]] for q in o['col']];o['lights']=[[*(lambda e:(e[0],q[1],e[1]))(xz(q[0],q[2])),*q[3:]] for q in o['lights']];o['glow']=[[*(lambda e:(e[0],q[1],e[1]))(xz(q[0],q[2])),*q[3:]] for q in o['glow']];return o
def flat_(o):
    g={}
    for (a_,m),d in o['g'].items():
        e=dict(P=d['p'],N=d['n'],U=d['u'],C=d['c'],T=d['t']) if 'p' in d else d;k=('n',m)
        if k in g: f=g[k];L=len(f['P']);g[k]={q:np.concatenate([f[q],e[q]+(L if q=='T' else 0)]) for q in f}
        else: g[k]=e
    return dict(o,g=g)
MARK=[];COL=[];GL=[]
def save(k,o,far,cell=60,low=.30):
    P=np.concatenate([d['P'] for d in o['g'].values()]);a,b=P.min(0),P.max(0);c=(a+b)/2;w=int(max(b[0]-a[0],b[2]-a[2]))+200;hao.X0,hao.Z0,hao.NX,hao.NZ=int(c[0]-w/2),int(c[2]-w/2),w,w;hao.field({('city',m):dict(P=d['P'],T=d['T']) for (_,m),d in o['g'].items()});kit.LIGHTS[:]=o['lights']
    for (_,m),d in o['g'].items():
        p,n=d['P'],d['N'];bn=~(np.linalg.norm(n,axis=1)>.4);n[bn]=[0,1,0];B=np.zeros((len(p),7),np.uint8);B[:,0]=np.round(np.clip(np.maximum(low,hao.sky(p,n)**.78),0,1)*255)
        if o['lights']: B[:,1:4]=np.round(np.sqrt(np.clip(hao.lamps(p,n)/2.,0,1))*255)
        if m=='emit': B[:,1:]=0;B[:,0]=90
        d['B']=B
    Pk=export.Pack()
    for (ar,m),d in export.group(o['g']).items():
        for i,T in export.split(d['P'],d['T'],cell): Pk.mesh(ar,m,d['P'][i],d['N'][i],d['U'][i],d['C'][i],d['B'][i],T,None,d['R'][i] if 'R' in d else None,file='x')
    f=RL.OUT+'L_'+k+'.bin';Pk.save(RL.OUT+'L_'+k+'%s.bin');os.replace(RL.OUT+'L_'+k+'x.bin',f);MARK.append([k,round(float(c[0]),1),round(float(c[2]),1),round(float(np.hypot(b[0]-a[0],b[2]-a[2]))/2,1),far]);COL.extend(o['col']);GL.extend(o['glow'])
    print(k,[round(float(v)) for v in(a[0],b[0],a[2],b[2],b[1])],'тр',sum(len(d['T']) for d in o['g'].values()),'КБ',os.path.getsize(f)//1000,flush=True)
from final2_base import base
HU=[];OLD={30:'asia',8023:'sary',7572:'saur',7449:'fest'}
only=[a for a in sys.argv[1:]]
W_=[('asia',asia,900,None),('keruen',keruen,900,None),('sary',sary,900,None),('kcity',kcity,900,None),('saur',saur,800,None),('fest',fest,700,None),('green',green,800,None),('mega',mega,1000,None),('zigzag',zigzag,900,None),('petr',petr,1400,None),('nur',nur,1200,(-506.,234.,0.)),('grand',grand,2200,(76.4,3294.8,math.atan2(.805,-.593)))]
HOLY=[[-506,234,56],[76.4,3294.8,108],[-1672,488,60]]
if __name__=='__main__':
    for k,f,far,at in W_:
        if only and k not in only: continue
        RN.seed(900+len(k));o=MK.grab(f);o=turn(o,*at) if at else o;o=flat_(o);save(k,o,far)
        if k=='zigzag': HU+=[grow(orient(ZIGP),.6)]
        elif k=='nur': HU+=[[(-545,207),(-467,207),(-467,262),(-545,262)]]
        elif k!='mega': HU+=base(o,6)
    if not only:
        json.dump(HU,open('/home/claude/ayaz3/build/real/hull3.json','w'));p='/home/claude/ayaz3/site/w/south.json';J=json.load(open(p));ks={m[0] for m in MARK}
        if 'civ' in J: n=J['civ'];J['col']=J['col'][:n[0]];J['glow']=J['glow'][:n[1]]
        J['civ']=[len(J['col']),len(J['glow'])];r2=lambda v:[round(float(q),3) if not isinstance(q,(str,int,type(None))) else q for q in v]
        J['marks']=[m for m in J['marks'] if m[0] not in ks]+MARK;J['col']+=[r2(c) for c in COL];J['glow']+=[r2(g) for g in GL];J['holy']=HOLY;open(p,'w').write(json.dumps(J,separators=(',',':'),ensure_ascii=False));print('готово',len(COL),round(time.time()-T0),'с')
