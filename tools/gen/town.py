# Город по карте: здания в центре и все остальные
from kit import *
import mb,city,skyline,texts,world as W,mapdata as MD
from skyline import ext,rect,orient,loft
YS=[0,1.4,4.2,9,18,36,72,144,400]
def face(m,p,t,uv,out):
    nn=np.cross(np.array(p[2],float)-p[0],np.array(p[3],float)-p[1])
    if nn@np.asarray(out,float)<0: p=[p[1],p[0],p[3],p[2]];uv=[uv[1],uv[0],uv[3],uv[2]] if uv else None
    quad(m,*p,tint=t,uv=uv)
def wall(m,P,y0,y1,t,dl=9.,u0=0,close=True):
    """стены по контуру с разбивкой: чтобы у земли и под соседями ложилась тень"""
    P=orient(P);L=u0;TX=m[:5] in('fac_t','fac_g') and m[-1].isdigit() or m in('fac_beige','fac_cream','fac_resd','fac_panel','fac_white','fac_strip');ys=[y0]+[y for y in YS if y0+.4<y<y1-.4]+[y1]
    for i in range(len(P) if close else len(P)-1):
        a,b=np.array(P[i],float),np.array(P[(i+1)%len(P)],float);l=float(np.linalg.norm(b-a))
        if l<.05: continue
        n=max(1,int(math.ceil(l/dl)));lu=l
        if TX: L=0 if l>=8 else .1;lu=12.8*max(1,round(l/12.8)) if l>=8 else l   # целое число модулей на стену: окна не режутся углом
        for k in range(n):
            p,q=a+(b-a)*k/n,a+(b-a)*(k+1)/n;u,v=L+lu*k/n,L+lu*(k+1)/n
            for c,d in zip(ys,ys[1:]): quad(m,(p[0],c,p[1]),(q[0],c,q[1]),(q[0],d,q[1]),(p[0],d,p[1]),tint=t,uv=[(u,c),(v,c),(v,d),(u,d)])
        L+=l
def grow(P,d):
    P=np.array(orient(P),float);n=len(P);o=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n];u=(b-a)/(np.linalg.norm(b-a)+1e-9);v=(c-b)/(np.linalg.norm(c-b)+1e-9);nu=np.array([-u[1],u[0]]);nv=np.array([-v[1],v[0]]);m=nu+nv;L=np.linalg.norm(m)
        m=nu if L<.3 else m/L;o.append(tuple(b+m*d/max(.45,m@nu)))
    return o
def roof(P,y,t=(.42,.42,.43),m='roof'): poly(m,orient(P),y,True,t)
def band(P,y,h,d,t,m='plain'):
    """карниз: выступающий пояс"""
    Q=grow(P,d);wall(m,Q,y,y+h,t,60);poly(m,orient(Q),y+h,True,t);poly(m,orient(Q),y,False,[q*.7 for q in t])
def wcol(P,h,y0=0,th=.35):
    P=orient(P)
    for i in range(len(P)):
        a,b=np.array(P[i],float),np.array(P[(i+1)%len(P)],float);l=np.linalg.norm(b-a)
        if l<.1: continue
        u=(b-a)/l;n=np.array([-u[1],u[0]]);c=(a+b)/2-n*th;solid(c[0],c[1],l/2,th,y0,h,math.atan2(-u[1],u[0]))
def rr_(x,z,w,d,r,n=5,ry=0,cor=(1,1,1,1)):
    """прямоугольник со скруглёнными углами"""
    o=[];M=R(0,ry,0)
    for k,(sx,sz,a0) in enumerate(((1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,math.pi*1.5))):
        rk=r if cor[k] else .3
        for i in range(n+1 if cor[k] else 1): a=a0+(i/n*math.pi/2 if cor[k] else math.pi/4);v=M@np.array([sx*(w/2-rk)+rk*math.cos(a),0,sz*(d/2-rk)+rk*math.sin(a)]);o.append((x+v[0],z+v[2]))
    return o
def along(P,step):
    P=[np.array(p,float) for p in orient(P)];o=[]
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)];l=np.linalg.norm(b-a);n=max(1,round(l/step)) if l>step*.6 else 1;u=(b-a)/(l+1e-9)
        for k in range(n): o.append((a+(b-a)*k/n,np.array([-u[1],u[0]]),math.atan2(-u[1],u[0])))
    return o
# ——————————————— Arlan Towers ———————————————
def talan():
    BZ=(.62,.50,.36);LT=(.70,.61,.48);GL=(.62,.52,.40);DK=(.20,.16,.12);area('city')
    def tower(x,z,w,d,h,cor):
        P=rr_(x,z,w,d,5.5,6,0,cor);wall('fac_talan',P,0,h,GL,7);roof(P,h-1,(.4,.4,.4))
        # рёбра и пояса сеткой, как на фото
        for p,n,a in along(P,1.9): q=p+n*.22;box('plain',q[0],0,q[1],.26,h+5.2,.46,ry=a,tint=BZ,skip='y-')
        G=grow(P,.40)
        for y in np.arange(3.1,h+.5,3.1): wall('plain',G,y-.16,y+.16,LT,40)
        # открытая рама короны
        for y in(h+2.6,h+5.2): wall('plain',grow(P,.5),y-.45,y+.1,LT,40);wall('plain',grow(P,-.4)[::1],y-.45,y+.1,DK,40)
        box('concrete',x,h-1,z,w*.45,4.4,d*.4,tint=(.55,.55,.55));wcol(P,30)
    tower(181,170,19,27,98,(1,1,1,1));tower(147,203,19,28,84,(1,1,1,1))
    # подиум: верхний этаж нависает над улицей, внизу витрины на колоннах
    Pd=[(136.5,153),(192,158),(192,216),(136.5,216)];area('city')
    U=orient(Pd);Lw=grow(Pd,-4.2)
    wall('fac_talan',U,5.4,11.4,GL,7);roof(U,11.2,(.32,.27,.23));poly('plain',orient(U),5.4,False,(.30,.22,.15))
    for y in(5.4,11.2): wall('plain',grow(U,.30),y-.25,y+.45,LT,40)
    for p,n,a in along(U,2.1): q=p+n*.2;box('plain',q[0],5.3,q[1],.24,6.2,.5,ry=a,tint=BZ)
    x0,z0,x1,z1=min(q[0] for q in Lw),min(q[1] for q in Lw),max(q[0] for q in Lw),max(q[1] for q in Lw)
    for A in([(x0,177),(x0,z0),(x1,min(q[1] for q in Lw if q[0]>170)),(x1,z1),(x0,z1),(x0,193)],):
        for a,b in zip(A,A[1:]):
            l=math.hypot(b[0]-a[0],b[1]-a[1]);n=np.array([(b[1]-a[1])/l,-(b[0]-a[0])/l]);c=np.array([(a[0]+b[0])/2-166,(a[1]+b[1])/2-185]);n=n if n@c>0 else -n;k=max(1,int(l/7))
            for i in range(k):
                p,q=[np.array(a)+(np.array(b)-a)*(i+e)/k for e in(0,1)]
                for u,v in((0,1.4),(1.4,5.4)): face('fac_shop',[(p[0],u,p[1]),(q[0],u,q[1]),(q[0],v,q[1]),(p[0],v,p[1])],(.24,.20,.16),[(l*i/k,u),(l*(i+1)/k,u),(l*(i+1)/k,v),(l*i/k,v)],(n[0],0,n[1]))
            solid(c[0]+166-n[0]*.3,c[1]+185-n[1]*.3,l/2,.3,0,5.4,math.atan2(-(b[1]-a[1]),b[0]-a[0]))
    for p,n,a in along(grow(Pd,-1.4),8.6): cyl('plain',(p[0],0,p[1]),(p[0],5.4,p[1]),.42,.42,12,(.42,.31,.20));solid(p[0],p[1],.4,.4,0,5.4)
    # стеклянный фонарь на крыше
    for i in range(6):
        for j in range(5): x0,z0=158+i*3.6,183+j*3.6;quad('glass' if RN.random()<.8 else'dark',(x0,12.6,z0+3.4),(x0+3.4,12.6,z0+3.4),(x0+3.4,12.6,z0),(x0,12.6,z0),tint=(.10,.22,.26))
    box('plain',168.6,11.2,191.8,22.6,1.3,19,tint=DK,skip='y-')
    # колоннада обходит вход: зал галереи открыт со стороны улицы
    gallery()
def gallery():
    """торговый зал: пустые витрины и манекены"""
    area('cityd');x0,x1,z0,z1=140.7,163,176,194;y=.06;TR_=(.72,.66,.58)
    box('dark',140.3,0,185,1.2,5.3,7.6,tint=(1,1,1)) if False else None
    slab('terrazzo',x0,z0,x1,z1,y,.12,(1.15,1.08,.98),sub=2.4,col=False);slab('plaster',x0,z0,x1,z1,5.2,.15,(.8,.76,.7),sub=2.4,col=False)
    for z,o in((z0,1),(z1,-1)): wallx('plasterw',x0,x1,z,0,5.2,.25,tint=TR_,sub=2.4)
    wallz('plasterw',z0,z1,x1,0,5.2,.25,tint=TR_,sub=2.4)
    for i in range(3):
        for s,z in((1,z0+.2),(-1,z1-.2)):
            x=x0+3.6+i*6.6;box('dark',x,.3,z+s*.02,5.0,3.0,.05);box('plain',x,3.35,z+s*.12,5.4,.55,.16,tint=(.30,.22,.13));[box('plain',x+q,0,z+s*.14,.22,3.4,.2,tint=(.42,.31,.20)) for q in(-2.6,2.6)]
            if RN.random()<.7: box('pane',x+rr(-1,1),.35,z+s*.2,2.2,rr(.7,2.2),.03,rz=0,tint=(.4,.45,.45))
    for i,x in enumerate((147,156)): cyl('plain',(x,0,185),(x,5.2,185),.55,.55,18,(.55,.42,.26));solid(x,185,.55,.55,0,5.2)
    furn('sofa.two-seat',151.5,y,185.6,0,tint=(.7,.6,.5));furn('plant.floor-02',149.4,y,183.2,.3,1.1,(.6,.5,.35),nodes=lambda n:'leaves' not in n);furn('sofa.two-seat',159.6,y,180.4,1.3,tint=(.7,.6,.5))
    for i in range(26): box('plain',rr(x0+1,x1-1),y+.004,rr(z0+1,z1-1),rr(.15,.4),.006,rr(.2,.5),ry=rr(0,3),tint=tj((.7,.66,.6),.5,1))
    for i in range(20): box('pane',rr(x0,x0+3),y+.005,rr(z0+2,z1-2),rr(.1,.4),.015,rr(.1,.4),ry=rr(0,3),tint=(.7,.8,.82))
    for x,z in((158,190),(145,179.5),(160.5,184.2)): boxes_(x,z)
    light(152,4.4,185,(1,.62,.30),150,.2,0,1.2);sphere('emit',152,4.5,185,.16,8,6,tint=(1,.7,.35));fire(160.4,y+.02,187.6,1.0,'barrel');barrel(160.4,187.6,y)
    texts.put('ARLAN GALLERY',136.1,6.9,185,-math.pi/2,1.15,.18,'goldt',(1.3,.95,.5));area('city')
def boxes_(x,z):
    for i in range(5): crate(x+rr(-.8,.8),z+rr(-.8,.8),rr(.35,.6),rr(0,3))
# ——————————————— «Волга» ———————————————
def moscow():
    area('city');WH=(.84,.86,.87);BL=(.055,.13,.21);cx,cz,wd,dp,H=242,176,52,17,60;k=.62
    def S(u,f):  # точка контура: u от -1 до 1 вдоль фасада, f=-1 север
        a=max(-1,min(1,u));zz=dp/2*(1-abs(a)**4.5)**.45;return cx+a*wd/2,cz+f*zz
    n=44;us=np.sin(np.linspace(-math.pi/2,math.pi/2,n+1));yc=lambda u:5+ (H*.99)*(abs(u)/.88)**2.7*1.0+7
    ys=lambda a,b:[a]+[y for y in(12,18,27,40,52) if a+.5<y<b-.5]+[b]
    for f in(-1,1):
        L=0
        for i in range(n):
            (xa,za),(xb,zb)=S(us[i],f),S(us[i+1],f);l=math.hypot(xb-xa,zb-za);out=((za+zb)/2-cz)*0+f
            o=np.array([(xa+xb)/2-cx,0,((za+zb)/2-cz)*9.]);ta=lambda u:H+1.2-2.5*math.cos(u*1.5)
            h0,h1=ta(us[i]),ta(us[i+1]);c0,c1=(min(h0,yc(us[i])),min(h1,yc(us[i+1]))) if f<0 else(h0,h1)
            for a,b in zip(ys(10,min(c0,c1)),ys(10,min(c0,c1))[1:]): face('fac_msk',[(xa,a,za),(xb,a,zb),(xb,b,zb),(xa,b,za)],WH,[(L,a),(L+l,a),(L+l,b),(L,b)],o)
            m=min(c0,c1);face('fac_msk',[(xa,m,za),(xb,m,zb),(xb,c1,zb),(xa,c0,za)],WH,[(L,m),(L+l,m),(L+l,c1),(L,c0)],o) if abs(c0-c1)>.05 else None
            if f<0 and(c0<h0-.1 or c1<h1-.1):
                for e in range(3): g=lambda c,h:c+(h-c)*e/3;gg=lambda c,h:c+(h-c)*(e+1)/3;face('fac_mskg',[(xa,g(c0,h0),za),(xb,g(c1,h1),zb),(xb,gg(c1,h1),zb),(xa,gg(c0,h0),za)],BL,[(L,g(c0,h0)),(L+l,g(c1,h1)),(L+l,gg(c1,h1)),(L,gg(c0,h0))],o)
            L+=l
    ring=[S(u,-1) for u in us]+[S(u,1) for u in us[::-1][1:-1]];roof(ring,H-1.4);tube('plain',[(x,H+1.0-2.5*math.cos((x-cx)/(wd/2)*1.5)+.3,z) for x,z in ring],.55,5,WH,closed=True)
    v=[u for u in np.linspace(-.88,.88,41)];tube('plain',[(S(u,-1)[0],min(H+.6,yc(u)),S(u,-1)[1]-.25) for u in v],.55,5,WH)
    # стеклянная шахта лифтов и наклонный «кристалл» на крыше
    sx,sz=S(.36,-1);box('fac_mskg',sx,10,sz-1.3,4.2,H+4,3.4,tint=(.10,.26,.24));[box('plain',sx+q,10,sz-3.05,.35,H+4,.3,tint=(.30,.45,.42)) for q in(-2,0,2)]
    for y in np.arange(16,H+12,6.3): box('plain',sx,y,sz-3.0,4.5,.3,.3,tint=(.30,.45,.42));box('plain',sx-4.4,y,sz-.4,4.4,.22,.3,tint=WH,rz=.5)
    A=[(cx-8,H-13,cz-dp/2-1.2),(cx+4,H-13,cz-dp/2-1.2),(cx+9,H-4,cz-dp/2-1.6),(cx+7,H+11,cz-2),(cx-9,H+13.5,cz-2),(cx-15,H-1,cz-dp/2-.8)];c=np.mean(A,0)+[0,2,-1.4]
    for i in range(6):
        a,b=np.array(A[i]),np.array(A[(i+1)%6]);q=[c,a,b];nn=np.cross(q[1]-q[0],q[2]-q[0]);q=q if nn[2]<0 else[c,b,a];nn=nn if nn[2]<0 else -nn;raw('fac_mskg',q,np.tile(nn/np.linalg.norm(nn),(3,1)),[(p[0]-cx,p[1]) for p in q],[0,1,2],(.11,.25,.27));tube('plain',[a,b],.3,4,WH)
    Bk=[(cx-9,H-1.5,cz+4),(cx+7,H-1.5,cz+4),(cx+7,H+11,cz-2),(cx-9,H+13.5,cz-2)];face('fac_mskg',Bk,(.10,.2,.22),[(0,0),(16,0),(16,14),(0,14)],(0,.5,1))
    for s,x in((-1,cx-9),(1,cx+7)): h=H+(13.5 if s<0 else 11);q=[np.array(p,float) for p in((x,H-1.5,cz+4),(x,h,cz-2),(x,H-1.5,cz-dp/2))];nn=np.cross(q[1]-q[0],q[2]-q[0]);q=q if nn[0]*s>0 else q[::-1];raw('fac_mskg',q,np.tile([s,0,0.],(3,1)),[(p[2],p[1]) for p in q],[0,1,2],(.10,.2,.22))
    for i in range(5): box('concrete',cx+16+i*1.6-8,H-1.4,cz+3,1.2,rr(1.5,3),2,tint=(.5,.5,.5))
    # подиум: каменный низ, тёмное стекло, белая лента и терраса
    P=[(214,155.5),(268,153.5),(273,155),(275.5,159),(276,186),(214,186)];ST=(.55,.54,.52)
    wall('fac_shop',P,0,5.6,ST,7);wall('fac_adp',P,5.6,11.0,(.06,.15,.16),7);wcol(P,30)
    band(P,5.3,.45,.25,(.62,.61,.59));band(P,10.8,.8,1.0,WH);wall('fac_dark',grow(P,-2.2),11.6,14.2,(.10,.13,.14),9);band(P,14.0,.7,1.4,WH);roof(P,14.75,(.45,.45,.46))
    for p,n,a in along(P,6.2):
        if n[1]<-.5: cyl('plain',(p[0]-n[0]*.4,11.6,p[1]-n[1]*.4),(p[0]-n[0]*.4,14,p[1]-n[1]*.4),.16,.16,6,WH)
    for i in range(14): box('plain',rr(218,270),14.75,rr(184,185.5) if i%2 else rr(157,161),rr(1.5,3),rr(.8,1.8),rr(1,2),tint=tj((.5,.55,.6),.7,1.1))
    texts.put('ВОЛГА',236,16.7,155.2,math.pi,3.6,.5,'plain',(.92,.93,.94));[box('steel',224+i*4,14.7,155.8,.12,1.0,.12,tint=(.4,.4,.4)) for i in range(7)]
    texts.put('САУДА ОРТАЛЫҒЫ',262,4.6,153.3,math.pi,1.15,.12,'plain',(.85,.85,.85));texts.put('ТОРГОВЫЙ ЦЕНТР',232,4.6,154.3,math.pi,1.15,.12,'plain',(.85,.85,.85))
    area('cityd');box('dark',247,0,154.1,5.4,3.6,.6);box('plain',247,3.7,153.2,7,.3,3,tint=(.30,.36,.42))
    for i in range(7): box('wood',247+rr(-.2,.2),.25+i*.5,153.7,5.6,.28,.05,rz=rr(-.1,.1),tint=tj((.72,.64,.55),.6,1))
    solid(247,153.8,2.9,.5,0,4)
# ——————————————— Jade Palace ———————————————
def eave(cx,cz,w,d,y,h,ov,t,k=.55,ry=0,n=6):
    """изогнутая черепичная крыша с задранными углами"""
    M=R(0,ry,0);nr=6;rings=[]
    for i in range(nr+1):
        u=i/nr;s=1-u;W2=w/2*(k+(1-k)*s)+ov*s**1.6;D2=d/2*(k+(1-k)*s)+ov*s**1.6;yy=y+h*(u**.72);r=[]
        for e in range(4):
            A,B=[(-1,1),(1,1),(1,-1),(-1,-1)][e],[(1,1),(1,-1),(-1,-1),(-1,1)][e]
            for q in range(n): f=q/n;a=A[0]+(B[0]-A[0])*f;b=A[1]+(B[1]-A[1])*f;lift=(abs(2*f-1)**5)*ov*.42*s*s;v=M@np.array([a*W2,0,b*D2]);r.append((cx+v[0],yy+lift,cz+v[2]))
        rings.append(r)
    n4=len(rings[0])
    for A,B in zip(rings,rings[1:]):
        for i in range(n4): j=(i+1)%n4;c=((A[i][0]+A[j][0])/2-cx,1.2,(A[i][2]+A[j][2])/2-cz);face('plain',[A[i],A[j],B[j],B[i]],t,None,c)
    A=rings[0];c0=[(p[0]*.80+cx*.20,p[1]-.05,p[2]*.80+cz*.20) for p in A]
    for i in range(n4): j=(i+1)%n4;face('plain',[A[i],A[j],c0[j],c0[i]],(.30,.09,.07),None,(0,-1,0))
    for e in range(4): tube('plain',[np.array(r[e*n])+[0,.12,0] for r in rings],.16,5,[q*.75 for q in t])
    return rings[-1]
def beijing():
    area('city');CR=(.68,.61,.50);TQ=(.03,.24,.30);RD=(.42,.07,.05);x,z=207.5,246;P=[(x-10.5,z+7),(x-7,z+10.2),(x+7,z+10.2),(x+10.5,z+7),(x+10.5,z-7),(x+7,z-10.2),(x-7,z-10.2),(x-10.5,z-7)]
    wall('fac_beij',P,4.4,62,CR,7);wall('fac_shop',P,0,4.4,(.40,.34,.27),7);band(P,4.2,.6,.5,(.74,.68,.58));band(P,58.4,.7,.5,(.74,.68,.58));roof(P,62);wcol(P,30)
    eave(x,z,21,20.4,61.5,4.2,2.6,TQ,.74)
    y=65
    for w,h,k in((15,4.6,.72),(11.6,4.2,.70),(8.4,3.8,.06)):
        O=[(x+w/2*1.04*math.cos(a),z+w/2*1.04*math.sin(a)) for a in np.linspace(0,2*math.pi,9)[:-1]+math.pi/8];wall('fac_dark',O,y,y+h,(.30,.07,.05),9)
        for a,b in grow(O,.5): cyl('plain',(a,y,b),(a,y+h,b),.26,.26,7,RD)
        wall('plain',grow(O,.7),y,y+.9,(.80,.78,.72),20);eave(x,z,w,w,y+h-.3,3.0,1.9,TQ,k);y+=h+2.1
    lathe('goldt',[(.7,0),(.9,.8),(.35,1.5),(.5,2.4),(.1,4.2),(0,4.4)],x,y+.6,z,10,(.05,.30,.34))
    # ступенчатое крыло и ворота во двор
    for dx,dz,w,d,h in((-13.5,3,9,13,26),(-19.5,4,8,12,19),(-25.5,5,8,11,12)):
        Q=rect(x+dx,z+dz,w,d);wall('fac_beij',Q,0,h,CR,7);roof(Q,h);eave(x+dx,z+dz,w,d,h-.2,2.4,1.5,TQ,.5);wcol(Q,20)
    area('cityd');gx,gz=x,229.4
    for q in(-5.4,-2.6,2.6,5.4): cyl('plain',(gx+q,0,gz),(gx+q,6.2,gz),.32,.30,12,RD);lathe('granite',[(.6,0),(.6,.5),(.4,.8)],gx+q,0,gz,10,(.8,.8,.78));solid(gx+q,gz,.4,.4,0,5)
    box('plain',gx,5.2,gz,12.4,.8,.4,tint=(.05,.18,.30));box('plain',gx,4.5,gz,11.6,.35,.3,tint=RD);eave(gx,gz,12.6,2.0,6.1,1.8,1.3,TQ,.25)
    texts.put('JADE PALACE',gx,5.6,gz-.22,math.pi,.72,.06,'goldt',(1.3,.95,.5))
    for q in(-9,9):  # каменные львы
        box('granite',gx+q,0,gz-1,1.3,1.0,1.9,tint=(.8,.79,.76),col=True);sphere('granite',gx+q,1.75,gz-.7,.62,12,8,tint=(.72,.71,.68),sy=1.15);sphere('granite',gx+q,2.45,gz-1.25,.46,12,8,tint=(.74,.73,.70));[cyl('granite',(gx+q+e*.28,1.0,gz-1.45),(gx+q+e*.25,1.9,gz-1.2),.15,.17,7,(.72,.71,.68)) for e in(-1,1)]
        for k in range(9): a=k/9*6.28;sphere('granite',gx+q+.40*math.cos(a),2.45+.40*math.sin(a),gz-1.05,.17,6,4,tint=(.70,.69,.66))
    for i in range(6): lantern(gx-5+i*2,4.2,gz)
    area('city')
def lantern(x,y,z): cyl('plain',(x,y,z),(x,y-.25,z),.01,.01,3,(.1,.1,.1));sphere('plain',x,y-.5,z,.26,10,7,tint=(.50,.05,.04),sy=.85);cyl('goldt',(x,y-.76,z),(x,y-.70,z),.12,.12,8,(.9,.65,.3));cyl('plain',(x,y-1.05,z),(x,y-.76,z),.03,.05,5,(.55,.06,.05))
# ——————————————— круглая площадь: ворота с аркой ———————————————
KC=(.66,.61,.53);KD=(.78,.74,.67);KB=(.30,.21,.16)
def kmg_gate():
    area('city');x=-698.;hw=8.2;ar=24.;dx=8.5
    def blk(z0,z1,y0,y1,d): 
        P=[(x-d,z0),(x+d,z0),(x+d,z1),(x-d,z1)];wall('fac_kmg',P,y0,y1,KC,7);roof(P,y1);return P
    for s in(-1,1):
        z=lambda a:s*a;q=lambda a,b:(min(s*a,s*b),max(s*a,s*b))
        P=blk(*q(hw,31),7.6,46,dx);wall('fac_kmgb',P,0,7.6,KB,7);band(P,7.3,.7,.45,KD);band(P,30.5,.8,.5,KD);band(P,45.6,1.2,.9,KD);wcol(P,46)
        P=blk(*q(hw+1.4,24),46.8,57,dx-1.6);band(P,56.6,1.0,.8,KD);P=blk(*q(hw+3.5,18),57.6,65,dx-3);band(P,64.6,1.0,.8,KD);cyl('steel',(x,65,s*14.5),(x,79,s*14.5),.35,.06,5,(.8,.8,.78))
        for f in(-1,1):
            for a in(hw+1.2,13.2,18.2,23.2,29.8): box('plain',x+f*(dx+.35),7.6,s*a,.7,38,1.5,tint=KD)
    # перемычка над аркой
    P=blk(-hw,hw,ar+hw+1.2,46,dx-.3);band(P,45.6,1.2,.9,KD);P=blk(-hw-1.4,hw+1.4,46.8,52,dx-1.6);band(P,51.6,.9,.7,KD);n=14
    for i in range(n):
        t0,t1=math.pi*i/n,math.pi*(i+1)/n;c=lambda t:(hw*math.cos(t),ar+hw*math.sin(t));(za,ya),(zb,yb)=c(t0),c(t1);top=ar+hw+1.25
        for f in(-1,1): face('plain',[(x+f*(dx-.25),ya,za),(x+f*(dx-.25),top,za),(x+f*(dx-.25),top,zb),(x+f*(dx-.25),yb,zb)],KD,None,(f,0,0))
        face('plain',[(x-dx,ya,za),(x+dx,ya,za),(x+dx,yb,zb),(x-dx,yb,zb)],[q*.75 for q in KD],None,(0,-math.sin((t0+t1)/2),-math.cos((t0+t1)/2)))
    for s in(-1,1): face('fac_kmgb',[(x-dx,0,s*hw),(x+dx,0,s*hw),(x+dx,ar,s*hw),(x-dx,ar,s*hw)],KC,[(0,0),(17,0),(17,ar),(0,ar)],(0,0,-s))
    # баррикада в проёме: пройти можно сбоку
    area('cityd')
    for z in(-4.6,-2.1,.4): jersey(x+3,z,math.pi/2+rr(-.12,.12))
    sandbags(x+1.4,-3.4,math.pi/2,5,4);boardb('stopz',x+3.4,2.1,-2.1,math.pi/2,2.2);coil(x+3,-6.6,x+3,1.6,.8,.8)
    fire(x-2.4,.02,-5.6,1.0,'barrel');barrel(x-2.4,-5.6)
    # бронзовая девушка на перилах мостика (фото)
    gx,gz=-655,16;BR=(.16,.17,.15);yy=float(city.h_ground(gx,gz))
    box('granite',gx,yy-.2,gz,2.2,1.1,2.2,tint=(.75,.72,.68),col=True);y=yy+.9;P=lambda a,b,c:(gx+a,y+b,gz+c)
    for s in(-1,1): tube('steel',[P(s*.11,0,.02),P(s*.12,.45,.05),P(s*.10,.9,0)],.085,8,BR,r1=.12);sphere('steel',*P(s*.11,.05,-.1),.10,8,5,tint=BR,sy=.6)
    lathe('steel',[(.30,.55),(.26,.8),(.19,1.0),(.15,1.12),(.20,1.35),(.17,1.5),(.07,1.56),(.06,1.66)],*P(0,0,0),14,BR);sphere('steel',*P(0,1.80,-.02),.155,14,10,tint=BR,sy=1.2)
    tube('steel',[P(-.17,1.44,0),P(-.42,1.42,-.10),P(-.72,1.72,-.18)],.055,8,BR,r1=.035);[tube('steel',[P(-.72,1.72,-.18),P(-.80+k*.03,1.86+.02*k,-.22+k*.02)],.013,4,BR) for k in range(4)]
    tube('steel',[P(.17,1.44,0),P(.34,1.16,.05),P(.30,.9,-.12)],.055,8,BR,r1=.04)
    for k in range(9): a=(k-4)*.13;tube('steel',[P(.05,1.90,.02+a*.3),P(.28,1.92+.02*k%2,.10+a*.5),P(.58,1.80+a*.12,.16+a*.8),P(.86,1.84+a*.2,.20+a)],.05,5,BR,r1=.012)
    area('city')
# ——————————————— Ақ Шатыр ———————————————
KX,KZ,KY=-1018.,3.,6.0
def khan_in():
    x,z=KX,KZ;area('city');H=112;n=60;m=20;ax=24;A0=.17;ZV=11.7 # проём со стороны площади
    RZ=80.;rq=lambda t:.13+.87*(1-t)**1.7   # профиль по фото: внизу полого, наверху широкое кольцо
    def p(t,a): r=rq(t);return np.array([x+ax*t**1.1-8+84*r*math.cos(a),KY+H*t*.86,z+RZ*r*math.sin(a)])
    for i in range(m):
        for k in range(n):
            a0,a1=k/n*2*math.pi,(k+1)/n*2*math.pi;am=(a0+a1)/2
            if i<2 and min(am,2*math.pi-am)<A0:
                q0,q1=[math.asin(min(1,(ZV+.05)/(RZ*rq(i_/m)))) for i_ in(i,i+1)]
                if max(abs(a0-2*math.pi*(k>30)),abs(a1-2*math.pi*(k>30)))>.2:   # край проёма срезан по стене тамбура
                    sg=1 if k<30 else -1;e=.10472*2*sg;A,B_=(sg*q0,sg*q1);g=.95;V=[p(i/m,e),p(i/m,A),p((i+1)/m,B_),p((i+1)/m,e)];quad('khan',*(V if sg>0 else[V[1],V[0],V[3],V[2]]),tint=(.60*g,.62*g,.63*g))
                continue
            if RN.random()<(.34 if 2.0<a0<2.5 and 1<i<7 else 0): continue
            g=(.98 if k%2 else .86)*(1-.05*((i*7+k*3)%5==0));se=.10/m;quad('khan',p(i/m,a1),p(i/m,a0),p((i+1)/m-se,a0),p((i+1)/m-se,a1),tint=(.60*g,.62*g,.63*g));quad('khan',p((i+1)/m-se,a1),p((i+1)/m-se,a0),p((i+1)/m,a0),p((i+1)/m,a1),tint=(.36,.38,.39))
    # верх: светлое металлическое кольцо, над ним жалюзи уступами, плоская крышка и одна наклонная мачта
    c=p(1.,0)*.5+p(1.,math.pi)*.5;Rt=84*rq(1.);lathe('panel',[(Rt+.5,-3.2),(Rt+.9,-3.0),(Rt+.35,.4),(Rt-.3,.5)],c[0],c[1],c[2],32,(.78,.80,.82));lathe('steel',[(Rt+1.3,-3.5),(Rt+1.3,-3.0),(Rt+.6,-2.9)],c[0],c[1],c[2],32,(.40,.42,.44))
    for q in range(7): a_=Rt-.3-q*.42;lathe('steel',[(a_-.8,.5+q*1.25),(a_,.62+q*1.25),(a_-.12,1.45+q*1.25),(a_-.9,1.55+q*1.25)],c[0],c[1],c[2],28,(.46,.48,.50));lathe('dark',[(a_-.8,.4+q*1.25),(a_-.95,1.9+q*1.25)],c[0],c[1],c[2],20)
    lathe('panel',[(Rt-3.4,9.2),(Rt-3.6,9.7),(0,10.0)],c[0],c[1],c[2],28,(.70,.72,.74))
    for q in range(6): a_=q/6*6.283+.3;box('dark',c[0]+(Rt+.62)*math.cos(a_),c[1]-2.2,c[2]+(Rt+.62)*math.sin(a_),1.1,1.2,.25,ry=math.pi/2-a_)
    tube('steel',[(c[0]-1,c[1]+9.5,z),(c[0]+4.5,c[1]+48,z)],1.0,8,(.80,.82,.83),r1=.22)
    for s in(-1,1): tube('steel',[(x-4+s*9,KY,z+s*7),(c[0],c[1],c[2])],1.0,7,(.62,.64,.66),r1=.7);solid(x-4+s*9,z+s*7,1.2,1.2,KY,KY+5)
    # насыпь и пол
    lathe('snow',[(108,-.2),(103,1.5),(98.5,3.0)],x-8,0,z,56,(.62,.62,.62),a0=.125,a1=2*math.pi-.125);lathe('concrete',[(98.8,2.7),(98.6,3.3),(83.5,KY+.55),(82.6,KY+.6),(82.4,KY)],x-8,0,z,56,(.60,.59,.57),a0=.125,a1=2*math.pi-.125)
    # наклонные световые стаканы на бетонном поясе, как на фото
    for k in range(26):
        a=(k+.5)/26*2*math.pi
        if min(a,2*math.pi-a)<.24: continue
        ca,sa=math.cos(a),math.sin(a);X0,Z0_=x-8+91*ca,z+91*sa;q0,q1=(X0-.5*ca,3.6,Z0_-.5*sa),(X0+1.3*ca,7.2,Z0_+1.3*sa);cyl('panel',q0,q1,2.0,2.0,14,(.72,.75,.77));cyl('carglass',(X0+1.29*ca,7.19,Z0_+1.29*sa),(X0+1.34*ca,7.27,Z0_+1.34*sa),1.75,1.75,14,(.10,.30,.30));solid(X0,Z0_,1.9,1.9,0,7)
    # два низких крытых выхода по сторонам
    for a in(1.75,-1.75): ca,sa=math.cos(a),math.sin(a);e=(x-8+101*ca,z+101*sa);box('panel',e[0],0,e[1],9,4.6,16,ry=math.pi/2-a,tint=(.50,.54,.57),col=True);e=(x-8+109.2*ca,z+109.2*sa);box('dark',e[0],.1,e[1],7,3.2,.3,ry=math.pi/2-a);area('cityd');lathe('terrazzo',[(83,KY),(30,KY),(0,KY)],x-8,0,z,40,(.9,.88,.84))
    for th in np.arange(0,math.pi,math.pi/9): solid(x-8,z,81*math.cos(math.pi/18),81*math.sin(math.pi/18),0,KY,th)
    for k in range(40): a=(k+.5)/40*2*math.pi;(min(a,2*math.pi-a)>.20) and solid(x-8+83*math.cos(a),z+81*math.sin(a),.6,6.7,0,14,-a)
    # лестница
    N=16
    for i in range(N): X=x+76+(N-i)*1.25;box('conc2',X,0,z,1.27,KY*(i+1)/N,22,tint=tj((.78,.78,.76),.92,1.06),skip='y-');solid(X,z,.64,11,0,KY*(i+1)/N)
    solid(x+72.6,z,4.6,11,0,KY);box('conc2',x+75.9,KY-.2,z,2.2,.215,22,tint=(.78,.78,.76))
    for s in(-1,1): box('granite',x+86,0,z+s*11.6,24,KY*.62,1.2,tint=(.5,.49,.47));solid(x+86,z+s*11.6,12,.6,0,KY)
    # вход: белый портал, стеклянный тамбур с дверями, внутри проход под крышей
    FR=(.66,.69,.70);DK=(.13,.15,.16);xf=x+75.6;GL=(.26,.36,.40);y=KY
    for s in(-1,1): box('plain',xf,KY,z+s*11.2,2.6,9.4,1.6,tint=FR,col=True)
    box('plain',xf,KY+8,z,2.8,2.0,24,tint=FR);texts.put('АҚ ШАТЫР',xf+1.45,KY+9,z,math.pi/2,1.5,.2,'plain',(.10,.34,.46))
    zs=[-10.4,-7.2,-3.6,0,3.6,7.2,10.4]
    for q in zs: box('plain',xf,KY,z+q,.22,8,.16,tint=DK,col=abs(q)>.1) if q else box('plain',xf,KY+3.1,z,.22,4.9,.16,tint=DK)
    for h in(3.0,5.5,7.86): box('plain',xf,KY+h,z,.20,.16,20.8,tint=DK)
    for i in range(6):
        a,b=z+zs[i]+.08,z+zs[i+1]-.08
        for h0,h1 in((3.16,5.5),(5.66,7.86)):
            if (i,h0<4) in((1,True),(4,False)): # разбитое стекло: остался угол
                quad('pane',(xf,y+h0,a),(xf,y+h0,a+1.3),(xf,y+h0+.5,a+.7),(xf,y+h1-.3,a),tint=GL,two=True);continue
            quad('pane',(xf,y+h0,a),(xf,y+h0,b),(xf,y+h1,b),(xf,y+h1,a),tint=GL,two=True)
        if i in(2,3): continue   # средние двери распахнуты
        c=(a+b)/2;box('plain',xf,y,c,.12,3,.10,tint=DK);solid(xf,c,.12,(b-a)/2,y,y+3)
        if i!=4: quad('pane',(xf,y+.12,a),(xf,y+.12,b),(xf,y+3,b),(xf,y+3,a),tint=GL,two=True)
        else:   # забито досками
            for q in range(5): box('wood',xf+.1,y+.25+q*.55,c,.06,.30,b-a-.1+rr(-.2,.2),rx=rr(-.05,.05),tint=(.62,.50,.38))
        box('steel',xf+.12,y+1.05,a+.25,.05,.5,.05,tint=(.8,.8,.8));box('plain',xf,y,c,.14,.12,b-a,tint=DK)
    for zz,sg in((z-3.45,1),(z+3.45,-1)):    # распахнутые створки внутрь
        M=R(0,sg*1.25,0);w=1.65
        c_=np.array([xf,0,zz])+M@np.array([0,0,sg*w/2]);ry=sg*1.25
        for dz in(-w/2,w/2): q=np.array([c_[0],0,c_[2]])+M@np.array([0,0,dz]);box('plain',q[0],y+.03,q[2],.07,2.9,.09,ry=ry,tint=DK)
        for h in(.03,2.86): box('plain',c_[0],y+h,c_[2],.07,.10,w,ry=ry,tint=DK)
        q0,q1=[c_+M@np.array([0,0,d]) for d in(-w/2,w/2)];quad('pane',(q0[0],y+.1,q0[2]),(q1[0],y+.1,q1[2]),(q1[0],y+2.86,q1[2]),(q0[0],y+2.86,q0[2]),tint=GL,two=True);solid(c_[0],c_[2],.06,w/2,y,y+2.9,ry)
    area('cityd')
    for s in(-1,1):   # стены тамбура и карманы с кассами
        zz=z+s*ZV;box('panel',x+68.6,y,zz,14.6,9.4,.3,tint=(.86,.89,.92),sub=2.4);solid(x+68.6,zz,7.3,.2,y,y+9)
        box('plain',x+68.6,y,z+s*(ZV-.2),14,.5,.12,tint=DK);box('panel',x+66,y,z+s*(ZV-1.5),4.4,1.1,1.0,tint=(.55,.60,.64),col=True);box('dark',x+66,y+1.1,z+s*(ZV-1.5),4.5,.06,1.1)
    box('panel',x+68.6,y+9.3,z,14.8,.25,2*ZV+.3,tint=(.84,.87,.90),sub=2.4);quad('plain',(x+61.4,y+9.28,z-ZV+.2),(x+75.6,y+9.28,z-ZV+.2),(x+75.6,y+9.28,z+ZV-.2),(x+61.4,y+9.28,z+ZV-.2),tint=(.55,.58,.60))
    for q in(-7,0,7): box('plain',x+68.6,y+9.05,z+q,12,.16,.35,tint=(.75,.8,.84))
    fire(x+70.5,y+.02,z+8.2,1.1,'barrel');barrel(x+70.5,z+8.2,y)
    for i in range(3): box('plain',x+61.2,y,z-10+i*1.3,.08,1.05,1.1,tint=(.5,.52,.54),col=True)
    sign('khan_plan' if 'khan_plan' in signs.RECT else 'p1',x+62.5,y+2.2,z+ZV-.2,math.pi,1.2)
    for i in range(10): box('pane',x+rr(70,75),y+.004,z+rr(-9,9),rr(.1,.35),.012,rr(.08,.25),ry=rr(0,3),tint=(.7,.8,.82))
    area('city')
    y=KY
    # замёрзшее море и пляж с пальмами
    bx,bz=x-24,z+26;P=[(bx+19*math.cos(a)*(1+.12*math.sin(3*a)),bz+13*math.sin(a)*(1+.1*math.cos(2*a))) for a in np.linspace(0,2*math.pi,29)[:-1]];poly('ice',orient(P),y+.10,True,(.55,.85,.95));tube('stone',[(a,y+.08,b) for a,b in P],.32,6,(.9,.88,.8),closed=True)
    Q=grow(P,7);poly('stone',orient(Q),y+.03,True,(1.1,.98,.74))
    for i in range(9): a=i/9*6.28+.3;palm(bx+22.5*math.cos(a),bz+16.5*math.sin(a),y,rr(5,7.5),rr(0,6))
    for i in range(9): a=2.9+i*.26;sunbed(bx+22.4*math.cos(a+.2),bz+17.2*math.sin(a+.2),y,-a+1.57+rr(-.3,.3))
    # карусель
    cx,cz=x+22,z-26;lathe('wood',[(7,y),(7,y+.3),(0,y+.3)],cx,0,cz,24,(.6,.45,.35));cyl('plain',(cx,y,cz),(cx,y+5,cz),.6,.5,12,(.55,.12,.10));lathe('cloth',[(7.4,y+4.0),(7.4,y+4.6),(3,y+6.0),(0,y+7.2)],cx,0,cz,20,(.52,.14,.12));lathe('cloth',[(7.3,y+4.55),(3,y+5.9)],cx,0,cz,20,(.3,.1,.08),inv=True)
    for k in range(10):
        a=k/10*6.28;q=(cx+5.4*math.cos(a),cz+5.4*math.sin(a));cyl('goldt',(q[0],y+.3,q[1]),(q[0],y+4.2,q[1]),.045,.045,6,(.8,.58,.25));horse(q[0],y+rr(.9,1.6),q[1],-a,k);solid(q[0],q[1],.45,.45,y,y+2)
    solid(cx,cz,.6,.6,y,y+5)
    # лагерь
    for i,(a,b,r) in enumerate(((36,20,.4),(41,27,1.3),(30,30,2.0),(46,14,.1))): tent(x+a,z+b,4.6,4.6,y,RN.choice([(.30,.34,.24),(.16,.24,.34),(.5,.46,.38)]),1.8,1.3,r)
    fire(x+37,y+.02,z+13,1.2,'barrel');barrel(x+37,z+13,y)
    for i in range(14): crate(x+rr(26,50),z+rr(30,38),rr(.4,.8),rr(0,3),y)
    for i in range(8): sandbags(x+58,z-14+i*3.2 if abs(-14+i*3.2)>4 else z-20,math.pi/2,5,4,y)
    # киоски вдоль дуги
    for i in range(7): a=math.pi*(.62+i*.12);qx,qz=x-8+62*math.cos(a),z+50*math.sin(a);box('panel',qx,y,qz,7,3.4,4,ry=-a+math.pi/2,tint=tj((.55,.60,.64),.7,1.1),col=True);M=R(0,-a-math.pi/2,0);f=M@np.array([0,0,2.03]);quad('dark',*[M@np.array(v)+[qx,y,qz] for v in((-2.8,.9,2.02),(2.8,.9,2.02),(2.8,2.6,2.02),(-2.8,2.6,2.02))]);sign(['azyk','gul','phone','salon','ice','obmen','dari'][i] if ['azyk','gul','phone','salon','ice','obmen','dari'][i] in signs.RECT else'azyk',qx+f[0],y+3.0,qz+f[2],-a-math.pi/2,4.6,.7,off=.03)
    area('city')
def palm(x,z,y,h,a):
    P=[(x+.5*math.cos(a)*t*t*2,y+h*t,z+.5*math.sin(a)*t*t*2) for t in np.linspace(0,1,7)];tube('bark',P,.20,7,(.42,.32,.22),r1=.12);t=P[-1];solid(x,z,.22,.22,y,y+4)
    for k in range(9):
        b=k/9*6.28;L=rr(1.8,2.6);V=[];T=[]
        for i in range(6): u=i/5;c=np.array([t[0]+math.cos(b)*L*u*(1-.35*u),t[1]+.35*math.sin(u*2.2)-1.9*u*u,t[2]+math.sin(b)*L*u*(1-.35*u)]);s=np.array([-math.sin(b),0,math.cos(b)])*.30*math.sin(math.pi*min(1,u*.9+.12));V+=[c-s-[0,.10,0],c+[0,.05,0],c+s-[0,.10,0]]
        for i in range(5):
            for e in(0,1): q=i*3+e;T+=[(q,q+1,q+3),(q+1,q+4,q+3)]
        T=np.array(T);meshM('cloth',V,T,tint=(.30,.25,.14));meshM('cloth',V,T[:,::-1],tint=(.22,.18,.10))
def sunbed(x,z,y,r):
    M=R(0,r,0);q=M@np.array([0,0,-.75]);box('plain',x,y+.3,z,.62,.06,1.3,ry=r,tint=(.8,.8,.76));box('plain',x+q[0],y+.32,z+q[2],.62,.06,.75,ry=r,rx=.7,tint=(.8,.8,.76));[box('plain',x+(M@np.array([a,0,b]))[0],y,z+(M@np.array([a,0,b]))[2],.05,.3,.05,tint=(.6,.6,.58)) for a in(-.26,.26) for b in(-.5,.5)];solid(x,z,.35,.9,y,y+.45,r)
def horse(x,y,z,r,k):
    c=[(.78,.74,.66),(.30,.18,.12),(.62,.52,.36)][k%3];M=R(0,r,0);p=lambda a,b,d:tuple(M@np.array([a,b,d],float)+[x,y,z]);tube('plain',[p(0,.1,-.5),p(0,.06,0),p(0,.12,.42)],.22,9,c,r1=.2);tube('plain',[p(0,.2,.42),p(0,.62,.68)],.14,8,c,r1=.09);tube('plain',[p(0,.62,.62),p(0,.50,.96)],.09,7,c,r1=.055)
    for a,b,d in((-.12,-.4,.25),(.12,-.4,-.1),(-.12,.4,.3),(.12,.4,.55)): tube('plain',[p(a,0,b),p(a,-.35,b+d*.3),p(a,-.62,b+d*.1)],.055,5,c,r1=.035)
    box('plain',*p(0,.24,-.05),.3,.08,.36,ry=r,tint=(.5,.08,.06));tube('plain',[p(0,.2,-.6),p(0,.0,-.85),p(0,-.3,-.9)],.06,5,[q*.5 for q in c],r1=.02)
# ——————————————— все остальные здания ———————————————
SKIP={64013,64014,1097,64494,1101,1102,64011,64012,13407,13408,13462,1100,13797,13798,38378,1092,1093,1094,1095,63872,63961,63962,63963,63886,63887,63888,11646,1155,63913,63914,63915,63916,14574,14575,14576,14577,14578,772,12556,63917,63918,1167,1138,64006,1150}
# какие ЖК где стоят: штукатурка, пёстрый кирпич, клинкер, фиброцемент, панель, бирюзовые, травертин, кирпич; под ними свой первый этаж
KIND=[0,6,2,4,7,1,3,5];BASE={0:0,6:0,2:1,4:3,7:0,1:1,3:1,5:2}
def ground_of(n,i): return 2 if (i*5+n)%3==0 else BASE.get(n,(0,1,3)[(n+i%2)%3]) if isinstance(BASE,dict) else BASE[n] if n<len(BASE) else (0,1,3)[(n+i%2)%3]
ST_=[('fac_beige',(.70,.63,.51)),('fac_cream',(.72,.68,.60)),('fac_resd',(.68,.66,.61)),('fac_panel',(.62,.62,.60)),('fac_beige',(.64,.55,.44)),('fac_white',(.76,.76,.74)),('fac_dark',(.20,.26,.29)),('fac_cream',(.66,.60,.50))]
FIX={1091:('fac_adp',(.10,.17,.20),17),38377:('fac_dark',(.24,.29,.32),12),771:('fac_mfa',(.74,.73,.69),13),1096:('fac_cream',(.74,.72,.66),13),63880:('fac_mfa',(.74,.70,.62),26),63881:('fac_mfa',(.72,.68,.60),24),1128:('fac_cream',(.72,.66,.54),26),63912:('fac_blue',(.05,.10,.16),50),11648:('fac_white',(.80,.81,.80),40),1139:('fac_white',(.76,.76,.74),38),32328:('fac_resd',(.70,.68,.62),46),13461:('fac_dark',(.16,.24,.24),12),1363:('fac_dark',(.34,.36,.38),12)}
SHOP=['azyk','dari','obmen','phone','gul','damhana','shash','azyk']
def porches(P2,j,g,cap=(.30,.30,.30)):
    """козырьки и ступени там, где на текстуре первого этажа нарисован подъезд"""
    a,b=np.array(P2[j]),np.array(P2[(j+1)%len(P2)]);l=float(np.linalg.norm(b-a))
    if l<8 or g not in(0,1,3): return
    u=(b-a)/l;nn=np.array([-u[1],u[0]]);ry=math.atan2(nn[0],nn[1]);n=max(1,round(l/12.8));w=l/n
    for k in range(min(n,6)):
        c=a+u*(w*(k+2.3/12.8));f=c+nn*.85;box('multi' if 0 else 'steel',f[0],3.02,f[1],3.1*w/12.8,.16,1.7,ry=ry,tint=cap);box('plain',f[0],3.18,f[1],3.1*w/12.8,.09,1.7,ry=ry,tint=(.72,.73,.76))
        f=c+nn*.75;box('concrete',f[0],0,f[1],2.5*w/12.8,.16,1.5,ry=ry,tint=(.6,.6,.58));f=c+nn*.55;box('concrete',f[0],.16,f[1],2.3*w/12.8,.16,1.1,ry=ry,tint=(.6,.6,.58))
        if k%2==0: f=c+nn*1.5+u*2.0*w/12.8;box('steel',f[0],0,f[1],.08,3.05,.08,ry=ry,tint=(.4,.42,.44));f=c+nn*1.5-u*1.4*w/12.8;box('steel',f[0],0,f[1],.08,3.05,.08,ry=ry,tint=(.4,.42,.44))
def generic():
    sg=0
    for h0,h1,i,p in MD.load()['b']:
        if i in SKIP or h1-h0<3 or h0>6 and h1-h0<6: continue
        P=[(float(MD.fx(a)),float(MD.fz(b))) for a,b in p];q=np.array(P);m=q.mean(0);w=q.max(0)-q.min(0)
        if m[0]<-1500 or m[0]>760 or m[1]<-560 or m[1]>720 or min(w)<2.2 or m[1]>336 and -810<m[0]<630 and not(m[1]<368 and abs(m[0])<130): continue   # юг собирает south.py
        if abs(m[0]+698)<8 and abs(m[1])<31.5: continue
        if q[:,0].max()>-154 and q[:,0].min()<112 and q[:,1].max()>-66 and q[:,1].min()<76: continue
        if -46<m[0]<82 and 205<m[1]<330 or -232<m[0]<-78 and -112<m[1]<-30 or abs(m[0])<60 and -230<m[1]<-180: continue
        if 312<m[1]<345 and q[:,0].max()>-105 and q[:,0].min()<122: continue
        H=(h1-h0)*.72;y0=h0*.72;circ=-740<m[0]<-505 and abs(m[1])<112;k=(i*7+int(m[0]))%8;st,t=ST_[k];g=.86+(i%9)/36
        if circ: st,t,g='fac_kmg',KC,1
        elif H>52 and k<4: st,t='fac_blue',(.10,.17,.25)
        if i in FIX: st,t,H=FIX[i];g=1
        elif H<9 and min(w)>9: H=9
        gb=None
        if st in('fac_beige','fac_cream','fac_resd','fac_panel','fac_white') or st=='fac_dark' and i not in FIX and H>9: n_=KIND[k];st='fac_t%d'%n_;gb='fac_g%d'%ground_of(n_,i);t=(.68*(.94+(i%5)*.03),.68*(.95+(i%7)*.016),.68*(.94+(i%4)*.03));g=1
        t=tuple(a*g for a in t);near=W.WX0-30<m[0]<W.WX1+30 and W.WZ0-34<m[1]<W.WZ1+30 or i in FIX
        if not near: area('far');ext(st,P,y0,H+y0,t);continue
        area('city')
        P=[a for j,a in enumerate(orient(P)) if math.hypot(a[0]-orient(P)[j-1][0],a[1]-orient(P)[j-1][1])>.4]
        if len(P)<3: continue
        D=[min(.86,a*1.12+.03) for a in t]
        if y0>2: wall(st,P,y0,H+y0,t);roof(P,H+y0);continue
        wcol(P,min(H,30));lo=4.2 if H>8 else 0
        if circ: wall('fac_kmgb',P,0,5.2,KB);band(P,5.0,.5,.3,KD);wall(st,P,5.2,H,t);band(P,H-.3,.9,.7,KD);H>14 and band(P,H*.72,.4,.3,KD);roof(P,H+.62)
        else:
            if gb: D=[(.62,.55,.43),(.60,.60,.58),(.20,.17,.15),(.42,.42,.41),(.40,.40,.38),(.62,.63,.63),(.46,.38,.28),(.56,.53,.48)][int(st[-1])]
            if lo: wall(gb or 'fac_shop',P,0,lo,(t if gb else [a*.72 for a in t] if st!='fac_dark' else(.34,.34,.33)));band(P,lo-.15,.42,.35,D)
            wall(st,P,lo,H,t)
            if H>12 and st not in('fac_dark','fac_adp','fac_blue'):
                for y in([H*.55] if H<24 else[H*.4,H*.72]): band(P,y,.35,.22,D)
            band(P,H-.1,.8 if H>12 else .5,.45,D);roof(P,H+.72 if H>12 else H+.42)
            # надстройки и антенны на крыше
            if min(w)>12 and H>10:
                for _ in range(2): a=q.mean(0)+np.array([rr(-.2,.2)*w[0],rr(-.2,.2)*w[1]]);inside(P,a) and box('concrete',a[0],H+.3,a[1],rr(3,5),rr(2,3.2),rr(3,5),tint=(.5,.5,.5))
        # подъезды, вывески, доски на фасадах, выходящих к дороге
        area('cityd');P2=orient(P)
        for j in range(len(P2)):
            a,b=np.array(P2[j]),np.array(P2[(j+1)%len(P2)]);l=np.linalg.norm(b-a)
            if l<9: continue
            u=(b-a)/l;nn=np.array([-u[1],u[0]]);ry=math.atan2(nn[0],nn[1]);c=(a+b)/2+nn*7;rd=float(W.samp('dr',c[0],c[1]))
            if rd>16 or not(W.WX0<c[0]<W.WX1 and W.WZ0<c[1]<W.WZ1): continue
            if gb and lo: porches(P2,j,int(gb[-1]));continue
            for e in range(max(1,int(l/24))):
                f=a+u*(l*(e+.5)/max(1,int(l/24)));q_=lambda o,s=0:f+nn*o+u*s
                g_=q_(.05);box('dark',g_[0],.15,g_[1],1.9,2.6,.16,ry=ry);g_=q_(.7);box('concrete',g_[0],0,g_[1],3.2,.18,1.4,ry=ry,tint=(.8,.8,.8));solid(g_[0],g_[1],1.6,.7,0,.18,ry);g_=q_(.75);box('steel',g_[0],2.95,g_[1],3.0,.12,1.5,ry=ry,tint=(.32,.33,.35))
                if not circ and H>8 and l>14:
                    s_=5.2*(1 if e%2 else -1);g_=q_(.42,s_)
                    if abs(s_)+3<l/2/max(1,int(l/24))+8: sg+=1;id=SHOP[(sg*5+i)%8];id=id if id in signs.RECT else'azyk';boardb(id,g_[0],3.55,g_[1],ry,4.6,.62)
                    for v in range(3):
                        g_=q_(.12,s_+rr(-1.6,1.6));box('wood',g_[0],rr(.5,2.6),g_[1],rr(1.8,2.8),.24,.05,ry=ry,rz=rr(-.2,.2),tint=tj((.70,.62,.52),.55,1))
def inside(P,a):
    c=False;n=len(P)
    for i in range(n):
        (x0,y0),(x1,y1)=P[i-1],P[i]
        if (y0>a[1])!=(y1>a[1]) and a[0]<(x1-x0)*(a[1]-y0)/(y1-y0)+x0: c=not c
    return c
# ——— огни города: места, которые можно найти и зажечь ———
POI=[['talan',133.2,186.5],['moscow',247,150.2],['beijing',207.5,226.6],['cordon',404,3.5],['adp',4,316],['lights',-275,66],['emerald',-296,-30.5],['kmg',-676,-3],['khan',-985,16],['mfa',-4,219],['park',-2,-104],['keruen',-372,29.6]]
def pois():
    import kit
    kit.MISC['poi']=[(x,z,3.4) for _,x,z in POI]
    for i,(k,x,z) in enumerate(POI):
        y=KY if k=='khan' else float(city.h_ground(np.array(x),np.array(z)));POI[i]=[k,x,z,round(y,3)];area('cityd')
        # жаровня на треноге и мачта с красной тканью: видно издалека
        for a in(0,2.09,4.19): cyl('steel',(x+.55*math.cos(a),y,z+.55*math.sin(a)),(x+.16*math.cos(a),y+.95,z+.16*math.sin(a)),.03,.03,6,(.12,.12,.13))
        lathe('rust',[(.12,.80),(.42,.92),(.56,1.12),(.58,1.16),(.52,1.14),(.38,1.0),(0,.96)],x,y,z,16,(.42,.30,.22));solid(x,z,.42,.42,y,y+1.0)
        for q in range(6): a=rr(0,6);cyl('bark',(x-.3*math.cos(a),y+1.04+q*.02,z-.3*math.sin(a)),(x+.32*math.cos(a),y+1.16+q*.02,z+.32*math.sin(a)),.045,.04,6,(.22,.17,.13))
        mx,mz=x+1.7,z+.9;cyl('steel',(mx,y,mz),(mx,y+6.4,mz),.045,.03,6,(.35,.36,.38));solid(mx,mz,.1,.1,y,y+4)
        V=[];T=[]
        for u in range(7):
            for v in range(3): V.append((mx+u*.30,y+6.2-v*.42-.05*u*(v>0)-.03*u,mz+.16*math.sin(u*1.1+v*.5)))
        for u in range(6):
            for v in range(2): a=u*3+v;T+=[(a,a+1,a+3),(a+1,a+4,a+3)]
        T=np.array(T);meshM('cloth',V,T,tint=(.80,.34,.05));meshM('cloth',V,T[:,::-1],tint=(.68,.27,.04))
        crate(x-1.5,z+.8,.7,rr(0,2),y);barrel(x-1.3,z-.9,y,tint=(.35,.28,.22))
HAND=[(1092,9.4),(13462,40),(1100,40),(13797,40),(13798,40),(13407,20),(13408,20),(63872,40),(1102,30),(1101,30),(38378,30),(63913,16),(63914,16),(63915,16),(63916,16)]
def hand_cols():
    B={i:p for _,_,i,p in MD.load()['b']}
    for i,h in HAND: wcol([(float(MD.fx(a)),float(MD.fz(b))) for a,b in B[i]],h)
    for s in(-1,1): z0,z1=sorted((s*37.6,s*60));wcol([(136,z0),(327,z0),(327,z1),(136,z1)],30)
def build():
    import props
    pois();RN.seed(1001);talan();RN.seed(1002);moscow();RN.seed(1003);beijing();RN.seed(1004);kmg_gate();RN.seed(1005);khan_in();RN.seed(1006);generic();hand_cols();props.build();area('out')
