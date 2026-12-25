// Велосипед и ящик-усилитель: собираются один раз, дальше общая геометрия
import * as THREE from 'three';
import {dynMat,tex} from './dyn.js';
const PI=Math.PI,V=(x,y,z)=>new THREE.Vector3(x,y,z);
function bake(L){let n=0;const G=L.map(([g,p,r,s])=>{const q=g.index?g.toNonIndexed():g.clone();q.applyMatrix4(new THREE.Matrix4().compose(V(...p),new THREE.Quaternion().setFromEuler(new THREE.Euler(...(r||[0,0,0]))),V(...(s||[1,1,1]))));n+=q.attributes.position.count;return q});
 const o=new THREE.BufferGeometry();for(const[k,m]of[['position',3],['normal',3],['uv',2]]){const a=new Float32Array(n*m);let i=0;for(const g of G){a.set(g.attributes[k].array,i);i+=g.attributes[k].array.length}o.setAttribute(k,new THREE.BufferAttribute(a,m))}o.computeBoundingSphere();return o}
const cyl=(a,b,r,s=7,r2=r)=>{const A=V(...a),B=V(...b),d=B.clone().sub(A),l=d.length(),q=new THREE.Quaternion().setFromUnitVectors(V(0,1,0),d.normalize()),e=new THREE.Euler().setFromQuaternion(q),c=A.add(B).multiplyScalar(.5);return[new THREE.CylinderGeometry(r2,r,l,s),[c.x,c.y,c.z],[e.x,e.y,e.z]]};
const box=(x,y,z,w,h,d,r)=>[new THREE.BoxGeometry(w,h,d),[x,y,z],r];
let BG=null;
// нос велосипеда смотрит на −z; начало координат на земле под кареткой
function bikeGeo(){if(BG)return BG;const R=.335,F=[0,R,-.60],B=[0,R,.47],H=[0,.84,-.40],H2=[0,.70,-.43],S=[0,.80,.20],C=[0,.29,.05],f=[],k=[],s=[],a=[],sn=[];
 f.push(cyl(H,S,.016),cyl(H2,C,.019),cyl(S,C,.016),cyl([0,.74,-.415],[0,.97,-.365],.021));
 for(const x of[-.045,.045])f.push(cyl([x*.5,.78,.19],[x*1.3,R,.47],.009),cyl([x*.6,.29,.06],[x*1.3,R,.47],.010),cyl([x,.71,-.43],[x*1.05,R,-.60],.011));
 for(const w of[F,B]){k.push([new THREE.TorusGeometry(R-.022,.022,8,30),w,[0,PI/2,0]]);s.push([new THREE.TorusGeometry(R-.048,.009,5,30),w,[0,PI/2,0]],cyl([-.05,w[1],w[2]],[.05,w[1],w[2]],.022));for(let i=0;i<9;i++){const q=i*PI/9;s.push(cyl([0,w[1]+Math.sin(q)*.29,w[2]+Math.cos(q)*.29],[0,w[1]-Math.sin(q)*.29,w[2]-Math.cos(q)*.29],.0022,3))}
  for(let i=0;i<7;i++){const q=.35+i*.36,z=w===F?-1:1;f.push([new THREE.BoxGeometry(.055,.006,.135),[0,w[1]+Math.sin(q)*(R+.03),w[2]-Math.cos(q)*(R+.03)*z],[-Math.atan2(Math.cos(q),Math.sin(q)*z),0,0]])}}
 s.push(cyl([0,.97,-.365],[0,1.05,-.40],.014),cyl([-.12,1.05,-.42],[.12,1.05,-.42],.0125));for(const x of[-1,1]){s.push(cyl([x*.12,1.05,-.42],[x*.24,1.09,-.40],.0125),cyl([x*.24,1.09,-.40],[x*.31,1.08,-.28],.0125));k.push(cyl([x*.292,1.083,-.31],[x*.325,1.077,-.20],.019,9));s.push(cyl([x*.25,1.07,-.44],[x*.33,1.045,-.30],.006,5))}
 k.push(cyl([.03,1.05,-.44],[.05,.70,-.46],.005,4),cyl([-.10,1.03,-.45],[-.03,.72,-.46],.005,4));
 s.push(cyl([0,.78,.20],[0,.93,.235],.013));k.push([new THREE.SphereGeometry(.10,12,8),[0,.95,.27],[0,0,0],[1.05,.36,1.15]],[new THREE.SphereGeometry(.045,10,6),[0,.955,.15],[0,0,0],[.9,.55,2.2]]);
 s.push([new THREE.TorusGeometry(.095,.007,5,22),[.055,.29,.05],[0,PI/2,0]],cyl([.06,.29,.05],[.085,.14,.10],.010),cyl([-.06,.29,.05],[-.085,.44,.0],.010),cyl([.055,.385,.05],[.055,.37,.47],.0035,4),cyl([.055,.195,.05],[.055,.30,.47],.0035,4));k.push(box(.135,.14,.10,.10,.022,.065),box(-.135,.44,0,.10,.022,.065));
 // багажник с фляжным ящиком, фара
 for(const x of[-.06,0,.06])s.push(cyl([x,.74,.28],[x,.74,.72],.006,5));s.push(cyl([-.06,.74,.70],[-.05,R,.47],.006,5),cyl([.06,.74,.70],[.05,R,.47],.006,5));k.push(box(0,.85,.50,.27,.20,.34));s.push(box(0,.90,.325,.07,.05,.012));
 k.push([new THREE.CylinderGeometry(.045,.032,.08,14),[0,.955,-.47],[PI/2,0,0]]);
 for(const q of[[0,.963,.50,.26,.02,.33]])sn.push(box(...q));sn.push([new THREE.SphereGeometry(.08,9,6),[0,.985,.27],[0,0,0],[.9,.20,1.0]]);
 // варежки и рукава ездока, видны только от первого лица
 for(const x of[-1,1]){a.push([new THREE.SphereGeometry(.056,12,9),[x*.308,1.092,-.245],[.2,x*.3,0],[.86,.72,1.25]],[new THREE.SphereGeometry(.024,8,6),[x*.262,1.082,-.265],[0,0,0],[1,1,1.7]],cyl([x*.312,1.105,-.19],[x*.33,1.215,.12],.052,12,.074))}
 BG={f:bake(f),k:bake(k),s:bake(s),a:bake(a),n:bake(sn),l:new THREE.CircleGeometry(.036,14)};return BG}
const BC=[0x7e1f16,0x1c5b60,0xb88a16,0x35506b,0x51603a];
export function bikeMesh(i){const q=bikeGeo(),g=new THREE.Group(),f=dynMat('none',{color:BC[i%BC.length],roughness:.45,metalness:.2}),k=dynMat('none',{color:0x141518,roughness:.8}),s=dynMat('none',{color:0x8c9195,roughness:.35}),n=dynMat('none',{color:0xaeb4ba,roughness:1}),c=dynMat('none',{color:0x2b2f27,roughness:.95});
 const M=(ge,m)=>{const o=new THREE.Mesh(ge,m);g.add(o);return o};M(q.f,f).castShadow=true;M(q.k,k).castShadow=true;M(q.s,s);g.snow=M(q.n,n);g.arms=M(q.a,c);g.arms.visible=false;g.lamp=M(q.l,new THREE.MeshBasicMaterial({color:0xffe2a8}));g.lamp.position.set(0,.955,-.513);g.lamp.rotation.y=PI;g.lamp.visible=false;g.mats=[f,k,s,n,c];return g}
// усилитель: ящик на треноге, шкала, лампа и складная мачта
let RG=null;export function relayMesh(){if(!RG){const b=[],k=[],s=[],w=[];b.push(box(0,.86,0,.62,.50,.36),box(0,1.125,0,.66,.04,.40));for(const x of[-1,1])b.push(box(x*.325,.86,0,.03,.42,.28));
  k.push(box(0,.88,.185,.50,.36,.012),box(-.30,.86,.19,.05,.10,.03));for(const[x,z]of[[-.24,-.12],[.24,-.12],[-.24,.12],[.24,.12]])k.push(cyl([x*.7,.62,z*.7],[x*1.7,0,z*2.6],.020));
  for(let i=0;i<4;i++)s.push([new THREE.CylinderGeometry(.024,.027,.03,12),[-.16+i*.075,.77,.20],[PI/2,0,0]]);s.push(cyl([.24,.62,.05],[.30,.14,.42],.008,5),cyl([.30,.14,.42],[.55,.03,.52],.008,5));
  s.push(cyl([-.22,1.12,-.05],[-.22,2.3,-.05],.024),cyl([-.22,2.3,-.05],[-.22,3.35,-.05],.016),cyl([-.22,3.35,-.05],[-.22,4.1,-.05],.009));for(const[y,l]of[[2.5,.75],[2.85,.60],[3.2,.48],[3.55,.36]])s.push(cyl([-.22-l,y,-.05],[-.22+l,y,-.05],.008,5));s.push(cyl([-.22,2.35,-.45],[-.22,3.65,.35],.010,5));
  for(const[x,z]of[[1.2,-1.0],[-1.5,-.7],[-1.2,1.0]])s.push(cyl([-.22,2.9,-.05],[x,0,z],.004,4));k.push(box(.02,1.20,.04,.10,.10,.10),box(.52,.16,.10,.34,.30,.22));for(const y of[.70,.74])for(let i=0;i<6;i++)if(y<.72)w.push(box(-.25+i*.10,.655,.183,.05,.035,.006));w.push(box(-.13,1.08,.183,.20,.05,.006));RG={b:bake(b),k:bake(k),s:bake(s),w:bake(w)}}
 const g=new THREE.Group(),b=dynMat('none',{color:0x8a955c,roughness:.7}),k=dynMat('none',{color:0x17191b,roughness:.8}),s=dynMat('none',{color:0x8a9094,roughness:.4});const w=dynMat('none',{color:0xe0b020,roughness:.6});for(const[ge,m]of[[RG.b,b],[RG.k,k],[RG.s,s],[RG.w,w]]){const o=new THREE.Mesh(ge,m);o.castShadow=true;g.add(o)}
 g.dial=new THREE.Mesh(new THREE.PlaneGeometry(.24,.085),new THREE.MeshBasicMaterial({color:0x2a2417}));g.dial.position.set(-.02,.965,.193);g.nd=new THREE.Mesh(new THREE.PlaneGeometry(.006,.080),new THREE.MeshBasicMaterial({color:0xe0301c}));g.nd.position.set(-.02,.965,.195);
 g.led=new THREE.Mesh(new THREE.SphereGeometry(.030,12,8),new THREE.MeshBasicMaterial({color:0xff2a14}));g.led.position.set(.175,.965,.20);g.gl=new THREE.Sprite(new THREE.SpriteMaterial({map:tex.glow,color:0xff3a1c,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,opacity:.6}));g.gl.position.set(-.22,4.12,-.05);g.gl.scale.setScalar(1.4);g.top=new THREE.Mesh(new THREE.SphereGeometry(.035,8,6),g.led.material);g.top.position.set(-.22,4.12,-.05);
 g.add(g.dial,g.nd,g.led,g.gl,g.top);g.mats=[b,k,s,w];return g}
export function battMesh(){const g=new THREE.Group(),k=dynMat('none',{color:0x1a1c1f,roughness:.7}),r=dynMat('none',{color:0x8e2418,roughness:.6}),s=dynMat('none',{color:0x9a9fa2,roughness:.4}),A=(ge,m)=>{const o=new THREE.Mesh(ge,m);o.castShadow=true;g.add(o)};A(bake([box(0,.11,0,.34,.20,.19)]),k);A(bake([box(0,.222,0,.35,.024,.20)]),r);A(bake([cyl([-.11,.23,.04],[-.11,.27,.04],.015),cyl([.11,.23,.04],[.11,.27,.04],.015)]),s);g.mats=[k,r,s];return g}
