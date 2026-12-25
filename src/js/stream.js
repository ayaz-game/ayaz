// Подгрузка города: плитки 128 м вокруг игрока, вдали лёгкий силуэт. Лишнее выгружается, память не растёт
import * as THREE from 'three';
import * as G from './gfx.js';
import {clamp} from './util.js';
export const show=v=>{if(root&&root.visible!==v)root.visible=v;if(S.gnd)S.gnd.visible=v};
const TS=128,CS_=512,N=8,dec=s=>{const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a};
export const S={marks:[],M:new Map(),T:new Map(),F:new Map(),J:null,near:230,far:900,busy:0,job:null,q:[],ready:false,h:null,stat:{}};
let scene,ph,TPL,H,tset,fset,play,tex,R,root;
export function init(o){({scene,ph,TPL,H,R}=o);const J=S.J=o.J,low=o.low;S.near=low?130:o.q>1?250:200;S.far=low?700:o.q>1?1100:900;S.low=low;root=new THREE.Group();root.matrixAutoUpdate=false;scene.add(root);
 tset=new Set(J.t.map(t=>t[0]+'_'+t[1]));fset=new Set(J.f.map(t=>t[0]+'_'+t[1]));const b=dec(J.play.d);play=(i,j)=>{const w=J.play.w;if(i<0||j<0||i>=w||j>=J.play.h)return 0;const k=j*w+i;return b[k>>3]>>(7-(k&7))&1};
 // одна «свёрнутая» текстура покрытия на все плитки: материал земли один
 const n=N*TS,d=new Uint8Array(n*n*4);for(let i=0;i<d.length;i+=4){d[i]=0;d[i+1]=240;d[i+2]=225;d[i+3]=255}tex=new THREE.DataTexture(d,n,n);tex.wrapS=tex.wrapT=THREE.RepeatWrapping;tex.magFilter=tex.minFilter=THREE.LinearFilter;tex.needsUpdate=true;G.SUF.near.uTm.value=tex;R.initTexture(tex);tex.image.data=null;
 // дальняя земля: дороги всего города одной небольшой картинкой
 const g=new THREE.PlaneGeometry(3200,3200,16,16).rotateX(-Math.PI/2),m=new THREE.Mesh(g,G.mat('ground','v','cfar'));const k=g.attributes.position.count,B=new Uint8Array(k*4).fill(255);g.setAttribute('aB',new THREE.BufferAttribute(B,4,true));g.setAttribute('aL2',new THREE.BufferAttribute(new Uint8Array(k*4),4,true));g.setAttribute('color',new THREE.BufferAttribute(new Uint8Array(k*4).fill(197),4,true));m.frustumCulled=false;m.position.y=-.72;m.receiveShadow=false;m.renderOrder=3;S.gnd=m;scene.add(m);S.ready=true}
// расстояние до края, где кончается застройка (для стены бури)
export function edge(x,z){const P=S.J.play,u=(x-P.x)/P.s,v=(z-P.z)/P.s,i=Math.floor(u),j=Math.floor(v);if(!play(i,j))return-1;let d=99;for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)if((a||b)&&!play(i+a,j+b)){const dx=a<0?u-i:a>0?1-(u-i):0,dz=b<0?v-j:b>0?1-(v-j):0;d=Math.min(d,Math.hypot(dx,dz)*P.s)}return d}
const key=(x,z)=>Math.floor(x/TS)+'_'+Math.floor(z/TS),rd=(t,x,z)=>Math.hypot(Math.max(t.x-x,0,x-t.x-TS),Math.max(t.z-z,0,z-t.z-TS));
export const tileAt=(x,z)=>S.T.get(key(x,z));
export const height=(x,z)=>{const t=tileAt(x,z);if(!t?.h)return 0;const u=clamp((x-t.x)/2,0,63.999),v=clamp((z-t.z)/2,0,63.999),i=u|0,j=v|0,f=u-i,g=v-j,D=t.h,k=j*65+i;return((D[k]*(1-f)+D[k+1]*f)*(1-g)+(D[k+65]*(1-f)+D[k+66]*f)*g)/100};
export const sky=(x,z)=>{const t=tileAt(x,z);if(!t?.s)return .95;return t.s[(clamp((z-t.z)/2,0,63)|0)*64+(clamp((x-t.x)/2,0,63)|0)]/255};
// готово ли всё рядом с точкой
export const okAt=(x,z,r=24)=>{if(!S.ready||z>8500)return true;for(const a of[-r,r])for(const b of[-r,r]){const k=key(x+a,z+b);if(tset.has(k)&&!S.T.get(k)?.on)return false}return true};
async function grab(p){const b=new Uint8Array(await new Response((await fetchR(p)).body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());return b}
async function fetchR(p){for(let k=0;;k++)try{const r=await fetch(window.AU?AU(p):p);if(!r.ok)throw new Error(p+' '+r.status);return r}catch(e){if(k>4)throw e;await new Promise(o=>setTimeout(o,400*(k+1)))}}
const cut=b=>{const L=new DataView(b.buffer,b.byteOffset).getUint32(0,true);return[JSON.parse(new TextDecoder().decode(b.subarray(4,4+L))),4+L]};
function mesh(o,suf=''){const m=new THREE.Mesh(o.g,G.mat(o.m,'v',suf));const tp=o.m==='pane'||o.m==='emit';m.userData.m=o.m;m.matrixAutoUpdate=false;m.castShadow=false;m.receiveShadow=!tp;if(o.m==='pane')m.renderOrder=2;return m}
// сборка плитки по шагам: за кадр тратим не больше бюджета
function*build(t,b){const[J,o]=cut(b);t.h=new Int8Array(dec(J.h).buffer);const g=t.g=new THREE.Group();g.matrixAutoUpdate=false;t.c=[];const sh=[];yield;
 const im=b.subarray(b.length-J.w);let bmp=null,bad=0;createImageBitmap(new Blob([im],{type:'image/webp'}),{colorSpaceConversion:'none',premultiplyAlpha:'none'}).then(q=>bmp=q,()=>bad=1);
 for(const m of G.unpack(b,J.m,o)){const e=mesh(m,m.m==='ground'?'near':'');g.add(e);if(m.a==='n'&&['fac','multi','concrete','metal','panel'].includes(m.m))sh.push(m.g);if(m.a==='d'){const s=m.g.boundingSphere,c={x:s.center.x,z:s.center.z,r:s.radius,m:[e],near:0,far:S.low?20:55};t.c.push(c)}yield}
 if(!S.lite&&sh.length){const p=G.shadowProxy(sh);t.px=p;g.add(p);yield}
 t.col=ph.addT(J.c);if(S.lite){const p=H.boxes(t.col);if(p){t.px=p;g.add(p)}}yield;
 for(const f of[()=>G.trees(TPL[0],J.t),()=>G.props(TPL[1],J.p)]){const n0=G.CULL.length,L=f();for(const q of L){if(S.lite)q.castShadow=false;g.add(q)}t.c.push(...G.CULL.splice(n0));t.im=(t.im||[]).concat(L);yield}
 while(!bmp&&!bad)yield 1;
 if(bmp){const c=document.createElement('canvas');c.width=c.height=64;const q=c.getContext('2d',{willReadFrequently:true});q.drawImage(bmp,0,0,64,64);const d=q.getImageData(0,0,64,64).data;t.s=new Uint8Array(4096);for(let i=0;i<4096;i++)t.s[i]=d[i*4+1];const gl=R.getContext();R.state.bindTexture(gl.TEXTURE_2D,R.properties.get(tex).__webglTexture);const PS=[gl.UNPACK_FLIP_Y_WEBGL,gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,gl.UNPACK_ALIGNMENT],pv=PS.map(e=>gl.getParameter(e));[false,false,4].forEach((v,i)=>gl.pixelStorei(PS[i],v));gl.texSubImage2D(gl.TEXTURE_2D,0,((t.i%N)+N)%N*TS,((t.j%N)+N)%N*TS,gl.RGBA,gl.UNSIGNED_BYTE,bmp);PS.forEach((e,i)=>gl.pixelStorei(e,pv[i]));bmp.close();yield}
 G.CULL.push(...t.c);root.add(g);H.enter(t,J);t.on=true;}
function drop(k,t){S.T.delete(k);if(t.on){H.leave(t);const s=new Set(t.c);for(let i=G.CULL.length-1;i>=0;i--)if(s.has(G.CULL[i]))G.CULL.splice(i,1)}if(t.col)ph.delT(t.col);if(t.g){root.remove(t.g);const im=new Set(t.im);t.g.traverse(o=>{if(im.has(o))o.dispose();else if(o.isMesh)o.geometry.dispose()})}}
async function load(k,t){S.busy++;try{const b=await grab(`w/t/${k}.bin`);if(S.T.get(k)!==t)return;t.it=build(t,b);S.q.push(t)}catch(e){console.warn(e);S.T.delete(k)}finally{S.busy--}}
// знаковые здания: каждое отдельным файлом
async function loadL(k,f){S.busy++;try{const b=await grab(`w/t/L_${k}.bin`);const[J,o]=cut(b);f.it=(function*(){const g=f.g=new THREE.Group();g.matrixAutoUpdate=false;f.c=[];const sh=[];for(const m of G.unpack(b,J,o)){const e=mesh(m);g.add(e);const s=m.g.boundingSphere;f.c.push({x:s.center.x,z:s.center.z,r:s.radius,m:[e],near:0,far:m.a==='d'?(S.low?110:190):f.far});if(m.a==='n'&&!['leaf','wire','furn','fence','pane','emit','sign','signe','sign2','signe2'].includes(m.m))sh.push(m.g);yield}
  if(!S.lite&&sh.length){f.px=G.shadowProxy(sh);g.add(f.px);H.px(f.px,1)}G.CULL.push(...f.c);root.add(g);f.on=true})();S.q.push(f)}catch(e){console.warn(e);S.M.delete(k)}finally{S.busy--}}
async function loadF(k,f){S.busy++;try{const b=await grab(`w/t/f${k}.bin`);const[J,o]=cut(b);f.it=(function*(){f.m=new Map();for(const m of G.unpack(b,J,o)){const e=mesh(m),n=m.a.slice(1);e.receiveShadow=false;(f.m.get(n)||f.m.set(n,[]).get(n)).push(e);root.add(e);e.visible=false;yield}f.on=true})();S.q.push(f)}catch(e){console.warn(e);S.F.delete(k)}finally{S.busy--}}
// силуэт квартала 256 м прячем, когда все четыре его плитки уже стоят вблизи
const four=n=>{const[i,j]=n.split('_').map(Number);for(const a of[0,1])for(const b of[0,1]){const k=(i*2+a)+'_'+(j*2+b);if(tset.has(k)&&!S.T.get(k)?.on)return false}return true};
let tk=0;
export function update(x,z,vx=0,vz=0,ms=3.2){if(!S.ready)return;const out=z>8500;S.gnd.position.x=Math.round(x/200)*200;S.gnd.position.z=Math.round(z/200)*200;S.gnd.updateMatrix();S.gnd.updateMatrixWorld();
 const ax=x+clamp(vx*3,-90,90),az=z+clamp(vz*3,-90,90);
 if(!out&&(tk-=1)<0){tk=8;const W=[];const n=Math.ceil(S.near/TS)+1,ci=Math.floor(x/TS),cj=Math.floor(z/TS);
  for(let i=ci-n;i<=ci+n;i++)for(let j=cj-n;j<=cj+n;j++){const k=i+'_'+j;if(!tset.has(k)||S.T.has(k))continue;const t={i,j,x:i*TS,z:j*TS};const d=Math.min(rd(t,x,z),rd(t,ax,az)+10);if(d<S.near)W.push([d,k,t])}
  W.sort((a,b)=>a[0]-b[0]);for(const[d,k,t]of W){if(S.busy>=(d<40?6:3))break;S.T.set(k,t);load(k,t)}
  for(const[k,t]of S.T)if(t.on&&rd(t,x,z)>S.near+70)drop(k,t);
  const fi=Math.floor(x/CS_),fj=Math.floor(z/CS_),r=S.far+160;for(let i=fi-3;i<=fi+3;i++)for(let j=fj-3;j<=fj+3;j++){const k=i+'_'+j;if(!fset.has(k)||S.F.has(k))continue;const d=Math.hypot(Math.max(i*CS_-x,0,x-(i+1)*CS_),Math.max(j*CS_-z,0,z-(j+1)*CS_));if(d<r&&S.busy<4){const f={i,j};S.F.set(k,f);loadF(k,f)}}
  for(const[k,mx,mz,r0,far]of S.marks){const F_=Math.min(far,S.far+250),d=Math.hypot(mx-x,mz-z)-r0,f=S.M.get(k);if(!f&&d<F_&&S.busy<5){const q={far:F_};S.M.set(k,q);loadL(k,q)}else if(f?.on&&d>F_+300){root.remove(f.g);const s=new Set(f.c);for(let i=G.CULL.length-1;i>=0;i--)if(s.has(G.CULL[i]))G.CULL.splice(i,1);if(f.px)H.px(f.px,0);f.g.traverse(o=>o.isMesh&&o.geometry.dispose());S.M.delete(k)}}
  for(const[k,f]of S.F){const d=Math.hypot(Math.max(f.i*CS_-x,0,x-(f.i+1)*CS_),Math.max(f.j*CS_-z,0,z-(f.j+1)*CS_));if(f.on&&d>r+500){for(const L of f.m.values())for(const m of L){root.remove(m);m.geometry.dispose()}S.F.delete(k)}else if(f.m)for(const[n,L]of f.m){const c=L[0].geometry.boundingSphere,v=!four(n)&&Math.hypot(c.center.x-x,c.center.z-z)-c.radius<S.far;for(const m of L)m.visible=v}}}
 // очередь сборки: ближние первыми
 if(S.q.length){const t0=performance.now();S.q.sort((a,b)=>(a.x!=null?rd(a,x,z):a.far?120:400)-(b.x!=null?rd(b,x,z):b.far?120:400));while(S.q.length&&performance.now()-t0<ms){const t=S.q[0];if(t.x!=null&&S.T.get(t.i+'_'+t.j)!==t){S.q.shift();if(t.g&&t.col)ph.delT(t.col);continue}const r=t.it.next();if(r.done){t.it=null;S.q.shift();tk=0}else if(r.value===1){S.q.push(S.q.shift());if(S.q.every(q=>q.it))break}}}}
export const all=()=>!S.busy&&!S.q.length;
