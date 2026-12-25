import sys,time;sys.path.insert(0,'/home/claude/ayaz3/gen')
import numpy as np,mb,city,export
city.build();import inner;inner.build();import kit
P=export.Pack()
I={}
for k,b in mb.A.items(): d={q:np.concatenate(b[q.lower()]) for q in('P','N','U','C','T')};B=np.zeros((len(d['P']),7),np.uint8);B[:,0]=255;d['B']=B;I[k]=d
for (a,m),d in export.group(I).items():
    for i,T in export.split(d['P'],d['T'],68 if a=='out' else 1e6): P.mesh(a,m,d['P'][i],d['N'][i],d['U'][i],d['C'][i],d['B'][i],T,None,d['R'][i] if 'R' in d else None)
print(P.save('/home/claude/ayaz3/build/pv.bin'),len(P.m))
import base64;open('/home/claude/ayaz3/site/w/world.json','w').write('{"d":"'+base64.b64encode(open('/home/claude/ayaz3/build/pv.bin','rb').read()).decode()+'"}')
st={}
for (a,m),b in mb.A.items():
    n=sum(len(t) for t in b['t']);st[a]=st.get(a,0)+n
print(st)
# карта покрытия
import cv2
xs=np.arange(-150,118,.25)+.125;zs=np.arange(-62,130,.25)+.125;X,Z=np.meshgrid(xs,zs);r,g,s=city.mask_ground(X,Z);s=s+(city.fbm(X,Z,.9,3)-.5)*.18;im=np.dstack([np.clip(s,0,1),g,r]);cv2.imwrite('/home/claude/ayaz3/site/w/mask.webp',(im*255).clip(0,255).astype(np.uint8))
