from export import *
def packs(path,L):
    H=[];B=[]
    for n,(P,N,U,T) in L:
        _,i,inv=np.unique(T.ravel(),return_index=True,return_inverse=True);o=np.argsort(i);r=np.empty_like(o);r[o]=np.arange(len(o));vv=T.ravel()[i][o];T=r[inv.ravel()].reshape(-1,3);P,N,U=P[vv],N[vv],U[vv]
        A_=[];d=dict(k=n,n=len(P),t=int(T.size))
        for q,x,st in(('position',P,.0005),('uv',U,1/4096.),('normal',N,None)):
            x=np.asarray(x,np.float64)
            if st is None: l,sc=np.full(3,-1.),np.full(3,1/100.);y,b=np.round((x+1)*100).clip(0,255).astype(np.uint8),1
            else: l=x.min(0);e=np.maximum(x.max(0)-l,1e-4);n_=np.ceil(e/st);sc=e/n_;y,b=np.round((x-l)/sc).astype(np.uint16),2
            A_.append([q,x.shape[1],b,[float('%.6g'%t) for t in l],[float('%.8g'%t) for t in sc]]);B.append(code(y.T))
        d['A']=A_;d['w'],c=codei(T,len(P));B.append(c);H.append(d)
    H[0]['J']=[];j=json.dumps(H,separators=(',',':')).encode();z=gzip.compress(struct.pack('<I',len(j))+j+b''.join(B),9,mtime=0);open(path,'wb').write(z);return len(z)
