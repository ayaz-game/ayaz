# Сборщик геометрии: координаты игры (x — восток, y — вверх, z — юг)
import numpy as np, math
from mapbox_earcut import triangulate_float64
A={}          # (area,mat) -> списки
COL=[]        # столкновения: x,z,hx,hz,yaw,y0,y1,flags
AREA='out'
def area(a):
    global AREA; AREA=a
UVS=dict(asphalt=.33,pave=.5,concrete=.4,conc2=.35,plaster=.35,plasterw=.4,brick=.5,metal=.6,rust=.7,wood=.6,stone=.5,tile=1.0,terrazzo=.7,granite=.8,snow=.3,panel=.42,ice=.35,carpet=.5,cloth=.8,plain=1,lime=.42,fac_gold=1,fac_dark=1)
def _b(mat):
    k=(AREA,mat)
    if k not in A: A[k]=dict(p=[],n=[],u=[],c=[],t=[],k=0)
    return A[k]
def raw(mat,P,N,UV,T,tint=(1,1,1),C=None):
    assert C is not None or len(tint)==3,(mat,tint)
    b=_b(mat);P=np.asarray(P,float).reshape(-1,3);N=np.asarray(N,float).reshape(-1,3);T=np.asarray(T,int).reshape(-1,3)
    if UV is None: UV=boxuv(P,N,UVS.get(mat,.5))
    b['p'].append(P);b['n'].append(N);b['u'].append(np.asarray(UV,float).reshape(-1,2))
    b['c'].append(np.tile(np.asarray(tint,float),(len(P),1)) if C is None else np.asarray(C,float));b['t'].append(T+b['k']);b['k']+=len(P)
def boxuv(P,N,s):
    a=np.abs(N);o=np.empty((len(P),2));my=(a[:,1]>=a[:,0])&(a[:,1]>=a[:,2]);mx=(~my)&(a[:,0]>=a[:,2]);mz=~(my|mx)
    o[my]=P[my][:,[0,2]];o[mx]=P[mx][:,[2,1]];o[mz]=P[mz][:,[0,1]];return o*s
def R(rx=0,ry=0,rz=0):
    cx,sx,cy,sy,cz,sz=math.cos(rx),math.sin(rx),math.cos(ry),math.sin(ry),math.cos(rz),math.sin(rz)
    X=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Z=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]);return Y@X@Z
def solid(x,z,hx,hz,y0,y1,yaw=0,f=0): COL.append([x,z,hx,hz,yaw,y0,y1,f])
def quad(mat,a,b,c,d,tint=(1,1,1),sub=0,uv=None,two=False):
    # a,b,c,d против часовой, если смотреть с лицевой стороны
    a,b,c,d=[np.asarray(q,float) for q in(a,b,c,d)];n=np.cross(b-a,d-a);n=n if n@n>1e-10 else np.cross(c-a,d-b);n/=np.linalg.norm(n)+1e-12
    nu=max(1,int(math.ceil(np.linalg.norm(b-a)/sub))) if sub else 1;nv=max(1,int(math.ceil(np.linalg.norm(d-a)/sub))) if sub else 1
    u=np.linspace(0,1,nu+1);v=np.linspace(0,1,nv+1);U,V=np.meshgrid(u,v);U=U.ravel()[:,None];V=V.ravel()[:,None]
    P=a*(1-U)*(1-V)+b*U*(1-V)+c*U*V+d*(1-U)*V
    i=np.arange(nu)[None,:]+np.arange(nv)[:,None]*(nu+1);i=i.ravel();T=np.concatenate([np.stack([i,i+1,i+nu+2],1),np.stack([i,i+nu+2,i+nu+1],1)])
    UV=None
    if uv is not None: q=[np.asarray(e,float) for e in uv];UV=q[0]*(1-U)*(1-V)+q[1]*U*(1-V)+q[2]*U*V+q[3]*(1-U)*V
    raw(mat,P,np.tile(n,(len(P),1)),UV,T,tint)
    if two: raw(mat,P,np.tile(-n,(len(P),1)),UV,T[:,::-1],tint)
FC={'x+':((1,-1,1),(1,-1,-1),(1,1,-1),(1,1,1)),'x-':((-1,-1,-1),(-1,-1,1),(-1,1,1),(-1,1,-1)),'z+':((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),'z-':((1,-1,-1),(-1,-1,-1),(-1,1,-1),(1,1,-1)),'y+':((-1,1,1),(1,1,1),(1,1,-1),(-1,1,-1)),'y-':((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1))}
def box(mat,x,y,z,w,h,d,ry=0,rx=0,rz=0,tint=(1,1,1),sub=0,col=False,skip='',bev=0,f=0):
    """центр x,z; y — низ (если нет наклона)"""
    M=R(rx,ry,rz);c=np.array([x,y+h/2,z]);s=np.array([w,h,d])/2
    if bev and min(w,h,d)>bev*2.2:
        for k,F in FC.items():
            if k in skip: continue
            ax='xyz'.index(k[0]);q=[]
            for v in F:
                v=np.array(v,float)*s
                for i in range(3):
                    if i!=ax: v[i]-=math.copysign(bev,v[i])
                q.append(M@v+c)
            quad(mat,*q,tint=tint,sub=sub)
        E=[]
        for ax in range(3):
            o=[i for i in range(3) if i!=ax]
            for s1 in(-1,1):
                for s2 in(-1,1):
                    P=[]
                    for e,(i,j) in((-1,o),(1,o)):
                        v=np.zeros(3);v[ax]=e*(s[ax]-bev);v[i]=s1*s[i];v[j]=s2*(s[j]-bev);w_=v.copy();w_[i]=s1*(s[i]-bev);w_[j]=s2*s[j];P.append((v,w_))
                    a,b=P[0];d_,c_=P[1][0],P[1][1];Q=[a,b,c_,d_];n=np.cross(Q[1]-Q[0],Q[3]-Q[0]);m=np.zeros(3);m[o[0]]=s1;m[o[1]]=s2
                    if n@m<0: Q=Q[::-1]
                    quad(mat,*[M@v+c for v in Q],tint=tint)
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    g=np.array([sx,sy,sz],float);P=[]
                    for i in range(3):
                        v=g*(s-bev);v[i]=g[i]*s[i];P.append(M@v+c)
                    n=np.cross(P[1]-P[0],P[2]-P[0]);T=[0,1,2]
                    if n@(M@g)<0: T=[0,2,1];n=-n
                    raw(mat,P,np.tile(n/np.linalg.norm(n),(3,1)),None,T,tint)
    else:
        for k,F in FC.items():
            if k in skip: continue
            quad(mat,*[M@(np.array(v,float)*s)+c for v in F],tint=tint,sub=sub)
    if col: solid(x,z,w/2,d/2,y,y+h,ry,f)
def lathe(mat,prof,x=0,y=0,z=0,seg=24,tint=(1,1,1),a0=0,a1=2*math.pi,flat=False,uvs=None,M=None,inv=False,vs=None):
    """prof: список (r,y)"""
    pr=np.asarray(prof,float);n=len(pr);an=np.linspace(a0,a1,seg+1)
    if flat:
        for i in range(n-1):
            for k in range(seg):
                P=[(pr[j][0]*math.cos(an[m]),pr[j][1],pr[j][0]*math.sin(an[m])) for j,m in((i,k+1),(i,k),(i+1,k),(i+1,k+1))]
                P=np.array(P);P=(P@M.T if M is not None else P)+[x,y,z]
                if np.linalg.norm(P[0]-P[1])<1e-6: P2=[P[0],P[2],P[3]]
                if np.linalg.norm(np.cross(P[1]-P[0],P[3]-P[0]))<1e-9: 
                    if np.linalg.norm(np.cross(P[2]-P[1],P[3]-P[1]))<1e-9: continue
                    nn=np.cross(P[2]-P[1],P[3]-P[1]);nn/=np.linalg.norm(nn);raw(mat,P[1:],np.tile(nn if not inv else -nn,(3,1)),None,[0,1,2] if not inv else[0,2,1],tint);continue
                quad(mat,*(P if not inv else P[::-1]),tint=tint)
        return
    d=np.gradient(pr,axis=0);nr=np.stack([d[:,1],-d[:,0]],1);nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9
    # острые изломы: дублируем кольца
    rows=[]
    for i in range(n):
        if 0<i<n-1:
            e0=pr[i]-pr[i-1];e1=pr[i+1]-pr[i];e0=e0/(np.linalg.norm(e0)+1e-9);e1=e1/(np.linalg.norm(e1)+1e-9)
            if e0@e1<.8: rows+= [(pr[i],np.array([e0[1],-e0[0]]),0),(pr[i],np.array([e1[1],-e1[0]]),1)];continue
        rows.append((pr[i],nr[i],1 if i<n-1 else 0))
    P=[];N=[];U=[];L=0;s=UVS.get(mat,.5)
    for q,(p,nv,_) in enumerate(rows):
        if q: L+=np.linalg.norm(p-rows[q-1][0])
        rr=max(p[0],.3)
        for a in an: P.append((p[0]*math.cos(a),p[1],p[0]*math.sin(a)));N.append((nv[0]*math.cos(a),nv[1],nv[0]*math.sin(a)));U.append((a*(vs or max(1,pr[:,0].max()))*s,L*s) if uvs is None else (a/(2*math.pi)*uvs[0],L*uvs[1]))
    P=np.array(P);N=np.array(N)
    if M is not None: P=P@M.T;N=N@M.T
    P=P+[x,y,z];T=[]
    for q in range(len(rows)-1):
        if np.linalg.norm(rows[q][0]-rows[q+1][0])<1e-9: continue
        for k in range(seg):
            a=q*(seg+1)+k;b=a+1;c=a+seg+1;e=c+1;T+= [(a,c,b),(b,c,e)]
    T=np.array(T)
    if inv: T=T[:,::-1];N=-N
    raw(mat,P,N,U,T,tint)
def align(d):
    d=np.asarray(d,float);d/=np.linalg.norm(d);u=np.array([0,1,0.]);v=np.cross(u,d);c=u@d
    if c<-.9999: return np.diag([1,-1,-1.])
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def cyl(mat,a,b,r0,r1=None,seg=10,tint=(1,1,1),caps=True,flat=False):
    a=np.asarray(a,float);b=np.asarray(b,float);r1=r0 if r1 is None else r1;L=np.linalg.norm(b-a);M=align(b-a)
    pr=[(r0,0),(r1,L)]
    if caps: pr=[(0,0)]+pr+[(0,L)]
    lathe(mat,pr,*a,seg=seg,tint=tint,M=M,flat=flat,vs=max(r0,.3))
def tube(mat,pts,r,seg=8,tint=(1,1,1),r1=None,closed=False):
    P=[np.asarray(p,float) for p in pts];n=len(P);V=[];N=[];U=[];L=0;s=UVS.get(mat,.5);prev=None
    for i in range(n):
        t=(P[(i+1)%n]-P[i-1]) if closed else P[min(i+1,n-1)]-P[max(i-1,0)];t/=np.linalg.norm(t)+1e-9
        if prev is None: q=np.cross(t,[0,1,0] if abs(t[1])<.9 else [1,0,0])
        else: q=prev-t*(prev@t)
        q/=np.linalg.norm(q)+1e-9;prev=q;w=np.cross(t,q)
        if i: L+=np.linalg.norm(P[i]-P[i-1])
        rr=r if r1 is None else r+(r1-r)*i/(n-1)
        for k in range(seg+1):
            a=k/seg*2*math.pi;d=q*math.cos(a)+w*math.sin(a);V.append(P[i]+d*rr);N.append(d);U.append((k/seg*max(1,round(r*6)),L*s))
    T=[]
    for i in range(n if closed else n-1):
        for k in range(seg):
            a=i*(seg+1)+k;c=((i+1)%n)*(seg+1)+k;T+=[(a,a+1,c),(a+1,c+1,c)]
    raw(mat,V,N,U,T,tint)
def poly(mat,pts,y,up=True,tint=(1,1,1)):
    p=np.asarray(pts,float);t=triangulate_float64(p,np.array([len(p)],np.uint32)).reshape(-1,3)
    P=np.stack([p[:,0],np.full(len(p),y),p[:,1]],1);a=P[t[0]];s=np.cross(a[1]-a[0],a[2]-a[0])[1]
    if (s>0)!=up: t=t[:,::-1]
    raw(mat,P,np.tile([0,1. if up else -1,0],(len(P),1)),None,t,tint)
def prism(ms,mt,pts,y0,y1,tint=(1,1,1),sub=0,tt=None):
    p=[tuple(q) for q in pts];ar=sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))
    if ar>0: p=p[::-1]
    for i in range(len(p)):
        a=p[i];b=p[(i+1)%len(p)];quad(ms,(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1]),tint=tint,sub=sub)
    if mt: poly(mt,p,y1,True,tt or tint)
def sphere(mat,x,y,z,r,seg=16,rings=10,tint=(1,1,1),sy=1,flat=False,t0=0,t1=math.pi,inv=False):
    t=np.linspace(t1,t0,rings+1);lathe(mat,[(max(0,r*math.sin(a)),r*sy*math.cos(a)) for a in t],x,y,z,seg=seg,tint=tint,flat=flat,inv=inv)
def meshM(mat,P,T,M=None,at=(0,0,0),tint=(1,1,1),UV=None,N=None,C=None):
    P=np.asarray(P,float);T=np.asarray(T,int)
    if N is None:
        fn=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);N=np.zeros_like(P)
        for k in range(3): np.add.at(N,T[:,k],fn)
        N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    if M is not None: P=P@M.T;N=N@M.T;N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    raw(mat,P+np.asarray(at,float),N,UV,T,tint,C)
# шум
_g=np.random.default_rng(7).random((256,256))
def noise(x,z,s=1.):
    x=np.asarray(x,float)*s;z=np.asarray(z,float)*s;i=np.floor(x).astype(int);j=np.floor(z).astype(int);u=x-i;v=z-j;u=u*u*(3-2*u);v=v*v*(3-2*v)
    g=lambda a,b:_g[a&255,b&255];return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
def fbm(x,z,s=1.,o=4):
    r=0;a=.5;t=0
    for k in range(o): r=r+a*noise(np.asarray(x)+k*17.3,np.asarray(z)+k*9.1,s*2**k);t+=a;a*=.5
    return r/t
