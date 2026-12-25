"""Карта (OSM из 3D-модели) в координатах игры: один масштаб на весь город."""
import json,numpy as np,os
B='/home/claude/ayaz3/build/map/';K=.52
def make():
    import pickle
    d=pickle.load(open('/home/claude/astana_src/raw.pkl','rb'));b=d['map_3.osm_buildings'];s=b['scale'][0];v=b['v'][:,:2]/s;c=np.load('/home/claude/astana_src/comp.npz')
    KS=np.array([-2690.,860.]);src=open('/home/claude/scripts/city1.py').read()
    # угол восстановлен по известной паре: Байтерек
    li,ls,lt=b['li'],b['ls'],b['lt'];S=set(np.where((np.abs((c['mn']+c['mx'])[:,0]/2+1750)<1200)&(np.abs((c['mn']+c['mx'])[:,1]/2-600)<700))[0].tolist());ang=[];w=[]
    for i in range(len(ls)):
        if c['plab'][i] in S and b['mats'][b['mi'][i]]=='wall':
            q=c['v'][li[ls[i]:ls[i]+lt[i]]];e=q[1]-q[0];L=np.hypot(e[0],e[1])
            if L>3: ang.append(np.degrees(np.arctan2(e[1],e[0]))%90);w.append(L)
    h,e=np.histogram(ang,180,(0,90),weights=w);a=e[h.argmax()]+.25;a=a-90 if a>45 else a;t=np.radians(a);U=np.array([np.cos(t),np.sin(t)]);R=np.array([U[1],-U[0]])
    G=lambda p:(lambda q:np.stack([q@U-1938.6,q@R-8],-1))(np.asarray(p)[...,:2]-KS)
    o={'roads':[],'angle':float(a),'paths':[]}
    for n,q in d.items():
        if q['k']!='curve' or 'osm_' not in n: continue
        k=n.split('osm_')[1]
        for sp in q['sp']:
            P=G(np.asarray(sp)[:,:2]/s)
            if P[:,0].max()<-2400 or P[:,0].min()>1300 or P[:,1].max()<-900 or P[:,1].min()>1200: continue
            (o['roads'] if k.startswith('roads') else o['paths']).append([k,np.round(P,1).tolist()])
    for nm in('map_3.osm_water',):
        q=d[nm];o['water']=[np.round(G(q['v'][q['li'][x:x+n]]/s),1).tolist() for x,n in zip(q['ls'],q['lt']) if (lambda g:(g[:,0].max()>-2400)&(g[:,0].min()<1300)&(g[:,1].min()<1200)&(g[:,1].max()>-900))(G(q['v'][q['li'][x:x+n]]/s))]
    json.dump(o,open(B+'real.json','w'));return o
def load():
    if not os.path.exists(B+'real.json'): make()
    r=json.load(open(B+'real.json'));C=json.load(open('/home/claude/ayaz/site/city/city.json'));r['b']=[(h0,h1,i,[(-(p[k+1]/10+1938.6),p[k]/10-8) for k in range(0,len(p),2)]) for h0,h1,c,i,p in (q[:5] for q in C['b'])];return r
# ——— настоящие метры -> метры игры. Внутри центрального квартала всё построено вручную, дальше масштаб постоянный ———
AX=[-257,-228,-137,-34,0,34,100,131,160];AG=[-150,-116,-57,-22,0,22,88,123,136.]
def fx(x):
    x=np.asarray(x,float);return np.where(x<AX[0],AG[0]+(x-AX[0])*K,np.where(x>AX[-1],AG[-1]+(x-AX[-1])*K,np.interp(x,AX,AG)))
def fz(z): return np.asarray(z,float)*K
if __name__=='__main__':
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    r=load();print(r['angle'],len(r['roads']),len(r['paths']),len(r['water']));f,a=plt.subplots(figsize=(26,12));W={'primary':4,'secondary':3.4,'trunk':4,'tertiary':2.6,'motorway':4}
    for w in r['water']: w=np.array(w);a.fill(fx(w[:,0]),fz(w[:,1]),color='#a8d0f0')
    for k,P in r['roads']: P=np.array(P);k=k[6:];a.plot(fx(P[:,0]),fz(P[:,1]),color={'primary':'#d66','trunk':'#d66','secondary':'#e93','tertiary':'#bb5'}.get(k,'#bbb'),lw=W.get(k,.8))
    for h0,h1,i,p in r['b']:
        p=np.array(p);X,Z=fx(p[:,0]),fz(p[:,1]);a.fill(X,Z,color=plt.cm.YlOrRd(min(1,.15+(h1-h0)/160)),ec='k',lw=.4)
        if -1000<X.mean()<560 and -260<Z.mean()<440: a.text(X.mean(),Z.mean(),f"{i}\n{h1-h0:.0f}",fontsize=5.5,ha='center',va='center')
    a.set_xlim(-1000,560);a.set_ylim(440,-260);a.set_aspect('equal');a.set_xticks(range(-1000,560,50));a.set_yticks(range(-250,440,50));a.tick_params(labelsize=6);a.grid(alpha=.35);a.add_patch(plt.Rectangle((-150,-62),268,192,fill=False,ec='b',lw=2));plt.tight_layout();plt.savefig('/tmp/m2.png',dpi=110)
