"""Модели людей и монстров считаются один раз здесь, а не на телефоне игрока: w/cr_l.bin (телефон), w/cr_h.bin (компьютер)"""
import sys,json,base64,struct,gzip,numpy as np;sys.path[:0]=['/home/claude/ayaz3/test','/home/claude/ayaz3/gen']
import h;h.R='/home/claude/ayaz3'
from export import code,codei
open(h.R+'/site/_cr.html','w').write('<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.module.js"}}</script><script type="module">import * as C from "./js/creatures.js";window.go=k=>{C.setCoarse(k===-2?1:Math.abs(k));for(const n in C.Geo)delete C.Geo[n];for(const _ of k===-2?C.buildMen():k<0?C.buildExtra():C.buildCreatures());const o={},f=(n,g)=>{const a={};for(const q in g.attributes){const t=g.attributes[q],b=new Uint8Array(new Float32Array(t.array).buffer);let s="";for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode(...b.subarray(i,i+8192));a[q]=[t.itemSize,btoa(s)]}a.index=Array.from(g.index.array);o[n]=a};for(const n in C.Geo){const g=C.Geo[n];Array.isArray(g)?g.forEach((q,i)=>f(n+"#"+i,q)):f(n,g)}return o};fetch("_heads.json").then(r=>r.json()).then(j=>{Object.assign(C.HD,j);window.ok=1}).catch(e=>console.error(e))</script>')
import shutil;shutil.copy('/home/claude/ayaz3/gen/heads.json',h.R+'/site/_heads.json')
p,b,pg=h.start('_cr.html',400,300);pg.on('pageerror',lambda e:print('ERR',str(e)[:500]));pg.reload()
pg.wait_for_function('window.ok',timeout=90000,polling=300)
LV=dict(color=63,glow=63,skinWeight=31)
Q=dict(position=(2,None),uv=(2,None),normal=(1,-1),color=(1,0),glow=(1,0),skinIndex=(1,'i'),skinWeight=(1,0))
for nm,k in(("l",1.35),("h",1.),("x",-1.),("p",-2.)):
    if len(sys.argv)>1 and nm not in sys.argv[1:]: continue
    O=pg.evaluate('k=>go(k)',k);J=[];B=[]
    for n,a in O.items():
        T=np.array(a.pop('index')).reshape(-1,3);A={q:np.frombuffer(base64.b64decode(v[1]),np.float32).reshape(-1,v[0]) for q,v in a.items()};N=len(A['position'])
        v,fi=np.unique(T.ravel(),return_index=True);o=v[np.argsort(fi)];r=np.zeros(N,np.int64);r[o]=np.arange(len(o));T=r[T];d=dict(k=n,n=len(o),t=T.size,A=[])
        for q,x in A.items():
            x=x[o];w,lo=Q[q]
            if lo=='i': l,s=np.zeros(x.shape[1]),np.ones(x.shape[1]);y=x.astype(np.uint8)
            elif lo==-1: l,s=np.full(3,-1.),np.full(3,1/40.);y=np.round((x+1)*40).clip(0,255).astype(np.uint8)
            elif w==1: m=max(1e-6,float(x.max())) if q!='skinWeight' else 1.;LL=200 if q=='color' and nm in('p','x') else LV[q];l,s=np.zeros(x.shape[1]),np.full(x.shape[1],m/LL);y=np.round(x/m*LL).clip(0,255).astype(np.uint8)
            else: l=x.min(0);e=np.maximum(x.max(0)-l,1e-4);L=np.ceil(e/(.0008 if q=="position" else .003));s=e/L;y=np.round((x-l)/s).astype(np.uint16)
            d['A'].append([q,x.shape[1],w,[float('%.6g'%t) for t in l],[float('%.8g'%t) for t in s]]);B.append(code(y.T))
        d['w'],c=codei(T,len(o));B.append(c);J.append(d)
    j=json.dumps(J,separators=(',',':')).encode();z=gzip.compress(struct.pack('<I',len(j))+j+b''.join(B),9,mtime=0);open(h.R+f'/site/w/cr_{nm}.bin','wb').write(z);print(nm,len(z),{d['k']:(d['n'],d['t']//3) for d in J})
b.close();p.stop();import os;os.remove(h.R+'/site/_cr.html');os.remove(h.R+'/site/_heads.json')
