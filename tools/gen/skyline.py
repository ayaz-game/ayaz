# Район вокруг Байтерека: положение и план из модели (OSM), облик по фото
from kit import *
import json,texts
K=.52                                    # сжатие расстояний за пределами игровой зоны
CITY='/home/claude/ayaz/site/city/city.json'
def orient(P):
    P=[tuple(map(float,p)) for p in P];a=sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P)));return P[::-1] if a>0 else P
def ext(m,pts,y0,y1,t,roof='roof',rt=(.42,.42,.43),top=None):
    P=orient(pts);h=top or(lambda x,z:y1);L=0
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)];l=math.hypot(b[0]-a[0],b[1]-a[1])
        if l<.05: continue
        ha,hb=h(*a),h(*b);quad(m,(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],hb,b[1]),(a[0],ha,a[1]),tint=t,uv=[(L,y0),(L+l,y0),(L+l,hb),(L,ha)]);L+=l
    if roof:
        if top is None: poly(roof,P,y1,True,rt)
        else:
            n=len(P);c=np.mean(P,0);V=[(p[0],h(*p),p[1]) for p in P]+[(c[0],np.mean([h(*p) for p in P]),c[1])];T=[]
            for i in range(n): T+=[(n,(i+1)%n,i)] if True else[]
            N=np.tile([0,1.,0],(n+1,1));raw(roof,V,N,[(v[0],v[2]) for v in V],T,rt)
def rect(x,z,w,d,ry=0): M=R(0,ry,0);return [((M@np.array([a,0,b]))[0]+x,(M@np.array([a,0,b]))[2]+z) for a,b in((-w/2,d/2),(w/2,d/2),(w/2,-d/2),(-w/2,-d/2))]
def loft(m,rings,t,roof='roof',rt=(.4,.4,.42)):
    # rings: список колец; точка = (x,y,z)
    n=len(rings[0]);b=[(p[0],p[2]) for p in rings[0]];o=orient(b);rings=rings if o[0]==b[0] and o[1]==b[1] else [r[::-1] for r in rings];U=[0]
    for i in range(n): p,q=rings[0][i],rings[0][(i+1)%n];U.append(U[-1]+math.hypot(q[0]-p[0],q[2]-p[2]))
    for A,B in zip(rings,rings[1:]):
        for i in range(n): j=(i+1)%n;quad(m,A[i],A[j],B[j],B[i],tint=t,uv=[(U[i],A[i][1]),(U[i+1],A[j][1]),(U[i+1],B[j][1]),(U[i],B[i][1])])
    r=rings[-1]
    if roof: c=np.mean(r,0);V=[*map(tuple,r),tuple(c)];raw(roof,V,np.tile([0,1.,0],(n+1,1)),[(v[0],v[2]) for v in V],[(n,(i+1)%n,i) for i in range(n)],rt)
def ring(cx,cz,w,d,a,y,sl=0): M=R(0,a,0);o=[];
def ringp(cx,cz,w,d,a,yf): 
    M=R(0,a,0);o=[]
    for p,q in((-1,1),(1,1),(1,-1),(-1,-1)): v=M@np.array([p*w/2,0,q*d/2]);o.append((cx+v[0],yf(p,q),cz+v[2]))
    return o
# ——— три закрученные мятные башни с белыми полосами на общем стилобате ———
def lights():
    MINT=(.70,.86,.80);c=(-300,64);BW=(.80,.88,.86)
    def P(k): return rect(c[0],c[1],64*k,76*k)
    ext('fac_nl',P(1),0,9.4,MINT,rt=(.45,.45,.46));ext('plain',P(1.012),9.4,10.2,BW,'plain',(.42,.42,.43));ext('plain',P(1.01),4.4,5.0,BW,None)
    for z in(34,64,92): box('dark',c[0]+32.2,0,z,.5,4,11,tint=(.02,.03,.03));box('plain',c[0]+33.2,4.4,z,3.4,.35,13,tint=BW)
    tube('steel',[(c[0]+33,0,60),(c[0]+33,15,64),(c[0]+33,0,68)],.35,5,(.55,.52,.20))
    # x, z, высота, начальный угол, закрутка, размер
    for x,z,h,a0,tw,w in((-287,39,118,-.10,.46,25),(-314,64,140,.06,-.42,25),(-286,90,104,.12,.50,26)):
        n=34;Rg=[];S=lambda u:1.0-.20*math.sin(math.pi*min(1,(u/.92)**.85))+.10*max(0,u-.55)**1.4*2.2
        for i in range(n+1):
            u=i/n;q=S(u);a=a0+tw*(u*u*(3-2*u))
            Rg.append(ringp(x,z,w*q,w*q,a,(lambda p,q_,y=h*u,k=(max(0,u-.95)/.05):y+k*(p*1.6-q_*1.1))))
        loft('fac_nl',Rg,MINT);t=Rg[-1];m=np.mean(t,0)
        # козырёк у подножия и надстройка на крыше
        ext('fac_nl',rect(x,z,w*1.22,w*1.22,a0),9.4,12.6,MINT,rt=(.35,.55,.52));box('concrete',m[0],m[1]-1.5,m[2],10,4.4,8,ry=a0+tw,tint=(.42,.44,.45))
        tube('plain',[tuple(np.array(p)+[0,.35,0]) for p in t],.4,4,BW,closed=True)
        for k in range(4): cyl('steel',(m[0]+rr(-4,4),h,m[2]+rr(-3,3)),(m[0]+rr(-4,4),h+rr(6,10),m[2]+rr(-3,3)),.12,.05,3,(.2,.2,.2))
# ——— две стеклянные пластины с отогнутым боком, рёбрами и ступенчатой короной ———
def emerald():
    G=(.06,.22,.21);E=(.22,.50,.46);PL=(.40,.62,.60)
    def slab_(cx,cz,ang,mir,W,D,H,L,y0,hs,core):
        """u — вдоль фасада, край u=+W/2 уходит наружу выше y0; hs — высоты полос от прямого края"""
        M=R(0,ang,0);n=len(hs);us=np.linspace(-W/2,W/2,n+1);tq=[max(0,(i-n*.45)/(n*.55))**1.25 for i in range(n+1)];top=max(hs)*H
        U=lambda i,y:us[i]+L*tq[i]*max(0,(y-y0)/(H-y0))**1.18
        w=lambda u,y,v:tuple(M@np.array([u*mir,y,v])+[cx,0,cz])
        def q(m,p,t,uv=None,out=None):
            nn=np.cross(np.array(p[1])-p[0],np.array(p[3])-p[0]);o=M@np.array([out[0]*mir,out[1],out[2]],float)
            if nn@o<0: p=[p[1],p[0],p[3],p[2]];uv=[uv[1],uv[0],uv[3],uv[2]] if uv else None
            quad(m,*p,tint=t,uv=uv)
        for i,h in enumerate(hs):
            ys=np.unique(np.clip(np.concatenate([[0,y0],np.linspace(y0,h*H,8)]),0,h*H))
            for a,b in zip(ys,ys[1:]):
                for v in(D/2,-D/2): q('fac_em',[w(U(i,a),a,v),w(U(i+1,a),a,v),w(U(i+1,b),b,v),w(U(i,b),b,v)],G,[(us[i],a),(us[i+1],a),(us[i+1],b),(us[i],b)],(0,0,v))
                for k,s in((i,-1),(i+1,1)):
                    nb=hs[i+s] if 0<=i+s<n else 0
                    if b>nb*H+.01: a_=max(a,nb*H);q('fac_side' if nb==0 and s>0 else'fac_em',[w(U(k,a_),a_,D/2),w(U(k,a_),a_,-D/2),w(U(k,b),b,-D/2),w(U(k,b),b,D/2)],PL if nb==0 and s>0 else G,[(0,a_),(D,a_),(D,b),(0,b)],(s,0,0))
            y=h*H;q('roof',[w(U(i,y),y,D/2),w(U(i+1,y),y,D/2),w(U(i+1,y),y,-D/2),w(U(i,y),y,-D/2)],(.3,.33,.33),None,(0,1,0))
        # вертикальные рёбра, выступают над крышей
        for i in range(n+1):
            h=max(hs[max(0,i-1)],hs[min(n-1,i)])*H+2.2;ys=[0,y0]+list(np.linspace(y0,h,7))[1:]
            for v in(D/2+.35,-D/2-.35): tube('plain',[w(U(i,y),y,v) for y in ys],.50,4,E if i not in(n//2,) else(.10,.26,.25))
        # ядро короны и тёмный шов по центру фасада
        a,b,hc=core;P_=[(w(us[a],0,D*.36)[0],w(us[a],0,D*.36)[2]),(w(us[b],0,D*.36)[0],w(us[b],0,D*.36)[2]),(w(us[b],0,-D*.36)[0],w(us[b],0,-D*.36)[2]),(w(us[a],0,-D*.36)[0],w(us[a],0,-D*.36)[2])]
        ext('fac_em',P_,hs[a]*H-2,hc*H,G)
        for i in range(a,b+1):
            for v in(D*.36,-D*.36): p=w(us[i],0,v);cyl('plain',(p[0],hs[a]*H,p[2]),(p[0],hc*H+1.5,p[2]),.4,.4,4,E,caps=False)
        m=w((us[a]+us[b])/2,0,0)
        for dx in(-2.5,2.5): cyl('steel',(m[0]+dx,hc*H,m[2]),(m[0]+dx,hc*H+15,m[2]),.3,.06,4,(.5,.5,.5))
    an=1.1;u=np.array([math.cos(an),-math.sin(an)]);A=np.array([-262,-126.]);B=A-u*62
    slab_(*A,an,1,40,25,186,13,70,[.90,.95,.95,1,1,1,1,.985,.965],(3,5,1.13))
    slab_(*B,an,-1,36,25,160,12,56,[.88,.88,.94,1,1,1,.985,.965],(2,4,1.09))
    c=(A+B)/2
    # бежевая жилая башня рядом
    ext('fac_resd',rect(-236,-66,19,16,.08),0,54,(.66,.61,.52));ext('fac_resd',rect(-236,-66,14,11,.08),54,60,(.66,.61,.52))
    for s in(-1,1): ext('fac_dark',rect(-236+s*5,-57.7,3.4,1.4,.08),4,52,(.10,.14,.17))
# ——— дом с аркой: наклонная крыша и сквозной проём ———
def arch_house():
    x0,x1,zf,zb=-228,-160,-45,-60;W=(.78,.81,.84);top=lambda x:76-(x-x0)/(x1-x0)*19;hx0,hx1=x0+25,x0+42;hy0,hy1=22,47
    def seg(a,b,y0,y1f):
        for z,f in((zf,1),(zb,-1)):
            p,q=(a,b) if f>0 else(b,a);quad('fac_nur',(p,y0,z),(q,y0,z),(q,y1f(q),z),(p,y1f(p),z),tint=W,uv=[(p,y0),(q,y0),(q,y1f(q)),(p,y1f(p))])
    seg(x0,hx0,0,top);seg(hx1,x1,0,top);seg(hx0,hx1,hy1,top);seg(hx0,hx1,0,lambda x:hy0)
    for x,y0,y1 in((x0,0,top(x0)),(x1,0,top(x1))): s=1 if x==x1 else -1;q=[(x,y0,zf),(x,y0,zb),(x,y1,zb),(x,y1,zf)];q=q if s>0 else[q[1],q[0],q[3],q[2]];quad('fac_nur',*q,tint=W,uv=[(0,y0),(15,y0),(15,y1),(0,y1)])
    quad('concrete',(hx0,hy0,zf),(hx1,hy0,zf),(hx1,hy0,zb),(hx0,hy0,zb),tint=(.6,.6,.6));quad('concrete',(hx0,hy1,zb),(hx1,hy1,zb),(hx1,hy1,zf),(hx0,hy1,zf),tint=(.4,.4,.4))
    quad('fac_nur',(hx0,hy0,zf),(hx0,hy0,zb),(hx0,hy1,zb),(hx0,hy1,zf),tint=W,uv=[(0,hy0),(15,hy0),(15,hy1),(0,hy1)]);quad('fac_nur',(hx1,hy0,zb),(hx1,hy0,zf),(hx1,hy1,zf),(hx1,hy1,zb),tint=W,uv=[(0,hy0),(15,hy0),(15,hy1),(0,hy1)])
    quad('panel',(x0,top(x0),zf),(x1,top(x1),zf),(x1,top(x1),zb),(x0,top(x0),zb),tint=(.8,.8,.82))
    ext('fac_dark',rect((x0+x1)/2,zf+5,70,10),0,7.6,(.22,.28,.33))
    # ступенчатые корпуса за ним и за игровым домом
    for i,(a,b,h) in enumerate(((-216,-196,44),(-196,-172,62),(-150,-128,58),(-128,-104,68),(-104,-84,52))): [(ext('fac_sw',rect((a+b)/2+sx,-88-q*.9,(b-a)*k_,20-q*1.8),h*y0_,h*y1_,(.80,.82,.84)),ext('plain',rect((a+b)/2+sx,-88-q*.9,(b-a)*k_+.8,20.8-q*1.8),h*y1_-.6,h*y1_+.7,(.80,.82,.84),'plain',(.5,.5,.5))) for q,(sx,k_,y0_,y1_) in enumerate(((0,1,0,.74),(-(b-a)*.10,.80,.74,.88),(-(b-a)*.18,.64,.88,1)))]
# ——— железнодорожные башни-близнецы ———
def rail():
    B=(.055,.15,.36);C=(.74,.68,.55)
    def tw(x,z,r,a0,h0,h1,flip):
        # синий скруглённый объём со срезанной верхушкой + кремовая пластина с синими окнами
        A=np.linspace(a0,a0+math.pi*1.12,17);P=[(x+r*math.cos(a),z+r*math.sin(a)) for a in A];d=np.array([math.cos(a0+math.pi*.56),math.sin(a0+math.pi*.56)])
        f=lambda px,pz:h0+(h1-h0)*(.5+.5*np.clip(((px-x)*d[0]+(pz-z)*d[1])/r,-1,1))
        ext('fac_blue',P,0,h0,B,top=f)
        n=np.array([-d[1],d[0]]);p=lambda u,v:(x+n[0]*u-d[0]*v,z+n[1]*u-d[1]*v)
        ext('fac_ktz',[p(-r*.98,-3),p(r*.98,-3),p(r*.98,9),p(-r*.98,9)],0,h0,C,top=lambda px,pz:h0-6+(4 if flip else 0));
        for u in(-r*.98,r*.98): q=p(u,3);cyl('plain',(q[0],0,q[1]),(q[0],h0-3,q[1]),1.5,1.5,8,C)
    tw(-362,-100,15.5,math.pi*.62,150,172,0);tw(-332,-92,14.5,-math.pi*.55,158,178,1);cyl('steel',(-332,170,-92),(-332,198,-92),.6,.1,5,(.6,.6,.6))
    for y in(58,88,120): box('fac_dark',-347,y,-96,16,5,5,ry=-.26,tint=(.10,.16,.22))
    # кремовый корпус с большим экраном
    ext('fac_ktz',[(-368,-44),(-322,-44),(-314,-52),(-314,-78),(-368,-78)],0,27,C);lathe('plain',[(6,0),(6,33),(5.6,34),(0,34)],-368,0,-50,20,C)
    for y in(8,13,18,23): lathe('fac_dark',[(6.05,y),(6.05,y+2.6)],-368,0,-50,20,(.08,.16,.30))
    box('dark',-340,9,-43.7,22,13,.5,tint=(.02,.02,.025));box('steel',-340,8.6,-43.8,23,.5,.6,tint=(.4,.4,.42));box('dark',-313.6,9,-65,.5,12,18);texts.put('ТЕМІР ЖОЛЫ',-341,28,-44,0,3.6,.5,'plain',(.06,.16,.5))
    ext('fac_dark',rect(-396,-62,40,30),0,17,(.40,.44,.46))
    # медная овальная башня
    P=[(-534+15*math.cos(a),-66+11*math.sin(a)) for a in np.linspace(0,2*math.pi,25)[:-1]];ext('fac_cop',P,0,118,(.52,.27,.15),top=lambda x,z:112+(x+534)*.5);ext('fac_em',[(-525,-56),(-517.6,-62),(-517.6,-72),(-526,-77)],0,124,(.06,.20,.18))
# ——— дом с аркой и белый шатёр за ней ———
def kmg():
    x=-478;C=(.72,.68,.60);D=(.80,.77,.70)
    for s in(-1,1):
        z=s*27
        ext('fac_kmg',rect(x,z,26,26),0,56,C);ext('fac_kmg',rect(x,z+s*-3,20,18),56,68,C);ext('fac_kmg',rect(x,z-s*5,12,11),68,77,C);box('plain',x,56,z,27.4,1.2,27.4,tint=D);box('plain',x,68,z-s*3,21.4,1,19.4,tint=D);box('plain',x,77,z-s*5,13,1,12,tint=D);cyl('steel',(x,78,z-s*5),(x,94,z-s*5),.5,.08,5,(.8,.8,.78))
        ext('fac_kmg',rect(x-2,s*50,22,22),0,44,C);box('plain',x-2,44,s*50,23.4,1,23.4,tint=D)
        # изогнутые крылья к площади
        for r0,r1,h in((88,102,27),):
            for i in range(9):
                a0=math.pi+s*(-.62-i*.10);a1=a0-s*.10;cx=x+74
                q=[(cx+r1*math.cos(a0),-r1*math.sin(a0)),(cx+r1*math.cos(a1),-r1*math.sin(a1)),(cx+r0*math.cos(a1),-r0*math.sin(a1)),(cx+r0*math.cos(a0),-r0*math.sin(a0))];ext('fac_kmg',q,0,h,C);poly('plain',orient(q),h+.8,True,D)
    # перемычка с аркой
    ext('fac_kmg',rect(x,0,18,30),38,50,C);box('plain',x,50,0,19.4,1.2,31,tint=D);n=12
    for f in(1,-1):
        xx=x+f*9.05;pr=[]
        for i in range(n):
            t0,t1=math.pi*i/n,math.pi*(i+1)/n;p=lambda t:(12.5*math.cos(t),25+9.5*math.sin(t));a,b=p(t0),p(t1);q=[(xx,a[1],a[0]),(xx,38,a[0]),(xx,38,b[0]),(xx,b[1],b[0])];nn=np.cross(np.array(q[1])-q[0],np.array(q[3])-q[0]);quad('plain',*(q if nn[0]*f>0 else[q[1],q[0],q[3],q[2]]),tint=D)
        for s in(-1,1): box('plain',xx-f*.4,0,s*13.6,1.2,38,2.4,tint=D)
    for i in range(6): box('granite',x+22+i*1.6,0,0,1.6,2.4-i*.4,40,tint=(.5,.45,.4))
    khan(-640,6)
def khan(x,z):
    # юрта: крутой изгиб полотна, наклонная мачта, тёмное кольцо, насыпь с входом
    H=118;n=48;m=18;ax=26
    def p(t,a): r=(1-t)**1.9*.93+.07*(1-t**6);return np.array([x+ax*t**1.1-10+86*r*math.cos(a),9+H*t*.86,z+70*r*math.sin(a)])
    for i in range(m):
        for k in range(n):
            a0,a1=k/n*2*math.pi,(k+1)/n*2*math.pi
            if RN.random()<.045+(.25 if 1.9<a0<2.5 and i<8 else 0): continue
            g=.92+.08*((k%2)*1.)-.05*(i%3==0);quad('khan',p(i/m,a1),p(i/m,a0),p((i+1)/m,a0),p((i+1)/m,a1),tint=(.60*g,.62*g,.63*g))
    c=p(.97,0)*.5+p(.97,math.pi)*.5;lathe('dark',[(6.6,-5),(5.6,0),(5.0,4),(4.2,5),(0,5.4)],c[0],c[1],c[2],20);tube('steel',[(c[0],c[1],z),(c[0]+7,c[1]+44,z)],.9,6,(.75,.77,.78),r1=.2)
    lathe('plain',[(112,0),(92,8.5),(84,9.4)],x-6,0,z,40,(.26,.25,.22))
    for k in range(18): a=k/18*2*math.pi;q=(x-8+90*math.cos(a),z+76*math.sin(a));cyl('panel',(q[0],8,q[1]),(q[0]+2*math.cos(a),13,q[1]+2*math.sin(a)),3.4,3.4,10,(.62,.65,.66))
    for i in range(10): box('granite',x+118-i*3,0,z,3,(i+1)*.9,44,tint=(.14,.16,.16))
    box('dark',x+84,9,z,8,9,40,tint=(.02,.025,.03));box('plain',x+88.2,16,z,.5,3.4,42,tint=(.10,.12,.12))
# ——— жилые дома вдоль аллеи: уступы, эркеры, арочные мансарды, зелёные крыши ———
def resid(x0,x1,zf,s,seed=1):
    """zf — линия фасада, s: +1 дом южнее линии, -1 севернее"""
    r=random.Random(seed);C=(.70,.63,.52);D=(.80,.75,.66);GR=(.09,.17,.15);Z=lambda d:zf+s*d
    def B(m,a,b,d0,d1,y0,y1,t,roof='roof',rt=(.45,.45,.45)): ext(m,rect((a+b)/2,(Z(d0)+Z(d1))/2,b-a,abs(d1-d0)),y0,y1,t,roof,rt)
    # двухэтажный стилобат с колоннами и витринами
    B('fac_dark',x0,x1,0,13,0,7.4,(.20,.22,.24));B('fac_dark',x0,x1,13,22,0,7.4,(.34,.32,.29),None);box('plain',(x0+x1)/2,7.4,Z(6.4),x1-x0+1,.9,13.8,tint=D);box('plain',(x0+x1)/2,3.6,Z(-.1),x1-x0,.4,.5,tint=D)
    x=x0
    while x<x1: box('plain',x,0,Z(-.35),1.0,7.6,.9,tint=D);x+=5.2
    L=x1-x0;n=max(2,round(L/40));w=L/n
    for i in range(n):
        a=x0+i*w;h=28.5+r.choice((0,3.2,3.2));B('fac_beige',a,a+w,8,22,7.4,h,C);box('plain',a+w/2,h-.2,Z(7.8),w,.7,1.6,tint=D);box('plain',a+w/2,h-6.8,Z(7.9),w,.35,.8,tint=D)
        # мансарда
        ya,yb=h+.4,h+5.2;p=lambda u,d,y:(a+u*w,y,Z(d));q=[p(0,8,ya),p(1,8,ya),p(1,11.5,yb),p(0,11.5,yb)];nn=np.cross(np.array(q[1])-q[0],np.array(q[3])-q[0]);quad('plain',*(q if nn[1]>0 else[q[1],q[0],q[3],q[2]]),tint=GR);q=[p(0,22,ya),p(1,22,ya),p(1,18.5,yb),p(0,18.5,yb)];nn=np.cross(np.array(q[1])-q[0],np.array(q[3])-q[0]);quad('plain',*(q if nn[1]>0 else[q[1],q[0],q[3],q[2]]),tint=GR);poly('plain',orient([(a,Z(11.5)),(a+w,Z(11.5)),(a+w,Z(18.5)),(a,Z(18.5))]),yb,True,(.3,.33,.32))
        # эркеры: тёмное остекление между белыми пилонами
        for k in range(3):
            c=a+w*(k+.5)/3+(r.random()-.5);hh=h-(7 if k!=1 else 3);B('fac_dark',c-2.1,c+2.1,6.6,8,7.4,hh,(.07,.09,.11),None)
            for e in(-2.4,2.4): box('plain',c+e,7.4,Z(7.3),.55,hh-7,1.6,tint=D)
            lathe('plain',[(2.7,hh),(2.7,hh+.5),(1.8,hh+1.8),(0,hh+2.4)],c,0,Z(7.6),14,D)
        # угловая башня с аркой
        c=a+6.5;B('fac_beige',c-6.5,c+6.5,6.8,20,7.4,h+4.5,C,None);B('fac_dark',c-2.6,c+2.6,6.4,7,9,h+1,(.06,.08,.10),None);m=10;V=[]
        for f,dd in((1,6.8),(-1,20)):
            for j in range(m):
                t0,t1=math.pi*j/m,math.pi*(j+1)/m;y=lambda t:h+4.5+4.2*math.sin(t);X=lambda t:c+6.5*math.cos(t);q=[(X(t0),h+4.5,Z(dd)),(X(t0),y(t0)+.01,Z(dd)),(X(t1),y(t1),Z(dd)),(X(t1),h+4.5,Z(dd))];nn=np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0]);want=-s*f;quad('plain',*(q if nn[2]*want>0 else q[::-1]),tint=C)
        for j in range(m):
            t0,t1=math.pi*j/m,math.pi*(j+1)/m;y=lambda t:h+4.5+4.2*math.sin(t);X=lambda t:c+6.7*math.cos(t);q=[(X(t0),y(t0),Z(6.2)),(X(t1),y(t1),Z(6.2)),(X(t1),y(t1),Z(20.4)),(X(t0),y(t0),Z(20.4))];nn=np.cross(np.array(q[1])-q[0],np.array(q[3])-q[0]);quad('plain',*(q if nn[1]>0 else[q[1],q[0],q[3],q[2]]),tint=GR)
        lathe('dark',[(2.4,0),(2.4,.1),(0,.1)],c,h+6.0,Z(6.7),16,M=R(math.pi/2,0,0))
    return
# ——— восток: золотые башни, дом министерств, резиденция ———
def gold():
    for z in(-38,38):
        x=389;lathe('fac_gold',[(13.6,6),(12.9,18),(12.0,32),(11.2,46),(10.6,58),(10.0,66)],x,0,z,32,(.50,.37,.07),uvs=None);lathe('goldt',[(10.0,66),(9.7,68),(6.5,70.5),(3.2,72.5),(1.6,75),(.7,80),(.12,90)],x,0,z,20,(.62,.44,.13))
        box('fac_dark',x-11.8,8,z,1.2,60,4.2,rz=-.06,tint=(.05,.09,.15));lathe('granite',[(20,0),(19,5.4),(14.4,6)],x,0,z,32,(.42,.24,.18));M=0
    for z,t in((-104,(.10,.30,.30)),(84,(.55,.56,.55))):
        ext('fac_resd',rect(447,z,24,24,.1),0,88,(.78,.77,.74));ext('fac_dark',rect(434.6,z,1.4,9,.1),6,86,(.05,.10,.17))
        if z<0: lathe('plain',[(15,88),(0,102)],447,0,z,4,t,flat=True)
        else: lathe('plain',[(13,88),(13,91),(9,96),(4,99),(0,100)],447,0,z,18,t)
    akorda(502,0)
    # белокаменные лестницы и галереи перед башнями
    for s in(-1,1):
        box('plain',365,5.2,s*28,46,1,13,tint=(.7,.68,.64))
        for k in range(9): cyl('plain',(345+k*5,0,s*22.6),(345+k*5,5.2,s*22.6),.5,.5,8,(.72,.70,.66))
        for i in range(8): box('granite',342-i*1.1,0,s*30,1.1,5.2-i*.62,9,tint=(.6,.57,.52))
def akorda(x,z):
    """дворец: главный фасад на запад; герб и флаг намеренно не изображены"""
    W=(.80,.81,.80);G=(.62,.72,.80);f=lambda *a,**k:box('plain',*a,tint=W,**k)
    ext('fac_pal',rect(x+16,z,30,104),0,31,W);ext('fac_pal',rect(x+17,z,24,66),31,37,W);f(x+16,31,z,31.6,1.2,105.6);f(x+16,24,z,31.2,.6,105);f(x+17,37,z,25.4,1,67)
    for i in range(27): f(x+.9,32.2,z-52+i*4,.5,1.5,.5)
    f(x+.9,33.6,z,.7,.35,105)
    # боковые ризалиты и пилястры
    for s in(-1,1):
        ext('fac_pal',rect(x+2,z+s*43,6,18),0,32,W);f(x+1.8,32,z+s*43,7.6,1.1,19.4)
        for k in range(8): f(x+.4,1,z+s*(17+k*2.4+(4 if k>3 else 0)),.7,29,.8)
    # центральная ротонда с колоннами
    A=np.linspace(math.pi*.5,math.pi*1.5,15);cx=x+6;ext('fac_dark',[(cx+15*math.cos(a),z+17*math.sin(a)) for a in A],3,31,(.10,.17,.24));
    for a in np.linspace(math.pi*.56,math.pi*1.44,10): cyl('plain',(cx+17.6*math.cos(a),3,z+19.6*math.sin(a)),(cx+17.6*math.cos(a),29,z+19.6*math.sin(a)),1.0,.86,12,W)
    for y0,y1,k in((29,32.6,1.1),(1,3,1.16),(36,38,1.0)):ext('plain',[(cx+18.4*k*math.cos(a),z+20.6*k*math.sin(a)) for a in np.linspace(math.pi*.5,math.pi*1.5,17)],y0,y1,W,'plain',W)
    ext('fac_pal',[(cx+17*math.cos(a),z+19*math.sin(a)) for a in A],32.6,36,W)
    dx=x+12;lathe('plain',[(18.5,37),(18.5,40),(19.3,40.4),(19.3,41.2),(17.6,41.6)],dx,0,z,40,W);D=[(17.6*math.cos(t),41.6+16.4*math.sin(t)) for t in np.linspace(0,math.pi*.47,13)];lathe('dome',D,dx,0,z,40,(.035,.22,.50))
    for k in range(20): a=k/20*2*math.pi;tube('goldt',[(dx+(r+.12)*math.cos(a),y,z+(r+.12)*math.sin(a)) for r,y in D],.16,3,(.75,.55,.18))
    lathe('goldt',[(17.9,41.4),(17.9,42.3),(17.2,42.5)],dx,0,z,40,(.7,.5,.18));lathe('plain',[(2.6,57.4),(2.6,60),(3.4,60.4),(3.4,61.4),(1.8,62)],dx,0,z,14,W);lathe('goldt',[(1.6,62),(1.1,72),(.5,82),(.3,84)],dx,0,z,10,(.8,.58,.18));sphere('goldt',dx,85,z,1.5,12,8,(.8,.58,.18))
    for i in range(18): box('granite',x-15.6-i*.55,0,z,.55,3-i*.165,26,tint=tj((.70,.68,.64),.94,1.05),skip='y-');solid(x-15.6-i*.55,z,.28,13,0,3-i*.165)
    for s in(-1,1): box('granite',x-19.5,0,z+s*13.6,9.6,2.0,1.2,tint=(.70,.68,.64));solid(x-19.5,z+s*13.6,4.8,.6,0,2)
    # высокие голубые витражи между пилястрами, гранитный цоколь, пилястры и балюстрада по всему периметру
    ext('granite',rect(x+16,z,30.7,104.7),0,3.2,(.62,.60,.57),None);ext('plain',rect(x+16,z,30.8,104.8),8.0,8.5,W,None)
    for s in(-1,1):
        for k in range(6): zz=z+s*(18.4+k*2.4+(4.2 if k>3 else 0));box('fac_lc',x+(.75 if k<4 else -1.25),4.4,zz,.35,19,1.35,tint=(.50,.64,.72))
        for k in range(9): xx=x+2+k*3.5;box('plain',xx,3.2,z+s*52.3,.8,27.2,.7,tint=W);k<8 and box('fac_lc',xx+1.75,4.6,z+s*52.12,1.5,18.6,.3,tint=(.50,.64,.72))
        for k in range(13): f(x+2+k*2.4,32.2,z+s*52,.5,1.5,.5)
        f(x+16,33.6,z+s*52,31,.35,.7)
    for k in range(27): zz=z-52+k*4;box('plain',x+31.3,3.2,zz,.7,27.2,.8,tint=W);k<26 and box('fac_lc',x+31.1,4.6,zz+2,.3,18.6,1.6,tint=(.50,.64,.72));f(x+30.6,32.2,zz,.5,1.5,.5)
    f(x+30.6,33.6,z,.7,.35,105);box('goldt',x-9.6,3.2,z,.3,5.6,3.0,tint=(.34,.20,.08));lathe('goldt',[(.0,0),(1.5,.02),(1.5,.25),(1.1,.32),(0,.4)],x-13.4,33.6,z,24,(.75,.55,.18),M=R(0,0,math.pi/2))
def cordon():
    """кольцо обороны вокруг резиденции: стены, проволока, вышки, техника"""
    CO=(.40,.39,.37);x0,x1,z0,z1=440,480,-34,34
    def tw(x,z,ry,h=4.4): box('concrete',x,0,z,2.4,h,.28,ry=ry,tint=tj(CO,.8,1.05));box('concrete',x,0,z,2.4,.5,1.3,ry=ry,tint=CO)
    for z in np.arange(z0,z1,2.5): 
        if abs(z)>5: tw(x0,z,math.pi/2)
    for x in np.arange(x0,476,5): tw(x,z0,0,4.2);tw(x,z1,0,4.2)
    for s in(-1,1):
        for z in np.arange(34,80,5): tw(440,s*z,math.pi/2,4.2)
    coil(x0-1.8,z0,x0-1.8,-5,0,1.0);coil(x0-1.8,5,x0-1.8,z1,0,1.0);coil(x0,z0,x0,-5,4.3,.9);coil(x0,5,x0,z1,4.3,.9)
    def tower(x,z,h=9,y=0):
        for a,b in((-1.4,-1.4),(1.4,-1.4),(1.4,1.4),(-1.4,1.4)): cyl('steel',(x+a*1.3,y,z+b*1.3),(x+a,y+h,z+b),.11,.11,4,(.2,.21,.2),caps=False)
        for k in range(3): yy=y+h*(k+.2)/3;cyl('steel',(x-1.7,yy,z-1.7),(x+1.7,yy+2.4,z-1.7),.05,.05,3,(.2,.21,.2),caps=False);cyl('steel',(x-1.7,yy,z+1.7),(x-1.7,yy+2.4,z-1.7),.05,.05,3,(.2,.21,.2),caps=False)
        box('wood',x,y+h,z,3.4,.15,3.4,tint=(.4,.36,.3));
        for a,b,w,d in((0,-1.6,3.3,.1),(0,1.6,3.3,.1),(-1.6,0,.1,3.3),(1.6,0,.1,3.3)): box('rust',x+a,y+h+.15,z+b,w,1.05,d,tint=(.42,.45,.34))
        for a,b in((-1.5,-1.5),(1.5,-1.5),(1.5,1.5),(-1.5,1.5)): cyl('steel',(x+a,y+h,z+b),(x+a,y+h+2.5,z+b),.05,.05,4,(.2,.2,.2),caps=False)
        box('metal',x,y+h+2.5,z,4,.08,4,rz=.06,tint=(.4,.42,.42));lathe('steel',[(0,0),(.34,.02),(.42,.5),(0,.5)],x-1.7,y+h+1.5,z,12,(.5,.5,.52),M=R(0,0,math.pi/2))
    for z in(z0,-9,9,z1): tower(x0+4,z)
    import city
    for x,z,r in((x0-9,-14,-1.4),(x0-9,15,-1.75),(410,-9,-1.2),(x0+12,-3,-1.5)): city.btr(x,z,r)
    # маскировочные сети, прожекторы и заслон из грузовиков у ворот
    for z in(-24,24): meshM('cloth',[(x0+2,4.3,z-8),(x0+2,4.3,z+8),(x0+14,2.6,z+9),(x0+14,2.6,z-9)],np.array([(0,1,2),(0,2,3)]),tint=(.16,.18,.11));meshM('cloth',[(x0+2,4.28,z-8),(x0+2,4.28,z+8),(x0+14,2.58,z+9),(x0+14,2.58,z-9)],np.array([(0,2,1),(0,3,2)]),tint=(.10,.11,.08))
    for z in(-19,-26,20,27): sandbags(x0-4,z,math.pi/2,5,5)
    # ближняя линия — прямо за спиной игрока на старте
    X=133
    for z in np.arange(-40,41,2.5):
        if abs(z)>3.4: tw(X,z,math.pi/2,3.2)
    coil(X-1.6,-40,X-1.6,-3.6,0,.9);coil(X-1.6,3.6,X-1.6,40,0,.9);coil(X,-40,X,-3.6,3.1,.7);coil(X,3.6,X,40,3.1,.7)
    tower(X+4,-7.5,6.5);tower(X+4,7.5,6.5);city.btr(X+7,-1.5,-1.3);sandbags(X-3.4,-5.4,math.pi/2,4,4);sandbags(X-3.4,5.4,math.pi/2,4,4)
    for z in(-3.2,3.2): box('steel',X,0,z,.25,4.6,.25,tint=(.3,.3,.3))
    box('steel',X,4.4,0,.22,.3,6.6,tint=(.3,.3,.3));boardb('stopz',X-.3,3.0,-6.2,-math.pi/2,2.6);boardb('stopz',X-.3,3.0,12,-math.pi/2,2.6);boardb('food1',X-.3,2.2,6.4,-math.pi/2,1.5)
    for z,r in((-18,1.2),(17,.9),(26,2.1)): car(RN.randrange(6),X-5.4,z,r,(1,1,1),0,burnt=True)
    for i in range(8): crate(X+6+rr(-1,3),14+i*1.4,rr(.5,.9),rr(0,1))
    tent(X+11,20,6,8,ry=math.pi);tent(X+11,-20,6,8,ry=math.pi)
    # опрокинутые заслоны на подступах
# ——— министерство с колоннадой, башня с зелёным куполом, прочее ———
def north():
    C=(.72,.66,.54);x,z=0,-206
    ext('fac_beige',rect(x,z,84,20),0,20,C);box('plain',x,20,z,86,1,21.6,tint=(.8,.75,.66))
    for i in range(20): cyl('plain',(x-34+i*3.6,2,z+12),(x-34+i*3.6,18,z+12),.8,.7,8,(.8,.76,.68))
    box('plain',x,18,z+11,74,2.4,4,tint=(.8,.75,.66))
    for s in(-1,1): ext('fac_beige',rect(x+s*44,z,14,40),0,24,C)
    x,z=-92,-168;ext('fac_resd',rect(x,z,26,22),0,64,(.74,.72,.68));P=[(x+9*math.cos(a),z+10+8*math.sin(a)) for a in np.linspace(0,2*math.pi,17)[:-1]];ext('fac_ns',P,0,70,(.16,.34,.30));[cyl('plain',(x+9.3*math.cos(a),0,z+10+8.3*math.sin(a)),(x+9.3*math.cos(a),70,z+10+8.3*math.sin(a)),.38,.38,5,(.74,.76,.74),caps=False) for a in np.linspace(-.3,math.pi+.3,7)];lathe('plain',[(10.0,69.4),(10.0,71),(9,71.2)],x,0,z+10,24,(.74,.76,.74));lathe('plain',[(9.0,71),(8.4,73),(6.6,75.4),(3.6,77.2),(1,78),(0,78.4)],x,0,z+10,24,(.10,.32,.26));cyl('steel',(x,78,z+10),(x,88,z+10),.2,.05,5,(.6,.6,.6))
    ext('fac_dark',[(-176,-140),(-140,-140),(-134,-152),(-140,-164),(-176,-164)],0,30,(.12,.2,.26))
def south():
    # стеклянный длинный зал за архивом и дома по ту сторону эстакады
    n=8
    for i in range(n):
        a0,a1=math.pi*i/n,math.pi*(i+1)/n;q=[(-210,3+9*math.sin(a0),52+16*math.cos(a0)),(-150,3+9*math.sin(a0),52+16*math.cos(a0)),(-150,3+9*math.sin(a1),52+16*math.cos(a1)),(-210,3+9*math.sin(a1),52+16*math.cos(a1))];nn=np.cross(np.array(q[1])-q[0],np.array(q[3])-q[0]);quad('fac_dark',*(q if nn[1]>0 or i==0 and nn[2]>0 else[q[1],q[0],q[3],q[2]]),tint=(.30,.38,.42),uv=[(0,i*3),(60,i*3),(60,i*3+3),(0,i*3+3)])
    ext('fac_dark',rect(-180,52,60,32),0,3.2,(.5,.5,.5));ext('fac_ktz',rect(-140,80,40,20),0,18,(.66,.62,.55))
def west_alley():
    for s in(-1,1):
        for i in range(11): lowlamp(-172-i*26,s*15)
        for i in range(18): lowpillar(-166-i*9,s*5.6)
        for a in range(6): b=-160-a*46;box('granite',b-20,0,s*16,40,.6,.5,tint=(.8,.8,.8));box('granite',b-20,0,s*4.4,40,.45,.4,tint=(.8,.8,.8))
        for i in range(17): TREES.append(['fir' if i%3 else'birch',-160-i*15+rr(-4,4),s*rr(20,33),rr(0,6),rr(.8,1.25)])
        for i in range(8): TREES.append(['fir',140+i*17+rr(-4,4),s*rr(24,38),rr(0,6),rr(.8,1.2)]);lowlamp(140+i*20,s*19)
    for i in range(22): lowcar(rr(-440,-158),RN.choice((-1,1))*rr(36,41),math.pi/2+rr(-.3,.3),RN.choice([(.35,.35,.36),(.5,.5,.5),(.15,.15,.16),(.42,.2,.18)]),burnt=RN.random()<.2)
SKIP={1092,1093,1094,1095,1100,13462,13461,13797,13798,38378,1101,1102,64013,64014,64454,1096,64012,1064,13407,13408,1152,63994,63996,771,13459,1146,1144,1145,1147,63872,13995}
def generic():
    for b in json.load(open(CITY))['b']:
        h0,h1,c,i,p=b[:5]
        if i in SKIP: continue
        q=np.array([(-(p[k+1]/10+1938.6),p[k]/10-8) for k in range(0,len(p),2)]);zr=q[:,1].mean()
        if zr>560: q=np.stack([q[:,0]*K,128+(q[:,1]-645)*K],1)
        elif zr>225: continue
        elif zr>0: q=np.stack([q[:,0]*K,q[:,1]*.425],1)
        else: q=q*K
        m=q.mean(0);w=q.max(0)-q.min(0);H=(h1-h0)*.72
        if m[0]<-425 and abs(m[1])<150 or m[0]<-700: continue
        if -238<m[0]<-60 and -112<m[1]<0 or -345<m[0]<-60 and 0<m[1]<62: continue
        if -470<m[0]<-300 and -115<m[1]<0 or -330<m[0]<-215 and -170<m[1]<0: continue
        if q[:,0].max()>-154 and q[:,0].min()<128 and q[:,1].max()>-66 and q[:,1].min()<108: continue
        if q[:,1].max()>96 and q[:,1].min()<127 and q[:,0].max()>-250: continue
        if m[1]>90 and q[:,0].min()<-233 and q[:,0].max()>-251: continue
        if -150<m[0]<130 and 110<m[1]<260 or m[0]>70 and m[0]<260 and 0<m[1]<96 or -60>m[0]>-160 and 60<m[1]<100: continue
        if abs(m[0]+57)<16 and abs(m[1])<300: continue
        if m[0]>60 and m[0]<300 and abs(m[1])<86: continue
        if m[0]>300 and abs(m[1])<90 or abs(m[0])<50 and -230<m[1]<-180 or H<4: continue
        if -190<m[0]<-70 and -190<m[1]<-130: continue
        k=(i*7)%10;big=H>44;st='fac_em' if H>120 else 'fac_blue' if big and k<4 else 'fac_resd' if big else('fac_beige' if k<6 else 'fac_panel');g=.8+k/40;t={'fac_em':(.10,.18,.24),'fac_blue':(.10,.19,.30),'fac_resd':(.70*g,.68*g,.63*g),'fac_beige':(.72*g,.64*g,.52*g),'fac_panel':(.66*g,.66*g,.64*g)}[st];ext(st,q,h0*.72,h1*.72,t)
def far():
    """даль и здания, которые смотрятся издалека; те, к которым можно подойти, получают столкновения в town.build"""
    area('city');shifted(lights,8,-12);shifted(emerald,30,-26);arch_house();shifted(rail,14,-23);gold();north()
    resid(136,327,-38,-1,3);resid(136,327,38,1,5);boardb('ad',152,40.5,-51,0,14,3.6);boardb('ad',178,40.5,53,math.pi,14,3.6)
    import syganak;area('city');shifted(syganak.far,190);area('cityd');cordon();area('far')
    import city
    for x,z,h,a in((-240,-250,90,.6),(320,-240,80,2.4),(-330,240,96,.8)): city.crane(x,z,h,a)
