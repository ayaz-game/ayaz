// Время суток: 1 — день под сажей, .5 — сумерки, 0 — ночь
import * as THREE from 'three';
import {U,SKY,sky} from './gfx.js';
// ядерная зима: сажа закрывает солнце, днём ржавые сумерки, ночью ни звёзд, ни луны
const K={
 1:{zen:[.052,.049,.048],mid:[.110,.096,.082],hor:[.235,.175,.118],cl:[.040,.037,.036],cls:[.40,.22,.11],cov:.74,star:0,aur:0,skU:[.150,.142,.134],skH:[.145,.124,.104],skD:[.072,.066,.060],fog:[.112,.100,.088],fogS:[.13,.075,.042],fd:.0014,sun:[.92,.60,.36],el:.16,env:1,gain:1.18},
 .5:{zen:[.028,.029,.032],mid:[.062,.057,.055],hor:[.130,.092,.066],cl:[.024,.024,.026],cls:[.17,.085,.045],cov:.80,star:0,aur:0,skU:[.098,.099,.104],skH:[.088,.080,.074],skD:[.048,.046,.046],fog:[.066,.062,.060],fogS:[.07,.034,.018],fd:.0028,sun:[.30,.17,.10],el:.09,env:1,gain:1.42},
 0:{zen:[.006,.008,.011],mid:[.014,.017,.021],hor:[.046,.032,.024],cl:[.007,.009,.012],cls:[.030,.016,.010],cov:.82,star:0,aur:0,skU:[.036,.044,.056],skH:[.028,.032,.038],skD:[.018,.020,.023],fog:[.022,.023,.026],fogS:[.0,.0,.0],fd:.0058,sun:[.10,.12,.15],el:.55,env:1,gain:1.65}};
const mix=(a,b,t)=>Array.isArray(a)?a.map((v,i)=>v+(b[i]-v)*t):a+(b-a)*t;
export function at(d){const a=d>=.5?K[.5]:K[0],b=d>=.5?K[1]:K[.5],t=d>=.5?(d-.5)*2:d*2,o={};for(const k in a)o[k]=mix(a[k],b[k],t);return o}
const set=(u,c)=>u.value.setRGB(...c);
export function skyState(d){const s=at(d);set(SKY.uZen,s.zen);set(SKY.uMid,s.mid);set(SKY.uHor,s.hor);set(SKY.uCl,s.cl);set(SKY.uClS,s.cls);SKY.uCov.value=s.cov;SKY.uStar.value=s.star;SKY.uAur.value=s.aur;SKY.uDisc.value=d>.4?1:0;set(U.uSkyU,s.skU);set(U.uSkyH,s.skH);set(U.uSkyD,s.skD);set(U.uFog,s.fog);set(U.uFogS,s.fogS);U.uFogD.value=s.fd;
 if(d>.25)U.uSunD.value.set(-1,s.el,.13).normalize();else U.uSunD.value.set(.45,.62,-.5).normalize();return s}
// три карты отражений: закат, сумерки, ночь
export function envs(r){const p=new THREE.PMREMGenerator(r),sc=new THREE.Scene();sc.add(sky(true));const o={};for(const d of[1,.5,0]){skyState(d);const f=SKY.uDisc.value;SKY.uDisc.value=.25;o[d]=p.fromScene(sc,0,.1,200).texture;SKY.uDisc.value=f}p.dispose();return o}
export function apply(d,sun,scene,E,post){const s=skyState(d);sun.color.setRGB(...s.sun);sun.intensity=1;const e=E[d>.75?1:d>.25?.5:0];if(scene.environment!==e)scene.environment=e;scene.environmentIntensity=1;if(post)post.u.gain.value=s.gain;return s}
const v=new THREE.Vector3();
export function aimSun(sun,p,R=62){const s=sun.shadow.camera;if(s.right!==R){s.left=-R;s.right=R;s.top=R;s.bottom=-R;s.near=1;s.far=460;s.updateProjectionMatrix()}
 const tx=2*R/sun.shadow.mapSize.x*4;v.set(Math.round(p.x/tx)*tx,0,Math.round(p.z/tx)*tx);sun.target.position.copy(v);sun.position.copy(v).addScaledVector(U.uSunD.value,240);sun.target.updateMatrixWorld()}
