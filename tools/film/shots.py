# раскадровка нового мультика: каждый кадр снят с настоящей 3D-модели игры
import math
from palettes import *
def sm(a,b,x): t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*t
def mixl(a,b,t): return [mix(x,y,t) for x,y in zip(a,b)]
SHOTS={}

def az(x,z): return math.atan2(x,z)
az=lambda dx,dz:math.atan2(dx,dz)
def glow(O,x,y,r,k,c=(255,150,60),core=(255,226,170)):
    import cv2,numpy as np
    H,W=O.shape[:2];R=int(r*9)+3;x0,y0=int(x)-R,int(y)-R;xa,ya,xb,yb=max(0,x0),max(0,y0),min(W,x0+2*R),min(H,y0+2*R)
    if xb<=xa or yb<=ya: return
    yy,xx=np.mgrid[ya:yb,xa:xb].astype(np.float32);d=np.hypot(xx-x,(yy-y)*1.25);p=O[ya:yb,xa:xb].astype(np.float32);g=(np.exp(-(d/(r*3.2))**2)*.55*k)[...,None];p=p*(1-g)+np.array(c,np.float32)*g;a=(np.clip(r-d+.5,0,1)*k)[...,None];p=p*(1-a)+np.array(core,np.float32)*a;O[ya:yb,xa:xb]=np.clip(p,0,255)
def flash(M,O,t):
    import cv2
    k=max(math.exp(-max(0,t-1)*5)*(t>=1),.8*math.exp(-max(0,t-2.6)*5)*(t>=2.6),.55*math.exp(-max(0,t-3.7)*6)*(t>=3.7));return cv2.addWeighted(O,1-k*.85,O*0+255,k*.85,0) if k>.01 else O
def eyes(M,O,t):
    H,W=O.shape[:2]
    for i,o in enumerate(M.INFO[13]):
        for j,(x,y,d) in enumerate(o):
            t0=2.35+i*.17 if j<2 else 3.25+i*.09+(j-2)*.13;k=sm(t0,t0+.10,t)
            if k>0: glow(O,(x*.5+.5)*W,(-y*.5+.5)*H,(2.0 if j<2 else 1.35)*(5/max(d,1))*(H/664),k)
    return O
# 1. Обычный вечер: полёт к Байтереку
# экраны телефонов: холодные точки в тёплом вечере
def phones(M,O,t):
    H,W=O.shape[:2]
    for i,(x,y,d) in enumerate(M.INFO[13]):
        k=sm(2.7+i*.22,3.1+i*.22,t) if M.PH0 is None else 1
        k*=.75+.25*(math.sin(t*19+i*2)>0)
        u,v=int((x*.5+.5)*W),int((-y*.5+.5)*H)
        if 0<=u<W and 0<=v<H:
            e=M.DEP[max(0,v-3):v+4,max(0,u-3):u+4].astype(float);D=(2**((e[:,:,0]+e[:,:,1]/255)/255*9)-1).max()
            if D<d-.12: continue
        if k>.02 and abs(x)<1.1: glow(O,(x*.5+.5)*W,(-y*.5+.5)*H,max(1.6,9/max(d,1)),k,c=(120,170,255),core=(225,238,255))
    return O
def phones1(M,O,t): M.PH0=None;return phones(M,O,t)
def phones2(M,O,t): M.PH0=1;return phones(M,O,t)
def sky(dep): return (dep[:,:,0]>=253)
# чёрная стена сажи: клубится за горизонтом и съедает небо
_N={}
def cloud(H,W,s):
    import cv2,numpy as np
    if s not in _N:
        r=np.random.default_rng(s);n=lambda k:cv2.resize(r.random((max(3,H//k),max(3,2*W//k)),np.float32),(2*W,H),interpolation=cv2.INTER_CUBIC)
        _N[s]=n(170)*.5+n(80)*.27+n(36)*.15+n(15)*.08
    return _N[s]
def wall(O,m,top,t,k=1,sp=9,s=3):
    """m: маска неба 0..1; top: высота верхней кромки в долях кадра (0 верх)"""
    import cv2,numpy as np
    H,W=O.shape[:2];N=cloud(H,W,s);dx=int(t*sp)%W;a=N[:,dx:dx+W];b=N[:,(dx//2+300)%W:(dx//2+300)%W+W]
    yy=np.linspace(0,1,H,dtype=np.float32)[:,None];edge=top+(a.mean(0)[None]-.5)*.5+(N[int(H*.37),dx:dx+W][None]-.5)*.30
    d=(yy-edge)+ (a-.5)*.22;al=np.clip(d*70,0,1)*m*k
    sh=np.clip((a*.55+b*.45-.36)*3.2,0,1);sh=np.where(sh>.62,1.,np.where(sh>.36,.5,0)).astype(np.float32);sh=cv2.GaussianBlur(sh,(0,0),1.2);rim=np.exp(-np.clip(d,0,1)*24)*.55
    c=np.array([13,14,19],np.float32)+np.array([30,31,38],np.float32)*(sh*.75)[...,None]+np.array([70,58,54],np.float32)*rim[...,None]
    return np.clip(O*(1-al[...,None])+c*al[...,None],0,255).astype(np.uint8)
FL="const fk=(q)=>1+.16*Math.sin(q*17)+.10*Math.sin(q*31+1)+.07*Math.sin(q*53);"
# 1. Последний вечер
PH="const ph=(i,t0=2.6)=>t>t0+i*.22?'phone':'';"
SHOTS['A1']=dict(dur=6.0,setup="F.eve()",tick="F.eve();const Z=17000,k=t/6;"+PH+"""
 return F.city({p:[mix(-76.6,-76.9,k),1.66,Z+mix(194.4,192.6,k)],at:[-60,mix(9,12,k),Z+150],fov:56,P:[-77,Z+194,0],warm:first?25:1,tint:['dana'],glow:()=>['dana','a','b','m','k1'].map(i=>F.hand(i)),pre:()=>{
  F.act('dana','man_dana',-75.3,0,Z+190.2,3.4-1.25*sm(2.5,3.6,t),{s:.965,arm:ph(0)});F.act('a','man_a',-78.6,0,Z+184-(t<2.8?t*1.1:3.1),3.0,{v:t<2.8?1.1:0,arm:ph(1)});F.act('b','man_b',-72.6,0,Z+181+(t<3?t:3),0,{v:t<3?1:0,arm:ph(2)});F.act('m','man_mar0',-81.5,0,Z+187.4,1.1,{arm:ph(3)});F.act('k1','man_k',-74.6,0,Z+171,0,{s:1,arm:ph(4)})}})""",
 ink=lambda t:dict(pal=DUSK,gain=1.0,skyLo=.26,skyGain=.95,fogTone=.42,fogK=1/420,win=.40,snowG=0,dark=1-sm(0,1.2,t),eyeN=.5),tint=1,post=phones1)
# дом гаснет окно за окном
SHOTS['A2']=dict(dur=5.6,setup="F.eve()",tick="const q=1-sm(1.0,3.6,t);F.eve(t<3.6?1:t<4.4?(Math.sin(t*47)>0?.6:.05):0,t<3.9?1:0,sm(2.4,5,t));a.U.uLv2.value=q;const Z=17000,k=t/5.6;"+PH+"""
 return F.city({p:[mix(-154.6,-153.8,k),1.5,Z+186.6],at:[mix(-149,-146,k),mix(6.4,9,k),Z+166],fov:60,P:[-154,Z+186,0],warm:first?25:1,tint:['dana'],glow:()=>['dana','a','k2','m'].map(i=>F.hand(i)),pre:()=>{F.hideAll();
  F.act('dana','man_dana',-152.6,0,Z+182.6,3.0-.6*sm(3,4.4,t),{s:.965,arm:ph(0,-9)});F.act('a','man_a',-149.4,0,Z+178,2.8,{arm:ph(0,-9)});F.act('k1','man_k',-156.6,0,Z+176.4,3.2,{s:.72});F.act('k2','man_k',-155.6,0,Z+177.6,3.0,{s:.78,arm:ph(0,-9)});F.act('m','man_mar0',-147.2,0,Z+173.4,2.6,{arm:ph(0,-9)})}})""",
 ink=lambda t:dict(pal=mixl(DUSK,NIGHT,sm(1.2,5,t)),gain=mix(1.0,1.15,sm(1,5,t)),skyLo=mix(.26,.08,sm(1.5,5,t)),skyGain=.9,fogTone=.3,fogK=1/420,win=.40*(1-sm(1.0,3.8,t)),snowG=0,eyeN=.5,dark=sm(5.2,5.6,t)),tint=1,post=phones2)


import worldmap
SHOTS['B1']=dict(dur=12.5,draw=worldmap.draw)
# 3. Полёт
PL="""const pl=(x,y,z,r,p,b,rp)=>{const c=a.areas.cess,q=a.areas.prop;c.visible=q.visible=true;c.traverse(o=>o.visible=true);c.position.set(x,y,z);c.rotation.order='YXZ';c.rotation.set(p,r,b);c.updateMatrixWorld();const v=c.position.clone().set(0,1.14,-2.32).applyQuaternion(c.quaternion);q.position.copy(c.position).add(v);q.rotation.order='YXZ';q.rotation.set(p,r,b);q.rotateZ(rp)};"""
SHOTS['C1']=dict(dur=4.8,air=1,tint=1,setup="F.eveOff();F.hideAll();await F.near(-60,60)",tick=PL+"""const k=t/4.8,x=-70+t*13,y=122+t*1.2,z=60-t*3,r=-Math.PI/2+.22;return F.city({p:[x+5.6-k*3.4,y+.9+k*.7,z+7.4+k*3.4],at:[x+.4-k*2.6,y+1.0,z],fov:42,P:[x*.6,z,90],roll:-.03,tint:['dana'],pre:()=>{pl(x,y,z,r,.05,-.07+Math.sin(t*1.3)*.03,t*31);const b=F.act('dana','man_dana',0,0,0,0,{warm:first,pose:F.SIT});const c=a.areas.cess,v=c.position.clone().set(.30,.62,-.62).applyQuaternion(c.quaternion);b.root.position.copy(c.position).add(v);b.root.quaternion.copy(c.quaternion);b.root.rotateY(Math.PI);b.J.neck.rotation.y=.9*sm(1,2.6,t);b.J.head.rotation.y=.5*sm(1,2.6,t);b.root.updateMatrixWorld(true)},warm:first?20:1})""",
 ink=lambda t:dict(pal=mixl(DUSK,NIGHT,.45),skyLo=.20,skyGain=.8,fogTone=.33,fogK=1/500,win=.30,snowG=.0,hz=.8,hzEl=2,hzW=14,L=[[-70+t*13+.2,123.1+t*1.2,60-t*3+.3,2.1,1.0]],dark=1-sm(0,.5,t)))
SHOTS['C2']=dict(dur=5.4,air=1,tint=1,setup="F.eveOff();F.hideAll();Object.assign(a.P,{x:0,z:14120,y:0});for(let i=0;i<10;i++)a.visuals(.04)",tick=PL+"""const k=t/5.4,u=sm(0,1,k),x=10-k*26,y=3+k*k*22+k*9,z=14112-k*58;return F.city({p:[mix(5.2,5.0,u),1.35,mix(14141.4,14140.8,u)],at:[mix(3,1,u),mix(3.0,7.4,u),14118],fov:50,P:[5,14140,0],tint:['dana'],warm:first?20:1,pre:()=>{pl(x,y,z,Math.PI*.14,.20,.10,t*31);F.act('dana','man_dana',3.3,0,14137.2,Math.PI+.12,{s:.965,warm:first,arm:t<3.9?'wave':'',pose:t>0?{head:[-.16,.1,0]}:{}})}})""",
 ink=lambda t:dict(pal=mixl(COLD,DUSK,.62),gain=1.05,skyLo=.18,skyGain=1.05,fogTone=.45,fogK=1/420,snowG=0,hz=.7,hzEl=7,hzW=20,dark=sm(5.0,5.4,t)))
# 4. Сажа
def compD1(M,ims,info,t):
    import numpy as np
    O=M.grade(ims[0],ims[1],info,SHOTS['D1']['ink'](t),t);m=sky(ims[1]).astype(np.float32);return wall(O,m,mix(.44,.02,sm(0,5.6,t)),t,1,46)
SHOTS['D1']=dict(dur=5.4,air=1,setup="F.eveOff();F.hideAll();await F.near(60,60)",tick=PL+"""const x=150-t*15,y=96-t*1.5,z=120-t*11,r=.93;return F.city({p:[x-9.6,y+1.0,z-8.4],at:[x+6,y+2.2,z+6.5],fov:56,P:[x*.5,z*.5,80],roll:.05,pre:()=>pl(x,y,z,r,-.05,.10+Math.sin(t*1.7)*.05,t*31),warm:first?20:1})""",
 ink=lambda t:dict(pal=mixl(COLD,DUSK,.35*(1-sm(1,5,t))),gain=mix(1.7,1.2,sm(1,5.4,t)),skyLo=.22,skyGain=.8,fogTone=.34,fogK=1/420,win=0,snowG=0,hz=.0,L=[[150-t*15,97.1-t*1.5,120-t*11,2.0,.9]]),comp=compD1,snow=lambda t:dict(amt=.7*sm(1,5,t),soot=.95,wind=(.9,.25),big=1.3))
def compD2(M,ims,info,t):
    import numpy as np
    O=M.grade(ims[0],ims[1],info,SHOTS['D2']['ink'](t),t);m=sky(ims[1]).astype(np.float32);return wall(O,m,mix(.40,.05,sm(0,3.6,t)),t,1,30,5)
SHOTS['D2']=dict(dur=5.2,air=1,setup="F.eveOff();F.hideAll();Object.assign(a.P,{x:119,z:11912,y:0});for(let i=0;i<14;i++)a.visuals(.04)",tick=PL+"""const g=a.areas.hgate,q=sm(1.3,4.5,t);return F.city({p:[mix(112.4,112.9,t/5.2),1.5,11910.6],at:[117.2,2.3,11893],fov:60,P:[113,11910,0],warm:first?20:1,pre:()=>{g.position.set(0,6.4*(1-q),0);g.updateMatrixWorld(true);pl(119,.03,11905,0,0,0,.5);
  F.act('dam','man_a',110.6,0,11898.4,Math.PI*.96,{warm:first,arm:t<4.6?'up':'',pose:{}})}})""",
 ink=lambda t:dict(pal=COLD,gain=mix(1.0,.55,sm(1.2,4.6,t)),skyLo=.42,skyGain=.8,fogTone=.5,fogK=1/260,snowG=0,dark=sm(4.5,5.2,t)),comp=compD2,snow=lambda t:dict(amt=.35*(1-sm(3,4.5,t)),soot=.95,wind=(.5,.3)))
# 5. Убежище открывается
SHOTS['E1']=dict(dur=5.6,setup="F.eveOff();F.hideAll();await F.near(-150,185)",tick="""a.yd.apw.visible=true;const R=[['r1','man_b',-146,190,1,2.9],['r2','zz',-149.5,193,.4,2.7],['r3','man_k',-155.5,191.5,1.2,3.0],['r4','man_a',-151.2,186.5,0,2.6],['r5','man_k',-150.6,188.2,.35,2.8]];const k=t/5.6;
 return F.city({p:[mix(-157.3,-157.0,k),1.42,mix(185.9,185.4,k)],at:[-152.9,1.25,173.6],fov:37,P:[-157,186,0],warm:first?25:1,pre:()=>{a.yd.apw.visible=true;
  F.act('mar','man_mar',-150.35,0,173.9,-.55,{warm:first,arm:'wave'});R.forEach(([id,kd,x,z,dl,v],i)=>{if(kd==='zz')kd='man_b';const L=[-152,174.2],d0=Math.hypot(L[0]-x,L[1]-z),s=Math.max(0,(t+1.2-dl))*v;let X,Z,Y=0,r;if(s<d0){const u=s/d0;X=x+(L[0]-x)*u;Z=z+(L[1]-z)*u;r=Math.atan2(L[0]-x,L[1]-z)}else{const e=s-d0;X=L[0];Z=L[1]-e;r=Math.PI;Y=-Math.min(3.2,Math.max(0,(e-1.2)*.62))}F.act(id,kd,X,Y,Z,r,{v,s:i===4?.68:1,warm:first}).root.visible=Y>-2.6})}})""",
 ink=lambda t:dict(pal=mixl(COLD,NIGHT,.45),gain=1.55,skyLo=.03,skyGain=.55,fogTone=.20,fogK=1/110,snowG=.55,hz=.25,L=[[-150.9,1.3,173.6,3.4,1.0]],dark=1-sm(0,.4,t)),snow=lambda t:dict(amt=1.05,soot=.92,big=1.5,wind=(-.10,.24)))
SHOTS['G3']=dict(dur=4.8,setup="""window.bus5&&(bus5.visible=false);window.D7=[];const fl=(x,z)=>a.ph.floor(x,z,3);[[-29.2,37.9,1.75],[-28.6,35.5,.75],[-26.6,34.9,.15],[-30.9,36.2,1.35],[-32.8,38.6,1.7],[-31.6,33.4,.8],[-27.6,32.6,.2]].forEach(([x,z,r],i)=>{const e=a.spawn('w',x,z,fl(x,z),r);e.film=1;D7.push(e)});
 const m=new T.Mesh(new T.CircleGeometry(2.2,48),new T.MeshBasicMaterial({color:0x010203}));m.rotation.x=-Math.PI/2;m.position.set(-26.6,fl(-26.6,37.2)+.13,37.2);m.scale.set(1.0,.8,1);a.scene().add(m);window.w7=m""",
 tick="""const r=F.city({p:V([-22.6,.78,39.7],[-23.6,.62,39.0],sm(0,5.2,t)),at:V([-28.6,.72,35.9],[-28.6,.86,35.9],sm(0,5.2,t)),fov:36,warm:first?20:1,pre:()=>{D7.forEach((e,i)=>{const b=e.b;b.root.visible=true;b.root.position.set(e.x,e.y,e.z);b.root.rotation.set(0,e.r,0);b.animate(.04,'stand',0,0,0);const up=sm(1.5+i*.14,1.9+i*.14,t);const J=b.J;J.neck.rotation.x=mix(1.25,-.15,up);J.head.rotation.x=mix(.45,.1,up)+Math.sin(t*23+i)*.03*(1-up);b.root.updateMatrixWorld(true)})}});
 const E=[],c=a.cam;D7.forEach((e,i)=>{const h=e.b.J.head,o=[];for(const[x,y,z]of[[-.050,.020,.10],[.050,.020,.10],[-.075,.055,.02],[.075,.055,.02],[0,.065,.08],[-.03,-.03,.16],[.035,-.03,.15]]){const v=h.position.clone().set(x,y,z);h.localToWorld(v);const d=v.distanceTo(c.position);v.project(c);o.push([v.x,v.y,d])}E.push(o)});r[r.length-1].push(E);return r""",
 ink=lambda t:dict(pal=COLD,skyLo=.30,skyGain=.6,fogTone=.60,fogK=1/22,fog0=8,hz=.85,hzEl=5,hzW=13,eyeN=.25,gain=.95,L=[]),snow=lambda t:dict(amt=.5,soot=.45),post=eyes)

# 8. Три года
SHOTS['H1']=dict(dur=3.6,setup="""F.studio();const S=F.S9=new T.Scene();const cv=document.createElement('canvas');cv.width=4096;cv.height=1024;const g=cv.getContext('2d');const tx=F.t9=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;F.g9=g;F.k9=0;g.fillStyle='#77736c';g.fillRect(0,0,4096,1024);const rn=(i,s)=>{const v=Math.sin(i*127.1+s*311.7)*43758.5453;return v-Math.floor(v)};F.rn=rn;for(let i=0;i<900;i++){g.fillStyle=`rgba(${rn(i,1)>.5?'20,20,22':'170,165,155'},${.03+rn(i,2)*.05})`;g.beginPath();g.ellipse(rn(i,3)*4096,rn(i,4)*1024,20+rn(i,5)*120,10+rn(i,6)*60,rn(i,7)*3,0,7);g.fill()}g.strokeStyle='rgba(20,20,22,.5)';g.lineWidth=5;for(let y=0;y<=1024;y+=256){g.beginPath();g.moveTo(0,y);g.lineTo(4096,y+6);g.stroke()}
 F.seg=[];const num=[[[0,20],[26,0],[26,130]],[[78,65],[58,34],[70,4],[100,4],[112,64],[100,126],[70,126],[58,96],[78,65]],[[190,40],[178,66],[150,60],[144,26],[160,2],[184,8],[190,40],[186,100],[166,130]],[[262,8],[236,40],[230,92],[250,130],[276,112],[276,78],[252,62],[232,80]]];num[1]=[[86,2],[64,24],[60,66],[66,108],[88,130],[110,108],[116,66],[110,22],[86,2]];for(const d of num)for(let i=1;i<d.length;i++)F.seg.push([d[i-1],d[i]].map(([x,y])=>[3330+x*2.1,300+y*2.6]));F.ks=0;
 const W=new T.Mesh(new T.PlaneGeometry(12,3),new T.MeshStandardMaterial({map:tx,roughness:.95}));W.position.set(0,1.5,0);S.add(W,F.box(40,6,.1,0x77736c,20,1.5,-.056));S.add(new T.HemisphereLight(0x7f96b8,0x20242c,.35));const l=F.l9=new T.PointLight(0xffa050,9,7,1.6);S.add(l);
 const lam=F.lam=new T.Group();lam.add(F.cyl(.004,.004,2,0x111111,0,1,0));lam.add(F.cyl(.03,.11,.09,0x2a2a2a,0,0,0));const bl=new T.Mesh(new T.SphereGeometry(.045,12,10),new T.MeshBasicMaterial({color:0xffd9a0}));bl.position.y=-.06;lam.add(bl);S.add(lam)""",
 tick=FL+"""const k=sm(-.3,3.3,t),x=mix(-5.6,4.45,k),g=F.g9,rn=F.rn;const cf=((x+2.2+6)/12*4096-140)/178,N=Math.min(18*30,Math.floor(cf*30));g.lineCap='round';const st=(a,b,c,d)=>{for(const[o,s,w]of[[3,'rgba(16,15,15,.75)',9],[0,'rgba(226,220,206,.95)',6]]){g.strokeStyle=s;g.lineWidth=w;g.beginPath();g.moveTo(a+o,b+o);g.lineTo(c+o,d+o);g.stroke()}};
 for(;F.k9<N;F.k9++){const i=F.k9,gr=Math.floor(i/5),c=Math.floor(gr/6),row=gr%6,X=140+c*178+(rn(gr,1)-.5)*16,Y=150+row*138+(rn(gr,2)-.5)*18,j=i%5;if(j<4)st(X+j*24,Y+(rn(i,3)-.5)*12,X+j*24+(rn(i,4)-.5)*12,Y+92+(rn(i,5)-.5)*12);else st(X-16,Y+74,X+92,Y+14)}
 const ks=Math.floor(sm(2.5,3.35,t)*F.seg.length);for(;F.ks<ks;F.ks++){const[[a,b],[c,d]]=F.seg[F.ks];g.lineWidth=14;for(const[o,q,w]of[[4,'rgba(16,15,15,.8)',20],[0,'rgba(240,234,220,1)',13]]){g.strokeStyle=q;g.lineWidth=w;g.beginPath();g.moveTo(a+o,b+o);g.lineTo(c+o,d+o);g.stroke()}}F.t9.needsUpdate=true;
 const s=Math.sin(t*2.4)*.16;const C=new T.PerspectiveCamera(42,innerWidth/innerHeight,.03,30);C.position.set(x,1.45,2.25);C.lookAt(x+.15,1.5,0);F.lam.position.set(x+.5+s,2.12,.75);F.lam.rotation.z=s*.9;F.l9.position.set(x+.5+s,1.95,.95);F.l9.intensity=8*(.92+.08*fk(t));return F.shootS(F.S9,C)""",
 ink=lambda t:dict(pal=FIRE,warmC=.40,gain=1.55,snowG=0,fogK=0,vig=.9,edge=.9,dark=0))
# 10. Жребий: чья спичка погаснет первой. Потом в темноте открываются глаза
OFF=[5.0,7.05,6.5,6.75,6.3]

# 6. Первая зима
SHOTS['F1']=dict(dur=4.4,setup="""F.eveOff();F.hideAll();await F.near(-60,118);const G=window.T6=new T.Group(),M=c=>new T.MeshLambertMaterial({color:c}),b=(w,h,d,c,x,y,z)=>{const m=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshBasicMaterial({color:c}));m.position.set(x,y,z);G.add(m);return m};
 const c=new T.Mesh(new T.CylinderGeometry(1.05,1.05,4.2,20),new T.MeshBasicMaterial({color:0x4a5a68}));c.rotation.z=Math.PI/2;c.position.set(0,1.95,0);G.add(c);b(4.6,.18,1.7,0x24282e,0,.85,0);for(const x of[-1.6,1.6])for(const z of[-.8,.8]){const w=new T.Mesh(new T.CylinderGeometry(.42,.42,.26,14),new T.MeshBasicMaterial({color:0x101114}));w.rotation.x=Math.PI/2;w.position.set(x,.42,z);G.add(w)}b(.10,.10,.30,0x15181c,2.0,1.1,.95);G.position.set(-55.6,a.ph.floor(-55.6,107,3),107);G.rotation.y=.5;a.scene().add(G);
 window.B6=[];for(let i=0;i<11;i++){const g=new T.Group();const m=new T.Mesh(new T.CylinderGeometry(.15,.11,.28,12),new T.MeshBasicMaterial({color:i%3?0x5a6672:0x2c62a8}));g.add(m);a.scene().add(g);B6.push(g)}""",
 tick="""const k=t/4.4;T6.visible=true;return F.city({p:[mix(-65.4,-64.6,k),1.7,mix(117.2,116.6,k)],at:[mix(-50,-49,k),mix(3.4,4.4,k),96],fov:48,P:[-65,117],warm:first?25:1,pre:()=>{for(let i=0;i<11;i++){const u=i*.93,x=-57.0-u*.62-Math.sin(i*1.7)*.12,z=108.5+u*.50+Math.cos(i*2.3)*.12,y=a.ph.floor(x,z,3),r=Math.atan2(.62,-.50)+Math.sin(i*2.1+t*.5)*.25;F.act('q'+i,['man_a','man_b','man_k'][i%3],x,y,z,r,{warm:first,arm:'can',s:.95+.05*Math.sin(i*3),pose:{spine:[.16,0,0],neck:[.10+.05*Math.sin(t+i),0,0]}});const b=B6[i];b.visible=true;b.position.set(x+Math.cos(r)*-.30,y+.36,z+Math.sin(r)*.30)}}})""",
 ink=lambda t:dict(pal=mixl(COLD,NIGHT,.25),gain=1.55,skyLo=.05,skyGain=.62,fogTone=.30,fogK=1/130,snowG=.8,hz=.25,dark=1-sm(0,.3,t)),snow=lambda t:dict(amt=.9,soot=.75,big=1.2,wind=(-.22,.20)))
SHOTS['F2']=dict(dur=3.2,setup="""F.studio();const S=F.SF=new T.Scene(),A=o=>{S.add(o);return o};A(F.box(12,.2,10,0x6a665e,0,-.1,0));A(F.box(12,.2,10,0x4a4844,0,3.1,0));A(F.box(.2,3.2,10,0x7a766c,-4.6,1.5,0));A(F.box(.2,3.2,10,0x7a766c,4.6,1.5,0));A(F.box(9.4,.7,.2,0x6a665e,0,.3,-3.6));A(F.box(9.4,.6,.2,0x6a665e,0,2.9,-3.6));for(const x of[-4.4,-1.5,1.5,4.4])A(F.box(.14,2.2,.16,0x2a2c2e,x,1.65,-3.6));
 const sky=new T.Mesh(new T.PlaneGeometry(26,12),new T.MeshBasicMaterial({color:0xb8c6d6}));sky.position.set(0,3,-12);S.add(sky);for(let i=0;i<9;i++){const m=new T.Mesh(new T.BoxGeometry(2.0,2+((i*37)%5),.5),new T.MeshBasicMaterial({color:0x5e6b7c}));m.position.set(-9+i*2.3,1,-11);S.add(m)}
 const gm=new T.MeshBasicMaterial({color:0xe6eef6,side:2});const sh=(pts,x)=>{const s=new T.Shape();pts.forEach(([a,b],i)=>i?s.lineTo(a,b):s.moveTo(a,b));const m=new T.Mesh(new T.ShapeGeometry(s),gm);m.position.set(x,.65,-3.55);S.add(m)};for(const[x,f]of[[-2.95,1],[0,-1],[2.95,1]]){sh([[-1.42,0],[-.9*f,0],[-1.2,.7],[-1.05,.95],[-1.42,1.5]].map(([a,b])=>[a*f,b]),x);sh([[1.42,0],[.3,0],[.75,.35],[1.0,.2],[1.42,.9]].map(([a,b])=>[a*f,b]),x);sh([[-.4,2.0],[.5,2.0],[.15,1.45]],x)}
 for(const s of[-1,1])for(let j=0;j<2;j++){const x=s*(1.7+j*1.9);for(let y=0;y<4;y++)A(F.box(1.0,.05,3.6,0x8a8478,x,.25+y*.52,-.6));for(const z of[-2.3,1.1])for(const q of[-.48,.48])A(F.box(.05,2.1,.05,0x4a4844,x+q,1.05,z))}
 const R=q=>{const v=Math.sin(q*91.7)*4375.5;return v-Math.floor(v)};for(let i=0;i<34;i++)A(F.box(.10+R(i)*.24,.05+R(i+9)*.16,.10+R(i+5)*.20,[0x8a5a3a,0xa8a294,0x5a6a72,0x9a8a4a][i%4],(R(i+3)-.5)*3.2,.05,-3+R(i+7)*4.8,R(i)*6));A(F.box(.09,.13,.09,0xb04a30,1.36,.86,-.4));
 for(let i=0;i<5;i++){const m=new T.Mesh(new T.SphereGeometry(1,16,8),new T.MeshStandardMaterial({color:0xd8e0e8,roughness:1}));m.scale.set(1.5,.28,.9);m.position.set(-3.2+i*1.7,.02,-3.1);m.receiveShadow=true;S.add(m)}
 S.add(new T.HemisphereLight(0xa8bcd6,0x4a505a,1.5));const d=new T.DirectionalLight(0xc8dcf2,2.4);d.position.set(1.5,4.6,-9);d.target.position.set(0,0,1);d.castShadow=true;d.shadow.mapSize.set(2048,2048);Object.assign(d.shadow.camera,{left:-7,right:7,top:7,bottom:-7});d.shadow.bias=-.002;S.add(d,d.target)""",
 tick="""const k=t/3.2;return F.shootS(F.SF,F.cam([mix(-.25,.10,k),1.5,mix(4.3,3.6,k)],[.1,1.15,-3],48))""",ink=lambda t:dict(pal=COLD,gain=1.25,snowG=0,fogK=0,vig=.8),snow=lambda t:dict(amt=.30,soot=.8,wind=(-.12,.18)))
SHOTS['F3']=dict(dur=4.8,setup="""window.T6&&(T6.visible=false);window.B6&&B6.forEach(b=>b.visible=false);F.eveOff();F.hideAll();await F.near(-60,118);const G=window.T7=new T.Group(),b=(w,h,d,c,x,y,z,r=0,p=G)=>{const m=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshBasicMaterial({color:c}));m.position.set(x,y,z);m.rotation.y=r;p.add(m);return m};
 for(const s of[-1,1])for(let r=0;r<4;r++)for(let i=0;i<5-(r>2);i++)b(.62,.22,.36,(i+r)%2?0x7a7668:0x65614f,s*(2.6+i*.64+(r%2)*.3),.12+r*.22,0,(i*7%3-1)*.06);
 b(1.7,2.3,1.7,0x5c6660,-4.9,1.15,-1.9);b(1.9,.12,1.9,0xb8c2cc,-4.9,2.36,-1.9);b(.8,.7,.04,0x14181c,-4.9,1.5,-1.03);b(.16,1.15,.16,0x3a3e42,2.35,.57,.5);b(.16,1.15,.16,0x3a3e42,-2.35,.57,.5);const P=window.A7=new T.Group();for(let i=0;i<8;i++)b(.58,.11,.08,i%2?0xd8d8d4:0x8a2c24,-.3-i*.58,0,0,0,P);P.position.set(2.35,1.1,.5);G.add(P);b(.34,.18,.30,0x4a5240,-2.9,1.02,.05,.5);
 for(let i=0;i<6;i++){const w=new T.Mesh(new T.TorusGeometry(.34,.02,6,16),new T.MeshBasicMaterial({color:0x2a2c30}));w.rotation.y=Math.PI/2+.3;w.position.set(3.4+i*.36,1.15,.1);G.add(w)}
 G.position.set(-45,a.ph.floor(-45,104,3),104);G.rotation.y=.62;a.scene().add(G);G.updateMatrixWorld(true)""",
 tick="""const k=t/4.8;T7.visible=true;A7.rotation.z=-1.22*sm(.3,1.7,t)+Math.sin(t*5)*.02*sm(1.7,1.9,t);const L=(u,v)=>{const q=T7.localToWorld(T7.position.clone().set(u,0,v));return[q.x,a.ph.floor(q.x,q.z,3),q.z]};const c=L(mix(.9,.4,k),mix(9.2,8.2,k)),g=L(-.1,-8);return F.city({p:[c[0],c[1]+1.45,c[2]],at:[g[0],mix(3.6,4.2,k),g[2]],fov:44,P:[c[0],c[2]],warm:first?25:1,pre:()=>{for(let i=0;i<4;i++){const s=1.0+i*1.25+t*1.25,q=L(-.55+(i%2)*1.0,-s),r=T7.rotation.y+Math.PI;F.act('s'+i,['man_a','man_b'][i%2],q[0],q[1],q[2],r,{v:1.25,warm:first,pose:{spine:[.14,0,0]}})}}})""",
 ink=lambda t:dict(pal=COLD,gain=1.6,skyLo=.05,skyGain=.62,fogTone=.42,fogK=1/46,fog0=9,snowG=.85,hz=.2),snow=lambda t:dict(amt=1.15,soot=.55,big=1.3,wind=(-.45,.28)))

# 5б. Марат закрывает дверь
SHOTS['E2']=dict(dur=4.6,setup="""const R=F.R5=F.room(),S=R.S;const K=0x6d6f70;S.add(F.box(4.2,3.2,.3,K,-3.1,1.6,-1.6),F.box(4.2,3.2,.3,K,3.1,1.6,-1.6),F.box(2.2,.9,.3,K,0,2.75,-1.6));for(const s of[-1,1])S.add(F.box(.12,2.3,.44,0x2c2f31,1.0*s,1.12,-1.58));S.add(F.box(2.1,.12,.44,0x2c2f31,0,2.27,-1.58));
 const bg=new T.Mesh(new T.PlaneGeometry(6,5),new T.MeshBasicMaterial({color:0x9fb0c6}));bg.position.set(0,1.6,-2.95);S.add(bg);for(let i=0;i<5;i++)S.add(F.box(1.9,.16,.30,0x8c9092,0,.08+i*.16,-1.95-i*.2));
 const m=R.m=F.bdy('man_mar',{lu:[-.95,0,-.25],lf:[-1.25,.5,0],ru:[-1.05,0,.10],rf:[-.35,0,0],neck:[.02,.25,0]});m.position.set(.40,0,-1.02);m.rotation.y=-.35;S.add(m);const g=R.g=F.fig('girl');g.scale.setScalar(.84);g.position.set(.64,.60,-.80);g.rotation.y=-.9;S.add(g);
 const D=R.d=new T.Group();D.position.set(-.98,0,-1.40);D.add(F.box(1.94,2.2,.12,0x54585a,.97,1.12,0),F.box(1.7,.10,.05,0x3a3d3f,.97,1.75,.08),F.box(1.7,.10,.05,0x3a3d3f,.97,.45,.08));const w=R.w=new T.Mesh(new T.TorusGeometry(.20,.026,8,24),new T.MeshStandardMaterial({color:0xa06a3a}));w.position.set(1.55,1.12,.16);D.add(w);S.add(D);D.traverse(o=>o.castShadow=false);R.l=R.lamp(-1.25,1.45,.25,15);R.amb.intensity=.5;const c=R.c=new T.DirectionalLight(0x9fb8d8,1.6);c.position.set(-.5,3.4,-2.9);c.target.position.set(0,0,1);S.add(c,c.target)
 for(const[k,x,z,r]of[['man_b',-2.5,-.2,2.2],['man_k',-3.1,.5,2.0],['man_a',2.6,.2,-2.2]]){const q=F.bdy(k,{spine:[.18,0,0],neck:[.15,0,0]});q.position.set(x,0,z);q.rotation.y=r;S.add(q)}""",
 tick="""const R=F.R5,q=sm(1.6,4.0,t);R.d.rotation.y=-1.45*(1-q);R.c.intensity=1.6*(1-.9*q);R.l.intensity=15*F.fk(t);R.w.rotation.z=t>4?-(t-4)*4:0;R.m.position.x=.40+.10*q;if(R.n!==(t*12|0)){R.n=t*12|0;R.m.re({neck:[.02,mix(.25,-.35,sm(.8,1.8,t)),0],head:[.05,mix(.2,-.2,sm(.8,1.8,t)),0],spine:[.02+.015*Math.sin(t*2),mix(0,.18,q),0]})}const k=t/4.6;return F.shootS(R.S,F.cam([mix(-.7,-.35,k),1.5,mix(3.0,2.6,k)],[mix(.12,.28,k),1.22,-1.3],42))""",
 ink=lambda t:dict(pal=mixl(FIRE,NIGHT,.35),warmC=1.0,gain=1.55,snowG=0,fogK=0,vig=.8,edge=.9,dark=sm(4.35,4.6,t)),snow=lambda t:dict(amt=.22*(1-sm(1.6,3.6,t)),soot=.8,wind=(.05,.2)))
S6SET=r'''F.studio();const S=F.S6=new T.Scene();S.add(F.box(12,6,.2,0x9c9284,0,2.8,-1.6),F.box(12,.2,8,0x4a4038,0,-.1,1.6),F.box(12,.16,.06,0x5a5048,0,.12,-1.47));
 for(let i=0;i<6;i++)S.add(F.box(.03,5.6,.02,0x7a7062,-4.6+i*1.9,2.8,-1.49));S.add(F.box(1.2,.72,.65,0x3a322a,1.55,.36,-1.0),F.cyl(.16,.13,.26,0x9a9a96,1.3,.85,-.95),F.cyl(.05,.05,.13,0xb0a898,1.75,.79,-.85),F.box(.9,1.25,.05,0x20242a,3.3,2.25,-1.48),F.box(1.02,.07,.10,0x6a6054,3.3,2.9,-1.46),F.box(1.02,.07,.10,0x6a6054,3.3,1.6,-1.46),F.box(.06,1.3,.08,0x6a6054,3.3,2.25,-1.45));
 const w=F.bdy('man_b',{ru:[-.78,0,.60],rf:[-1.30,0,.85],lu:[-.78,0,-.60],lf:[-1.30,0,-.85],neck:[.12,0,0],head:[.08,0,0]});w.position.set(-.35,0,-.30);w.rotation.y=.95;w.castShadow=false;S.add(w);F.w6=w;const mug=F.cyl(.05,.043,.11,0xe0d8c8,0,0,0);w.updateMatrixWorld(true);{const J=w.b.J,l=J.lh.localToWorld(new T.Vector3(0,-.05,0)),q=J.rh.localToWorld(new T.Vector3(0,-.05,0));mug.position.copy(l.add(q).multiplyScalar(.5)).applyMatrix4(w.matrixWorld)}mug.castShadow=false;S.add(mug);
 S.add(F.cyl(.34,.30,.55,0x35302c,1.15,.27,1.35,0,0,22),F.cyl(.30,.30,.02,0xffa040,1.15,.56,1.35,0,0,22));
 S.add(new T.HemisphereLight(0x7f96b8,0x20242c,.7));const p=new T.PointLight(0xff8a36,30,14,1.35);p.position.set(1.15,.72,1.35);p.castShadow=false;S.add(p);F.p6=p;
 const L=F.L6=new T.Vector3(1.15,.66,1.35),zw=-1.48;const M=new T.Matrix4();const dz=L.z-zw;M.set(dz,0,-L.x,L.x*zw, 0,dz,-L.y,L.y*zw, 0,0,-zw,L.z*zw, 0,0,-1,L.z);F.M6=M;
 const a0=new T.Scene();a0.background=new T.Color(0xffffff);const bm=new T.MeshBasicMaterial({color:0,side:2,depthTest:false});
 const mk=(g,mx)=>{const s=new T.Scene();s.background=new T.Color(0xffffff);const m=new T.Mesh(g,bm);m.matrixAutoUpdate=false;m.frustumCulled=false;m.matrix.copy(M).multiply(mx);s.add(m);s.m=m;s.mx=mx;return s};
 F.A6=mk(w.geometry,new T.Matrix4().makeRotationY(.95).setPosition(-.35,0,-.30));
 const e=a.L.b;e.root.position.set(0,0,0);e.root.rotation.set(0,0,0);e.root.scale.setScalar(1);F.b6=e;for(let i=0;i<30;i++)e.animate(.05,'attack',0,.42,0);F.B6=mk(F.bake(e),new T.Matrix4());F.F6=new T.Scene();F.F6.background=new T.Color(0xffffff);const wf=new T.Mesh(w.geometry,bm);wf.position.copy(w.position);wf.rotation.copy(w.rotation);F.F6.add(wf);const mf=mug.clone();mf.material=bm;F.F6.add(mf);const tb=F.box(1.2,.72,.65,0,1.55,.36,-1.0);tb.material=bm;const pt=F.cyl(.16,.13,.26,0,1.3,.85,-.95);pt.material=bm;const fl=F.box(12,.2,8,0,0,-.1,1.6);fl.material=bm;const st=F.cyl(.34,.30,.55,0,1.15,.27,1.35,0,0,22);st.material=bm;F.F6.add(tb,pt,fl,st)'''
S6TICK=FL+r'''const R=F.studio(),k=sm(0,6.6,t),C=new T.PerspectiveCamera(mix(37,33,k),innerWidth/innerHeight,.05,50);C.position.set(mix(1.0,.45,k),mix(1.35,1.5,k),mix(5.6,5.1,k));C.lookAt(mix(.35,-.25,k),mix(1.35,1.62,k),-1.2);F.p6.intensity=30*fk(t);
 const u=sm(2.5,5.2,t),e=F.b6;if((F.n6=(F.n6||0)+1)%3===1||first){e.animate(.12,'attack',0,.30+.16*Math.sin(t*2.6),0);const m=F.B6.m;m.geometry.dispose();m.geometry=F.bake(e);const s=mix(.60,.68,u);m.matrix.copy(F.M6).multiply(new T.Matrix4().makeRotationY(1.05).scale(new T.Vector3(s,s,s)).setPosition(-.42,-.02,-.36))}
 const r=F.shootS(F.S6,C);for(const s of[F.A6,F.B6,F.F6]){R.render(s,C);r.splice(r.length-1,0,R.domElement.toDataURL('image/jpeg',.9))}return r'''
# 7. Кто пил чёрный снег: на стене тень человека становится чужой
def comp6(M,ims,info,t):
    import cv2,numpy as np
    col,dep,A,B,F=ims[0],ims[1],ims[2][:,:,0],ims[3][:,:,0],ims[4][:,:,0]
    sd=lambda m:(lambda b:cv2.distanceTransform(b,cv2.DIST_L2,3)-cv2.distanceTransform(1-b,cv2.DIST_L2,3))((m<128).astype(np.uint8))
    k=sm(2.5,5.2,t);k=min(1,max(0,k+.05*math.sin(t*19)*(k>.05)*(k<.95)));d=sd(A)*(1-k)+sd(B)*k;m=np.clip(d/5+.5,0,1);wall=(F>128)
    s=cv2.GaussianBlur((m*wall).astype(np.float32),(0,0),1.6)[...,None];c=(col*(1-s*.93)).astype(np.uint8)
    return M.grade(np.ascontiguousarray(c),dep,info,SHOTS['G1']['ink'](t),t)
SHOTS['G1']=dict(dur=6.6,setup=S6SET,tick=S6TICK,ink=lambda t:dict(pal=FIRE,warmC=.55,gain=1.5,snowG=0,fogK=0,win=0,vig=.8,edge=.9,dark=1-sm(0,.3,t)),comp=comp6)
def eyes2(M,O,t):
    H,W=O.shape[:2];k=sm(1.55,1.75,t)*(1-sm(2.32,2.36,t))+sm(2.42,2.46,t)
    if k>0:
        for x,y,d in M.INFO[13]: glow(O,(x*.5+.5)*W,(-y*.5+.5)*H,.0105*H/d*1.0,k,c=(150,190,230),core=(236,244,252))
    return O
SHOTS['G2']=dict(dur=3.4,setup="""const S=F.S7=new T.Scene();F.studio();S.add(F.box(12,6,.2,0x6c6860,0,2.4,-1.5));const b=F.m7=F.bdy('man_k',{});{const g=b.b.mesh.geometry.clone(),p=g.attributes.position,c=g.attributes.color,q=new Float32Array(p.count*3);for(let i=0;i<p.count;i++){const k=p.getY(i)<1.50?.30:1;q[i*3]=c.getX(i)*k;q[i*3+1]=c.getY(i)*k;q[i*3+2]=c.getZ(i)*k*1.1}g.setAttribute('color',new c.constructor(q,3));b.b.mesh.geometry=g}S.add(b);S.add(F.a7=new T.HemisphereLight(0x7f96b8,0x20242c,.5));const p=F.p7=new T.PointLight(0xff8a36,9,8,1.4);p.position.set(.75,1.0,.95);p.castShadow=true;S.add(p);const c=new T.DirectionalLight(0x9fc0e8,1.5);c.position.set(-3,2.4,1.2);S.add(c)""",
 tick="""const u=sm(.9,1.9,t),j=Math.sin(t*41)*.012*(1-u);F.sc7??=(()=>{const g=new T.Group();for(let i=0;i<3;i++){const m=new T.Mesh(new T.TorusGeometry(.088+i*.010,.030,10,26),new T.MeshStandardMaterial({color:0x4a3a34,roughness:1}));m.rotation.set(Math.PI/2-.16+i*.1,i*.07,0);m.position.set(0,-.012-i*.024,.012);m.scale.set(1,1.12,1);g.add(m)}F.S7.add(g);return g})();F.m7.re({spine:[mix(.42,.10,u),0,0],chest:[mix(.30,.04,u)+j,0,0],neck:[mix(.45,-.02,u),j*2,0],head:[mix(.42,.06,u),j*2,.02],lu:[-.5,0,-.3],ru:[-.5,0,.3],lf:[-1.3,0,0],rf:[-1.3,0,0]});F.p7.intensity=9*F.fk(t)*(1-.75*sm(1.4,2.3,t));{const J=F.m7.b.J.neck;F.sc7.position.copy(J.localToWorld(new T.Vector3(0,.035,0)));F.sc7.quaternion.copy(J.getWorldQuaternion(F.sc7.quaternion.clone()))}const C=F.cam([.16,1.52,mix(1.62,1.18,sm(0,3.4,t))],[.0,mix(1.46,1.60,u),0],34);const r=F.shootS(F.S7,C);const hd=F.m7.b.J.head;const e=window.EY||[.0325,.072,.098];r[r.length-1].push([-1,1].map(s=>{const v=hd.localToWorld(new T.Vector3(s*e[0],e[1],e[2]));const d=v.distanceTo(C.position);v.project(C);return[v.x,v.y,d]}));return r""",
 ink=lambda t:dict(pal=mixl(FIRE,COLD,sm(1.2,2.4,t)),warmC=.7,gain=1.5,snowG=0,fogK=0,vig=.95,edge=.9,dark=sm(3.2,3.4,t)),post=eyes2)
# 8. Три года: вода, шахматы, пустые койки
SHOTS['H2']=dict(dur=2.9,setup="""const R=F.R8=F.room(),S=R.S;R.table(0,0,2.2,.9);const gl=(c,o)=>new T.MeshStandardMaterial({color:c,roughness:.35,transparent:o<1,opacity:o});const y0=.765;
 const cyl=(r0,r1,h,c,x,y,z,o=1)=>{const m=new T.Mesh(new T.CylinderGeometry(r0,r1,h,22),gl(c,o));m.position.set(x,y,z);m.castShadow=o===1;m.receiveShadow=true;S.add(m);return m};
 cyl(.10,.085,.17,0x8fb6c8,0,y0+.085,0,.35);R.wt=cyl(.083,.080,.10,0x9fc4d8,0,y0+.055,0);for(const x of[-.17,.17])S.add(F.box(.025,.62,.025,0x4a3828,x,y0+.31,-.02));S.add(F.box(.40,.025,.10,0x4a3828,0,y0+.36,-.02));
 cyl(.125,.03,.17,0x1a1a1c,0,y0+.42,0);cyl(.128,.124,.05,0x9a9282,0,y0+.525,0);cyl(.130,.128,.06,0x2a2a2c,0,y0+.58,0);cyl(.022,.022,.06,0x707678,0,y0+.32,0);for(let i=0;i<9;i++){const q=i*2.4,m=F.box(.05+i%3*.012,.05,.055,0xcfe2ee,Math.cos(q)*.07*(i>4?.4:1),y0+.63+(i>4?.05:0),Math.sin(q)*.07*(i>4?.4:1),q,q*.7,q*.3);S.add(m)}
 R.dr=F.gl(0xe4f2fa,.010);S.add(R.dr);S.add(F.box(.26,.20,.22,0x2c3034,-.62,y0+.10,-.05,.3));for(let i=0;i<4;i++)S.add(F.box(.09,.07,.08,0x9fb4c4,-.68+i%2*.11,y0+.22+(i>1)*.04,-.05+(i%3)*.05,i));R.can(.72,y0,-.10,.5);R.l=R.lamp(.42,y0,-.36,5);R.amb.intensity=.45;const m=R.m=F.bdy('man_mar',{spine:[.32,0,0],chest:[.18,0,0],neck:[.22,0,0],lu:[-.7,0,-.2],ru:[-.7,0,.2],lf:[-1.0,0,0],rf:[-1.0,0,0]});m.position.set(-.15,0,-.78);S.add(m)""",
 tick="""const R=F.R8,p=(t*1.25+.2)%1,y0=.765;R.dr.visible=p<.75;R.dr.position.set(0,y0+.285-.19*Math.pow(p/.75,2),0);R.wt.scale.y=1+.04*Math.exp(-((p-.78)%1+1)%1*9);R.l.intensity=5*F.fk(t);const k=t/2.9;return F.shootS(R.S,F.cam([mix(-.42,-.28,k),1.20,mix(1.34,1.22,k)],[.02,1.10,0],36))""",
 ink=lambda t:dict(pal=mixl(FIRE,COLD,.35),warmC=.55,gain=1.5,snowG=0,fogK=0,vig=.8,edge=.85))
SHOTS['H3']=dict(dur=3.4,setup="""const R=F.R9=F.room(),S=R.S;R.table(0,0,1.0,.8,.70);const y=.735;for(let i=0;i<8;i++)for(let j=0;j<8;j++)S.add(F.box(.052,.012,.052,(i+j)%2?0xd8c8a4:0x4a3424,-.182+i*.052,y,-.182+j*.052));const pc=(i,j,c,h)=>{const x=-.182+i*.052,z=-.182+j*.052;const g=new T.Group();g.add(F.cyl(.013,.019,h,c,0,h/2,0,0,0,10));const b=new T.Mesh(new T.SphereGeometry(.013,10,8),new T.MeshStandardMaterial({color:c}));b.position.y=h;b.castShadow=true;g.add(b);g.position.set(x,y+.006,z);S.add(g);return g};
 for(const[i,j,h]of[[0,0,.07],[1,2,.05],[2,1,.05],[4,0,.10],[5,2,.05],[7,1,.05],[6,3,.07]])pc(j,i,0x241a14,h);for(const[i,j,h]of[[0,6,.05],[2,5,.05],[3,7,.10],[4,4,.05],[6,6,.05],[7,7,.07]])pc(j,i,0xe8dcc0,h);R.pc=pc(5,3,0xe8dcc0,.07);
 R.chair(-.86,0,Math.PI/2);const m=R.m=F.bdy('man_mar',{...F.SIT,hy:.52,spine:[.26,0,0],chest:[.16,0,0],neck:[.12,0,0],ru:[-.85,0,.35],rf:[-1.2,0,0],lu:[-.75,0,-.1],lf:[-.95,0,0]});m.position.set(-.86,0,0);m.rotation.y=Math.PI/2;S.add(m);S.add(F.box(.46,.34,.46,0x5a4634,.80,.17,0));const g=R.g=F.fig('girl');g.position.set(.76,.02,0);g.rotation.y=-Math.PI/2;S.add(g);
 R.bunk(-2.4,-2.6,3,[1,0,1]);R.bunk(.2,-2.6,3,[0,1,0]);R.bunk(2.8,-2.6,3,[1,0,0]);R.l=R.lamp(.30,.735,-.33,6);R.amb.intensity=.4""",
 tick="""const R=F.R9,u=sm(1.0,1.9,t),v=sm(2.1,2.6,t);if(R.n!==(t*12|0)){R.n=t*12|0;R.m.re({lu:[mix(-.75,-1.18,u-.7*v),0,mix(-.1,.10,u)],lf:[mix(-.95,-.42,u-.7*v),0,0],head:[.10+.10*u-.16*v,0,0],spine:[.26+.10*u-.08*v,0,0]})}R.pc.position.x=-.182+.052*mix(5,4,u*(1-0*v));R.pc.position.y=.741+.05*Math.sin(Math.PI*u);R.g.rotation.x=0;R.g.rotation.z=.05*v;R.l.intensity=6*F.fk(t);const k=t/3.4;return F.shootS(R.S,F.cam([mix(.10,-.05,k),1.34,mix(2.35,2.1,k)],[-.02,.98,-.2],40))""",
 ink=lambda t:dict(pal=FIRE,warmC=.55,gain=1.6,snowG=0,fogK=0,vig=.8,edge=.85))
SHOTS['H4']=dict(dur=3.6,setup="""const R=F.R10=F.room(),S=R.S;R.B=[];const cs=[0x6d5a4a,0x50606a,0x5c6450,0x7a5a4a];for(let c=0;c<5;c++){const x=-4+c*2.05,z=-2.45;R.bunk(x,z,3,[0,0,0]);for(let i=0;i<3;i++){const y=.42+i*.86,g=new T.Group();g.add(F.box(1.74,.13,.70,cs[(c+i)%4],.04,.09,0),F.box(.34,.12,.5,0xa8a090,-.72,.20,0),F.box(1.2,.20,.46,cs[(c+i+1)%4],.22,.22,.02));g.position.set(x,y,z);S.add(g);R.B.push(g)}}R.l=R.lamp(-2.2,1.95,.9,26);R.amb.intensity=1.1;R.k=[7,2,12,4,14,9,0,11,5,13]""",
 tick="""const R=F.R10,k=sm(0,3.6,t),x=mix(-2.6,2.2,k);R.B.forEach((g,i)=>g.visible=true);R.k.forEach((i,j)=>{if(t>.45+j*.27)R.B[i].visible=false});const n=(t-.45)/.27,f=n>0&&n<10&&n%1<.22?.35:1;R.l.position.x=x-.2;R.l.intensity=26*F.fk(t)*f;R.amb.intensity=1.1*(.4+.6*f);return F.shootS(R.S,F.cam([x,1.5,2.6],[x+.35,1.25,-2.4],50))""",
 ink=lambda t:dict(pal=mixl(FIRE,COLD,.25+.35*sm(0,3.4,t)),warmC=.45,gain=1.5,snowG=0,fogK=0,vig=.9,edge=.9,dark=sm(3.35,3.6,t)))
# 9–10. Рация
DESK="""const R=F.room(),S=R.S;R.table(.35,-2.15,1.9,.75);const y0=.765;R.radio(.25,y0,-2.28,-.05);R.chair(.15,-1.25,Math.PI);R.chair(1.75,-1.55,-2.2);R.l=R.lamp(-.36,y0,-2.2,7);R.amb.intensity=1.0;S.add(F.box(.30,.03,.22,0xb8b0a0,.86,y0+.015,-2.05,.3),F.cyl(.04,.036,.09,0xb0a898,.72,y0+.045,-2.38));R.bunk(-3.2,-2.5,3,[0,1,0]);
 R.nt=[];for(let i=0;i<60;i++){const g5=Math.floor(i/5),j=i%5,x=1.25+(g5%4)*.30,y=2.15-Math.floor(g5/4)*.24;const m=j<4?F.box(.012,.15,.01,0xe0d8c8,x+j*.045,y,-2.995,0,0,.05*Math.sin(i*3)):F.box(.012,.24,.01,0xe0d8c8,x+.065,y,-2.995,0,0,1.15);m.material=R.nm??=new T.MeshBasicMaterial({color:0xb9ab92});S.add(m);R.nt.push(m)}
"""
SHOTS['I1']=dict(dur=8.8,setup=DESK+"""F.R11=R;const m=R.m=F.bdy('man_a',{...F.SIT,hy:.52,spine:[.24,0,0],chest:[.16,0,0],neck:[.10,0,0],ru:[-.95,0,.10],rf:[-.55,0,0],lu:[-.6,0,-.2],lf:[-1.2,0,0]});m.position.set(.15,0,-1.28);m.rotation.y=Math.PI;S.add(m)""",
 tick="""const R=F.R11,N=5,L=8.8/N,n=Math.min(N-1,t/L|0),u=t-n*L,c=[0xffa050,0xffb060,0xff9040,0xffa858,0xff8838][n];R.l.color.setHex(c);R.l.intensity=[8,6.6,7.4,5.2,4.4][n]*F.fk(t);R.nt.forEach((m,i)=>m.visible=i<12+n*12);R.can1??=R.can(1.15,0,-1.0,.4);R.can1.visible=n%2===0;const q=Math.sin(t*1.7+n)*.5+Math.sin(t*.7)*.5;R.knob.rotation.y=q*2.2;R.needle.position.x=-.09+q*.10;
 if(R.n!==(t*12|0)){R.n=t*12|0;R.m.re({ru:[-.95+.03*Math.sin(t*3),0,.10],rf:[-.55+.05*Math.sin(t*2.3),0,0],spine:[.20+n*.045+.02*Math.sin(t*1.2),0,[0,.03,-.03,.04,0][n]],neck:[.10+n*.05,[0,.2,-.15,.1,0][n],0],head:[.05+n*.05,[0,.15,-.1,.05,0][n],0]})}
 const k=t/8.8;return F.shootS(R.S,F.cam([mix(-1.05,-.62,k),mix(1.62,1.50,k),mix(.62,-.02,k)],[mix(.42,.36,k),mix(1.18,1.10,k),-2.3],44))""",
 ink=lambda t:dict(pal=mixl(FIRE,NIGHT,.18*min(4,int(t/1.76))*.6),warmC=.55,gain=1.55,snowG=0,fogK=0,vig=.85,edge=.85,dark=max(1-sm(0,.4,t),max([0]+[.92*math.exp(-abs(t-1.76*i)*13) for i in range(1,5)]))))
def led(M,O,t):
    H,W=O.shape[:2];x,y,d=M.INFO[13][0];k=sm(2.7,2.85,t)*(.86+.18*math.sin(t*13))*(1-sm(6.5,6.9,t)*0)
    M.LL=(x,y,d,k)
    if k>0: glow(O,(x*.5+.5)*W,(-y*.5+.5)*H,.0165*H/d,k,c=(255,56,16),core=(255,132,84))
    return O
SHOTS['J1']=dict(dur=7.4,setup=DESK+"""F.R12=R;R.can(1.30,y0,-2.10,.5);R.nt.forEach(m=>m.visible=true);R.g2=new T.PointLight(0xffa030,0,4,1.5);S.add(R.g2);S.add(F.box(.36,.05,.30,0x5c4a38,1.76,.50,-1.52,.4))""",
 tick="""const R=F.R12,k=sm(0,5.4,t),o=sm(2.7,2.9,t);R.led.material.color.setHex(o>.5?0xff6030:0x301008);R.g2.position.set(.48,1.02,-1.95);R.g2.intensity=2.7*o*(.85+.15*Math.sin(t*13));const ou=t<1.5?1:t<2.05?(Math.sin(t*61)>.2?.8:.15):0;R.l.intensity=5.5*ou*F.fk(t);R.amb.intensity=mix(1.0,.62,1-ou);R.bulb.material.color.setHex(ou>.5?0xffd9a0:0x1a1612);R.needle.position.x=-.02+(o?Math.sin(t*21)*.012*Math.exp(-(t-2.8)*.5):0);
 const C=F.cam([mix(2.05,.50,k),mix(1.62,1.10,k),mix(.25,-1.42,k)],[mix(1.35,.34,k),mix(.78,.94,k),-2.2],mix(46,34,k));const r=F.shootS(R.S,C);r[r.length-1].push([F.pt(R.led,C)]);return r""",
 ink=lambda t:dict(pal=mixl(FIRE,NIGHT,.45+.55*sm(1.4,2.1,t)),warmC=mix(.8,1.5,sm(2.6,3.0,t)),gain=1.9,snowG=0,fogK=0,vig=.95,edge=.85,dark=max(1-sm(0,.4,t),sm(6.2,6.9,t))),post=led)
SHOTS['X']=dict(dur=9,setup="F.eveOff()",tick="const q=window.X0||{};return F.city({p:q.p,at:q.at,fov:q.fov||55,P:q.P,warm:first?25:1,tint:q.tint})",ink=lambda t:dict(pal=COLD,gain=1.2,skyLo=.1))
