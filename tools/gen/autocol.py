import ctypes,numpy as np,mb,city
L=ctypes.CDLL('/home/claude/ayaz3/gen/libautocol.so')
SKIP={'sign','signe','paint','leaf','ground','emit','emitp','emitb','emitr','khan'}
AR=['out','under','cafe','pharm','stair','flat','arch','lobby','sph','lrtA','lrtB']
SEEDS=[(112.6,0,4.4),(50,0,50),(0,0,-30),(20,0,96),(62,.1,100),(72,8,106),(-57,0,70),(-65,8,106),(-75,0,95),(-57,-4.5,12),(-98,0,0),(-95,.15,-42),(-108,.15,-42),(-118.6,.15,-38),(-110,7.35,-42),(-90,1.5,47),(-116,1.5,55),(5,.9,0),(4,84,4)]
B0=None
def bnd(): return B0 or(city.X0,city.X1,city.Z0,city.Z1)
def points(sp=.09,AR=AR,top=14):
    X0,X1,Z0,Z1=bnd()
    P=[];M=[];names=[];r=np.random.default_rng(3)
    for (a,m),b in mb.A.items():
        if a not in AR or m in SKIP: continue
        V=np.concatenate(b['p']);T=np.concatenate(b['t']);A=V[T];lo=A.min(1);hi=A.max(1)
        k=(hi[:,0]>X0)&(lo[:,0]<X1)&(hi[:,2]>Z0)&(lo[:,2]<Z1)&((lo[:,1]<top)|(lo[:,1]>80))&(hi[:,1]>-5);A=A[k]
        if not len(A): continue
        e1=A[:,1]-A[:,0];e2=A[:,2]-A[:,0];ar=np.linalg.norm(np.cross(e1,e2),axis=1)/2;n=np.minimum(4000,np.ceil(ar/sp**2)+1).astype(int);i=np.repeat(np.arange(len(A)),n);u=r.random(len(i));v=r.random(len(i));f=u+v>1;u[f]=1-u[f];v[f]=1-v[f];Q=A[i,0]+e1[i]*u[:,None]+e2[i]*v[:,None];q=((Q[:,1]<top)|(Q[:,1]>80))&(Q[:,0]>X0)&(Q[:,0]<X1)&(Q[:,2]>Z0)&(Q[:,2]<Z1);Q=Q[q]
        if not len(Q): continue
        names.append((a,m));P.append(Q.astype(np.float32));M.append(np.full(len(Q),len(names)-1,np.uint8))
    return (np.concatenate(P),np.concatenate(M),names) if P else (np.zeros((0,3),np.float32),np.zeros(0,np.uint8),names)
def hmap():
    X0,X1,Z0,Z1=bnd();x=np.arange(X0-2,X1+3,1.);z=np.arange(Z0-2,Z1+3,1.);X,Z=np.meshgrid(x,z);H=city.h_ground(X,Z).astype(float)
    for a,b,c,d in city.HOLES: H[(X>a-.2)&(X<b+.2)&(Z>c-.2)&(Z<d+.2)]=-99
    return x,z,H
def find(pts=None,rad=.30):
    P,M,names=pts or points();x,z,H=hmap();C=np.array(mb.COL,float);S=np.array(SEEDS,float);cap=400000;o=np.zeros((cap,7),np.float32);fp=lambda a,t:a.ctypes.data_as(ctypes.POINTER(t));P=np.ascontiguousarray(P);H=np.ascontiguousarray(H)
    n=L.autocol(len(P),fp(P,ctypes.c_float),fp(M,ctypes.c_ubyte),len(C),fp(C,ctypes.c_double),len(x),len(z),ctypes.c_double(x[0]),ctypes.c_double(z[0]),fp(H,ctypes.c_double),len(S),fp(S,ctypes.c_double),cap,fp(o,ctypes.c_float),ctypes.c_float(rad));return o[:n],names
def clusters(o,names):
    """соседние клетки одного пола в группы"""
    fl=lambda v:int(np.floor(v*4+1e-3));d={(fl(a[0]),fl(a[1]),round(a[5]*2)):i for i,a in enumerate(o)};seen=set();G=[]
    for k in d:
        if k in seen: continue
        q=[k];seen.add(k);g=[]
        while q:
            c=q.pop();g.append(d[c])
            for dx in(-1,0,1):
                for dz in(-1,0,1):
                    for dy in(-1,0,1):
                        t=(c[0]+dx,c[1]+dz,c[2]+dy)
                        if t in d and t not in seen: seen.add(t);q.append(t)
        G.append(g)
    return sorted(G,key=lambda g:-len(g))
KEEP=[(8.4,0,1.6,.95),(12.5,0,3.5,.95)]      # проёмы, которые нельзя закрывать: x,z,полуширины
def fix(verbose=True):
    """достроить столкновения там, где видимый предмет можно пройти насквозь"""
    global B0,SEEDS
    import world as W
    for k,x,z,r,sc in kit_trees(): mb.solid(x,z,.24*min(1,sc),.24*min(1,sc),0,3.5)
    tot=pass_(points(),verbose);S0=SEEDS;nx=6;nz=2;xs=np.linspace(W.WX0,W.WX1,nx+1);zs=np.linspace(W.WZ0,W.WZ1,nz+1);r=np.random.default_rng(1)
    for i in range(nx):
        for j in range(nz):
            B0=(xs[i]-6,xs[i+1]+6,zs[j]-6,zs[j+1]+6);X=r.uniform(B0[0]+2,B0[1]-2,900);Z=r.uniform(B0[2]+2,B0[3]-2,900);k=~((X>city.X0-4)&(X<city.X1+4)&(Z>city.Z0-4)&(Z<city.Z1+4))&(W.samp('db',X,Z)>1);X=X[k];Z=Z[k];SEEDS=list(zip(X,city.h_ground(X,Z),Z))+[(-1026.,6.,3.),(-980.,6.,3.)]*(i==0)+[(p+a,8.,city.LZ-4) for p in city.ST.values() for a in(3,)]
            SEEDS=[q for q in SEEDS if B0[0]<q[0]<B0[1] and B0[2]<q[2]<B0[3]]
            if SEEDS: tot+=pass_(points(.11,['out','city','cityd','lrtA','lrtB'],12),verbose)
    B0=None;SEEDS=S0;return tot
def kit_trees():
    import kit;return kit.TREES
def pass_(pts,verbose):
    tot=0
    for it in range(3):
        if not len(pts[0]): break
        o,names=find(pts);n=0;fl=lambda v:int(np.floor(v*4+1e-3));cells={}
        for a in o:
            if a[2]-a[5]>1.15 or any(abs(a[0]-x)<hx and abs(a[1]-z)<hz and a[5]<3 for x,z,hx,hz in KEEP): continue
            y0=a[5]-.05 if a[2]-a[5]<.95 else a[2]-.05;y1=a[3]+(.6 if a[3]-a[5]>1.48 else .02);cells[(fl(a[0]),fl(a[1]),round(float(y0)*4),round(float(y1)*4+.3))]=(y0,max(y1,a[5]+.66))
        # склейка в прямоугольники
        left=set(cells)
        for k in sorted(cells):
            if k not in left: continue
            i,j,p,q=k;w=1
            while (i+w,j,p,q) in left: w+=1
            h=1
            while all((i+u,j+h,p,q) in left for u in range(w)): h+=1
            y0,y1=9e9,-9e9
            for u in range(w):
                for v in range(h): c=(i+u,j+v,p,q);left.discard(c);y0=min(y0,cells[c][0]);y1=max(y1,cells[c][1])
            mb.COL.append([(i+w/2)*.25,(j+h/2)*.25,w*.125,h*.125,0,float(y0),float(y1),0]);n+=1
        tot+=n
        if verbose: print('проход',it,'клеток',len(o),'новых столкновений',n)
        if not n: break
    return tot
if __name__=='__main__':
    import inner,time;t=time.time();city.build();inner.build();print('сборка',round(time.time()-t));pts=points();print('точек',len(pts[0]));o,names=find(pts)
    from collections import Counter
    print(Counter(names[int(a[4])] for a in o).most_common(40))
    for g in clusters(o,names)[:70]:
        q=o[g];m=Counter(names[int(a[4])] for a in q).most_common(2);print(len(g),'x',q[:,0].min().round(1),q[:,0].max().round(1),'z',q[:,1].min().round(1),q[:,1].max().round(1),'пол',np.median(q[:,5]).round(2),'выс',(q[:,2]-q[:,5]).min().round(2),(q[:,3]-q[:,5]).max().round(2),m)
