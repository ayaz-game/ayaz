"""Упрощение в Blender и запись: w/r/имя.bin (компьютер: 3 сетки), w/r/имя_l.bin (телефон: 2 сетки), картинки webp"""
import sys,os,json,gzip,struct,numpy as np,bpy,cv2,mathutils
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),'/home/claude/ayaz3/gen']
import importlib.util;_s=importlib.util.spec_from_file_location('gexp','/home/claude/ayaz3/gen/export.py');gexp=importlib.util.module_from_spec(_s);_s.loader.exec_module(gexp);code,codei=gexp.code,gexp.codei
D='/home/claude/ayaz3/build/rp/';W='/home/claude/ayaz3/site/w/r/';os.makedirs(W,exist_ok=True)
def lod(z,n):
    """собрать с общими вершинами, упростить с защитой лица, вернуть расклеенные массивы"""
    P,T,U,Wt,K,al,N=z['P'],z['T'],z['U'],z['W'],z['K'],z['al'],z['N'];kn=z['kn'];pv=np.zeros(len(P),int);pv[T.ravel()]=np.repeat(K,3)
    key=np.column_stack([np.round(P*2e4).astype(np.int64),pv]);_,f,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();Q=P[f];TT=inv[T];ok=(TT[:,0]!=TT[:,1])&(TT[:,1]!=TT[:,2])&(TT[:,0]!=TT[:,2]);TT=TT[ok];uvl=U[T[ok]];KK=K[ok];H=P[:,1].max();hy=z['J'][4][1]
    groups=[('hard',np.isin(kn[KK],['eye','brow','lash','teeth'])),('hair',kn[KK]=='hair'),('rest',~np.isin(kn[KK],['eye','brow','lash','teeth','hair']))]
    tot=len(TT);out=[];nr=sum(m.sum() for g,m in groups if g=='rest');nh=groups[1][1].sum();nf=groups[0][1].sum()
    want=dict(hard=min(1.,n*.10/max(nf,1)),hair=min(1.,n*.22/max(nh,1)));left=n-sum(want[g]*m.sum() for g,m in groups if g in want);want['rest']=min(1.,left/max(nr,1))
    for g,m in groups:
        if not m.any(): continue
        t=TT[m];u=uvl[m];k=KK[m];ix,ti=np.unique(t.ravel(),return_inverse=True);ti=ti.reshape(-1,3);me=bpy.data.meshes.new('m');me.from_pydata(Q[ix].tolist(),[],ti.tolist());l=me.uv_layers.new(name='U');l.data.foreach_set('uv',u.reshape(-1).astype(np.float32));me.polygons.foreach_set('material_index',k.astype(np.int32))
        for i in range(len(kn)): me.materials.append(None)
        o=bpy.data.objects.new('m',me);bpy.context.scene.collection.objects.link(o);w=Wt[f][ix]
        for b in range(18):
            vg=o.vertex_groups.new(name=str(b));s=np.where(w[:,b]>.003)[0]
            for i in s: vg.add([int(i)],float(w[i,b]),'REPLACE')
        if want[g]<.985:
            if g=='rest':
                vg=o.vertex_groups.new(name='prot');y=Q[ix][:,1];zf=Q[ix][:,2];pr=np.clip((y-(hy-.02))/.05,0,1)*np.clip((zf-z['J'][4][2]-.02)/.05,0,1)
                for i in range(len(ix)): vg.add([i],float(1-.80*pr[i]),'REPLACE')
            d=o.modifiers.new('d','DECIMATE');d.ratio=float(want[g]);d.use_collapse_triangulate=True
            if g=='rest': d.vertex_group='prot';d.vertex_group_factor=1.
        dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);q=e.to_mesh();q.calc_loop_triangles();nv=len(q.vertices);p=np.zeros(nv*3,np.float32);q.vertices.foreach_get('co',p);p=p.reshape(-1,3);lt=np.zeros(len(q.loop_triangles)*3,np.int32);q.loop_triangles.foreach_get('loops',lt);vt=np.zeros_like(lt);q.loop_triangles.foreach_get('vertices',vt);uu=np.zeros(len(q.loops)*2,np.float32);q.uv_layers[0].data.foreach_get('uv',uu);uu=uu.reshape(-1,2);w2=np.zeros((nv,18),np.float32)
        for v in q.vertices:
            for x in v.groups:
                if x.group<18: w2[v.index,x.group]=x.weight
        mi=np.zeros(len(q.loop_triangles),np.int32);q.loop_triangles.foreach_get('material_index',mi);out.append((p[vt],uu[lt],w2[vt],np.repeat(mi,3)));e.to_mesh_clear();bpy.data.objects.remove(o);bpy.data.meshes.remove(me)
    P2=np.concatenate([a[0] for a in out]);U2=np.concatenate([a[1] for a in out]);W2=np.concatenate([a[2] for a in out]);M2=np.concatenate([a[3] for a in out]);G2=np.where(kn[M2]=='eye',.45,0.)
    if 'dc' in z: c_,f_=z['dc'];d_=P2-c_;a_=d_@f_;G2=np.maximum(G2,np.exp(-(np.linalg.norm(d_-a_[:,None]*f_,axis=1)/.055)**2)*.55*np.char.startswith(kn[M2].astype(str),'skin'))
    # нормали берём с подробной модели
    bv=mathutils.bvhtree.BVHTree.FromPolygons(P.tolist(),T.tolist());c={};N2=np.zeros_like(P2)
    for i,p in enumerate(P2):
        k=(round(float(p[0]),5),round(float(p[1]),5),round(float(p[2]),5))
        if k not in c:
            q=bv.find_nearest(mathutils.Vector(p));t=T[q[2]];d=np.linalg.norm(P[t]-np.array(q[0]),axis=1)+1e-5;m=(N[t]/d[:,None]).sum(0);c[k]=m/np.linalg.norm(m)
        N2[i]=c[k]
    # четыре сильнейшие кости
    s=np.argsort(-W2,axis=1)[:,:4];w=np.take_along_axis(W2,s,1);w/=np.maximum(w.sum(1,keepdims=True),1e-6)
    k=np.column_stack([np.round(P2*1e5),np.round(U2*16384)]).astype(np.int64);_,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);o=np.argsort(i);r=np.empty_like(o);r[o]=np.arange(len(o));i=i[o];return P2[i],N2[i],U2[i],s[i],w[i],r[inv.ravel()].reshape(-1,3),(G2[i] if z.get('mon') is not None else None)
def pack(path,L,J,meta={}):
    H=[];B=[]
    for n,(P,N,U,s,w,T,G) in L:
        A_=[];d=dict(k=n,n=len(P),t=int(T.size))
        for q,x,st in(('position',P,.00025),('uv',U,1/4096.),('normal',N,None),('skinIndex',s,'i'),('skinWeight',w,1/63.),*((('glow',G[:,None],1/63.),) if G is not None else ())):
            x=np.asarray(x,np.float64)
            if st=='i': l,sc,y,b=np.zeros(4),np.ones(4),x.astype(np.uint8),1
            elif st is None: l,sc=np.full(3,-1.),np.full(3,1/100.);y,b=np.round((x+1)*100).clip(0,255).astype(np.uint8),1
            elif q in('skinWeight','glow'): l,sc=np.zeros(x.shape[1]),np.full(x.shape[1],st);y,b=np.round(x/st).clip(0,255).astype(np.uint8),1
            else: l=x.min(0);e=np.maximum(x.max(0)-l,1e-4);n_=np.ceil(e/st);sc=e/n_;y,b=np.round((x-l)/sc).astype(np.uint16),2
            A_.append([q,x.shape[1],b,[float('%.6g'%t) for t in l],[float('%.8g'%t) for t in sc]]);B.append(code(y.T))
        d['A']=A_;d['w'],c=codei(T,len(P));B.append(c);H.append(d)
    H[0]['J']=[[round(float(v),4) for v in j] for j in J];H[0].update(meta);j=json.dumps(H,separators=(',',':')).encode();z=gzip.compress(struct.pack('<I',len(j))+j+b''.join(B),9,mtime=0);open(path,'wb').write(z);return len(z)
def tex(nm,s_):
    c=cv2.imread(D+nm+'_c.png',cv2.IMREAD_UNCHANGED);n=cv2.imread(D+nm+'_n.png');r=[]
    for sz,q,suf in((2048,84,''),(1024,82,'_l')):
        a=c if sz==2048 else cv2.resize(c,(sz,sz),interpolation=cv2.INTER_AREA);p=W+nm+'_c'+suf+'.webp';cv2.imwrite(p,a,[cv2.IMWRITE_WEBP_QUALITY,q]);r.append(os.path.getsize(p))
    p=W+nm+'_n.webp';cv2.imwrite(p,cv2.resize(n,(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,86]);r.append(os.path.getsize(p));return r
if __name__=='__main__':
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    for nm in sys.argv[1:]:
        z=dict(np.load(D+nm+'.npz',allow_pickle=True));L=[(nm+'#%d'%i,lod(z,n)) for i,n in enumerate((13000,5200,1700))];a=pack(W+nm+'.bin',L,z['J']);b=pack(W+nm+'_l.bin',[(nm+'#0',L[1][1]),(nm+'#1',L[2][1])],z['J']);print(nm,[len(x[1][5]) for x in L],a,b,tex(nm,z),flush=True)
