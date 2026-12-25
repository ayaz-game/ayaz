// Материалы движущихся тел, вспомогательные текстуры
import * as THREE from 'three';
import {patch,tex as T,LITE} from './gfx.js';
import {tileFbm,tileWorley,rng,clamp,smooth} from './util.js';
export const tex={};
export function initTex(){const s=256,A=tileFbm(s,4,6,11),B=tileFbm(s,8,5,23),W=tileWorley(s,14,91),r=rng(3),d=new Uint8Array(s*s*4);for(let i=0;i<s*s;i++){d[i*4]=clamp(A[i]*.55+(1-W[i])*.4+B[i]*.2-.12)*255;d[i*4+1]=r()*255;d[i*4+2]=B[i]*255;d[i*4+3]=255}
 const t=new THREE.DataTexture(d,s,s);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=t.minFilter=THREE.LinearFilter;t.needsUpdate=true;tex.frost=t;
 const cv=(n,f)=>{const c=document.createElement('canvas');c.width=c.height=n;f(c.getContext('2d'),n);return new THREE.CanvasTexture(c)};
 {const n=128,d=new Uint8Array(n*n*4).fill(255),S=[[0,1],[.25,.38],[.6,.08],[1,0]];for(let y=0;y<n;y++)for(let x=0;x<n;x++){const r=Math.min(1,Math.hypot(x-63.5,y-63.5)/63);let a=0;for(let i=0;i<3;i++)if(r>=S[i][0]&&r<=S[i+1][0])a=S[i][1]+(S[i+1][1]-S[i][1])*(r-S[i][0])/(S[i+1][0]-S[i][0]);d[(y*n+x)*4+3]=a*255}const t=new THREE.DataTexture(d,n,n);t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;tex.glow=t} // не через canvas: Safari подмешивает в него шум
 tex.cookie=cv(512,(g,n)=>{const im=g.createImageData(n,n);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const q=Math.hypot(x-n/2,y-n/2)/(n/2),v=smooth(1,.78,q)*(.34+.66*smooth(.8,0,q))*(.93+.07*Math.cos(q*26))*(.86+A[(y&255)*256+(x&255)]*.24)+smooth(.28,0,q)*.4,i=(y*n+x)*4;im.data[i]=v*255;im.data[i+1]=v*248;im.data[i+2]=v*232;im.data[i+3]=255}g.putImageData(im,0,0)});tex.cookie.colorSpace=THREE.SRGBColorSpace}
const M={skin:['plaster',.9],cloth:['plasterw',.8],rust:['rust',1,1],paint:['metal',1],wood:['wood',1,1],none:[null]};
// все динамические материалы получают свет из проб: userData.own.uP
export function dynMat(name,o={}){const mon=o.mon;const q=M[name]||M.none,p={roughness:.8,...o};delete p.mon;delete p.rim;delete p.vertexColors;if(q[0]){p.normalMap=T[q[0]+'_n.jpg'];p.normalScale=new THREE.Vector2(q[1],q[1]);if(q[2])p.map=T[q[0]+'_c.jpg']}
 const lite=LITE.v&&!o.hq&&!(o.metalness>.4);if(lite){delete p.roughness;delete p.metalness;if(!mon){delete p.normalMap;delete p.normalScale}}delete p.hq;const m=lite?new THREE.MeshLambertMaterial(p):new THREE.MeshStandardMaterial(p);patch(m,{kind:'probe',glow:mon?1:0,own:{uP:{value:new THREE.Vector4(.1,.1,.1,.5)},uHot:{value:0}},emi:mon?'gEmi+=vG*uHot*vec3(2.6,.52,.07)+pow(1.-max(dot(normal,normalize(vViewPosition)),0.),3.)*(uP.rgb+uSkyU*uP.w)*'+(o.rim??.6).toFixed(2)+';':'gEmi+=diffuseColor.rgb*uHot;'});m.uP=m.userData.own.uP.value;m.uHot=m.userData.own.uHot;return m}
