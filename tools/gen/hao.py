import ctypes,numpy as np,mb,math,kit,city,world as W
L=ctypes.CDLL('/home/claude/ayaz3/gen/libhao.so');F=ctypes.POINTER(ctypes.c_float);fp=lambda a:a.ctypes.data_as(F)
X0,Z0,NX,NZ=-1240,-360,1880,900
r=np.random.default_rng(4);ND=44;i=np.arange(ND)+.5;ph=i*2.39996;ct=np.sqrt(1-i/ND);st=np.sqrt(i/ND);DIR=np.ascontiguousarray(np.stack([st*np.cos(ph),ct,st*np.sin(ph)],1).astype(np.float32))
_H=None
def field(src):
    global _H
    H=np.zeros((NZ,NX),np.float32);lo=np.zeros((NZ,NX),bool)
    for (a,m),d in src.items():
        if a not in('out','city','far') or not(m.startswith('fac_') or m in('panel','lime','concrete')) : continue
        A=d['P'][d['T']];mn=A[:,:,1].min(1);mx=A[:,:,1].max(1)
        for e in range(3):
            a0,b0=A[:,e][:,[0,2]],A[:,(e+1)%3][:,[0,2]];n=np.ceil(np.linalg.norm(b0-a0,axis=1)/.45).astype(int)+1;idx=np.repeat(np.arange(len(A)),n);t=(np.arange(n.sum())-np.repeat(np.cumsum(n)-n,n))/np.repeat(np.maximum(n-1,1),n);p=a0[idx]+(b0-a0)[idx]*t[:,None];ix=(p[:,0]-X0).astype(int);iz=(p[:,1]-Z0).astype(int);k=(ix>=0)&(iz>=0)&(ix<NX)&(iz<NZ);np.maximum.at(H,(iz[k],ix[k]),mx[idx][k]);lo[iz[k],ix[k]]|=mn[idx][k]<6
    H[~lo]=0;_H=np.ascontiguousarray(H);return _H
def sky(P,N,off=1.5):
    P=np.ascontiguousarray(P,np.float32);N=np.ascontiguousarray(N,np.float32);o=np.zeros(len(P),np.float32);L.hao(len(P),fp(P),fp(N),NX,NZ,ctypes.c_float(X0),ctypes.c_float(Z0),fp(_H),ND,fp(DIR),ctypes.c_float(off),fp(o));return o
def lamps(P,N):
    A=[[l[0],l[1],l[2],l[3],l[4],l[5],l[6]] for l in kit.LIGHTS if not(-150<l[0]<118 and -62<l[2]<130)];o=np.zeros((len(P),3),np.float32)
    if A: A=np.ascontiguousarray(A,np.float32);P=np.ascontiguousarray(P,np.float32);N=np.ascontiguousarray(N,np.float32);L.lights(len(P),fp(P),fp(N),len(A),fp(A),fp(o))
    return o
