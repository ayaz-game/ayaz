"""Атлас: кожа, одежда, волосы, обувь в одной картинке; грязь, тень в складках, борода, иней. Нормали и шероховатость (синий канал) отдельно"""
import sys,os,ctypes,numpy as np,cv2
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
from rp import *
S=2048;LB=ctypes.CDLL(os.path.dirname(os.path.abspath(__file__))+'/libras.so')
TI=dict(clo=(0,0,1100,1100),head=(1100,0,560,1073),hair=(1100,1080,948,948),body=(0,1100,480,480),hand=(0,1580,1100,220),shoe=(480,1100,480,480),hat=(1664,0,384,384),scarf=(1664,388,384,384),eye=(1664,776,190,190),brow=(1858,776,190,95),lash=(1858,873,190,92),teeth=(1664,970,190,104),clo2=(0,1804,1096,244),spare=(960,1100,136,480))
HC=(.625,.17,.985,.86);HN=(0.,.80,1.,1.)   # вырезы головы и кистей в развёртке кожи (y вниз)
def ras(uv,tri,at,tid=None,W=S,H=S):
    uv=np.ascontiguousarray(uv,np.float32);tri=np.ascontiguousarray(tri,np.int32);at=np.ascontiguousarray(at,np.float32);k=at.shape[1];o=np.zeros((H,W,k),np.float32);i=np.full((H,W),-1,np.int32);t=np.zeros(len(tri),np.int32) if tid is None else np.ascontiguousarray(tid,np.int32)
    p=lambda a,T:a.ctypes.data_as(ctypes.POINTER(T));LB.ras(p(uv,ctypes.c_float),p(tri,ctypes.c_int),len(tri),p(at,ctypes.c_float),k,W,H,p(o,ctypes.c_float),p(i,ctypes.c_int),p(t,ctypes.c_int));return o,i
def tris(F):
    T=[]
    for f in F:
        for i in range(1,len(f)-1): T.append((f[0],f[i],f[i+1]))
    return np.array(T,np.int32)
def rd(p,al=False):
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if a.ndim==2: a=cv2.cvtColor(a,cv2.COLOR_GRAY2BGR)
    if a.shape[2]==3: a=np.dstack([a,np.full(a.shape[:2],255,np.uint8)])
    return a
def put(D,im,t):
    x,y,w,h=TI[t];D[y:y+h,x:x+w]=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
def crop(im,r): h,w=im.shape[:2];return im[int(r[1]*h):int(r[3]*h),int(r[0]*w):int(r[2]*w)]
def uvto(U,t,r=(0,0,1,1)):
    x,y,w,h=TI[t];u=(U[:,0]-r[0])/(r[2]-r[0]);v=((1-U[:,1])-r[1])/(r[3]-r[1]);return np.stack([x+np.clip(u,.002,.998)*w,y+np.clip(v,.002,.998)*h],1)
_n=None
def vnoise(P,f,o=4,seed=0):
    """шум в объёме, без швов на развёртке"""
    r=np.random.default_rng(seed);T=r.random((32,32,32),np.float32);A=0;a=.5;s=0
    for k in range(o):
        q=P*f;i=np.floor(q).astype(np.int32);t=(q-i).astype(np.float32);t=t*t*(3-2*t);i&=31;j=(i+1)&31;x0,y0,z0=i[...,0],i[...,1],i[...,2];x1,y1,z1=j[...,0],j[...,1],j[...,2];tx,ty,tz=t[...,0],t[...,1],t[...,2]
        c=lambda a,b,c:T[a,b,c]
        v=((c(x0,y0,z0)*(1-tx)+c(x1,y0,z0)*tx)*(1-ty)+(c(x0,y1,z0)*(1-tx)+c(x1,y1,z0)*tx)*ty)*(1-tz)+((c(x0,y0,z1)*(1-tx)+c(x1,y0,z1)*tx)*(1-ty)+(c(x0,y1,z1)*(1-tx)+c(x1,y1,z1)*tx)*ty)*tz
        A=A+a*v;s+=a;a*=.5;f*=2.03;P=P+7.7
    return A/s
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def vao(P,N,T,n=40,R=.35):
    """затенение по вершинам: лучи по полусфере"""
    import mathutils,mathutils.bvhtree as B
    bv=B.BVHTree.FromPolygons([tuple(p) for p in P],[tuple(int(i) for i in t) for t in T]);r=np.random.default_rng(1);D=r.normal(size=(n,3));D/=np.linalg.norm(D,axis=1,keepdims=True);A=np.zeros(len(P))
    for i in range(len(P)):
        m=N[i];p=mathutils.Vector(P[i]+m*.004);h=0;w=0
        for d in D:
            c=d@m
            if c<0: d=-d;c=-c
            w+=c;q=bv.ray_cast(p,mathutils.Vector(d),R)
            if q[0] is not None: h+=c*(1-q[3]/R)**.5
        A[i]=1-h/w
    return A
def normals(P,T):
    N=np.zeros_like(P);a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]];n=np.cross(b-a,c-a)
    for i in range(3): np.add.at(N,T[:,i],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
