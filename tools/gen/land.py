"""Здания по фото от 24 декабря: мятные башни, ворота круглой площади, высотка-«сталинка», лазурные дома, министерство с забором, дорожная эстакада.
Координаты сразу на карте города"""
from kit import *
import texts,city
from skyline import ext,rect,loft,ringp,orient
from town import wall,roof,band,wcol,face,grow
# ——— мятные башни: три чуть повёрнутые мятные башни с тонкими белыми поясами на общем стилобате ———
def lights():
    MINT=(.66,.86,.82);BW=(.80,.87,.86);c=(-276.,43.);P=lambda k:rect(c[0],c[1],64*k,76*k)
    ext('fac_ns',P(1),0,9.4,MINT,rt=(.45,.45,.46));ext('plain',P(1.012),9.4,10.2,BW,'plain',(.42,.42,.43));ext('plain',P(1.01),4.4,5.0,BW,None)
    for z in(13,43,71): box('dark',c[0]+32.2,0,z,.5,4,11,tint=(.02,.03,.03));box('plain',c[0]+33.2,4.4,z,3.4,.35,13,tint=BW)
    tube('steel',[(c[0]+33,0,39),(c[0]+33,15,43),(c[0]+33,0,47)],.35,5,(.55,.52,.20))
    # ограждение кровли стилобата и световой фонарь двора
    ext('fac_lc',rect(c[0]+14,c[1],9,16),10.2,14.2,(.5,.66,.64),rt=(.3,.42,.42))
    for x,z,h,a0,w in((-262.5,17.5,124,-.02,22.5),(-291,43,152,-.10,22.5),(-262.5,69,114,.04,22.5)):
        tw=.19;n=30;f=lambda u:tw*(u*.35+.65*u*u*(3-2*u));S=lambda u:1-.045*math.sin(math.pi*u)
        Rg=[ringp(x,z,w*S(i/n),w*S(i/n),a0+f(i/n),lambda p,q,y=10+(h-10)*i/n:y) for i in range(n+1)];loft('fac_ns',Rg,MINT,None)
        a=a0+tw;T=ringp(x,z,w+.35,w+.35,a,lambda p,q:h);T1=[(p[0],h+1.5,p[2]) for p in T];loft('plain',[T,T1],BW,None)
        I0=ringp(x,z,w-.6,w-.6,a,lambda p,q:h+.1);I1=[(p[0],h+1.5,p[2]) for p in I0]
        for i in range(4): j=(i+1)%4;q=[I0[i],I0[j],I1[j],I1[i]];nn=np.cross(np.array(q[1])-q[0],np.array(q[3])-q[0]);m=np.array([x,h,z])-np.mean(q,0);quad('plain',*(q if nn@m>0 else[q[1],q[0],q[3],q[2]]),tint=(.6,.62,.62));q=[T1[i],T1[j],I1[j],I1[i]];nn=np.cross(np.array(q[1])-q[0],np.array(q[3])-q[0]);quad('plain',*(q if nn[1]>0 else[q[1],q[0],q[3],q[2]]),tint=BW)
        poly('roof',orient([(p[0],p[2]) for p in I0]),h+.1,True,(.40,.40,.41));M=R(0,a,0)
        for u,v,ww,dd,hh in((-3,2,9,6,3.4),(5,-4,4,4,2.4),(-6,-6,3,3,1.6)): q=M@np.array([u,0,v]);box('concrete',x+q[0],h,z+q[2],ww,hh,dd,ry=a,tint=(.62,.58,.50))
        for k in range(3): q=M@np.array([rr(-6,6),0,rr(-6,6)]);cyl('steel',(x+q[0],h,z+q[2]),(x+q[0],h+rr(6,9),z+q[2]),.10,.05,3,(.25,.25,.25))
        # юбка у подножия
        loft('fac_ns',[ringp(x,z,w*1.30,w*1.30,a0,lambda p,q:10.2),ringp(x,z,w*1.02,w*1.02,a0,lambda p,q:13.6)],MINT,None)
# ——— круглая площадь: дом с аркой, широкая лестница и каскад замёрзших фонтанов ———
SX,SZ=-681.,12.
KS=(.70,.66,.585);KD=(.80,.77,.70);KB=(.36,.28,.23);GR=(.40,.34,.30)
def gate():
    area('city');X,Z0=SX,SZ;dx=8.5;hw=9.;T=3.0
    def blk(s,a0,a1,y0,y1,d,m='fac_st',t=KS,rf=True):
        z0,z1=sorted((Z0+s*a0,Z0+s*a1));P=[(X-d,z0),(X+d,z0),(X+d,z1),(X-d,z1)];wall(m,P,y0,y1,t,7);rf and roof(P,y1);return P
    for s in(-1,1):
        # пилон арки с шаром
        P=blk(s,hw,hw+3,0,37,dx+.9,'plain',KD);band(P,36.4,1.0,.5,KD);band(P,20,.7,.35,KD);band(P,7.6,.6,.3,KD);sphere('plain',X+dx-.4,39.2,Z0+s*(hw+1.5),1.25,14,10,tint=KD);sphere('plain',X-dx+.4,39.2,Z0+s*(hw+1.5),1.25,14,10,tint=KD)
        for f in(-1,1): box('plain',X+f*(dx-.4),37.3,Z0+s*(hw+1.5),1.9,.8,1.9,tint=KD);box('fac_kg',X+f*(dx+.92),9,Z0+s*(hw+1.5),.08,10,1.3,tint=(.42,.37,.32))
        # башенка у арки: ступени, фонарь, шпиль
        P=blk(s,hw+3,hw+11,8,50,dx);wcol(P,46);band(P,36.6,.8,.5,KD);band(P,49.6,1.2,.9,KD);P=blk(s,hw+3.8,hw+10.2,50.8,57,dx-1.6);band(P,56.6,1.0,.7,KD)
        P=blk(s,hw+4.8,hw+9.2,57.6,62.5,dx-4.4);band(P,62.2,.9,.6,KD);c=Z0+s*(hw+7);P=blk(s,hw+5.9,hw+8.1,63,65.6,1.3,'plain',KD);band(P,65.5,.4,.35,KD);cyl('steel',(X,65.9,c),(X,77,c),.30,.05,6,(.8,.8,.78))
        for f in(-1,1):
            for q in(hw+3.5,hw+10.5): box('plain',X+f*(dx+.25),8,Z0+s*q,.6,41.6,1.0,tint=KD)
            for k in(0,1): box('fac_kg',X+f*(dx+.1),11,Z0+s*(hw+5.6+k*2.8),.25,24,1.7,tint=(.42,.37,.32))
        # широкий корпус: три высоких витража между пилястрами, сверху два этажа и карниз
        P=blk(s,hw+11,hw+25,8,46,dx);wcol(P,46);band(P,36.6,.8,.5,KD);band(P,45.6,1.3,.95,KD);P=blk(s,hw+12.5,hw+22,46.9,50.5,dx-2);band(P,50.2,.8,.5,KD)
        for f in(-1,1):
            for k in range(3): c=Z0+s*(hw+13.4+k*4.6);box('fac_kg',X+f*(dx+.18),11,c,.40,24.6,3.1,tint=(.42,.37,.32));box('plain',X+f*(dx+.30),35.4,c,.6,.8,3.6,tint=KD)
            for k in range(4): box('plain',X+f*(dx+.40),8,Z0+s*(hw+11.1+k*4.6),.8,28.6,1.0,tint=KD)
        # гранитный низ с тёмными проёмами
        P=blk(s,hw+3,hw+25,0,8,dx+.35,'fac_kmgb',KB,False);band(P,7.5,.9,.5,KD)
    # перемычка: ряд окон, карниз, широкая пологая арка с кессонами
    P=[(X-dx,Z0-hw),(X+dx,Z0-hw),(X+dx,Z0+hw),(X-dx,Z0+hw)];wall('plain',P,27,30,KD,7);wall('fac_st',P,30,36.4,KS,7);band(P,36.2,1.2,.5,KD);band(P,29.4,.6,.3,KD);roof(P,37.3);n=18;ys,b_=20.4,5.4
    for f in(-1,1):
        for k in range(7): box('plain',X+f*(dx+.2),30,Z0-7.8+k*2.6,.5,6.2,.5,tint=KD)
    e=lambda t,g=0:(Z0+(hw-g)*math.cos(t),ys+(b_-g)*math.sin(t))
    for i in range(n):
        t0,t1=math.pi*i/n,math.pi*(i+1)/n;(za,ya),(zb,yb)=e(t0),e(t1);nn=(0,-math.sin((t0+t1)/2),-math.cos((t0+t1)/2))
        for f in(-1,1): face('plain',[(X+f*dx,ya,za),(X+f*dx,27.05,za),(X+f*dx,27.05,zb),(X+f*dx,yb,zb)],KD,None,(f,0,0))
        face('plain',[(X-dx,ya,za),(X+dx,ya,za),(X+dx,yb,zb),(X-dx,yb,zb)],[q*.80 for q in KD],None,nn)
        if i%2==0 and 0<i<n-1:
            (za,ya),(zb,yb)=e(t0+.03,.06),e(t1-.0+math.pi/n*.55,.06)
            for k in range(5): x0=X-dx+1.0+k*3.1;face('plain',[(x0,ya,za),(x0+2.4,ya,za),(x0+2.4,yb,zb),(x0,yb,zb)],(.20,.18,.155),None,nn)
    # терраса под аркой
    def slab(x0,x1,a,y): box('granite',(x0+x1)/2,0,Z0,x1-x0,y,2*a,tint=GR,skip='y-');solid((x0+x1)/2,Z0,(x1-x0)/2,a,0,y)
    slab(X-10.2,X+9.4,hw,T);slab(X+9.4,X+12,22,T)
    N=20;st=.62
    for i in range(N):
        y=T*(1-(i+1)/(N+1));xx=X+12+st*(i+.5);box('granite',xx,0,Z0,st,y,14.6,tint=tj((.46,.40,.36),.92,1.06),skip='y-');solid(xx,Z0,st/2,7.3,0,y)
        xx=X-10.2-st*(i+.5);box('granite',xx,0,Z0,st,y,2*hw,tint=tj((.46,.40,.36),.92,1.06),skip='y-');solid(xx,Z0,st/2,hw,0,y)
    xe=X+12+N*st
    # перила: блестящие трубы на стойках
    for a in(-7.1,-2.6,2.6,7.1):
        for h in(.55,.95): tube('steel',[(X+11.4,T+h,Z0+a),(X+12,T+h,Z0+a),(xe,h,Z0+a),(xe+.6,h,Z0+a)],.035,5,(.72,.74,.76))
        for i in range(0,N+1,4): y=T*(1-i/N);cyl('steel',(X+12+i*st,y-.1,Z0+a),(X+12+i*st,y+.95,Z0+a),.03,.03,5,(.72,.74,.76),caps=False)
        if abs(a)>5: solid(X+12+N*st/2,Z0+a,N*st/2,.12,0,T+.9)
    # каскад по обе стороны: чаши одна ниже другой, вода встала льдом
    for s in(-1,1):
        zc=Z0+s*14.6;L=N*st/5
        for k in range(5):
            y=T-.25-k*.55;xx=X+12+L*(k+.5);box('granite',xx,0,zc,L,y,14.2,tint=(.33,.28,.25),skip='y-');solid(xx,zc,L/2,7.1,0,y+.25)
            box('granite',xx+L/2-.18,y,zc,.36,.28,14.2,tint=(.42,.36,.32));quad('ice',(xx-L/2,y+.12,zc+7),(xx+L/2-.3,y+.12,zc+7),(xx+L/2-.3,y+.12,zc-7),(xx-L/2,y+.12,zc-7),tint=(.62,.86,.95))
            for q in range(16): z=zc-6.8+q*.9+rr(-.2,.2);cyl('ice',(xx+L/2+.05,y+.24,z),(xx+L/2+.08,y+.24-rr(.25,.52),z),.09,.015,5,(.75,.95,1.0),caps=False)
        for a in(7.45,21.75): box('granite',X+12+N*st/2,0,Z0+s*a,N*st+.6,.9,.5,tint=GR)
        # сухие форсунки в один ряд
        for q in range(9): z=Z0+s*(8.6+q*1.5);cyl('steel',(X+12.3,T-.15,z),(X+12.3,T+.35,z),.05,.04,6,(.5,.5,.52))
        for x,z in((X+12.6,Z0+s*22.4),(xe,Z0+s*22.4)): box('granite',x,0,z,1.1,4.0 if x<xe-1 else 1.6,1.1,tint=GR,col=True)
    # аллея: плиты, каменные лавки со спинками, голые деревья, фонари
    x1=X+58
    quad('pave',(xe,.05,Z0+8.2),(x1,.05,Z0+8.2),(x1,.05,Z0-8.2),(xe,.05,Z0-8.2),tint=(.95,.92,.90),sub=8)
    for s in(-1,1):
        for k in range(5):
            x=xe+4+k*5.4;z=Z0+s*9.1
            if x>x1-2: continue
            for e_ in(-1.15,1.15): box('granite',x+e_,0,z,.38,.85,.75,tint=(.28,.25,.24));cyl('granite',(x+e_-.19,.85,z),(x+e_+.19,.85,z),.36,.36,12,(.28,.25,.24))
            box('wood',x,.42,z,2.0,.10,.6,tint=(.42,.30,.22));box('wood',x,.62,z+s*.32,2.0,.42,.07,tint=(.42,.30,.22));solid(x,z,1.3,.42,0,.9)
        for k in range(4): bare(xe+6.6+k*6.6,Z0+s*(11.6+(k%2)*.8),rr(.9,1.15))
        for k in range(2): x=xe+3+k*15;z=Z0+s*7.6;cyl('steel',(x,0,z),(x,4.4,z),.09,.06,7,(.16,.17,.17));sphere('plain',x,4.6,z,.26,10,7,tint=(.7,.7,.66));solid(x,z,.12,.12,0,4)
    # баррикада в проёме: пройти можно сбоку
    area('cityd')
    for z in(-5.2,-2.7,-.2): jersey(X+3,Z0+z,math.pi/2+rr(-.12,.12),T)
    sandbags(X+1.4,Z0-4,math.pi/2,5,4,T);boardb('stopz',X+3.4,T+2.1,Z0-2.7,math.pi/2,2.2);coil(X+3,Z0-7.4,X+3,Z0+1.2,T+.8,.8);fire(X-2.4,T+.02,Z0-6,1.0,'barrel');barrel(X-2.4,Z0-6,T)
    girl(-637.5,30.5);area('city')
def bare(x,z,s=1.):
    """подстриженное голое дерево"""
    cyl('bark',(x,0,z),(x,1.7*s,z),.13*s,.10*s,7,(.30,.25,.21));solid(x,z,.2,.2,0,2)
    for k in range(9):
        a=k/9*6.283+rr(-.2,.2);e=rr(.5,1.15);p=np.array([x,1.6*s,z]);q=p+np.array([math.cos(a)*1.1*e,1.0+rr(0,.8),math.sin(a)*1.1*e])*s;cyl('bark',tuple(p),tuple(q),.055*s,.03*s,4,(.28,.23,.20),caps=False)
        for _ in range(4): r=q+np.array([math.cos(a+rr(-1,1))*rr(.3,.8),rr(.3,1.0),math.sin(a+rr(-1,1))*rr(.3,.8)])*s;cyl('bark',tuple(q),tuple(r),.028*s,.008*s,3,(.30,.25,.22),caps=False)
def girl(gx,gz):
    BR=(.16,.17,.15);yy=0;box('granite',gx,yy-.2,gz,2.2,1.1,2.2,tint=(.75,.72,.68),col=True);y=yy+.9;P=lambda a,b,c:(gx+a,y+b,gz+c)
    for s in(-1,1): tube('steel',[P(s*.11,0,.02),P(s*.12,.45,.05),P(s*.10,.9,0)],.085,8,BR,r1=.12);sphere('steel',*P(s*.11,.05,-.1),.10,8,5,tint=BR,sy=.6)
    lathe('steel',[(.30,.55),(.26,.8),(.19,1.0),(.15,1.12),(.20,1.35),(.17,1.5),(.07,1.56),(.06,1.66)],*P(0,0,0),14,BR);sphere('steel',*P(0,1.80,-.02),.155,14,10,tint=BR,sy=1.2)
    tube('steel',[P(-.17,1.44,0),P(-.42,1.42,-.10),P(-.72,1.72,-.18)],.055,8,BR,r1=.035);[tube('steel',[P(-.72,1.72,-.18),P(-.80+k*.03,1.86+.02*k,-.22+k*.02)],.013,4,BR) for k in range(4)]
    tube('steel',[P(.17,1.44,0),P(.34,1.16,.05),P(.30,.9,-.12)],.055,8,BR,r1=.04)
    for k in range(9): a=(k-4)*.13;tube('steel',[P(.05,1.90,.02+a*.3),P(.28,1.92+.02*k%2,.10+a*.5),P(.58,1.80+a*.12,.16+a*.8),P(.86,1.84+a*.2,.20+a)],.05,5,BR,r1=.012)
# ——— высотка в духе московских: уступы, пинакли, ротонда со шпилем ———
TC=(-731.,-541.);TA=math.radians(28.2)
def triumf():
    area('city');BRK=(.56,.38,.215);CR=(.76,.67,.53);ca,sa=math.cos(TA),math.sin(TA);W=lambda u,v:(TC[0]+u*ca-v*sa,TC[1]+u*sa+v*ca);ry=-TA
    def rc(u,v,w,d): return [W(u+a*w/2,v+b*d/2) for a,b in((-1,1),(1,1),(1,-1),(-1,-1))]
    def bx(m,u,v,w,d,y0,h,t): x,z=W(u,v);box(m,x,y0,z,w,h,d,ry=ry,tint=t,skip='y-')
    def tw(u,v,w,d,y0,y1,crown=1,pin=1):
        """корпус: кирпич с кремовыми пилястрами, светлая корона из двух этажей, пинакли"""
        P=rc(u,v,w,d);yc=y1-7.4 if crown else y1;ext('fac_tr',P,y0,yc,BRK,None if crown else 'roof')
        if crown: ext('plain',rc(u,v,w+.7,d+.7),yc-.5,yc+.2,CR,'plain',CR);ext('fac_tr',rc(u,v,w+.3,d+.3),yc+.2,y1,CR)
        ext('plain',rc(u,v,w+1.1,d+1.1),y1-.3,y1+.7,CR,'plain',(.5,.48,.45))
        for L,D_,ax in((w,d,0),(d,w,1)):
            n=max(2,int(round(L/3.6)));
            for sg in(-1,1):
                for k in range(n+1):
                    q=-L/2+L*k/n;o=sg*(D_/2+.18);uu,vv=(u+q,v+o) if ax==0 else(u+o,v+q);wide=k in(0,n);bx('plain',uu,vv,.95 if wide or ax else .55,.95 if wide or not ax else .55,y0,y1-y0,CR)
                    if pin and k<n+(ax==0): x,z=W(uu,vv);box('plain',x,y1+.6,z,.75,1.5,.75,ry=ry,tint=CR,skip='y-');cyl('plain',(x,y1+2.1,z),(x,y1+4.4,z),.36,.04,5,CR,caps=False)
        for y in np.arange(y0+16,yc-6,19): ext('plain',rc(u,v,w+.5,d+.5),y,y+.5,CR,None)
    # цоколь
    for u,v,w,d in((0,0,64,17),(0,0,20,50)): ext('fac_kmgb',rc(u,v,w,d),0,7.5,(.50,.42,.33),rt=(.45,.44,.42));ext('plain',rc(u,v,w+.9,d+.9),7.1,8.0,CR,'plain',(.5,.48,.45))
    tw(0,0,45,12,8,66,0,0);tw(0,0,13,37,8,58,0,0)
    for s in(-1,1):
        tw(s*22.5,0,9.5,13.5,8,86);tw(s*31,0,9,15.5,8,58);tw(0,s*21,16.5,10.5,8,68)
    # главная башня
    tw(0,0,21,21,8,82,0,1);tw(0,0,17.5,17.5,82,98,0,1);tw(0,0,14,14,98,110,0,1);tw(0,0,10.5,10.5,110,118,1,1);x,z=W(0,0)
    for s in(-1,1): bx('plain',0,s*10.8,4.6,.8,8,90,CR);bx('fac_kg',0,s*11.25,3.0,.2,12,84,(.36,.30,.24));bx('plain',s*10.8,0,.8,4.6,8,90,CR);bx('fac_kg',s*11.25,0,.2,3.0,12,84,(.36,.30,.24))
    lathe('fac_kg',[(4.7,118),(4.7,124)],x,0,z,20,(.60,.50,.36));lathe('plain',[(5.5,124),(5.5,125.2),(4.2,125.6),(3.2,125.7)],x,0,z,20,CR);lathe('plain',[(5.4,117.6),(5.4,118.6),(4.8,118.7)],x,0,z,20,CR)
    for k in range(10): a=k/10*6.283;cyl('plain',(x+5.1*math.cos(a),118.6,z+5.1*math.sin(a)),(x+5.1*math.cos(a),124,z+5.1*math.sin(a)),.3,.3,6,CR,caps=False)
    lathe('fac_lc',[(3.0,125.7),(1.9,132),(1.0,138)],x,0,z,10,(.70,.72,.70),flat=True)
    for k in range(5): a=k/5*6.283;cyl('plain',(x+3.1*math.cos(a),125.6,z+3.1*math.sin(a)),(x+1.05*math.cos(a),138,z+1.05*math.sin(a)),.16,.12,4,(.78,.76,.70),caps=False)
    cyl('steel',(x,137.5,z),(x,147,z),.7,.05,6,(.72,.70,.62))
    # подъезды и следы зимы
    for s in(-1,1): u=s*8.7 if False else 0;a,b=W(0,s*25.4);box('dark',a,.1,b,4.2,3.6,.4,ry=ry);a,b=W(0,s*26.4);box('plain',a,3.9,b,7,.5,3,ry=ry,tint=CR)
    for u,v in((-30,11),(18,-11),(9,27)): x,z=W(u,v);snowp(x,z)
def snowp(x,z): lathe('snow',[(3.2,0),(2.4,.5),(1.2,.95),(0,1.1)],x,0,z,12,(.62,.62,.61))
# ——— лазурные дома: белые пилоны, выпуклое синее остекление, бирюзовые ленты, золотые рамы наверху ———
LAZ={1820,1824,1836,1837,1844,1878,1881,1882,1883,2244,2245,2246,2510,2511,3889,5057,6131,6153,7056,7073,7878}
AZ=(.76,.78,.79);AG=(.60,.43,.13)
def azur(b,P,h,ok,own):
    top=h-(6.4 if h>30 else 4.)
    for q in range(len(P)):
        a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=float(np.linalg.norm(c-a))
        if l<6: continue
        u=(c-a)/l;n=np.array([-u[1],u[0]]);ry=math.atan2(n[0],n[1]);M=max(1,round(l/9.8));w=l/M
        for m in range(M):
            f=a+u*w*(m+.5)
            if not ok(f): continue
            area('n');at=lambda s,o:f+u*s+n*o;s0,s1=-w*.40,w*.13;G=6;pts=[at(s0+(s1-s0)*k/G,.12+1.15*math.sin(math.pi*k/G)) for k in range(G+1)];U=0
            for k in range(G):
                p,r=pts[k],pts[k+1];d=float(np.linalg.norm(r-p));quad('fac_lz',(p[0],4.7,p[1]),(r[0],4.7,r[1]),(r[0],top,r[1]),(p[0],top,p[1]),tint=(.34,.50,.74),uv=[(U,4.7),(U+d,4.7),(U+d,top),(U,top)]);U+=d
            c0=at((s0+s1)/2,0)
            for y,up in((top,1),(4.7,-1)):
                for k in range(G): p,r=pts[k],pts[k+1];tr=[(c0[0],y,c0[1]),(p[0],y,p[1]),(r[0],y,r[1])];nn=np.cross(np.array(tr[1])-tr[0],np.array(tr[2])-tr[0]);tr=tr if nn[1]*up>0 else tr[::-1];raw('plain',tr,np.tile([0,float(up),0],(3,1)),None,[0,1,2],AZ)
            p,r=at(w*.20,.14),at(w*.36,.14);quad('fac_lc',(p[0],4.7,p[1]),(r[0],4.7,r[1]),(r[0],top+2,r[1]),(p[0],top+2,p[1]),tint=(.42,.70,.74),uv=[(0,4.7),(w*.16,4.7),(w*.16,top+2),(0,top+2)])
            area('d')
            if h>30:
                # рама с узором
                y0,y1=top+.5,h-.6;W_=(s1-s0);bar=lambda s,y,ww,hh,o=.55,d=.5:(lambda e:box('goldt',e[0],y,e[1],ww,hh,d,ry=ry,tint=AG,skip='z-'))(at(s,o))
                for y in(y0,y1-.45): bar((s0+s1)/2,y,W_+.4,.45)
                for s in(s0,(s0+s1)/2,s1): bar(s,y0,.42,y1-y0)
                for s in(s0,s1): bar(s,top-5.5,.36,6,.75)
                for k in(0,1): s=s0+W_*(.25+.5*k);bar(s,y0+1.2,W_*.24,.34);bar(s,(y0+y1)/2,W_*.24,.34);bar(s-W_*.1,y0+1.2,.30,(y1-y0)*.5);bar(s+W_*.1,(y0+y1)/2,.30,(y1-y0)*.34)
def rentad(P,ok):
    """объявление на первом этаже"""
    q=max(range(len(P)),key=lambda k:math.dist(P[k],P[(k+1)%len(P)])*(1 if (np.array(P[(k+1)%len(P)])-P[k])[0]>0 else .3));a,c=np.array(P[q],float),np.array(P[(q+1)%len(P)],float);l=np.linalg.norm(c-a);u=(c-a)/l;n=np.array([-u[1],u[0]]);ry=math.atan2(n[0],n[1]);f=a+u*l*.31+n*.5
    if not ok(f): return
    area('d');box('plain',f[0],1.0,f[1],3.5,2.1,.10,ry=ry,tint=(.80,.76,.62));g=f+n*.06
    for s,y,z,t in(('СДАЮ ПОСУТОЧНО',2.68,.36,(.45,.04,.03)),('ТЕПЛО. ВОДА. БЕЗ МУТАНТОВ',2.18,.205,(.05,.05,.06)),('ТӘУЛІКТІК ПӘТЕР. ЖЫЛЫ',1.80,.215,(.05,.05,.06)),('СТУЧАТЬ ТРИ РАЗА, НЕ РЫЧАТЬ',1.40,.17,(.05,.20,.42))): texts.put(s,g[0],y,g[1],ry,z,.012,'plain',t)
# ——— белый с синим: этажи-ленты и террасы наверху ———
SWP={7701,7702,7069};SWT=(.80,.82,.84)
# ——— дорожная эстакада над круглой площадью ———
from shapely.geometry import LineString,Point
# линия, круг без опор (x,z,r), ширина половины
BRS=[(LineString([(-638.2,-122),(-635.2,-104),(-631.6,-91),(-603.4,96),(-600.4,113)]),(-597,4,8),6.7),
     (LineString([(176,303.0),(200,302.2),(240,300.8),(290,299.8),(350,299.4),(400,299.8),(424,300.2)]),(290,300,13),7.0)]      # улица вдоль ЛРТ над проспектом
BY=5.6;BR0,BR1=6.,62.
def bry(s,BRL):
    L=BRL.length;d=min(s-BR0,L-BR0-s);t=np.clip(d/(BR1-BR0),0,1);return float(BY*(t*t*(3-2*t)*.35+.65*t))
def bpt(s,BRL):
    p=np.array(BRL.interpolate(s).coords[0]);t=np.array(BRL.interpolate(min(BRL.length,s+2)).coords[0])-np.array(BRL.interpolate(max(0,s-2)).coords[0]);t/=np.linalg.norm(t);return p,t,np.array([-t[1],t[0]])
def bridge(ok,far=False):
    return sum((bridge_(ok,far,*q) for q in BRS),[])
def bridge_(ok,far,BRL,CI,BW2):
    """полотно, парапеты, разметка, опоры; возвращает машины на мосту"""
    PR=[];st=12. if far else 3.;n=int(round((BRL.length-2*BR0)/st));CO=(.74,.74,.73);DK=lambda *c:tuple(v/.012 for v in c)
    for i in range(n):
        s0,s1=BR0+(BRL.length-2*BR0)*i/n,BR0+(BRL.length-2*BR0)*(i+1)/n;(p0,t0,n0),(p1,t1,n1)=bpt(s0,BRL),bpt(s1,BRL);m=(p0+p1)/2
        if not ok(m): continue
        y0,y1=bry(s0,BRL)+.03,bry(s1,BRL)+.03;v=lambda k,o,dy:(*(p0+n0*o if k==0 else p1+n1*o),y0+dy if k==0 else y1+dy);V=lambda k,o,dy:(lambda e:(e[0],e[2],e[1]))(v(k,o,dy))
        def q(m_,A,B,C,D_,t,out):
            nn=np.cross(np.array(B)-A,np.array(D_)-A);quad(m_,*((A,B,C,D_) if nn@np.array(out,float)>0 else(B,A,D_,C)),tint=t)
        w=BW2;q('asphalt',V(0,-w,0),V(0,w,0),V(1,w,0),V(1,-w,0),(.8,.8,.8),(0,1,0));lowp=min(y0,y1)<2.4
        for sg in(-1,1):
            o3=(n0[0]*sg,0,n0[1]*sg)
            if lowp: A,B=p0+n0*sg*(w+.3),p1+n1*sg*(w+.3);q('concrete',(A[0],-.2,A[1]),(B[0],-.2,B[1]),V(1,sg*(w+.3),.9),V(0,sg*(w+.3),.9),CO,o3)
            else: q('concrete',V(0,sg*(w+.3),-.75),V(1,sg*(w+.3),-.75),V(1,sg*(w+.3),.9),V(0,sg*(w+.3),.9),CO,o3)
            q('concrete',V(0,sg*w,0),V(1,sg*w,0),V(1,sg*w,.9),V(0,sg*w,.9),CO,(-o3[0],0,-o3[2]));q('concrete',V(0,sg*w,.9),V(1,sg*w,.9),V(1,sg*(w+.3),.9),V(0,sg*(w+.3),.9),CO,(0,1,0))
        if not lowp: q('concrete',V(0,-w-.3,-.75),V(1,-w-.3,-.75),V(1,w+.3,-.75),V(0,w+.3,-.75),(.55,.55,.55),(0,-1,0))
        if far: continue
        for o in(-.27,.10): q('dark',V(0,o,.02),V(1,o,.02),V(1,o+.17,.02),V(0,o+.17,.02),DK(.60,.36,.05),(0,1,0))
        if i%2==0:
            for o in(-w*.5,w*.5): q('dark',V(0,o-.09,.02),V(1,o-.09,.02),V(1,o+.09,.02),V(0,o+.09,.02),DK(.62,.62,.60),(0,1,0))
        ry=math.atan2(-t0[1],t0[0]);l=float(np.linalg.norm(p1-p0))
        for sg in(-1,1): c=m+n0*sg*(w+.15);tube('steel',[(lambda e:(e[0],e[1],e[2]))(V(0,sg*(w+.15),1.25)),V(1,sg*(w+.15),1.25)],.05,5,(.62,.64,.66));e=V(0,sg*(w+.15),.9);cyl('steel',e,(e[0],e[1]+.36,e[2]),.04,.04,4,(.62,.64,.66),caps=False);solid(c[0],c[1],l/2+.05,.2,0 if lowp else min(y0,y1)-.75,max(y0,y1)+1.2,ry)
        y=(y0+y1)/2;solid(m[0],m[1],l/2+.08,w,0 if lowp else y-.8,y,ry)
        # опоры
        if not lowp and int(s0/19)!=int(s1/19) and math.hypot(m[0]-CI[0],m[1]-CI[1])>CI[2]:
            for sg in(-1,1): c=m+n0*sg*3.6;cyl('concrete',(c[0],-.2,c[1]),(c[0],y-1.5,c[1]),.62,.62,12,CO,caps=False);solid(c[0],c[1],.6,.6,0,y-1)
            box('concrete',m[0],y-1.6,m[1],1.5,.9,11.4,ry=ry,tint=CO)
        # брошенные машины и фонари
        h=random.Random(i*31+7)
        if i%2==0 and h.random()<.42 and 6<i<n-6:
            o=h.choice((-1,1))*(w*h.choice((.27,.72)));c=m+n0*o;a=math.atan2(t0[0],t0[1])+(math.pi if o>0 else 0)+h.uniform(-.15,.15);k=h.choice(('car0','car1','car2','car3','car0'));PR.append([k,float(c[0]),float(c[1]),a,1,y,*((1,1,1) if k=='car3' else h.choice(((.80,.80,.82),(.10,.11,.13),(.42,.43,.45),(.50,.12,.10),(.10,.14,.28))))])
        if i%7==3:
            for sg in(-1,1): c=V(0,sg*(w+.15),.9);cyl('steel',c,(c[0],c[1]+7.2,c[2]),.10,.06,6,(.40,.42,.44));d=(c[0]-n0[0]*sg*1.6,c[1]+7.5,c[2]-n0[1]*sg*1.6);cyl('steel',(c[0],c[1]+7.2,c[2]),d,.05,.04,5,(.40,.42,.44));box('steel',d[0],d[1]-.08,d[2],.3,.12,.7,ry=math.atan2(n0[0],n0[1]),tint=(.5,.52,.54))
    return PR
# ——— министерство обороны: забор, посты, разбитый корпус, брошенная техника. Без надписей и гербов ———
FX0,FX1,FZ0,FZ1=-56.,49.,150.,247.
def truck(x,z,ry,burnt=False,y=0):
    """армейский грузовик: кабина, капот, кузов с дугами"""
    M=R(0,ry,0);g=(.40,.44,.30) if not burnt else(.16,.12,.10);m='rust';B=lambda a,b,c,w,h,d,t=g,mm=m:(lambda p:box(mm,p[0],y+b,p[2],w,h,d,ry=ry,tint=t))(M@np.array([a,0,c])+[x,0,z])
    B(0,.75,-.2,.9,.25,7.4,(.10,.10,.10));B(0,1.0,2.9,2.0,.95,1.5);B(0,1.0,1.55,2.3,1.75,1.4);B(0,1.95,2.27,1.9,.62,.05,(.02,.025,.03),'dark')
    for s in(-1,1): B(s*1.16,1.95,1.6,.04,.6,.9,(.02,.025,.03),'dark');B(s*.8,1.35,3.67,.28,.28,.06,(.7,.7,.66),'plain');B(s*1.2,1.15,-1.9,.08,.65,4.6)
    B(0,1.05,-1.9,2.4,.12,4.6);B(0,1.15,.42,2.4,.65,.08);B(0,1.15,-4.2,2.4,.65,.08);B(0,.85,3.75,2.3,.28,.16,(.14,.14,.14))
    for k in range(4):
        c=.2-k*1.42;P=[M@np.array([1.18*math.cos(t),1.75+1.35*math.sin(t)**.8 if math.sin(t)>0 else 1.75,c-0.])+[x,y,z] for t in np.linspace(0,math.pi,9)];tube('steel',[tuple(p) for p in P],.035,4,(.2,.2,.18))
    if not burnt:      # рваный тент на части дуг
        for t0,t1 in zip(np.linspace(0,math.pi,9),np.linspace(0,math.pi,9)[1:]):
            e=lambda t,c:M@np.array([1.21*math.cos(t),1.77+1.36*max(0,math.sin(t))**.8,c])+[x,y,z];q=[e(t0,.2),e(t1,.2),e(t1,-2.64),e(t0,-2.64)];quad('cloth',*q,tint=(.24,.27,.18),two=True)
    for a in(-1.05,1.05):
        for c in(2.75,-1.6,-3.1): p=M@np.array([a,0,c])+[x,0,z];lathe('plain',[(0,-.16),(.34,-.16),(.52,-.12),(.52,.12),(.34,.16),(0,.16)],p[0],y+.52,p[2],14,(.035,.035,.037),M=M@R(0,0,math.pi/2))
    solid(x,z,1.25,3.8,y,y+2.6,ry)
def tank(x,z,ry,tr=.5,burnt=True,y=0):
    M=R(0,ry,0);g=(.34,.38,.26) if not burnt else(.17,.13,.11);m='rust';p=lambda a,b,c:M@np.array([a,b,c],float)+[x,y,z]
    def hull(pr,w,t):
        c=np.mean([q[1] for q in pr])
        for i in range(len(pr)):
            a,b=pr[i],pr[(i+1)%len(pr)];q=[p(-w,a[1],a[0]),p(w,a[1],a[0]),p(w,b[1],b[0]),p(-w,b[1],b[0])];nn=np.cross(q[1]-q[0],q[3]-q[0]);q=q if nn@(sum(q)/4-p(0,c,0))>0 else q[::-1];quad(m,*q,tint=t)
        for s in(-1,1):
            P=[p(s*w,b,a) for a,b in pr];T=[(0,i,i+1) for i in range(1,len(pr)-1)];nn=np.cross(P[1]-P[0],P[2]-P[0]);T=T if nn@(M@np.array([s,0,0.]))>0 else[t_[::-1] for t_ in T];raw(m,P,np.tile(M@np.array([s,0,0.]),(len(P),1)),None,T,t)
    hull([(-3.2,.6),(-3.3,1.15),(-2.9,1.45),(2.2,1.45),(3.3,1.0),(2.9,.55)],1.05,g)
    for s in(-1,1):       # гусеницы и катки
        pr=[(-3.2,.45),(-3.35,.85),(-3.0,1.15),(3.0,1.15),(3.35,.85),(2.9,.25),(2.4,.02),(-2.6,.02)]
        for i in range(len(pr)):
            a,b=pr[i],pr[(i+1)%len(pr)];q=[p(s*1.1,a[1],a[0]),p(s*1.65,a[1],a[0]),p(s*1.65,b[1],b[0]),p(s*1.1,b[1],b[0])];nn=np.cross(q[1]-q[0],q[3]-q[0]);q=q if nn@(sum(q)/4-p(s*1.38,.6,0))>0 else q[::-1];quad('plain',*q,tint=(.055,.05,.05))
        for k in range(6): c=p(s*1.55,.42,-2.3+k*.92);lathe('rust',[(0,-.12),(.36,-.12),(.40,0),(.36,.12),(0,.12)],*c,12,(.20,.18,.15),M=M@R(0,0,math.pi/2))
        c=p(s*1.38,1.18,0);box('rust',*c,.62,.08,6.2,ry=ry,tint=g)
    a=ry+tr;M2=R(0,a,0);c=p(0,1.45,-.2);lathe('rust',[(1.25,0),(1.30,.25),(.95,.62),(.4,.74),(0,.76)],*c,16,g);e=M2@np.array([0,0,1.]);cyl('rust',tuple(c+np.array([0,.35,0])+e*1.0),tuple(c+np.array([0,.22 if burnt else .5,0])+e*5.2),.10,.085,10,(.14,.13,.12));lathe('rust',[(.34,0),(.34,.22),(0,.24)],c[0]+.4*math.cos(a),c[1]+.62,c[2],10,g)
    solid(x,z,1.7,3.4,y,y+2.1,ry)
def booth(x,z,ry):
    """будка поста"""
    M=R(0,ry,0);box('panel',x,.15,z,2.6,2.5,2.2,ry=ry,tint=(.62,.64,.60),col=True);box('concrete',x,0,z,3.0,.18,2.6,ry=ry,tint=(.6,.6,.6));box('metal',x,2.65,z,3.2,.16,2.8,ry=ry,tint=(.20,.26,.20))
    for a,b,w,d in((0,1.12,1.8,.04),(1.32,0,.04,1.4),(-1.32,0,.04,1.4)): p=M@np.array([a,0,b]);box('dark',x+p[0],1.15,z+p[2],w,1.0,d,ry=ry)
def fence(x0,z0,x1,z1,gap=()):
    """каменные столбы и кованые прутья; часть пролётов повалена"""
    L=math.hypot(x1-x0,z1-z0);u=np.array([(x1-x0)/L,(z1-z0)/L]);ry=math.atan2(-u[1],u[0]);n=max(1,round(L/5));d=L/n;ST=(.62,.59,.54);IR=(.06,.065,.07)
    for i in range(n+1):
        s=i*d;x,z=x0+u[0]*s,z0+u[1]*s
        if any(a+.3<s<b-.3 for a,b in gap): continue
        box('granite',x,0,z,.62,2.55,.62,ry=ry,tint=ST);box('granite',x,2.55,z,.80,.16,.80,ry=ry,tint=ST);solid(x,z,.33,.33,0,2.6)
    for i in range(n):
        a,b=i*d,(i+1)*d;m=(a+b)/2
        if any(g<m<h for g,h in gap): continue
        c=(x0+u[0]*m,z0+u[1]*m);h=RN.random();fell=h<.13;N=np.array([-u[1],u[0]])*(1 if h<.07 else -1);w=d-.62;box('granite',c[0],0,c[1],w,.45,.42,ry=ry,tint=ST);solid(c[0],c[1],w/2,.22,0,.5 if fell else 2.3,ry)
        th=0 if not fell else rr(.9,1.35);P=lambda s,y:(lambda y_:(c[0]+u[0]*s+N[0]*y_*math.sin(th),.45+y_*math.cos(th),c[1]+u[1]*s+N[1]*y_*math.sin(th)))(y-.45)
        for y in(.62,2.02): tube('steel',[P(-w/2,y),P(w/2,y)],.035,4,IR)
        k=int(w/.34)
        for e in range(k+1):
            if h>.9 and RN.random()<.45: continue
            s=-w/2+w*e/k;cyl('steel',P(s,.45),P(s,2.28),.022,.010,3,IR,caps=False)
def prop(k,x,z,ry=0,s=1,y=0,c=(1,1,1)):
    import props
    kit.PROPS.append([k,x,z,ry,s,y,*c])
    if k in props.EXT: a,b,h=props.EXT[k];solid(x,z,a*s,b*s,y,y+h*s,ry)
import kit
def modyard():
    area('city');cx=-4.
    G=lambda c,w=8:(c-w/2,c+w/2)
    fence(FX0,FZ0,FX1,FZ0,(G(cx-FX0,11),G(83,6)));fence(FX0,FZ1,FX1,FZ1,(G(cx-FX0,11),));fence(FX0,FZ0,FX0,FZ1,(G(30,9),G(85,9)));fence(FX1,FZ0,FX1,FZ1,(G(30,9),G(85,9)))
    # проходные: будка, шлагбаум, бетонные блоки змейкой, мешки, рогатки
    for x,z,a in((cx,FZ0,0.),(cx,FZ1,math.pi),(FX0,FZ0+30,math.pi/2),(FX1,FZ0+30,-math.pi/2),(FX0,FZ0+85,math.pi/2),(FX1,FZ0+85,-math.pi/2)):
        M=R(0,a,0);q=lambda u,v:(x+(M@np.array([u,0,v]))[0],z+(M@np.array([u,0,v]))[2]);big=abs(x-cx)<1;w=5.5 if big else 4.5
        e=q(-w-1.9,2.2);booth(*e,a+math.pi)
        for s in(-1,1): e=q(s*w,0);box('concrete',e[0],0,e[1],.9,3.0,.9,ry=a,tint=(.66,.64,.60),col=True)
        e=q(-w+.7,1.0);box('steel',e[0],0,e[1],.3,1.1,.3,ry=a,tint=(.7,.1,.07));t=rr(.5,1.1)
        for k in range(6): p0=q(-w+.7+k*1.1*math.cos(t),1.0);p1=q(-w+.7+(k+1)*1.1*math.cos(t),1.0);cyl('plain',(p0[0],1.05+k*1.1*math.sin(t),p0[1]),(p1[0],1.05+(k+1)*1.1*math.sin(t),p1[1]),.06,.06,6,(.62,.05,.04) if k%2 else(.76,.76,.74),caps=False)
        for u,v in((-2.4,-4.2),(.4,-4.6),(2.8,-8.4),(5.0,-8.0)): e=q(u,v);jersey(*e,a+rr(-.15,.15))
        for u,v in((w+2.4,-1.4),(-w-2.6,-2.0)): e=q(u,v);sandbags(*e,a+rr(-.1,.1),5,4)
        e=q(w+.5,-4.);prop('hedgp',*e,rr(0,3));e=q(-w-.8,-5.);prop('hedgp',*e,rr(0,3))
        e0,e1=q(-w-8,-1.4),q(-w-3.6,-1.4);coil(*e0,*e1,0,.9)
    # техника во дворе: всё брошено, многое сгорело
    for x,z,r in((-22,166,.5),(17,170,-2.2),(-43,205,.1),(38,196,2.9),(-30,238,1.9)): city.btr(x,z,r)
    tank(26,160,2.5,.7);tank(-46,163,.9,-.4,False);tank(20,240,-1.2,.2)
    for x,z,r,b in((-36,172,1.4,False),(40,168,.15,True),(41,212,3.05,False),(-47,190,.05,False),(-47,221,-.1,True),(3,239,1.7,False)): truck(x,z,r,b)
    for k,x,z,r in(('tentA',-14,238,.2),('tentA',36,238,1.7),('cratep',-16,160,.4),('cratep',12,162,1.4),('cratep',-40,232,.2),('barrelp',-20,161,0),('barrelp',33,230,0),('rub',30,188,.5),('rub',35,204,1.9),('rub',27,232,.6),('rub',-37,193,2.6),('tyrep',9,158,.3),('tyrep',-34,236,1.),('cont',-49,238,1.57),('hedgp',-12,184,.8),('hedgp',6,186,2.),('hedgp',-30,186,1.4)): prop(k,x,z,r)
    # воронки: кольцо вывернутой земли
    for x,z,r in((-24,178,3.2),(14,178,2.4),(33,178,3.6),(-34,233,2.6)): lathe('concrete',[(r*1.5,0),(r*1.12,.42),(r*.92,.5),(r*.72,.18),(r*.3,.03),(0,.02)],x,0,z,18,(.16,.13,.11))
    ruin(27.,211.)
def ruin(x,z):
    """обрушенный угол: зубья стен, плиты, арматура, гора обломков"""
    C=(.62,.60,.55)
    for i in range(46):
        a=rr(0,6.28);d=rr(0,1)**.6;px,pz=x+math.cos(a)*d*9.5,z+math.sin(a)*d*14;h=(1-d)*3.4;s=rr(.5,2.4);box('concrete',px,h*rr(.5,1)-.2,pz,s,rr(.18,.5),rr(.5,1.7),rx=rr(-.5,.5),ry=rr(0,3),rz=rr(-.5,.5),tint=tj(C,.45,1.0))
    lathe('concrete',[(10.5,0),(8,1.1),(4.5,2.6),(1.5,3.3),(0,3.5)],x,0,z,16,(.30,.28,.26));solid(x,z,6.5,9,0,1.8)
    for i in range(16): px,pz=x+rr(-6,6),z+rr(-9,9);cyl('steel',(px,rr(.5,2),pz),(px+rr(-1,1),rr(2.4,4.6),pz+rr(-1,1)),.025,.02,3,(.25,.13,.08),caps=False)
    for px,pz in((x-3,z+6),(x+2,z-7)): fire(px,1.6,pz,1.2,'wreck')
