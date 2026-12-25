// Живые люди и твари: основа MakeHuman (CC0), сборка в Blender (gen/rp). Сетка и картинки подгружаются, когда герой рядом
import * as THREE from 'three';
import {dynMat} from './dyn.js';
import * as G from './gfx.js';
import {clamp,lerp} from './util.js';
// скелет общий с тварями: [имя, родитель]
export const RB=[['hips',-1],['spine',0],['chest',1],['neck',2],['head',3],['jaw',4],['lu',2],['lf',6],['lh',7],['ru',2],['rf',9],['rh',10],['lt',0],['ls',12],['lft',13],['rt',0],['rs',15],['rft',16]];
export const RM={};export const real=n=>RM[n]?.ok?RM[n]:null;
export const small=()=>G.LOW.v;
export function need(n){let r=RM[n];if(r)return r.p;r=RM[n]={n,ok:0,L:[],seen:0};return r.p=(async()=>{const s=small(),o={},p='w/r/'+n;const[J,c,m]=await Promise.all([G.geos(p+(s?'_l':'')+'.bin',o,false),G.pic(p+'_c'+(s?'_l':'')+'.webp',false),s?null:G.pic(p+'_n.webp',false)]);
 r.L=Object.values(o)[0];r.J=J[0].J;r.bn=J[0].bn;if(r.J.length&&!r.bn)r.h=r.J[4][1]/1.535*1.76;c.colorSpace=THREE.SRGBColorSpace;for(const t of[c,m])if(t){t.flipY=false;t.anisotropy=s?2:8;t.needsUpdate=true}r.map=c;r.nor=m;r.ok=1;return r})().catch(e=>{delete RM[n];throw e})}
export function rmat(r,o={}){const p={map:r.map,roughness:1,alphaTest:r.bn?.24:.42,side:THREE.DoubleSide,hq:!small(),...o};delete p.gain;if(r.nor){p.normalMap=r.nor;p.normalScale=new THREE.Vector2(1,-1)}const m=dynMat('none',p);m.vertexColors=false;if(o.gain)m.color.setScalar(o.gain);else m.color.setRGB(1.16,1.18,1.25);return m}
export function rbones(J,bn){const RB_=bn||RB,B=RB_.map(([n],i)=>{const o=new THREE.Bone();o.name=n;return o});RB_.forEach(([,p],i)=>{const a=J[i],b=p<0?[0,0,0]:J[p];B[i].position.set(a[0]-b[0],a[1]-b[1],a[2]-b[2]);if(p>=0)B[p].add(B[i])});return B}
// подробность по расстоянию
export const rlod=(r,d)=>{const L=r.L,s=small();return L[Math.min(L.length-1,s?(d<11?0:1):(d<7?0:d<24?1:2))]};
// ——— человек, который стоит или сидит на месте: дышит, переминается, смотрит на героя ———
export const FIGS=[];
export class Fig extends THREE.Group{
 constructor(n,mode='stand',m=null){super();this.n=n;this.mode=mode;this.uP=m?.uP||new THREE.Vector4(.1,.1,.1,.5);this.material={uP:this.uP,color:new THREE.Color()};this.t=Math.random()*20;this.lk=0;this.inn=new THREE.Group();this.add(this.inn);this.m=null;this.wt=0;FIGS.push(this)}
 make(){const r=RM[this.n],B=rbones(r.J);this.mat=rmat(r);this.mat.userData.own.uP.value=this.uP;this.mat.uP=this.uP;const m=this.m=new THREE.SkinnedMesh(rlod(r,9),this.mat);m.add(B[0]);this.inn.add(m);this.inn.updateMatrixWorld(true);m.bind(new THREE.Skeleton(B));m.castShadow=!G.LITE.v;m.receiveShadow=true;m.frustumCulled=false;this.J=Object.fromEntries(B.map(b=>[b.name,b]));this.hy=r.J[0][1];this.r_=r;this.pose(1)}
 q(n,x,y=0,z=0,k=5,dt=.016){const b=this.J[n],a=1-Math.exp(-k*dt);b.rotation.x+=(x-b.rotation.x)*a;b.rotation.y+=(y-b.rotation.y)*a;b.rotation.z+=(z-b.rotation.z)*a}
 pose(dt){const T=this.t,S=Math.sin,q=(n,x,y,z,k)=>this.q(n,x,y,z,k,dt),br=S(T*1.45)*.016,w=S(T*.31+this.id)*.5+S(T*.17)*.5,h=this.J.hips.position,s=this.hy/.98,lk=this.lk;
  if(this.mode==='sit'){h.y=.53;q('hips',-.06,0,0);q('spine',.10+br,0,0);q('chest',.10+br,w*.04,0);q('neck',.02,lk*.45,0);q('head',-.08,lk*.5,w*.03);for(const[n,m]of[['l',1],['r',-1]]){q(n+'t',-1.46,0,.07*m);q(n+'s',1.42,0,0);q(n+'ft',0,0,0);q(n+'u',-.52+br,0,-.40*m);q(n+'f',-.82,0,-.28*m);q(n+'h',.05,0,0)}}
  else if(this.mode==='floor'){h.y=.13;q('hips',-.30,0,0);q('spine',.34+br,0,0);q('chest',.30+br,0,0);q('neck',-.05,lk*.45,0);q('head',-.22,lk*.5,w*.03);for(const[n,m]of[['l',1],['r',-1]]){q(n+'t',-1.86,0,.10*m);q(n+'s',2.12,0,0);q(n+'ft',-.30,0,0);q(n+'u',-1.02+br,0,-.40*m);q(n+'f',-.72,0,-.62*m);q(n+'h',.1,0,0)}}
  else{h.y=this.hy-.012-.006*Math.abs(w);h.x=w*.018;q('hips',.0,w*.05,w*.022);q('spine',.03+br,-w*.03,-w*.02);q('chest',.03+br,-w*.02,-w*.012);q('neck',.02,lk*.42,0);q('head',-.03,lk*.48,w*.03);const fold=this.arm==='fold',warm=this.arm==='warm';for(const[n,m]of[['l',1],['r',-1]]){q(n+'t',0,0,-w*.022-.02*m);q(n+'s',.03+(w*m>0?.05*Math.abs(w):0),0,0);q(n+'ft',-.02,0,0);if(fold){q(n+'u',-.42,0,-.40*m);q(n+'f',-1.55,0,-.95*m)}else if(warm){q(n+'u',-.62+br,0,-.42*m);q(n+'f',-1.0+S(T*1.1+m)*.05,0,-.30*m)}else{q(n+'u',.03+br*.8,0,-.485*m);q(n+'f',-.20+.05*w*m,0,.02*m)}q(n+'h',-.04,0,0)}}}
 tick(dt,px,py,pz,fx,fz,nf){if(!this.visible)return;const e=this.matrixWorld.elements,x=this.position.x,z=this.position.z,dx=px-x,dz=pz-z,d=Math.hypot(dx,dz);if(!this.m){if(d<(small()?55:95)){if(RM[this.n]?.ok)this.make();else need(this.n).catch(()=>{})}return}
  const m=this.m;m.visible=d<(small()?70:130)&&(d<4||(-dx*fx-dz*fz)/d>.2);this.r_.seen=nf;if(!m.visible)return;this.inn.scale.setScalar(1/(this.scale.x||1));const g=rlod(this.r_,d);if(m.geometry!==g)m.geometry=g;
  if(d>26&&(nf+this.id)%4)return;const k=d>26?4:1;this.t+=dt*k;let a=Math.atan2(dx,dz)-this.rotation.y;a=Math.atan2(Math.sin(a),Math.cos(a));const w=d<7&&Math.abs(a)<1.9?clamp(a,-1.15,1.15):0;this.lk+=(w-this.lk)*Math.min(1,dt*k*2.6);this.pose(dt*k)}
}
export function figs(dt,px,py,pz,fx,fz,nf){for(const f of FIGS)f.tick(dt,px,py,pz,fx,fz,nf);
 // на телефоне картинки тех, кого давно не видно, уходят из памяти видеокарты
 if(small()&&nf%240===0)for(const n in RM){const r=RM[n];if(r.ok&&r.map&&nf-r.seen>1500){r.map.dispose();r.nor?.dispose();r.seen=nf}}}

// руки героя: перчатки и рукава, подогнаны под рукоять, фонарь и цевьё (gen/rp/hand.py)
export const HD={};
export async function hands(){const s=small(),o={},q=n=>G.pic('w/r/hands_'+n+'.webp');const[J,cr,cl,nr,nl]=await Promise.all([G.geos('w/r/hands'+(s?'_l':'')+'.bin',o),q('R_c'+(s?'_l':'')),q('L_c'+(s?'_l':'')),s?null:q('R_n'),s?null:q('L_n')]);
 for(const t of[cr,cl,nr,nl])if(t){t.flipY=false;t.anisotropy=8;t.needsUpdate=true}cr.colorSpace=cl.colorSpace=THREE.SRGBColorSpace;const M=(c,n)=>{const p={map:c,roughness:1,hq:!s,side:THREE.DoubleSide};if(n){p.normalMap=n;p.normalScale=new THREE.Vector2(1,-1)}const m=dynMat('none',p);m.vertexColors=false;m.color.setScalar(1.9);return m};HD.mR=M(cr,nr);HD.mL=M(cl,nl);for(const k of'RLF')HD[k]=o[k][0]}

// оружие: одна картинка на всё, сталь и дерево отдельными материалами (gen/rp/guns.py)
export const GN={};
export async function guns(){const s=small(),q=n=>G.pic('w/r/guns_'+n+(s?'_l':'')+'.webp'),[,c,n]=await Promise.all([G.geos('w/r/guns.bin',GN),q('c'),q('n')]);for(const t of[c,n]){t.flipY=false;t.anisotropy=8;t.needsUpdate=true}c.colorSpace=THREE.SRGBColorSpace;GN.c=c;GN.n=n}
// k: части, что крепятся к оружию прямо; остальные добавляет вызывающий
export function gunKit(...k){const g=new THREE.Group(),M=(me)=>{const m=dynMat('none',{map:GN.c,normalMap:GN.n,roughness:1,metalness:me?.5:0,hq:true});m.vertexColors=false;m.color.setScalar(me?1.5:1.35);return m},m=M(1),w=M(0);g.mats=[m,w];g.part=(n,to=g,k_=0)=>{const m_=k_?M(1):m;if(k_){m_.color.setScalar(k_);g.mats.push(m_)}for(const[q,ma]of[['m',m_],['w',w]]){const ge=GN[n+'_'+q];if(!ge)continue;const o=new THREE.Mesh(ge,ma);o.castShadow=true;to.add(o)}return to};for(const n of k)g.part(n);return g}
