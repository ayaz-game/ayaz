async()=>{const a=ayaz,T=await import('https://cdn.jsdelivr.net/npm/three@0.186.1/build/three.module.js');
a.newGame();for(const k of ['free','see','a1','r0','walk'])a.fl.add(k);a.setMode('play');document.getElementById('hud').style.opacity=0;
const DM=SM=>new SM({side:2,vertexShader:`varying vec3 vv;
#include <common>
#include <skinning_pars_vertex>
void main(){
#include <skinbase_vertex>
#include <begin_vertex>
#include <skinning_vertex>
#include <project_vertex>
vv=mvPosition.xyz;}`,fragmentShader:`varying vec3 vv;void main(){vec3 n=normalize(cross(dFdx(vv),dFdy(vv)));if(n.z<0.)n=-n;vec3 w=(vec4(n,0.)*viewMatrix).xyz;float d=clamp(log2(1.+length(vv))/9.,0.,.9999)*255.;d=min(d,254.9);gl_FragColor=vec4(floor(d)/255.,fract(d),abs(w.y)>.7?1.:(atan(w.x,w.z)/6.2831853+.5)*.9,1.);}`});
const info=c=>{c.updateMatrixWorld();const e=c.matrixWorld.elements;return[c.fov,e[12],e[13],e[14],e[0],e[1],e[2],e[4],e[5],e[6],e[8],e[9],e[10]]};
const F=window.F={T,t:0,S:{},base:a.statues.map(q=>({...q}))};
F.st=()=>a.statues.filter(q=>!q.gone&&!q.sit&&!(q.y>5));
F.reset=()=>{a.statues.forEach((q,i)=>Object.assign(q,F.base[i]))};
// кадр города: свободная камера
F.city=(o)=>{const P=a.P,c=o.p,g=o.at;Object.assign(P,{x:o.P?o.P[0]:c[0],z:o.P?o.P[1]:c[2],hp:100,heat:100,gun:false,flash:false,noise:0,vx:0,vz:0});P.y=o.P?.[2]??Math.max(0,c[1]-1.6);P.yaw=Math.atan2(-(g[0]-c[0]),-(g[2]-c[2]));P.pitch=0;
 for(const e of a.en)e.b&&(e.b.root.visible=false);const n=o.warm||1;for(let i=0;i<n;i++)a.visuals(o.dt||.04);for(const e of a.en)if(!e.film)e.b.root.visible=false;o.pre?.();
 const cam=a.cam;cam.fov=o.fov||55;cam.near=.08;cam.updateProjectionMatrix();cam.position.set(...c);cam.up.set(Math.sin(o.roll||0),Math.cos(o.roll||0),0);cam.lookAt(...g);cam.updateMatrixWorld();
 const sc=a.scene();const hid=[];sc.traverse(o=>{if(o.isPoints&&o.visible){hid.push(o);o.visible=false}});a.draw();const col=a.R.domElement.toDataURL('image/jpeg',.93);
 let SM=null;const h2=[];sc.traverse(o=>{const m=o.material;if(!m)return;if(m.isShaderMaterial&&!SM)SM=m.constructor;if(o.visible&&(m.alphaTest>0||m.transparent||m.isShaderMaterial||o.isSprite)){h2.push(o);o.visible=false}});F.M??=DM(SM);
 const bg=sc.background;sc.background=null;sc.overrideMaterial=F.M;const R=a.R;R.setRenderTarget(null);R.setClearColor(0xffffff,1);R.clear();R.render(sc,cam);const dep=R.domElement.toDataURL('image/png');sc.overrideMaterial=null;sc.background=bg;let tin=null;if(o.tint){const M=F.MK??=new (a.statues[0]?T.MeshBasicMaterial:T.MeshBasicMaterial)({color:0,side:2});const R=a.R;sc.background=null;sc.overrideMaterial=M;R.setClearColor(0,1);R.clear();R.render(sc,cam);sc.overrideMaterial=null;const H=[];sc.traverse(q=>{if((q.isMesh||q.isPoints||q.isSprite)&&q.visible){H.push(q);q.visible=false}});const W=[];for(const id of o.tint){const b=F.AC[id]?.b;if(!b)continue;b.mesh.visible=true;W.push([b.mesh,b.mesh.material]);b.mesh.material=F.MV??=new T.MeshBasicMaterial({vertexColors:true,side:2})}R.autoClear=false;R.render(sc,cam);R.autoClear=true;for(const[m,q]of W){m.material=q}for(const q of H)q.visible=true;for(const[m]of W)m.visible=true;sc.background=bg;tin=R.domElement.toDataURL('image/png')}
 for(const o of h2)o.visible=true;for(const o of hid)o.visible=true;const I=info(cam);if(o.glow)I.push(o.glow().map(v=>{const d=v.distanceTo(cam.position);v.project(cam);return[v.x,v.y,d]}));return tin?[col,dep,tin,I]:[col,dep,I]};
F.hand=(id,n='rh',dy=-.11)=>{const b=F.AC[id].b,v=b.root.position.clone().set(0,dy,.05);return b.J[n].localToWorld(v)};
// павильон: своя сцена с настоящими тенями
F.studio=()=>{if(F.R2)return F.R2;const R=F.R2=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(innerWidth,innerHeight,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;F.M2=DM(T.ShaderMaterial);return R};
F.geo=k=>{const g=typeof k==='string'?a.Geo_[k]:k,q=new T.BufferGeometry();for(const n of['position','normal','color'])if(g.attributes[n]){const s=g.attributes[n];q.setAttribute(n,new T.BufferAttribute(s.array,s.itemSize,s.normalized))}q.index=g.index?new T.BufferAttribute(g.index.array,1):null;return q};
F.fig=(k,c)=>{const m=new T.Mesh(F.geo(k),new T.MeshStandardMaterial({color:c||0xffffff,vertexColors:!c,roughness:.95,side:2}));m.castShadow=m.receiveShadow=true;return m};
F.box=(w,h,d,c,x,y,z,ry=0,rx=0,rz=0)=>{const m=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshStandardMaterial({color:c,roughness:.9}));m.position.set(x,y,z);m.rotation.set(rx,ry,rz);m.castShadow=m.receiveShadow=true;return m};
F.cyl=(r0,r1,h,c,x,y,z,rx=0,rz=0,n=14)=>{const m=new T.Mesh(new T.CylinderGeometry(r0,r1,h,n),new T.MeshStandardMaterial({color:c,roughness:.8}));m.position.set(x,y,z);m.rotation.set(rx,0,rz);m.castShadow=m.receiveShadow=true;return m};
// поза монстра → неподвижная геометрия
F.bake=(b)=>{b.root.updateMatrixWorld(true);const m=b.mesh,g=m.geometry,n=g.attributes.position.count,p=new Float32Array(n*3),v=m.position.clone();for(let i=0;i<n;i++){m.getVertexPosition(i,v);p[i*3]=v.x;p[i*3+1]=v.y;p[i*3+2]=v.z}const q=new T.BufferGeometry();q.setAttribute('position',new T.BufferAttribute(p,3));if(g.attributes.color)q.setAttribute('color',new T.BufferAttribute(g.attributes.color.array,g.attributes.color.itemSize,g.attributes.color.normalized));q.index=g.index?new T.BufferAttribute(g.index.array,1):null;q.computeVertexNormals();return q};
F.shootS=(S,cam)=>{const R=F.studio();R.setClearColor(0x000000,1);R.render(S,cam);const col=R.domElement.toDataURL('image/jpeg',.94);const h=[];S.traverse(o=>{if(o.isMesh&&o.visible&&o.userData.nd){h.push(o);o.visible=false}});S.overrideMaterial=F.M2;R.setClearColor(0xffffff,1);const sh=R.shadowMap.autoUpdate;R.shadowMap.autoUpdate=false;R.render(S,cam);const dep=R.domElement.toDataURL('image/png');R.shadowMap.autoUpdate=sh;S.overrideMaterial=null;for(const o of h)o.visible=true;return[col,dep,info(cam)]};

// —— новый мультик: двор вечером, люди-актёры ——
F.Body=(()=>{const e=a.spawn('w',0,0,0,0);const B=e.b.constructor;e.b.root.visible=false;const i=a.en.indexOf(e);if(i>=0)a.en.splice(i,1);return B})();
F.AC={};F.act=(id,k,x,y,z,r,o={})=>{let q=F.AC[id];if(!q){q=F.AC[id]={b:new F.Body(k),k};a.scene().add(q.b.root)}const b=q.b;b.root.position.set(x,y,z);b.root.rotation.set(0,r,0);b.root.scale.setScalar(o.s||1);b.root.visible=true;q.on=1;b.animate(o.dt??.0417,o.arm||'',o.v||0,o.cr||0,o.lk||0);if(o.warm)for(let i=0;i<20;i++)b.animate(.05,o.arm||'',o.v||0,o.cr||0,o.lk||0);if(o.pose)F.pose(b,o.pose);if(b.mat.uP){const u=b.mat.uP.value;if(u&&o.p)Array.isArray(o.p)&&u.set?.(...o.p)}return b};
F.hideAll=()=>{for(const k in F.AC)F.AC[k].b.root.visible=false};
F.eve=(lv=1,tw=1,dk=0)=>{const O=a.PO;O.lv=1;O.gl=lv;O.tw=tw;O.dk=dk;a.U.uLv2.value=lv;a.U.uLive.value=1;a.SUF.yd.uFac.value=a.yd.T.a;a.areas.yd.position.z=17000;a.areas.yd.updateMatrixWorld(true);a.yd.apa.visible=true};
F.eveOff=()=>{const O=a.PO;O.lv=O.gl=O.tw=O.dk=0;a.U.uLive.value=0;a.SUF.yd.uFac.value=a.yd.T.b;a.areas.yd.position.z=0;a.areas.yd.updateMatrixWorld(true)};

F.near=async(x,z)=>{Object.assign(a.P,{x,z,y:0});for(let i=0;i<900;i++){a.CT.update(x,z,0,0,30);await new Promise(r=>setTimeout(r,6));if(i>20&&a.CT.all()&&a.CT.okAt(x,z,60))break}for(let i=0;i<4;i++)a.visuals(.04)};
F.pose=(b,p)=>{for(const k in p){if(k==='hy')b.J.hips.position.y=p[k];else if(b.J[k])b.J[k].rotation.set(...p[k])}b.root.updateMatrixWorld(true);return b};
F.SIT={hy:.50,hips:[0,0,0],spine:[.10,0,0],chest:[.12,0,0],lt:[-1.5,0,.06],rt:[-1.5,0,-.06],ls:[1.45,0,0],rs:[1.45,0,0],lft:[0,0,0],rft:[0,0,0]};
// человек для павильона: тело игры в нужной позе, застывшее в сетку
F.bdy=(k,p,arm='')=>{const b=new F.Body(k);for(let i=0;i<40;i++)b.animate(.05,arm,0,0,0);F.pose(b,p||{});const g=F.bake(b),m=F.fig(g);m.b=b;m.re=q=>{F.pose(b,q);const n=F.bake(b);m.geometry.dispose();m.geometry=n};return m};
F.gl=(c,r)=>{const m=new T.Mesh(new T.SphereGeometry(r,14,10),new T.MeshBasicMaterial({color:c}));return m};
F.fk=q=>1+.10*Math.sin(q*17)+.07*Math.sin(q*31+1)+.05*Math.sin(q*53);
F.cam=(p,at,fov)=>{const C=new T.PerspectiveCamera(fov,innerWidth/innerHeight,.04,80);C.position.set(...p);C.lookAt(...at);C.updateMatrixWorld();return C};
F.pt=(o,C,v)=>{const q=(v?new T.Vector3(...v):new T.Vector3()).applyMatrix4(o.matrixWorld),d=q.distanceTo(C.position);q.project(C);return[q.x,q.y,d]};
// убежище: одна комната на все сцены про три года
F.room=()=>{const S=new T.Scene(),W=0x86827a,A=o=>{S.add(o);return o},R={S,A};
 A(F.box(12,.2,9,0x57534c,0,-.1,.5));A(F.box(12,3.2,.2,W,0,1.6,-3.1));A(F.box(.2,3.2,9,W,-5,1.6,.5));A(F.box(.2,3.2,9,W,5,1.6,.5));A(F.box(12,.2,9,0x55524c,0,3.1,.5));
 for(let i=0;i<5;i++)A(F.box(.22,.24,9,0x4a4741,-4+i*2,2.92,.5));A(F.cyl(.09,.09,12,0x4c5052,0,2.72,-2.85,0,Math.PI/2,12));A(F.cyl(.05,.05,12,0x5a4a3c,0,2.5,-2.9,0,Math.PI/2,10));
 R.bunk=(x,z,n=3,bl=[1,1,1])=>{const g=new T.Group();for(let i=0;i<n;i++){const y=.42+i*.86;g.add(F.box(1.9,.06,.8,0x3c3833,0,y,0));if(bl[i])g.add(F.box(1.74,.13,.70,[0x6d5a4a,0x50606a,0x5c6450][i%3],.04,y+.09,0),F.box(.34,.12,.5,0xa8a090,-.72,y+.20,0));else for(let j=0;j<5;j++)g.add(F.box(.03,.02,.76,0x22201d,-.7+j*.35,y+.045,0))}for(const a of[-.94,.94])for(const b of[-.38,.38])g.add(F.box(.05,n*.86+.2,.05,0x33302c,a,n*.43+.1,b));g.position.set(x,0,z);A(g);return g};
 R.chair=(x,z,r)=>{const g=new T.Group();g.add(F.box(.42,.05,.42,0x6a4e34,0,.46,0),F.box(.42,.32,.04,0x6a4e34,0,.80,-.20));for(const a of[-.18,.18])for(const b of[-.18,.18])g.add(F.box(.045,b<0?.96:.46,.045,0x553e2a,a,b<0?.48:.23,b));g.position.set(x,0,z);g.rotation.y=r;A(g);return g};
 R.table=(x,z,w,d,h=.74)=>{const g=new T.Group();g.add(F.box(w,.05,d,0x6b523a,0,h,0));for(const a of[-1,1])for(const b of[-1,1])g.add(F.box(.06,h,.06,0x4a3828,a*(w/2-.06),h/2,b*(d/2-.06)));g.position.set(x,0,z);A(g);return g};
 // рация: корпус, шкала, ручка, лампочка, микрофон, антенный провод
 R.radio=(x,y,z,r=0)=>{const g=new T.Group();g.add(F.box(.56,.30,.30,0x39423a,0,.15,0),F.box(.50,.24,.02,0x59645a,0,.15,.155),F.box(.24,.09,.01,0xd8c79a,-.09,.20,.168));const k=F.cyl(.045,.045,.04,0x16181a,.15,.11,.18,Math.PI/2,0,18),n=F.box(.006,.075,.006,0xa02818,-.09,.20,.176);const mark=F.box(.008,.035,.01,0xe8e0d0,0,0,0);k.add(mark);mark.position.set(0,.022,.02);g.add(k,n);for(let i=0;i<5;i++)g.add(F.box(.13,.008,.012,0x20261f,-.12,.05+i*.016,.164));const L=F.gl(0x301008,.016);L.position.set(.21,.235,.17);g.add(L);g.add(F.cyl(.004,.004,1.9,0x111111,.24,1.2,-.05,0,.10,6),F.box(.07,.12,.05,0x1c1e20,.42,.06,.12));g.position.set(x,y,z);g.rotation.y=r;A(g);Object.assign(R,{rad:g,knob:k,needle:n,led:L});return g};
 R.can=(x,y,z,r=0)=>{const g=new T.Group();g.add(F.box(.17,.36,.30,0x2c62a8,0,.18,0),F.box(.05,.05,.20,0x2c62a8,0,.40,-.02),F.box(.07,.05,.07,0xd8d4c8,0,.39,.12));g.position.set(x,y,z);g.rotation.y=r;A(g);return g};
 R.lamp=(x,y,z,I=9,c=0xffa050)=>{const g=new T.Group();g.add(F.box(.12,.03,.12,0x4a4034,0,0,0),F.box(.13,.03,.13,0x4a4034,0,.19,0));const b=F.gl(0xffd9a0,.045);b.position.y=.10;R.bulb=b;g.add(b);g.position.set(x,y,z);g.traverse(o=>o.castShadow=false);A(g);const l=new T.PointLight(c,I,12,1.6);l.position.set(x,y+.32,z);l.castShadow=true;l.shadow.mapSize.set(1024,1024);l.shadow.bias=-.004;l.shadow.radius=2;A(l);return l};
 R.amb=A(new T.HemisphereLight(0x7f96b8,0x20242c,.30));return R};
F.sm=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)};F.mix=(a,b,t)=>a+(b-a)*t;F.v=(a,b,t)=>a.map((q,i)=>q+(b[i]-q)*t);
return 1}
