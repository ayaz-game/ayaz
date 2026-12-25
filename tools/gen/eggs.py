# Пасхалки: надписи и предметы на видных местах
from kit import *
import city
def build():
    LZ=city.LZ;A,B=city.ST['A'],city.ST['B'];area('out')
    # LRT: большая стена станции напротив прохода
    sign('e_lrt',A+16.7,2.7,LZ-9.48,math.pi,4.4);sign('e_moat',B+16.8,2.3,LZ-9.48,math.pi,3.3)
    # остановка на Сыганаке
    DS=city.DS;box('metal',30.0,.55,94.48+DS,1.9,1.75,.04,tint=(.42,.46,.50));sign('e_bus',30.0,1.72,94.51+DS,0,1.7);sign('e_bus2',30.25,1.12,94.51+DS,0,1.0,rz=.07)
    # площадь: карантинная стена
    sign('e_wind',-45.27,2.0,30,math.pi/2,6.4)
    # у кафе
    box('wood',-91.6,1.2,-36.02,4.3,1.35,.05,tint=(.42,.32,.24));sign('e_baur',-91.6,1.9,-35.98,0,4.0)
    # большой комплекс: фанерный щит у входа
    box('wood',25.4,.1,128.1+DS,4.6,2.2,.06,tint=(.95,.84,.68),col=True);sign('e_flat',25.4,1.25,128.06+DS,math.pi,4.2)
    # перед толпой на бульваре: лист фанеры на козлах
    x,z=-83.4,5.6;box('wood',x,.35,z,.06,1.45,3.0,tint=(.98,.88,.72),col=True);[cyl('wood',(x-.35,0,z+q),(x+.02,1.5,z+q),.04,.04,5,(.5,.4,.3)) for q in(-1.1,1.1)];sign('e_blink',x+.045,1.12,z,math.pi/2,2.7)
    area('under');sign('e_smile',-62.6,-4.5+1.0,8.05,0,2.8);area('out')
    # «Весна придёт»: трижды
    box('plain',79.72,1.0,75,.05,1.3,4.6,tint=(.66,.65,.62));sign('e_spring',79.68,1.65,75,-math.pi/2,4.2);sign('e_spring',B+11,3.3,LZ-9.48,math.pi,4.4);area('sph');a=2.35;sign('e_spring',2.09*math.cos(a),84+1.7,2.09*math.sin(a),math.pi/2-a,1.15);area('out')
    # имена
    r=2.6-math.pi;M=R(0,r,0);q=M@np.array([0,0,.158]);box('concrete',109.6,0,16.4,3.2,1.25,.3,ry=r,tint=(.74,.74,.72),col=True);sign('e_maks',109.6+q[0],.80,16.4+q[2],r,2.9)
    box('metal',-112.3,1.0,-35.98,2.9,1.0,.05,tint=(.50,.53,.55));sign('e_nurd',-112.3,1.5,-35.945,0,2.8)
    # растяжка над аллеей; надписи про друзей — в подземном переходе, у спуска со стороны площади
    area('under');sign('e_nurs',-46.7,-4.5+1.72,8.025,0,1.9);sign('e_moas',-44.35,-4.5+1.80,8.025,0,1.9,rz=-.03);area('out')
    x=88.6
    for z in(5.9,12.3): cyl('steel',(x,0,z),(x,5.0,z),.05,.05,7,(.30,.31,.32));solid(x,z,.1,.1,0,4)
    sign('e_prez',x,3.9,9.1,math.pi/2,5.8,two=True,rz=.012)
    # щит ARKAR: виден со старта; второй — на станции
    x,z,ry=83.2,21.5,2.12;M=R(0,ry,0);boardb('arkar',x,4.5,z,ry,6.6,d=.22,frame=(.10,.11,.12))
    for u in(-2.3,2.3): q=M@np.array([u,0,-.2]);cyl('steel',(x+q[0],0,z+q[2]),(x+q[0],6.2,z+q[2]),.11,.11,8,(.24,.25,.26));solid(x+q[0],z+q[2],.14,.14,0,6)
    boardb('arkar',A+11,2.6,LZ-9.42,math.pi,3.4,d=.06)
    # ступень метеоракеты Samgau-1, спустившаяся на парашюте
    c=np.array([56.,.62,-29.]);d=np.array([.80,.13,-.58]);d/=np.linalg.norm(d);L=5.6;a=c-d*L/2;b=c+d*L/2;W=(.80,.80,.77);BK=(.07,.08,.10)
    cyl('plain',a,b,.44,.44,22,W,caps=False);cyl('plain',a+d*.5,a+d*.8,.447,.447,22,BK,caps=False);cyl('plain',b-d*.9,b-d*.7,.447,.447,22,BK,caps=False);cyl('dark',a-d*.02,a+d*.05,.43,.43,18,(1,1,1));cyl('steel',a-d*.42,a,.34,.20,16,(.18,.17,.17),caps=False);cyl('plain',b,b+d*.35,.44,.30,22,(.12,.13,.15))
    s=np.cross(d,[0,1,0]);s/=np.linalg.norm(s);u=np.cross(s,d)
    for k in range(4):
        t=k*math.pi/2+.5;v=s*math.cos(t)+u*math.sin(t);quad('plain',a+d*.1+v*.43,a+d*1.0+v*.43,a+d*.55+v*1.05,a+d*.05+v*1.05,tint=(.62,.10,.07),two=True)
    h=(1.9,.27)
    for sg in(-1,1):
        n=s*sg;ex=np.cross(u,n);o=c+n*.452;quad('sign',o-ex*h[0]/2-u*h[1]/2,o+ex*h[0]/2-u*h[1]/2,o+ex*h[0]/2+u*h[1]/2,o-ex*h[0]/2+u*h[1]/2,uv=signs.uv('samgau'))
    solid(c[0],c[2],L/2+.2,.5,0,1.25,math.atan2(-d[2],d[0]))
    # купол парашюта, осевший на снег, и стропы
    q0=b+d*4.2;n=14;m=6;V=[];T=[]
    for i in range(m+1):
        for k in range(n): e=i/m*3.0;t=k/n*2*math.pi;x=q0[0]+e*math.cos(t)*1.15;z=q0[2]+e*math.sin(t)*.85;V.append((x,.38+.55*math.exp(-(e/1.3)**2)+.16*math.sin(t*5+i*1.7)*(e/3)+float(city.fbm(x,z,.9,2))*.35,z))
    for i in range(m):
        for k in range(n): a0=i*n+k;b0=i*n+(k+1)%n;T+=[(a0,b0,a0+n),(b0,b0+n,a0+n)]
    V=np.array(V);T=np.array(T);C=np.array([(.72,.20,.08) if (j%n)%4<2 else(.78,.76,.70) for j in range(len(V))])
    for TT in(T,T[:,::-1]): meshM('cloth',V,TT,C=C)
    for k in range(0,n,2): cyl('steel',b+d*.35,V[m*n+k],.008,.008,3,(.6,.6,.58),caps=False)
