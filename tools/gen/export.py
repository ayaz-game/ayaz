# Запись геометрии: w/<файл>.bin.json? -> один бинарник + описание
import numpy as np,json,gzip,struct
def weld(P,N,U,C,B,T,uv1=None,R=None):
    # склейка одинаковых вершин
    k=[np.round(P*200).astype(np.int32),np.round(N*60).astype(np.int32),np.round(U*400).astype(np.int32),np.round(C*120).astype(np.int32),B.astype(np.int32)]
    if uv1 is not None: k.append(np.round(uv1*8192).astype(np.int32))
    if R is not None: k.append(R[:,None].astype(np.int32))
    K=np.concatenate(k,1);v=np.ascontiguousarray(K).view(np.dtype((np.void,K.dtype.itemsize*K.shape[1]))).ravel();_,i,inv=np.unique(v,return_index=True,return_inverse=True)
    # порядок по первому появлению — лучше сжимается
    o=np.argsort(i);r=np.empty_like(o);r[o]=np.arange(len(o));i=i[o];return i,r[inv][T]
def _zz(e,w):
    b=8*w;m=1<<b;e=((e+m//2)%m)-m//2;return ((e<<1)^(e>>63)).astype({1:np.uint8,2:np.uint16,4:np.uint32}[w])
def _planes(a): return np.ascontiguousarray(a).view(np.uint8).reshape(-1,a.itemsize).T.tobytes()   # младшие байты отдельно от старших
def code(a):
    """a: каналы x n (uint8/uint16): разности соседних значений, байты по плоскостям"""
    w=a.itemsize;return b''.join(_planes(_zz(np.diff(c.astype(np.int64),prepend=0),w)) for c in np.atleast_2d(a))
def codei(T,n):
    """индексы: расстояние до наибольшей уже встреченной вершины"""
    i=T.ravel().astype(np.int64);hw=np.concatenate([[0],np.maximum.accumulate(i)[:-1]+1]);e=hw-i;w=4 if n>65535 else 2;assert e.min()>=0;return w,_planes(e.astype(np.uint32 if w==4 else np.uint16))
SIMP={'ground':(.12,.035,.0),'t_':(.55,.03,.05),'car':(.6,.012,.05)}
STEP={'far':.05,'city':.012,'cityg':.012,'cityd':.004}
class Pack:
    """несколько файлов: первый нужен для старта, остальные догружаются"""
    def __init__(s): s.f={}
    def mesh(s,area,mat,P,N,U,C,B,T,uv1=None,R=None,file='a'):
        """B: n x 7 uint8 (sky, l1 rgb, l2 rgb)"""
        B=(np.round(B/4.)*4).clip(0,255).astype(np.uint8);N=np.round(np.clip(N,-1,1)*42)/42
        st=STEP.get(area,.0025)
        # порядок вершин — по порядку треугольников
        i,T=weld(P,N,U,C,B,T,uv1,R);R=None if R is None else R[i];P=P[i];N=N[i];U=U[i];C=C[i];B=B[i];uv1=None if uv1 is None else uv1[i]
        T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
        if not len(T): return
        # земля и мелочь: лишние треугольники убираем с допуском, края кусков не трогаем
        q_=SIMP.get(mat) if area[:2] not in('t_','p_') else SIMP.get(area[:2])
        if q_ and len(T)>60:
            import meshoptimizer as mo
            ix=T.ravel().astype(np.uint32).copy();ds=np.zeros_like(ix);V=np.ascontiguousarray(P.astype(np.float32));
            k_=mo.simplify(ds,ix,V,target_index_count=int(len(ix)*q_[0])//3*3,target_error=q_[1]/float(mo.simplify_scale(V)),options=mo.SIMPLIFY_LOCK_BORDER if mat=='ground' else 0)
            T=ds[:k_].reshape(-1,3).astype(np.int64)
        v,fi=np.unique(T.ravel(),return_index=True);o=v[np.argsort(fi)];r=np.zeros(len(P),np.int64);r[o]=np.arange(len(o));T=r[T];P,N,U,C,B=P[o],N[o],U[o],C[o],B[o];uv1=None if uv1 is None else uv1[o];R=None if R is None else R[o]
        lo=P.min(0);hi=P.max(0);sc=np.maximum(hi-lo,1e-3);pl=np.minimum(65535,np.ceil(sc/st));q=np.round((P-lo)/sc*pl).astype(np.uint16);u0=U.min(0);us=np.maximum(U.max(0)-u0,1e-4);atl=mat in('sign','signe','sign2','signe2','fence2','leaf','car','furn','wire') or area[:2] in('t_','p_');ul=np.full(2,65535.) if atl else np.minimum(65535,np.ceil(us*512));uq=np.round((U-u0)/us*ul).astype(np.uint16)
        d=dict(a=area,m=mat,n=len(P),t=len(T)*3,lo=[round(float(v),4) for v in lo],sc=[float('%.7g'%(a/b)) for a,b in zip(sc,pl)],u0=[float('%.6g'%v) for v in u0],us=[float('%.7g'%(a/b)) for a,b in zip(us,ul)])
        F=s.f.setdefault(file,dict(m=[],b=[]));F['b']+=[code(q.T),code(np.round(N*42).astype(np.int8).T.copy().view(np.uint8)),code(uq.T),code(np.round(np.clip(C/1.3,0,1)*255).astype(np.uint8).T),code(B.T)]
        if uv1 is not None: d['v']=1;F['b'].append(code(np.round(np.clip(uv1,0,1)*65535).astype(np.uint16).T))
        if R is not None: d['r']=1;F['b'].append(code(R.astype(np.uint8)[None]))
        d['w'],b=codei(T,len(P));F['b'].append(b);F['m'].append(d)
    def save(s,pat):
        o={}
        for k,F in s.f.items():
            j=json.dumps(F['m'],separators=(',',':')).encode();raw=struct.pack('<I',len(j))+j+b''.join(F['b']);z=gzip.compress(raw,9,mtime=0);open(pat%k,'wb').write(z);o[k]=(len(F['m']),len(raw),len(z))
        return o
def split(P,T,cell):
    c=P[T].mean(1);k=np.floor(c[:,[0,2]]/cell).astype(int);K=k[:,0]*4096+k[:,1]
    for u in np.unique(K):
        t=T[K==u];i,inv=np.unique(t,return_inverse=True);yield i,inv.reshape(-1,3)

MULTI=['plain','paint','cloth','steel','bark','dark','roof','teal','gold','goldt','dome','khan','glass','carglass','egg']
FACS=['fac_beige','fac_panel','fac_white','fac_strip','fac_blue','fac_green','fac_nl','fac_em','fac_dark','fac_nur','fac_ktz','fac_kmg','fac_gold','fac_cop','fac_pal','fac_resd','fac_side','fac_adp','fac_mfa','fac_talan','fac_shop','fac_cream','fac_msk','fac_mskg','fac_beij','fac_kmgb']+['fac_t%d'%i for i in range(8)]+['fac_g%d'%i for i in range(4)]+['fac_exg','fac_exs','fac_exr','fac_egg']+['fac_t%d'%i for i in range(8,26)]+['fac_lz','fac_lc','fac_ns','fac_tr','fac_kg','fac_sw','fac_st','fac_lv','fac_mw','fac_gd','fac_gq','fac_gs','fac_md','fac_on','fac_rb','fac_nf']
ALIAS={'fac_beige':'fac_t0','fac_cream':'fac_t6','fac_resd':'fac_t2','fac_panel':'fac_t4','fac_white':'fac_t1','fac_strip':'fac_t5'}
def group(items):
    """items: {(area,mat):dict(P,N,U,C,T,B[,L])} -> то же с объединёнными multi / fac и каналом R (номер материала)"""
    o={};G={}
    for (a,m),d in items.items():
        m=ALIAS.get(m,m);g='multi' if m in MULTI else'fac' if m in FACS else None
        if g is None or 'L' in d or a[:2]=='t_': o[(a,m)]=d;continue
        k=(MULTI if g=='multi' else FACS).index(m);e=dict(d);e['C']=d['C']*.012 if m=='dark' else d['C'];e['R']=np.full(len(d['P']),k,np.uint8)
        if m=='khan': n=len(d['P']);e={q:np.concatenate([d[q],d[q]]) for q in('P','U','C','B')};e['N']=np.concatenate([d['N'],-d['N']]);e['T']=np.concatenate([d['T'],d['T'][:,::-1]+n]);e['R']=np.full(2*n,k,np.uint8)
        G.setdefault((a,g),[]).append(e)
    for k,L in G.items():
        off=np.cumsum([0]+[len(e['P']) for e in L[:-1]]);o[k]={q:np.concatenate([e[q] for e in L]) for q in('P','N','U','C','B','R')};o[k]['T']=np.concatenate([e['T']+f for e,f in zip(L,off)])
    return o
