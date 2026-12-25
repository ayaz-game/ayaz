// Рендер: загрузка геометрии, материалы, снег, небо, туман, постобработка
import * as THREE from 'three';
const C=(r,g,b)=>new THREE.Color(r,g,b);
export const LOW={v:false},LITE={v:false},ULT={v:false};
// лёгкий рендер: рассеянный свет без карт отражений и без карт нормалей на городе
const STD=o=>{if(!LITE.v)return new THREE.MeshStandardMaterial(o);const p={...o};for(const k of['roughness','metalness','normalMap','normalScale'])delete p[k];return new THREE.MeshLambertMaterial(p)};
// шум заранее посчитан в текстуру: одна выборка вместо четырёх хешей
const NZ=(()=>{const n=256,d=new Uint8Array(n*n);let a=1234567;for(let i=0;i<n*n;i++){a=Math.imul(a^a>>>15,2246822519)+i|0;a=Math.imul(a^a>>>13,3266489917);d[i]=(a^a>>>16)&255}const t=new THREE.DataTexture(d,n,n,THREE.RedFormat);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=t.minFilter=THREE.LinearFilter;t.needsUpdate=true;return t})();
// ——— общие параметры света ———
export const U={
 uSkyU:{value:C(.16,.20,.30)},uSkyH:{value:C(.26,.20,.20)},uSkyD:{value:C(.10,.11,.14)}, // небо сверху, у горизонта, отражённое от снега
 uFog:{value:C(.10,.12,.17)},uFogS:{value:C(.9,.36,.10)},uFogD:{value:.006},uFogH:{value:.05},
 uSunD:{value:new THREE.Vector3(-.93,.12,.12).normalize()},uL1:{value:1},uL2:{value:0},uB:{value:0},uBz:{value:0},uWin:{value:0},uT:{value:0},uSnow:{value:1},
 uMask:{value:null},uGl:{value:null},uMk2:{value:null},uGl2:{value:null},uGR:{value:new THREE.Vector4(-1125,-190,1600,540)},uSn:{value:null},uAs:{value:null},uPv:{value:null},uSnN:{value:null},uAsN:{value:null},uPvN:{value:null},uEnv:{value:1},uIn:{value:0},uNz:{value:NZ},uFac:{value:null},uLive:{value:0},uLv2:{value:1},uHo:{value:[new THREE.Vector4(1e9,1e9,0,0),new THREE.Vector4(1e9,1e9,0,0)]}};
const T={};const tl=new THREE.TextureLoader();
function load(name,ext,srgb,wrap=true){const k=name+ext;return T[k]||(T[k]=img('tm/'+k).then(t=>{if(wrap)t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=LOW.v?2:ext[1]==='n'?2:4;if(srgb)t.colorSpace=THREE.SRGBColorSpace;return t}))}
const PBR={asphalt:{},pave:{t:[.93,.95,1]},concrete:{},conc2:{},plaster:{},plasterw:{},brick:{},metal:{m:.35},rust:{m:.35},wood:{},granite:{},snow:{},lime:{},panel:{m:.1},ice:{},tile:{},stone:{},terrazzo:{},parq:{}};
export async function textures(){const L=[];for(const n in PBR){L.push([n,'_c.jpg',1],[n,'_n.jpg',0])}L.push(['furn','_c.webp',1],['furn','_n.jpg',0],['car','_c.jpg',1],['sign','.webp',1],['leaf','.webp',1],['facade','.webp',1]);const R={};
 await Promise.all(L.map(async([n,e,s])=>{const t=await load(n,e,s,!['sign','leaf','car','furn'].includes(n));R[n+e]=t}));
 const g=(a,b)=>{U[a].value=R[b]};g('uSn','snow_c.jpg');g('uSnN','snow_n.jpg');g('uAs','asphalt_c.jpg');g('uAsN','asphalt_n.jpg');g('uPv','pave_c.jpg');g('uPvN','pave_n.jpg');
 for(const k of['sign.webp','leaf.webp'])R[k].generateMipmaps=true;R['facade.webp'].wrapS=THREE.RepeatWrapping;R['facade.webp'].anisotropy=LOW.v?4:8;U.uFac.value=R['facade.webp'];tex=R;return R}
export let tex={};
export const FOG=`
uniform vec3 uFog,uFogS,uSunD;uniform float uFogD,uFogH,uIn;
vec3 fogAt(vec3 v){float s=max(dot(v,uSunD),0.);return uFog+uFogS*(pow(s,4.)*.30+pow(s,24.)*.55);}
vec3 applyFog(vec3 c,vec3 w,vec3 cam){vec3 d=w-cam;float l=length(d);d/=max(l,1e-3);float h=exp(-max(0.,min(w.y,cam.y))*uFogH*.35);float f=1.-exp(-pow(l*uFogD,1.35)*mix(1.,h,.55));return mix(c,fogAt(normalize(vec3(d.x,max(d.y,0.)*.6,d.z))),clamp(f,0.,1.));}`;
const NOI=`float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
uniform sampler2D uNz;float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return texture2D(uNz,(i+f+.5)*.00390625).r;}`;
// ——— правка стандартного материала ———
// o: kind: 'v' (свет в вершинах) | 'lm' (карта света) | 'probe' (динамика); snow; ground; fac
export function patch(m,o){const own=o.own||{};m.userData.own=own;
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U,own);
  s.vertexShader=(o.kind==='v'?'attribute vec4 aB;attribute vec3 aL2;varying vec4 vB;varying vec3 vL2;':o.kind==='lm'?'attribute vec2 aLm;varying vec2 vLm;':'')+(o.glow?'attribute float glow;varying float vG;':'')+(o.fac||o.multi?'attribute vec3 aR;varying vec3 vR;':'')+'varying vec3 vW;varying vec3 vWN;\n'+s.vertexShader
   .replace('#include <begin_vertex>','#include <begin_vertex>\n'+(o.kind==='v'?'vB=aB;vL2=aL2;':o.kind==='lm'?'vLm=aLm;':'')+(o.glow?'vG=glow;':'')+(o.fac||o.multi?'vR=aR;':'')+(o.wind?'{float k=position.y*position.y*.0016;transformed.x+=sin(uT*1.3+instanceMatrix[3][0])*k;transformed.z+=cos(uT*1.1+instanceMatrix[3][2]*2.)*k;}':''))
   .replace('#include <fog_vertex>','{vec4 q=vec4(transformed,1.);vec3 nn=objectNormal;\n#ifdef USE_INSTANCING\nq=instanceMatrix*q;nn=mat3(instanceMatrix)*nn;\n#endif\nvW=(modelMatrix*q).xyz;vWN=normalize(mat3(modelMatrix)*nn);}');
  if(o.wind)s.vertexShader='uniform float uT;\n'+s.vertexShader;
  let f=s.fragmentShader;
  f=`uniform vec3 uSkyU,uSkyH,uSkyD;uniform float uL1,uL2,uB,uWin,uT,uSnow,uEnv,uBz,uLive,uLv2;uniform sampler2D uSn,uSnN;varying vec3 vW;varying vec3 vWN;
  ${o.kind==='v'?'varying vec4 vB;varying vec3 vL2;':o.kind==='lm'?'varying vec2 vLm;uniform sampler2D uLa,uLb,uLs;':'uniform vec4 uP;uniform float uHot;'}${o.glow?'varying float vG;':''}
  ${o.ground?'uniform vec4 uHo[2];uniform sampler2D uMask,uGl,uMk2,uGl2,uTm,uAs,uPv,uAsN,uPvN;uniform vec4 uGR;uniform vec2 uOf;':''}${o.fac||o.multi?'varying vec3 vR;':''}${o.fac?'uniform sampler2D uFac;uniform vec4 uFA['+FA.length*2+'];uniform float uFM['+FA.length+'];':''}${NOI}${FOG}
  float gSky,gSnow=0.,gRo=0.,gWet=0.;vec3 gL,gNT;vec3 gEmi=vec3(0.);\n`+f;
  // запечённый свет
  const SN=o.multi?'vR.z':(o.snow||0).toFixed(2);const bake=o.ground?'{vec4 g='+(o.gv==='core'?'texture2D(uGl,mq)':o.gv==='near'?'vec4(mk.g,0.,0.,1.)':o.gv==='cfar'?'vec4(.8,0.,0.,1.)':o.gv==='air'?'vec4(.85,0.,0.,1.)':'texture2D(uGl2,mw)')+';gSky=g.r;gL=vec3(1.,.42,.13)*g.g*g.g*6.*uL1+vec3(.8,.9,1.)*g.b*g.b*6.*uL2;}':o.kind==='v'?'gSky=mix(vB.x,max(sqrt(vB.x)*.8,.10),uIn*(1.-step(.62,vB.x)));gL=vB.yzw*vB.yzw*6.*uL1+vL2*vL2*6.*uL2;':o.kind==='lm'?'{vec3 a=texture2D(uLa,vLm).rgb,b=texture2D(uLb,vLm).rgb;gSky=texture2D(uLs,vLm).r;gSky=mix(gSky,max(sqrt(gSky)*.8,.10),uIn);gL=a*a*6.*uL1+b*b*6.*uL2;}':'gSky=uP.w;gL=uP.rgb;';
  const LT=m.isMeshLambertMaterial;const GV=o.gv==='core'?'vec2 mq=(vW.xz-uOf-vec2(-150.,-62.))/vec2(268.,192.);vec3 mk=texture2D(uMask,mq).rgb;':o.gv==='near'?'vec3 mk=texture2D(uTm,vW.xz/1024.).rgb;':o.gv==='cfar'?'vec2 mw=(vW.xz-uGR.xy)/uGR.zw;vec3 mk=texture2D(uMk2,mw).rgb;':o.gv==='air'?'vec3 mk=vec3(0.,.9,.86);':'vec2 mw=(vW.xz-uGR.xy)/uGR.zw;vec3 mk=texture2D(uMk2,mw).rgb;';
  f=f.replace('#include <map_fragment>',(o.ground?'for(int i=0;i<2;i++)if(vW.x>uHo[i].x&&vW.x<uHo[i].y&&vW.z>uHo[i].z&&vW.z<uHo[i].w)discard;\n':'')+(o.ground&&LT?`
   ${GV}
   vec2 ddx=dFdx(vW.xz),ddy=dFdy(vW.xz);vec3 alb;if(mk.r>.5)alb=textureGrad(uAs,vW.xz*.31,ddx*.31,ddy*.31).rgb*1.7+.012;else{alb=textureGrad(uPv,vW.xz*.5,ddx*.5,ddy*.5).rgb;alb=mix(vec3(dot(alb,vec3(.33))),alb,.55)*vec3(.80,.81,.84);}
   float hN=vn(vW.xz*3.1)*.65+vn(vW.xz*17.)*.35,edge=mk.b+(hN-.5)*.5;gSnow=smoothstep(.40,.62,edge);float slush=smoothstep(.16,.42,edge)*(1.-gSnow);alb=mix(alb,alb*.55+vec3(.075),slush*.8);
   alb=mix(alb,textureGrad(uSn,vW.xz*.21,ddx*.21,ddy*.21).rgb*mix(vec3(.80,.785,.76),vec3(.40,.39,.385),smoothstep(.42,.80,vn(vW.xz*.31)))*(.86+.28*hN),gSnow);diffuseColor.rgb*=alb;`:o.ground?`
   ${GV}
   vec2 g1=vW.xz*.5,g2=vW.xz*.31,g3=vW.xz*.21;vec2 ddx=dFdx(vW.xz),ddy=dFdy(vW.xz);vec3 alb,nr;
   if(mk.r>.5){alb=textureGrad(uAs,g2,ddx*.31,ddy*.31).rgb*1.7+.012;nr=textureGrad(uAsN,g2,ddx*.31,ddy*.31).rgb;}
   else{vec3 cP=textureGrad(uPv,g1,ddx*.5,ddy*.5).rgb;alb=mix(vec3(dot(cP,vec3(.33))),cP,.55)*vec3(.80,.81,.84);nr=textureGrad(uPvN,g1,ddx*.5,ddy*.5).rgb;}
   float hN=vn(vW.xz*3.1)*.5+vn(vW.xz*9.)*.3+vn(vW.xz*27.)*.2;
   float edge=mk.b+(hN-.5)*.5+(.5-nr.g)*.12*(1.-mk.r);gSnow=smoothstep(.40,.62,edge);float slush=smoothstep(.16,.42,edge)*(1.-gSnow);
   vec2 nxy=(nr.rg*2.-1.)*(1.-slush*.5);gRo=mix(nr.b,.34,slush*.7);alb=mix(alb,alb*.55+vec3(.075,.075,.075),slush*.8);
   if(gSnow>.01){vec3 sc=textureGrad(uSn,g3,ddx*.21,ddy*.21).rgb,sn=textureGrad(uSnN,g3,ddx*.21,ddy*.21).rgb;alb=mix(alb,sc*mix(vec3(.80,.785,.76),vec3(.40,.39,.385),smoothstep(.46,.80,vn(vW.xz*.31)*.65+vn(vW.xz*1.9)*.35)),gSnow);nxy=mix(nxy,(sn.rg*2.-1.)*1.1,gSnow);gRo=mix(gRo,sn.b,gSnow);}
   ${ULT.v?'gWet=smoothstep(.43,.53,vn(vW.xz*.17)*.62+vn(vW.xz*.71+7.)*.38)*(1.-smoothstep(.1,.6,gSnow))*(1.-slush*.35);alb=mix(alb,alb*.42+vec3(.052,.062,.070)*(.55+.9*vn(vW.xz*2.3)*vn(vW.xz*.9+3.)),gWet);gRo=mix(gRo*.92,.06,gWet);nxy*=1.-gWet*.94;':''}
   gNT=vec3(nxy,1.);diffuseColor.rgb*=alb;`:'#include <map_fragment>')+'\n'+(o.fac||'')+(o.pre||''));
  if(o.fac)f=f.replace('#include <map_pars_fragment>','#include <map_pars_fragment>\nvarying vec2 vFu;');
  if(o.fac)s.vertexShader='varying vec2 vFu;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvFu=uv;');
  // шероховатость в синем канале карты нормалей
  const refl=LT&&(o.multi||o.shine);
  f=f.replace(LT?'#include <normal_fragment_begin>':'#include <roughnessmap_fragment>',`float roughnessFactor=${LT?'1.':'roughness'};
   ${o.ground||o.fac?'roughnessFactor=gRo;':o.multi?'roughnessFactor=vR.x;':m.normalMap?'{vec3 q=texture2D(normalMap,vNormalMapUv).rgb;roughnessFactor*=clamp(q.b*1.15,.04,1.);}':''}
   ${bake}
   ${o.snow||o.multi?`{float n=vn(vW.xz*1.7)*.6+vn(vW.xz*6.3+vW.y)*.4;float up=vWN.y*(gl_FrontFacing?1.:-1.);float k=smoothstep(.52,.86,up+(n-.5)*.55)*smoothstep(.30,.62,gSky)*uSnow*${SN};float fr=${LOW.v?'0.':`smoothstep(.45,.9,vn(vW.xy*2.3+vW.z*2.1)*.6+vn(vW.zy*7.)*.4)*.28*smoothstep(.3,.7,gSky)*uSnow*${SN}`};
     vec3 sc=texture2D(uSn,vW.xz*.4).rgb*mix(vec3(.80,.785,.76),vec3(.40,.39,.385),smoothstep(.46,.80,vn(vW.xz*.31)*.65+vn(vW.xz*1.9)*.35));gSnow=k;diffuseColor.rgb=mix(diffuseColor.rgb,sc,max(k,fr));roughnessFactor=mix(roughnessFactor,.88,max(k,fr));diffuseColor.a=max(diffuseColor.a,k);}`:''}${LT?'\n#include <normal_fragment_begin>\n':''}`);
  f=f.replace('#include <metalnessmap_fragment>','float metalnessFactor='+(o.multi?'vR.y':'metalness')+'*(1.-gSnow);');
  // нормаль: XY из карты, Z восстанавливаем
  f=f.replace('#include <normal_fragment_maps>',o.ground&&LT?'':o.ground?`{vec3 q0=dFdx(vW),q1=dFdy(vW);vec3 tN=normalize(gNT);vec3 wn=normalize(vWN);vec3 tx=normalize(vec3(1.,0.,0.)-wn*wn.x),tz=normalize(vec3(0.,0.,1.)-wn*wn.z);vec3 w=normalize(tx*tN.x-tz*tN.y+wn*tN.z);normal=normalize((viewMatrix*vec4(w,0.)).xyz);}`:
   `#ifdef USE_NORMALMAP_TANGENTSPACE
    {vec2 q=texture2D(normalMap,vNormalMapUv).xy*2.-1.;vec3 mapN=vec3(q,sqrt(max(0.,1.-dot(q,q))));mapN.xy*=normalScale*(1.-gSnow*.8);normal=normalize(tbn*mapN);}
    #endif
    ${o.snow||o.multi?'if(gSnow>.02){vec3 sn=texture2D(uSnN,vW.xz*.4).rgb*2.-1.;vec3 w=normalize(vWN+vec3(sn.x,0.,-sn.y)*.5);normal=normalize(mix(normal,(viewMatrix*vec4(w,0.)).xyz,gSnow));}':''}`);
  f=f.replace('#include <emissivemap_fragment>',(o.emi||'')+(refl?`{vec3 vd=normalize(vW-cameraPosition),wn=normalize(vWN);float nv=max(-dot(vd,wn),0.);vec3 r=reflect(vd,wn);float kk=${o.multi?'clamp(vR.y*.9+(.5-vR.x)*.9,0.,.9)':o.shine.toFixed(2)};kk=mix(kk,1.,pow(1.-nv,4.)*min(kk*2.,1.))*(1.-gSnow);vec3 env=mix(uSkyH*.16+uSkyD*.25,mix(uSkyH*1.35,uSkyU*1.2,clamp(r.y*1.4,0.,1.)),smoothstep(.04,.30,r.y+.05*vn(vec2(atan(r.z,r.x)*9.,1.3))))+uFogS*pow(max(dot(r,uSunD),0.),20.)*5.;gEmi+=env*kk*smoothstep(.0,.55,gSky)*${o.multi?'mix(vec3(1.),diffuseColor.rgb*2.2,vR.y)':o.tint?'diffuseColor.rgb*2.6':'vec3(1.)'};}`:'')+'\ntotalEmissiveRadiance+=gEmi;');
  f=f.replace('#include <lights_fragment_maps>',`
   #if defined(USE_ENVMAP)&&defined(RE_IndirectSpecular)
   ${o.noenv?'radiance+=mix(uSkyD,uSkyU,.5+.5*inverseTransformDirection(normal,viewMatrix).y)*.7;':'radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness);'}
   #endif
   {vec3 wn=inverseTransformDirection(normal,viewMatrix);float u=wn.y;vec3 sk=u>0.?mix(uSkyH,uSkyU,u):mix(uSkyH,uSkyD,-u);
    float bm=1.${o.kind==='probe'?'*(.72+.4*u)':'+1.1*dot(normal-nonPerturbedNormal,normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz+geometryViewDir))'};
    irradiance+=(sk*gSky+gL*clamp(bm,.4,1.6))*PI;
    #if defined(USE_ENVMAP)&&defined(STANDARD)
    radiance*=uEnv*smoothstep(.0,.55,gSky);
    #endif
   }`);
  f=f.replace('#include <fog_fragment>',`gl_FragColor.rgb=applyFog(gl_FragColor.rgb,vW,cameraPosition);${ULT.v&&o.ground?'gl_FragColor.a=1.-gWet*.94;':''}`);
  if(o.pane)f=f.replace('#include <opaque_fragment>','float fr=pow(1.-abs(dot(normalize(vViewPosition),normal)),3.);diffuseColor.a=clamp(diffuseColor.a+fr*.6+gSnow,0.,1.);\n#include <opaque_fragment>');
  s.fragmentShader=f};
 m.customProgramCacheKey=()=>JSON.stringify([o.noenv?1:0,o.kind,o.snow||0,o.multi?1:0,o.ground?(o.gv||1):0,o.fac||'',o.emi||'',o.pre||'',o.glow?1:0,o.wind?1:0,o.pane?1:0,!!m.normalMap,!!m.isMeshLambertMaterial,o.shine||0]);return m}
// фасады вдали: окна рисует шейдер, поэтому чёткие с любого расстояния
// один материал на все фасады: параметры по номеру вершины
const FA=[[3.4,3.2,.46,.56,.05,.055,.065,.9,0],[3.0,3.0,.5,.5,.05,.055,.065,.9,0],[2.6,3.4,.5,.72,.045,.05,.06,.7,0],[2.2,3.6,1,.58,.05,.11,.2,.6,1],[1.8,3.7,.95,.74,.05,.10,.20,.3,1],[1.6,3.6,.94,.66,.05,.13,.13,.35,1],
 [1.7,3.3,1,.74,.045,.215,.185,.34,1],[2.0,3.6,1,.86,.016,.092,.088,.30,1],[2.2,3.7,.90,.88,.035,.045,.055,.4,1],[2.4,3.5,1,.56,.05,.15,.26,.55,1],[4.2,3.5,.80,.50,.04,.11,.26,.8,1],[3.6,3.4,.56,.74,.045,.048,.052,.85,0],[1.7,3.8,.98,.93,.40,.29,.055,.26,1],[1.9,3.6,.92,.80,.20,.10,.055,.3,1],[3.2,5.2,.62,.78,.09,.14,.18,.6,1],[2.9,3.1,.48,.52,.045,.05,.06,.9,0],[1.5,2.6,1,.55,.05,.17,.17,.34,1],[1.9,3.9,.90,.93,.018,.070,.088,.26,1],[3.4,5.6,.52,.70,.05,.07,.09,.8,0],[1.9,3.1,1,.80,.05,.13,.17,.22,0],[3.1,4.4,.86,.72,.035,.045,.05,.5,1],[2.7,3.3,.52,.60,.045,.055,.065,.85,1],[1.8,3.6,.96,.66,.035,.10,.14,.3,1],[1.8,3.6,1,.95,.022,.085,.15,.22,1],[2.5,3.1,.46,.52,.05,.055,.06,.9,0],[2.9,7.0,.52,.80,.16,.10,.05,.5,1],
 // 60…: лазурный, бирюзовый, мятный с белыми поясами, кирпич высотки, бронзовый витраж, бело-синие ленты, камень, белый с синими полосами
 [1.45,3.2,1,.80,.030,.115,.36,.22,1],[1.5,3.2,1,.80,.05,.30,.36,.22,1],[2.4,3.3,1,.83,.035,.20,.185,.24,1],[2.45,3.3,.46,.56,.045,.12,.125,.85,1],[1.5,3.4,1,.88,.115,.085,.07,.28,1],[2.3,3.5,1,.55,.035,.13,.33,.35,1],[2.9,3.7,.44,.62,.06,.062,.07,.85,1],[6.4,3.2,.66,.95,.035,.15,.36,.30,1],
 // 68…: дуга министерств, золотое стекло, стеклянные торцы, светлая стена с щелями, медцентры: лента, окна группами, плитка, стекло
 [2.9,3.4,.36,.42,.07,.07,.065,.85,0],[1.5,3.3,1,.94,.52,.34,.045,.16,1],[3.0,3.25,1,.76,.075,.20,.29,.25,1],[2.3,3.25,.72,.80,.055,.15,.21,.26,1],[2.4,4.1,1,.44,.02,.11,.095,.30,1],[4.6,3.9,.70,.42,.05,.14,.33,.40,1],[5.2,4.0,.44,.40,.04,.15,.135,.50,1],[1.6,4.2,1,.93,.10,.26,.36,.20,1]];
const FU={uFA:{value:FA.flatMap(f=>[new THREE.Vector4(f[0],f[1],f[2],f[3]),new THREE.Vector4(f[4],f[5],f[6],f[7])])},uFM:{value:FA.map(f=>f[8])}};
const FACS=`
 int fi=int(vR.x*255.+.5);if(fi>37&&fi<42){vec3 fN=normalize(vWN),vd=normalize(vW-cameraPosition);
  if(fi==41){vec2 p=vec2(vFu.x*.83333,vFu.y/.74),fw=clamp(fwidth(p),1e-4,1.);if(fw.x>.5)fw.x=.05;vec2 q=fract(p),id=floor(p);float far=smoothstep(.08,.4,max(fw.x,fw.y));
   float ln=max(1.-smoothstep(.008,.008+fw.x*1.3,min(q.x,1.-q.x)),1.-smoothstep(.012,.012+fw.y*1.3,min(q.y,1.-q.y)))*(1.-far);
   // листы металла чуть разные, подтёки сажи сверху вниз
   float st=smoothstep(.50,.85,vn(vec2(vFu.x*.55,vW.y*.05+3.)));diffuseColor.rgb*=(.93+.14*h21(id))*(1.-.30*st)*(1.-.27*ln);gRo=.42;
   vec3 rr=reflect(vd,normalize(fN+(vec3(h21(id+1.),h21(id+2.),h21(id+3.))-.5)*.03));float nv=max(-dot(vd,fN),0.);float ar=0.;
   if(vW.y<5.4){vec2 a=vec2((fract(vFu.x/4.)-.5)*3.55,vW.y);float w=1.12,top=3.2;ar=step(abs(a.x),w)*step(1.5,a.y)*step(a.y,top+sqrt(max(0.,w*w-a.x*a.x)));float tr=step(abs(a.x),w+.22)*step(a.y,top+sqrt(max(0.,(w+.22)*(w+.22)-a.x*a.x)));diffuseColor.rgb*=mix(mix(.92,1.22,tr),.10,ar);}
   gEmi+=(mix(uSkyH*.55,uSkyU*.75,clamp(rr.y,0.,1.))+uFogS*pow(max(dot(rr,uSunD),0.),14.)*2.2)*(.10+.34*pow(1.-nv,3.))*(1.-.5*ln)*(1.-ar*.6);}
  else if(fi==40){float rb=abs(fract(vFu.x/.62)-.5)*2.,fr=clamp(fwidth(vFu.x)/.62,0.,1.);diffuseColor.rgb*=mix(.62+.55*smoothstep(.55,.95,rb),.86,smoothstep(.3,.9,fr));gRo=.5;}
  else{
   vec2 p,id,q,w;float ln=0.,cy=0.,wm=0.,big=0.;vec3 base=vec3(.022,.085,.125);
   if(fi==38){p=vFu/vec2(2.35,3.05);p.y-=.16;w=vec2(.024,.022);base=vec3(.020,.105,.175);}
   else{vec3 k=(vW-vec3(50.,30.12,2316.))/25.;float la=asin(clamp(k.y/length(k),-1.,1.)),az=atan(k.z,k.x);
    if(vFu.x>.5){p=vec2(az*11.46,length(vW-vec3(75.4,54.6,2325.6))*.0+vW.y*.62);w=vec2(.05,.10);base=vec3(.030,.060,.075);}
    else{p=vec2(az*14.3239+la*3.2,la*16.5);w=vec2(.022,.030);
     // несущая сетка ромбами видна сквозь стекло
     float s1=az*3.81972+la*3.1,s2=az*3.81972-la*3.1,f1=max(fwidth(s1),.0005),f2=max(fwidth(s2),.0005);if(f1>.4)f1=.02;if(f2>.4)f2=.02;big=max(1.-smoothstep(.030,.030+f1*1.5,abs(fract(s1)-.5)),1.-smoothstep(.030,.030+f2*1.5,abs(fract(s2)-.5)));
     // перекрытия: голубые полосы, как на фото; спираль сдвигается от этажа к этажу
     float fl_=(vW.y-14.)/6.,fn=floor(fl_+.5),dy=abs(fl_-fn)*6.;float a0=az-1.5708+(fn-3.)*.10;float arc=smoothstep(1.02,.94,abs(a0+.10))*step(-.5,fn)*step(fn,5.5),fy=fwidth(vW.y);cy=(1.-smoothstep(.30,.30+fy*1.5+.05,dy))*arc*step(.10,h21(vec2(floor(az*9.),fn)));cy+=.30*exp(-dy*1.6)*arc;big=max(big,(1.-smoothstep(.22,.22+fy*1.5+.05,dy))*.6);
     vec2 wi=floor(vec2(az*14.3239+la*3.2,la*16.5));wm=step(.955,h21(wi*1.3+3.))*step(vW.y,40.)*(.5+.5*h21(wi));}}
   id=floor(p);q=fract(p);vec2 fw=clamp(fwidth(p),1e-4,1.);if(fw.x>.45)fw.x=.03;float far=smoothstep(.35,.9,max(fw.x,fw.y));
   ln=max(1.-smoothstep(w.x,w.x+fw.x*1.5,min(q.x,1.-q.x)),1.-smoothstep(w.y,w.y+fw.y*1.5,min(q.y,1.-q.y)))*(1.-far*.7);
   float r=h21(id+floor(vWN.xz*3.)),r2=h21(id*1.7+9.),brk=step(fi==38?.955:.975,r);
   // каждое стекло чуть наклонено: отражение ломается по панелям
   vec3 n=normalize(fN+(vec3(h21(id+1.1),h21(id+2.2),h21(id+3.3))-.5)*(fi==38?.055:.035)),rr=reflect(vd,n);float nv=max(-dot(vd,fN),0.),F=.24+.76*pow(1.-nv,2.8);
   float ho=.03+.085*vn(vec2(atan(rr.z,rr.x)*9.,1.3))+.05*step(.6,h21(vec2(floor(atan(rr.z,rr.x)*26.),4.)));
   vec3 sk=mix(uSkyH*1.35,uSkyU*1.1,clamp(rr.y*1.4,0.,1.))+uFogS*pow(max(dot(rr,uSunD),0.),24.)*5.;
   vec3 gd=mix(uSkyH*.30,(uSkyH+uSkyD)*.42*(.55+.75*vn(vW.xz*.18+rr.xz*9.)),smoothstep(-.02,-.35,rr.y));vec3 rf=mix(gd,sk,smoothstep(ho,ho+.02,rr.y));
   vec3 c=base*(.75+.5*r2);c=mix(c,vec3(.16,.20,.22),big*.30);c=mix(c,vec3(.010,.011,.012),brk);
   if(fi==38){float dr=step(.86,h21(vec2(id.x,7.)))*step(id.y,.5)*step(-.5,id.y);c=mix(c,vec3(.012,.018,.022),dr*.7);ln=max(ln,dr*(1.-smoothstep(.02,.02+fw.x*1.5,abs(q.x-.5))));}
   vec3 frm=fi==38?vec3(.030,.034,.038):vec3(.050,.066,.076);diffuseColor.rgb*=mix(c,frm*2.2,ln);gRo=mix(.22,.6,max(ln,brk));
   gEmi+=rf*F*(1.-ln*.8)*(1.-brk*.85)*(fi==38?.95:.85);gEmi+=(vec3(.05,.62,.85)*cy*.75*uL1+vec3(1.,.56,.22)*wm*.34*uL1)*(1.-ln)*(1.-brk);
  }}else if(fi>25&&fi<60){float L=float(fi>41?fi-30:fi-26),gd=step(7.5,L)*step(L,11.5);vec2 p=vec2(vFu.x/12.8,gd>.5?vFu.y/4.2:(vFu.y-4.2)/6.4);vec2 dx=dFdx(p)*vec2(1.,.033333),dy=dFdy(p)*vec2(1.,.033333);
  // полоса ленты; края полосы не пускаем в соседнюю
  float fy=clamp(fract(p.y),.004,.996);vec4 c=textureGrad(uFac,vec2(p.x,1.-(L+1.-fy)*.03333333),dx,dy);float gl=clamp((1.-c.a)*2.,0.,1.);vec2 md=floor(vec2(p.x*4.,p.y*2.));float r2=h21(md+L*7.+floor(vW.xz/60.)*3.),far=smoothstep(.2,.7,max(abs(dx.x)+abs(dy.x),abs(dFdx(p.y))+abs(dFdy(p.y))));
  float burn=smoothstep(.70,.86,vn(vW.xz*.021+vW.y*.028+11.));vec3 tx=c.rgb*(1.+.10*(vn(vec2(vFu.x*.21,vFu.y*.09))-.5)*(1.-gl));tx=mix(tx,vec3(.035,.032,.03)*(1.+gl*.2),burn*.75);
  diffuseColor.rgb*=tx/.60;gRo=mix(.9,.16,gl);float lit=step(1.-uWin*.22,r2)*step(h21(md*.71+5.),uWin)*(1.-gd);vec3 vd=normalize(vW-cameraPosition),fn=normalize(vWN);float nv=max(-dot(vd,fn),0.);vec3 rr=reflect(vd,fn);
  gEmi+=gl*(mix(uSkyH*1.5,uSkyU,clamp(rr.y*1.6,0.,1.))+uFogS*pow(max(dot(rr,uSunD),0.),16.)*4.)*(.10+.75*pow(1.-nv,3.))*(1.-burn*.8);gEmi+=vec3(1.,.62,.26)*lit*gl*(1.-burn)*1.6;}else
 {int fj=fi>59?fi-34:fi;vec4 A=uFA[fj*2],G=uFA[fj*2+1];float ml=uFM[fj];vec2 p=vFu/A.xy;vec2 id=floor(p),q=fract(p);vec2 fw=max(fwidth(p),1e-4);float far=smoothstep(.25,.8,max(fw.x,fw.y));
 vec2 a=vec2((1.-A.z)*.5,(1.-A.w)*.6),b=1.-vec2((1.-A.z)*.5,(1.-A.w)*.4);
 // окна утоплены в стену: край проёма виден под углом
 vec3 fN=normalize(vec3(vWN.x,0.,vWN.z)+1e-5),fV=normalize(vW-cameraPosition);float fd=max(-dot(fV,fN),.12);vec2 sh=vec2(fV.x*fN.z-fV.z*fN.x,fV.y)/fd*(fi==20?.34:.17)/A.xy;vec2 q3=q+sh;float nearK=1.-smoothstep(.03,.12,max(fw.x,fw.y));float rev=0.;if(A.z<.99)rev=max(step(q3.x,a.x),step(b.x,q3.x));rev=max(rev,max(step(q3.y,a.y),step(b.y,q3.y)))*nearK;
 vec2 e=smoothstep(a-fw,a+fw,q)*(1.-smoothstep(b-fw,b+fw,q));if(A.z>.99)e.x=1.;float w=mix(e.x*e.y,A.z*A.w,far);
 vec2 sd=id+floor(vWN.xz*7.)*13.+floor(vW.xz/60.)*3.;float r=h21(sd),r2=h21(sd+7.7);float brk=(fi==12?0.:1.)*step(r,(.14+.34*smoothstep(.4,.75,vn(vW.xz*.03+vW.y*.02)))*(fi==6||fi==7||(fi>15&&fi<20)||fi==22||fi==23?.34:fi>59?(fi==63||fi==66||fi==68?.55:.22):fi==20?1.7:1.));
 vec3 wall=diffuseColor.rgb*(.66+.34*vn(vec2(vFu.x*.35,vFu.y*.12)))*(.9+.1*h21(id.yy));wall*=1.-.40*smoothstep(.55,.8,vn(vec2(vFu.x*1.3,vFu.y*.09)+3.));
 float burn=smoothstep(.66,.82,vn(vW.xz*.021+vW.y*.028+11.));wall=mix(wall,vec3(.05,.045,.04),burn*.8);
 vec3 glass=mix(G.rgb*(.8+.4*r2),vec3(.012,.012,.014),max(brk,burn));float mull=ml*(1.-smoothstep(.02,.02+fw.x*1.5,abs(q.x-.5)))*(1.-far)*min(1.,.05/max(fw.x,1e-3));glass=mix(glass,wall*.7,mull);
 if(fi==20){float bd=step(.45,h21(id+3.3));vec2 pb=vec2(vFu.x+.06*sin(vFu.y*3.+id.x*5.),vFu.y/.31+.10*sin(id.x*7.+vFu.x*.7));float ln=smoothstep(.06,.14,abs(fract(pb.y)-.5)*2.-.0)*step(.16,h21(vec2(floor(pb.y),id.x)));vec3 wd=vec3(.17,.125,.085)*(.6+.8*h21(vec2(floor(pb.y)*3.1,id.x)))*(.75+.5*vn(vec2(vFu.x*1.4,vFu.y*30.)));glass=mix(glass,mix(vec3(.012),wd,ln),bd*(1.-far));glass=mix(glass,vec3(.10,.095,.09),bd*far);rev*=1.-bd;}
 glass=mix(glass,wall*(.42+.25*step(b.y,q3.y)),rev);
 diffuseColor.rgb=mix(wall,glass,w);gRo=mix(G.w,mix(.12,.9,max(brk,burn)),w*(1.-far*.35));float lit=step(1.-uWin*.16*step(r,.9),r2)*step(uWin*1.2-h21(sd*.37+2.)*1.0,2.)*step(h21(sd*.71+5.),uWin);gEmi+=vec3(1.,.62,.26)*lit*w*2.2;}`;
// двор пролога: лента из шести полос, свет в окнах гаснет по квартирам и подъездам
const FACY=FACS.replace('vec2(1.,.033333),dy','vec2(1.,.166667),dy').replace('vec2(1.,.033333);','vec2(1.,.166667);').replace('*.03333333)','*.16666667)').replace('gd=step(7.5,L)*step(L,11.5)','gd=step(3.5,L)').replace('float burn=smoothstep(.70,.86,vn(vW.xz*.021+vW.y*.028+11.));vec3 tx','float burn=(1.-uLive)*smoothstep(.70,.86,vn(vW.xz*.021+vW.y*.028+11.));vec3 tx').replace('*uLitMark*','').replace('step(h21(md*.71+5.),uWin)*(1.-gd);','step(h21(md*.71+5.),uWin)*(1.-gd);{float bl=h21(floor(vec2(vW.x+vW.z,vW.y)*vec2(.045,.11))+3.7);lit=max(lit,step(.02,uLive)*step(r2,gd>.5?.8:.36)*step(bl,uLv2));}').replace('gEmi+=vec3(1.,.62,.26)*lit*gl*(1.-burn)*1.6;','gEmi+=mix(vec3(1.,.50,.17),vec3(1.,.72,.40),h21(md*1.9+8.))*lit*gl*(1.-burn)*mix(1.6,(.10+2.3*dot(c.rgb,vec3(.33)))*mix(.45,1.1,h21(md+2.))*(gd>.5?.8:1.),step(.02,uLive));');
// матовые и металлические поверхности без текстур: [шероховатость, металл, снег]
const MU=[[.72,0,1],[.8,0,1],[.95,0,1],[.42,.55,1],[.95,0,1],[.95,0,0],[.95,0,1],[.4,.3,1],[.24,.85,.8],[.3,.8,.3],[.25,.4,.5],[.6,0,.6],[.08,0,.25],[.30,0,1],[.46,.55,.9]];
const G=(t,o={})=>({t,...o});
const DEF={
 plain:{r:.72},shell:{r:.72,snow:0},paint:{r:.8},cloth:{r:.95},plasterw:{x:'plasterw'},steel:{r:.42,m:.55},dark:{c:[.008,.008,.01],r:.95,snow:0},bark:{r:.95},birch:{r:.8,birch:1},
 glass:{r:.08,m:.0,snow:.25,env:1.5,spec:1},carglass:{r:.10,m:0,env:1.2},gold:{r:.24,m:.85,snow:.8,env:1.6,flat:1},egg:{r:.46,m:.55,snow:.9,env:1.1},goldt:{r:.3,m:.8,snow:.3},khan:{r:.6,snow:.6,two:1},dome:{r:.25,m:.4,snow:.5},teal:{r:.4,m:.3},roof:{r:.95},
 furn:{atlas:'furn'},car:{r:.38,m:.15,map:'car_c.jpg',env:1.1},sign:{map:'sign.webp',at:.5,r:.75,snow:.35,off:1},fence:{},signe:{map:'sign.webp',at:.4,r:.6,snow:0,sg:1},sign2:{map:'sign2.webp',at:.5,r:.75,snow:.35,off:1},signe2:{map:'sign2.webp',at:.4,r:.6,snow:0,sg:1},sign3:{map:'sign3.webp',at:.5,r:.75,snow:.35,off:1},signe3:{map:'sign3.webp',at:.4,r:.6,snow:0,sg:1},carpetd:{r:.97,snow:0},wire:{map:'sign.webp',at:.4,r:.6,snow:.3},leaf:{map:'leaf.webp',at:.42,r:.95,snow:.5,two:1},
 pane:{r:.06,m:0,o:.22,snow:.5,env:1.4,two:0},emit:{e:1},emitp:{e:2},emitb:{e:3},emitr:{e:4},ground:{ground:1},snow:{x:'snow',snow:0}};
export const mats={};
// один общий силуэт для теней вместо сотен отдельных
export function shadowProxy(L){let n=0,t=0;for(const g of L){n+=g.attributes.position.count;t+=g.index.count}const p=new Float32Array(n*3),i=new Uint32Array(t);let a=0,b=0;for(const g of L){p.set(g.attributes.position.array,a*3);const q=g.index.array;for(let k=0;k<q.length;k++)i[b+k]=q[k]+a;a+=g.attributes.position.count;b+=q.length}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setIndex(new THREE.BufferAttribute(i,1));g.computeBoundingSphere();const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({colorWrite:false,depthWrite:false}));m.castShadow=true;m.matrixAutoUpdate=false;m.renderOrder=-20;g.setDrawRange(0,0);m.onBeforeShadow=()=>g.setDrawRange(0,Infinity);m.onAfterShadow=()=>g.setDrawRange(0,0);return m}
// отдельные выключатели света: поезд и шар
const YL={value:1};export const SUF={bunk:{uL1:{value:0}},yl:{uL1:YL},yt:{uL1:{value:1}},yg:{uL1:{value:1}},yd:{uL1:YL,uFac:{value:null}},train:{uL1:{value:1}},sph:{uL2:{value:0}},south:{uMk2:{value:null},uGl2:{value:null},uGR:{value:new THREE.Vector4(-560,300,940,2380)}},expo:{uL1:{value:1}},near:{uTm:{value:null}},g0:{uOf:{value:new THREE.Vector2(0,0)}},g12:{uOf:{value:new THREE.Vector2(-12,0)}},cfar:{uMk2:{value:null},uGR:{value:new THREE.Vector4(0,0,1,1)}},air:{uMk2:{value:null},uGl2:{value:null},uGR:{value:new THREE.Vector4(0,0,1,1)}}};
const LM={a:{value:null},b:{value:null},s:{value:null}};export const setLM=(a,b,s)=>{LM.a.value=a;LM.b.value=b;LM.s.value=s};
export function mat(name,kind,suf=''){const k=name+'|'+kind+'|'+suf;if(mats[k])return mats[k];const fac=name==='fac';const d=DEF[name]||(PBR[name]?{x:name}:{r:.8});const o={vertexColors:true,roughness:d.r??1,metalness:d.m||0};
 if(d.x){const p=PBR[d.x];o.map=tex[d.x+'_c.jpg'];o.normalMap=tex[d.x+'_n.jpg'];o.metalness=p.m||0;o.normalScale=new THREE.Vector2(1.1,1.1)}
 if(d.atlas){o.map=tex.furn_c||tex['furn_c.webp'];o.normalMap=tex['furn_n.jpg'];o.alphaTest=.4}
 if(d.map)o.map=tex[d.map];if(d.at)o.alphaTest=d.at;if(d.o){o.transparent=true;o.opacity=d.o;o.depthWrite=false}if(d.c)o.color=new THREE.Color(...d.c);
 if(d.two)o.side=THREE.DoubleSide;if(d.off){o.polygonOffset=true;o.polygonOffsetFactor=-2;o.polygonOffsetUnits=-2}
 const m=STD(o);m.color.multiplyScalar(1.3);m.envMapIntensity=1;if(name==='granite')m.roughness=.8;if(name==='ice'){m.roughness=.42;m.normalScale?.set(.5,.5)}
 const p={noenv:/^(concrete|conc2|plaster|plasterw|brick|rust|wood|snow|lime|parq|sign|signe|leaf|wire|birch|bark|fence|furn)$/.test(name),kind,...(name==='ice'?{pre:'{float l=dot(diffuseColor.rgb,vec3(.33));diffuseColor.rgb=mix(vec3(.62),vec3(l),.45)*vec3(.50,.66,.80);}',emi:'{vec3 vd=normalize(vW-cameraPosition);float b=pow(max(dot(vd,uSunD),0.),2.);gEmi+=diffuseColor.rgb*(uFogS*(.8+3.*b)+(uSkyD+uSkyH)*.5)*max(gSky,.5);}'}:{}),snow:kind==='lm'?(d.snow??1)*1:(d.snow??1)};if(d.ground){p.ground=1;p.snow=0;p.gv=suf[0]==='g'?'core':suf==='near'||suf==='cfar'||suf==='air'?suf:''}if(kind==='lm'){p.own={uLa:LM.a,uLb:LM.b,uLs:LM.s}}if(kind==='probe'){p.own={uP:{value:new THREE.Vector4(.1,.1,.1,.5)},uHot:{value:0}};p.snow=0}
 if(d.o)p.pane=1;{const s={glass:.55,carglass:.42,pane:.12,gold:.62,egg:.5,goldt:.5,dome:.5,steel:.4,teal:.3,car:.10,metal:.12}[name];if(s){p.shine=s;p.tint=['gold','egg','goldt','dome','steel','teal','metal'].includes(name)}}if(suf&&SUF[suf])p.own={...(p.own||{}),...SUF[suf]};
 if(fac){p.fac=suf==='yd'?FACY:FACS;p.snow=.6;p.own={...(p.own||{}),...FU}}
 if(name==='multi'){p.multi=1;p.snow=0}
 if(name==='birch')p.pre='{float b=vn(vec2(vW.x*9.+vW.z*9.,vW.y*5.));float s=smoothstep(.62,.7,vn(vec2(atan(vWN.x,vWN.z)*2.2,vW.y*7.)))*smoothstep(.3,.5,b);diffuseColor.rgb=mix(vec3(.72,.70,.66)*(.8+.3*b),vec3(.06,.05,.05),max(s,1.-smoothstep(.1,1.1,vW.y)*.85));}';
 if(d.sg)p.emi='gEmi+=diffuseColor.rgb*diffuseColor.rgb*3.;';if(d.e)p.emi=['','gEmi+=diffuseColor.rgb*5.*uL1;','gEmi+=diffuseColor.rgb*5.*uL2;diffuseColor.rgb*=mix(.25,1.,uL2);','{float on=smoothstep(0.,.02,uB-vMapE);gEmi+=diffuseColor.rgb*5.*on;}','gEmi+=diffuseColor.rgb*4.*step(.35,vn(vec2(uT*3.,4.)))*uL1*.5;'][d.e];
 if(d.e===3){p.pre='';m.defines={...m.defines};const b=p;patch(m,b);const ob=m.onBeforeCompile;m.onBeforeCompile=s=>{ob(s);s.vertexShader='varying float vMapE;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvMapE=uv.x;');s.fragmentShader='varying float vMapE;\n'+s.fragmentShader};if(d.r===undefined)m.roughness=.4}else patch(m,p);
 if(kind==='probe')m.userData.P=p.own.uP.value;
 return mats[k]=m}
// ——— чтение бинарника ———
// ——— загрузка файлов: счётчик байтов, повтор при обрыве, версии в адресе ———
export const PG={got:0,tot:0,cb:null};const AU=p=>window.AU?window.AU(p):p,SZ=p=>window.VH?.[p]?.[1]||3e5;
const prog=n=>{PG.got+=n;PG.cb?.(Math.min(1,PG.got/Math.max(1,PG.tot)))};
export async function file(p,count=true){const sz=SZ(p);if(count)PG.tot+=sz;let g=0;for(let k=0;;k++)try{const r=await(k===0&&window.PRE?.[p]||fetch(AU(p)));if(!r.ok)throw new Error(p+' '+r.status);const rd=r.body.getReader(),ch=[];for(;;){const{done,value}=await rd.read();if(done)break;ch.push(value);const q=Math.min(value.length,sz-g);if(count&&q>0){g+=q;prog(q)}}if(count&&sz>g){prog(sz-g);g=sz}return await new Blob(ch).arrayBuffer()}catch(e){if(k>3)throw e;await new Promise(o=>setTimeout(o,700*(k+1)))}}
export const pic=(p,c)=>img(p,c);const img=(p,count=true,k=0)=>{const sz=SZ(p);if(count&&!k)PG.tot+=sz;return new Promise((o,x)=>tl.load(AU(p),t=>{if(count)prog(sz);o(t)},undefined,()=>k<3?setTimeout(()=>img(p,count,k+1).then(o,x),700*(k+1)):x(new Error(p))))};
const mapT=(n,c)=>img('w/'+n+'.webp',c).then(t=>{const m=n.slice(0,4)==='mask';t.generateMipmaps=!m;t.minFilter=m?THREE.LinearFilter:THREE.LinearMipmapLinearFilter;t.anisotropy=2;return t});
export async function maps(){const[m,l,c]=await Promise.all(['mask','gl','maskc'].map(n=>mapT(n,true)));m.flipY=false;l.flipY=true;c.flipY=false;SUF.cfar.uMk2.value=c;m.needsUpdate=l.needsUpdate=c.needsUpdate=true;U.uMask.value=m;U.uGl.value=l;return{gl:l.image}}
export const banner=i=>load('ban'+i,'.webp',1,false);
export async function southsign(){tex['sign2.webp']=await load('sign2','.webp',1,false)}
export async function yardTex(){const f=k=>load('facy_'+k,'.webp',1);const[a,b]=await Promise.all([f('a'),f('b')]);a.wrapT=b.wrapT=THREE.ClampToEdgeWrapping;a.anisotropy=b.anisotropy=LOW.v?4:8;a.needsUpdate=b.needsUpdate=true;return{a,b}}
export async function sign3(){tex['sign3.webp']=await load('sign3','.webp',1,false)}
export async function lightmaps(){setLM(...await Promise.all(['lm_a','lm_b','lm_s'].map(n=>mapT(n,false))))}
// на компьютере после старта подменяем быстрые текстуры чёткими
export async function hires(){for(const k in tex)try{const t=await img('t/'+k,false);tex[k].dispose();tex[k].image=t.image;tex[k].needsUpdate=true;await new Promise(o=>setTimeout(o,60))}catch{}}
class Rd{constructor(ab){this.b=new Uint8Array(ab);const L=new DataView(ab).getUint32(0,true);this.J=JSON.parse(new TextDecoder().decode(this.b.subarray(4,4+L)));this.o=4+L}
 c1(n){const b=this.b,o=this.o,r=new Uint8Array(n);let a=0;for(let i=0;i<n;i++){const v=b[o+i];a=a+(v>>>1^-(v&1))&255;r[i]=a}this.o+=n;return r}
 c2(n){const b=this.b,o=this.o,r=new Uint16Array(n);let a=0;for(let i=0;i<n;i++){const v=b[o+i]|b[o+n+i]<<8;a=a+(v>>>1^-(v&1))&65535;r[i]=a}this.o+=n*2;return r}
 ix(n,w){const b=this.b,o=this.o,r=w===4?new Uint32Array(n):new Uint16Array(n);let h=0;for(let i=0;i<n;i++){let e=b[o+i]|b[o+n+i]<<8;if(w===4)e+=(b[o+2*n+i]|b[o+3*n+i]<<8)*65536;r[i]=h-e;if(!e)h++}this.o+=n*w;return new THREE.BufferAttribute(r,1)}}
const unz=async ab=>new Rd(await new Response(new Blob([ab]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
export async function geos(p,Geo,count=true){const r=await unz(await file(p,count));for(const d of r.J){const g=new THREE.BufferGeometry(),n=d.n;for(const[q,k,w,lo,sc]of d.A){const a=q==='skinIndex'?new Uint16Array(n*k):new Float32Array(n*k);for(let c=0;c<k;c++){const v=w===2?r.c2(n):r.c1(n);for(let i=0;i<n;i++)a[i*k+c]=lo[c]+v[i]*sc[c]}if(q==='skinWeight')for(let i=0;i<n;i++){const o=i*4,s=a[o]+a[o+1]+a[o+2]+a[o+3]||1;for(let c=0;c<4;c++)a[o+c]/=s}g.setAttribute(q,new THREE.BufferAttribute(a,k))}g.setIndex(r.ix(d.t,d.w));const[a,b]=d.k.split('#');if(b!==undefined)(Geo[a]||=[])[+b]=g;else Geo[a]=g}return r.J}
export async function world(p,count=true){const r=await unz(await file(p,count));return r.J.map(d=>geom(r,d))}
export function*unpack(b,J,o){const r=Object.create(Rd.prototype);r.b=b;r.o=o;for(const d of J)yield geom(r,d)}
function geom(r,d){const n=d.n,g=new THREE.BufferGeometry(),p=new Float32Array(n*3),no=new Int8Array(n*4),u=new Float32Array(n*2),c=new Uint8Array(n*4),b=new Uint8Array(n*4),b2=new Uint8Array(n*4),fl=['sign','signe','sign2','signe2','sign3','signe3','wire','leaf','car','furn'].includes(d.m);
  for(let k=0;k<3;k++){const v=r.c2(n),l=d.lo[k],s=d.sc[k];for(let i=0;i<n;i++)p[i*3+k]=l+v[i]*s}for(let k=0;k<3;k++){const v=r.c1(n);for(let i=0;i<n;i++)no[i*4+k]=(v[i]<<24>>24)*3}
  for(let k=0;k<2;k++){const v=r.c2(n),l=d.u0[k],s=d.us[k];if(k&&fl)for(let i=0;i<n;i++)u[i*2+1]=1-l-v[i]*s;else for(let i=0;i<n;i++)u[i*2+k]=l+v[i]*s}
  for(let k=0;k<3;k++){const v=r.c1(n);for(let i=0;i<n;i++)c[i*4+k]=v[i]}for(let i=0;i<n;i++)c[i*4+3]=255;for(let k=0;k<7;k++){const v=r.c1(n),a=k<4?b:b2,o=k<4?k:k-4;for(let i=0;i<n;i++)a[i*4+o]=v[i]}
  g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('normal',new THREE.BufferAttribute(no,4,true));g.setAttribute('uv',new THREE.BufferAttribute(u,2));g.setAttribute('color',new THREE.BufferAttribute(c,4,true));
  if(d.v){const a=r.c2(n),e=r.c2(n),w=new Uint16Array(n*2);for(let i=0;i<n;i++){w[i*2]=a[i];w[i*2+1]=e[i]}g.setAttribute('aLm',new THREE.BufferAttribute(w,2,true))}else{g.setAttribute('aB',new THREE.BufferAttribute(b,4,true));g.setAttribute('aL2',new THREE.BufferAttribute(b2,4,true))}
  if(d.r){const q=r.c1(n),a=new Uint8Array(n*4);for(let i=0;i<n;i++){if(d.m==='fac')a[i*4]=q[i];else{const v=MU[q[i]];a[i*4]=v[0]*255;a[i*4+1]=v[1]*255;a[i*4+2]=v[2]*255}}g.setAttribute('aR',new THREE.BufferAttribute(a,4,true))}
  g.setIndex(r.ix(d.t,d.w));g.computeBoundingSphere();return{a:d.a,m:d.m,g,lm:!!d.v}}
// ——— небо ———
export const SKY={uZen:{value:C(.05,.08,.17)},uMid:{value:C(.16,.15,.24)},uHor:{value:C(.62,.36,.22)},uCl:{value:C(.10,.11,.17)},uClS:{value:C(1.5,.55,.18)},uCov:{value:.55},uStar:{value:0},uAur:{value:0},uStorm:{value:0},uDisc:{value:1}};
export function sky(env){const m=new THREE.Mesh(new THREE.SphereGeometry(100,48,32),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,depthTest:!env,uniforms:{...U,...SKY},vertexShader:'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(modelViewMatrix)*position,1.);gl_Position=vec4(p.xy,p.w*.99999,p.w);}',
 fragmentShader:`varying vec3 d;uniform vec3 uZen,uMid,uHor,uCl,uClS;uniform float uCov,uStar,uAur,uStorm,uT,uDisc;${NOI}${FOG}
 float fb(vec2 p){float a=.5,r=0.;for(int i=0;i<${LOW.v?3:4};i++){r+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.1;a*=.5;}return r;}
 void main(){vec3 v=normalize(d);float y=max(v.y,0.);float s=max(dot(v,uSunD),0.);
  vec3 c=mix(uHor*(.35+.9*pow(s,3.))+uFogS*pow(s,10.)*.8,uMid,smoothstep(.0,.22,y));c=mix(c,uZen,smoothstep(.12,.7,y));
  c+=uFogS*(pow(s,350.)*7.*uDisc+pow(s,40.)*.7);
  if(uStar>0.){vec2 q=v.xz/(1.+v.y)*170.;vec2 i=floor(q);float h=h21(i);vec2 o=fract(q)-.5-(vec2(h21(i+3.),h21(i+9.))-.5)*.7;float st=smoothstep(.09,.0,length(o))*step(.93,h)*(.4+.6*h21(i+1.7));c+=vec3(.8,.9,1.)*st*uStar*smoothstep(.03,.25,v.y);}
  if(uAur>0.){float a=atan(v.z,v.x);for(int k=0;k<3;k++){float f=float(k);float x=a*(2.4+f)+fb(vec2(a*2.+uT*.03+f*4.,uT*.02))*2.4;float b=pow(abs(sin(x+f*1.7)),14.);float h=smoothstep(.12,.24,y)*smoothstep(.95,.25,y);float r=.6+.4*vn(vec2(a*60.,uT*.5+f));c+=mix(vec3(.05,.9,.45),vec3(.35,.12,.7),smoothstep(.2,.7,y))*b*h*r*uAur*.32;}}
  vec2 p=v.xz/(v.y+.12)*.55+vec2(uT*.004,0.);float n=fb(p*1.3),n2=fb(p*2.9+7.);float den=n*.72+n2*.28;float k=smoothstep(1.-uCov-.12,1.-uCov+.20,den)*smoothstep(-.01,.10,v.y);
  float th=smoothstep(1.-uCov,1.-uCov+.34,den);vec3 cc=mix(uCl*2.1+uClS*(.10+pow(s,2.)*.55),uCl,th);cc+=uClS*pow(s,5.)*(1.-th)*1.1;cc=mix(cc,uHor*.8+uFogS*pow(s,8.)*.4,smoothstep(.22,.0,v.y)*.65);
  c=mix(c,cc,k*.94);vec3 fg=fogAt(normalize(vec3(v.x,y*.6,v.z)));c=mix(c,fg,smoothstep(.13,-.02,v.y)*.85);c=mix(c,fg,uStorm);
  if(v.y<0.)c=mix(fg,uSkyDn(),${env?'smoothstep(0.,-.12,v.y)':'0.'});gl_FragColor=vec4(c,1.);}`.replace('void main(){vec3 v','uniform vec3 uSkyD;vec3 uSkyDn(){return uSkyD*1.4;}\nvoid main(){vec3 v')}));m.frustumCulled=false;m.renderOrder=env?-10:10;return m}
// ——— предметы города: экземпляры по клеткам, вблизи подробные, вдали простые ———
const FAR_={car:[42,0],low:[210,1],lamp:[330,0],bus:[240,0],cont:[260,0],tentA:[170,0],btrp:[190,0],drift:[190,0],jersey:[150,0]};
export function props(parts,list){const by={},out=[],M=new THREE.Matrix4(),q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0),c=new THREE.Color(),geo={};for(const p of parts)(geo[p.a.slice(2)]||=[]).push(p);
 const add=(k,t)=>{const cs=/^car/.test(k)||/@car/.test(k)?LITE.v&&k[0]==='l'?150:72:/^(tentA|btrp|bus)/.test(k)?120:200,i=k+'|'+Math.floor(t[1]/cs+.5)+'|'+Math.floor(t[2]/cs+.5);(by[i]||=[]).push(t)};for(const t of list){add(t[0],t);if(/^car\d/.test(t[0]))add('low'+({car0:0,car1:1,car2:0,car3:2}[t[0]])+'@'+t[0],t)}
 for(const i in by){const k=i.split('|')[0].split('@')[0],L=by[i],key=k.replace(/[\dAB]$/,'')==='bus'?'bus':/^car/.test(k)?'car':/^low/.test(k)?'low':k,f=FAR_[key]||[LOW.v?80:120,0];let cx=0,cz=0,r=0;for(const t of L){cx+=t[1]/L.length;cz+=t[2]/L.length}for(const t of L)r=Math.max(r,Math.hypot(t[1]-cx,t[2]-cz));const ms=[];
  for(const p of geo[k]||[]){const im=new THREE.InstancedMesh(p.g,mat(p.m,'v'),L.length);im.userData.k=key+':'+p.m;L.forEach((t,j)=>{q.setFromAxisAngle(Y,t[3]);M.compose(new THREE.Vector3(t[1],t[5],t[2]),q,new THREE.Vector3(t[4],t[4],t[4]));im.setMatrixAt(j,M);const lk=key==='lamp'||key==='lamps'?.5:1;im.setColorAt(j,c.setRGB(t[6]*lk,t[7]*lk,t[8]*lk))});im.computeBoundingSphere();im.castShadow=/^(car|tent|bus|btr|cont|stop)/.test(k)&&!['sign','carglass','pane'].includes(p.m);im.receiveShadow=true;im.matrixAutoUpdate=false;out.push(im);ms.push(im)}
  CULL.push({x:cx,z:cz,r,m:ms,far:f[0]*(LOW.v?.72:1),near:key==='low'?(LOW.v?.72:1)*42:0})}return out}
export const CULL=[];
export function cull(x,z,k=1){for(const c of CULL){const d=Math.hypot(c.x-x,c.z-z),v=d-c.r<c.far*(c.far>300?Math.max(k,.7):k)&&(!c.near||d-c.r>=c.near);for(const m of c.m)m.visible=v}}
// ——— деревья: экземпляры ———
export function trees(parts,list){const out=[];const by={};for(const t of list)(by[t[0]]||=[]).push(t);const M=new THREE.Matrix4(),q=new THREE.Quaternion(),Y=new THREE.Vector3(0,1,0);
 for(const p of parts){const nm=p.a.slice(2);let L=nm==='fir'?by.fir:(by.birch||[]).filter((_,i)=>i%2===+nm.slice(-1));if(!L?.length)continue;
  // раскладываем по кускам карты, чтобы отсекались за кадром
  const cells={};for(const t of L){const k=Math.floor(t[1]/130+.5)+'|'+Math.floor(t[2]/130+.5);(cells[k]||=[]).push(t)}
  for(const k in cells){const a=cells[k],m=mat(p.m,'v').clone();const base=mats['tree|'+p.m]||(()=>{const d=DEF[p.m],o={vertexColors:true,roughness:.95};if(d.map){o.map=tex[d.map];o.alphaTest=d.at;o.side=THREE.DoubleSide}const mm=STD(o);mm.color.multiplyScalar(1.3);const pp={noenv:true,kind:'v',snow:p.m==='leaf'?.55:.7,wind:1};if(p.m==='birch')pp.pre=mat('birch','v').userData.pre||'{float b=vn(vec2(vW.x*9.+vW.z*9.,vW.y*5.));float s=smoothstep(.62,.7,vn(vec2(atan(vWN.x,vWN.z)*2.2,vW.y*7.)))*smoothstep(.3,.5,b);diffuseColor.rgb=mix(vec3(.72,.70,.66)*(.8+.3*b),vec3(.06,.05,.05),max(s,1.-smoothstep(.1,1.1,vW.y)*.85));}';return mats['tree|'+p.m]=patch(mm,pp)})();
   const im=new THREE.InstancedMesh(p.g,base,a.length);im.userData.k=nm+':'+p.m;a.forEach((t,i)=>{q.setFromAxisAngle(Y,t[3]);M.compose(new THREE.Vector3(t[1],(t[5]||0)-.05,t[2]),q,new THREE.Vector3(t[4],t[4],t[4]));im.setMatrixAt(i,M)});im.computeBoundingSphere();im.castShadow=true;im.receiveShadow=true;if(p.m==='leaf')im.customDepthMaterial=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,map:tex['leaf.webp'],alphaTest:.45,side:THREE.DoubleSide});out.push(im);{const b=im.boundingSphere;CULL.push({x:b.center.x,z:b.center.z,r:b.radius,m:[im],far:LOW.v?150:240,near:0})}}}
 return out}
