"""Замёрзшие люди: усадить готовую модель и записать неподвижную сетку w/r/fzN.bin (ближняя, средняя, дальняя)"""
import sys
from export import *
RB=[-1,0,1,2,3,4,2,6,7,2,9,10,0,12,13,0,15,16];NM=['hips','spine','chest','neck','head','jaw','lu','lf','lh','ru','rf','rh','lt','ls','lft','rt','rs','rft']
HUG=dict(y=.125,hips=(-.30,0,0),spine=(.40,.04,0),chest=(.40,0,0),neck=(.30,0,0),head=(.34,.16,.08),lu=(-1.02,0,-.40),ru=(-1.06,0,.40),lf=(-.72,0,-.62),rf=(-.70,0,.66),lh=(.1,0,0),rh=(.1,0,0),lt=(-1.86,0,.10),rt=(-1.92,0,-.06),ls=(2.12,0,0),rs=(2.16,0,0),lft=(-.30,0,0),rft=(-.30,0,0))
HUG2=dict(HUG,spine=(.46,0,0),chest=(.46,-.05,0),neck=(.36,0,0),head=(.42,-.2,-.06),lu=(-1.05,0,-.30),ru=(-.98,0,.44))
LEAN=dict(y=.125,hips=(-.26,0,0),spine=(.04,0,.03),chest=(.10,.05,.04),neck=(.16,0,.10),head=(.30,-.22,.18),lu=(-.06,0,-.42),ru=(-.62,0,.34),lf=(-.22,0,0),rf=(-.95,0,.60),lh=(-.1,0,0),rh=(.1,0,0),lt=(-1.27,0,.12),rt=(-1.80,0,-.10),ls=(.10,0,0),rs=(1.22,0,0),lft=(.15,0,0),rft=(-.12,0,0))
def eul(x,y,z):
    c,s=np.cos,np.sin;return np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])
def seat(P,N,s,w,J,A):
    R=[];T=[]
    for i,p in enumerate(RB):
        r=eul(*A.get(NM[i],(0,0,0)))
        if p<0: R.append(r);T.append(np.array([J[0][0],A['y'],J[0][2]]))
        else: R.append(R[p]@r);T.append(R[p]@(J[i]-J[p])+T[p])
    R=np.array(R);T=np.array(T);Q=np.zeros_like(P,dtype=np.float64);M=np.zeros_like(Q)
    for k in range(4):
        b=s[:,k];Q+=w[:,k:k+1]*(np.einsum('vij,vj->vi',R[b],P-J[b])+T[b]);M+=w[:,k:k+1]*np.einsum('vij,vj->vi',R[b],N)
    return Q,M/np.maximum(np.linalg.norm(M,axis=1,keepdims=True),1e-9)
def packs(path,L):
    H=[];B=[]
    for n,(P,N,U,T) in L:
        A_=[];d=dict(k=n,n=len(P),t=int(T.size))
        for q,x,st in(('position',P,.0005),('uv',U,1/4096.),('normal',N,None)):
            x=np.asarray(x,np.float64)
            if st is None: l,sc=np.full(3,-1.),np.full(3,1/100.);y,b=np.round((x+1)*100).clip(0,255).astype(np.uint8),1
            else: l=x.min(0);e=np.maximum(x.max(0)-l,1e-4);n_=np.ceil(e/st);sc=e/n_;y,b=np.round((x-l)/sc).astype(np.uint16),2
            A_.append([q,x.shape[1],b,[float('%.6g'%t) for t in l],[float('%.8g'%t) for t in sc]]);B.append(code(y.T))
        d['A']=A_;d['w'],c=codei(T,len(P));B.append(c);H.append(d)
    H[0]['J']=[];j=json.dumps(H,separators=(',',':')).encode();z=gzip.compress(struct.pack('<I',len(j))+j+b''.join(B),9,mtime=0);open(path,'wb').write(z);return len(z)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
for nm,A in(('fz0',HUG),('fz1',HUG2),('fz2',LEAN)):
    if len(sys.argv)>1 and nm not in sys.argv[1:]: continue
    z=dict(np.load(D+nm+'.npz',allow_pickle=True));J=np.array(z['J'],float);L=[]
    for n in(8000,2200,650):
        P,N,U,s,w,T,_=lod(z,n);Q,M=seat(P,N,s,w,J,A);lo_=Q[:,1]<.03;Q[lo_,1]=.004+.026*np.exp((Q[lo_,1]-.03)/.05);L.append((Q,M,U,T))
    lo=min(q[0][:,1].min() for q in L)
    print(nm,'низ',round(lo,3),packs(W+nm+'.bin',[(nm+'#%d'%i,q) for i,q in enumerate(L)]),packs(W+nm+'_l.bin',[(nm+'#0',L[1]),(nm+'#1',L[1]),(nm+'#2',L[2])]),tex(nm,z),[len(q[3]) for q in L],flush=True)
    np.savez('/tmp/seat_'+nm+'.npz',P=L[0][0],T=L[0][3],U=L[0][2],N=L[0][1])
