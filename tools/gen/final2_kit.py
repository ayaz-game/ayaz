import numpy as np
cat=np.concatenate
FACN=lambda m:m[:4]=='fac_'
def mv(o,c0,c1,s=(1,1,1),sel=None,col=True,y=0.,drop=('ground','leaf')):
    """перенос куска: центр c0 -> c1, масштаб s"""
    s=np.array(s,float);g={}
    for (a,m),d in o['g'].items():
        if m in drop: continue
        P,N,U,C,T=[d[k] for k in'pnuct'];k=np.ones(len(T),bool)
        if sel: q=P[T].mean(1);k=sel(q[:,0],q[:,2],q[:,1])
        if not k.any(): continue
        i,j=np.unique(T[k],return_inverse=True);p=(P[i]-[c0[0],0,c0[1]])*s+[c1[0],y,c1[1]];n=N[i]/s;n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;u=U[i].copy()
        if FACN(m): u=u*[(s[0]+s[2])/2,s[1]]
        e=dict(P=p,N=n,U=u,C=C[i],T=j.reshape(-1,3));kk=('city' if a in('out','city') else a,m)
        if kk in g: f=g[kk];L=len(f['P']);g[kk]={q:cat([f[q],e[q]+(L if q=='T' else 0)]) for q in f}
        else: g[kk]=e
    f=lambda x,z:((x-c0[0])*s[0]+c1[0],(z-c0[1])*s[2]+c1[1]);ok=lambda x,z:sel is None or bool(np.atleast_1d(sel(np.array([x]),np.array([z]),np.array([1.])))[0])
    r=dict(g=g,col=[[*f(c[0],c[1]),c[2]*s[0],c[3]*s[2],c[4],c[5]*s[1]+y,c[6]*s[1]+y,*c[7:]] for c in o['col'] if col and ok(c[0],c[1])],fires=[[*(lambda q:(q[0],v[1]+y,q[1]))(f(v[0],v[2])),*v[3:]] for v in o['fires'] if ok(v[0],v[2])],glow=[[*(lambda q:(q[0],v[1]*s[1]+y,q[1]))(f(v[0],v[2])),*v[3:]] for v in o['glow'] if ok(v[0],v[2])],lights=[[*(lambda q:(q[0],v[1]*s[1]+y,q[1]))(f(v[0],v[2])),*v[3:]] for v in o['lights'] if ok(v[0],v[2])],props=[[k,*f(x,z),r_,sc,yy+y,*cc] for k,x,z,r_,sc,yy,*cc in o['props'] if ok(x,z)]);return r
