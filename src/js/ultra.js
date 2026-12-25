// Ультра-режим для сильных компьютеров: мягкие тени в углах, отражения во льду, луч фонаря в пыли, лучи солнца. На телефонах не создаётся
import * as THREE from 'three';
const V='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
const C=`precision highp float;precision highp int;varying vec2 vUv;uniform highp sampler2D tD;uniform mat4 iP,P;uniform vec2 px;uniform float time;
 vec3 vp(vec2 uv){float d=textureLod(tD,uv,0.).r;vec4 p=iP*vec4(uv*2.-1.,d*2.-1.,1.);return p.xyz/p.w;}
 float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
 float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
 float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
`;
export class Ultra{
 constructor(R,post){this.R=R;this.post=post;const gl=R.getContext(),bf=gl.blendFuncSeparate.bind(gl);
  // светящиеся частицы не трогают маску льда в альфа-канале
  gl.blendFuncSeparate=(a,b,c,d)=>{const q=a===gl.SRC_ALPHA&&b===gl.ONE;bf(a,b,q?gl.ZERO:c,q?gl.ONE:d)};
  const HF=THREE.HalfFloatType;this.rt=new THREE.WebGLRenderTarget(4,4,{type:HF,samples:4});this.rt.depthTexture=new THREE.DepthTexture(4,4,THREE.FloatType);
  const h=(t=THREE.UnsignedByteType)=>new THREE.WebGLRenderTarget(4,4,{type:t,depthBuffer:false});this.a=[h(HF),h(HF)];this.v=[h(HF),h(HF)];this.s=h(HF);
  const base=()=>({tD:{value:this.rt.depthTexture},iP:{value:new THREE.Matrix4()},P:{value:new THREE.Matrix4()},px:{value:new THREE.Vector2()},time:{value:0}}),M=(u,f,o={})=>{const m=new THREE.ShaderMaterial({uniforms:{...base(),...u},vertexShader:V,fragmentShader:C+f,depthTest:false,depthWrite:false,...o});m.toneMapped=false;return m};
  // тени в углах: малый радиус для мебели и складок, большой для дворов
  this.ao=M({},`void main(){vec3 p=vp(vUv);if(-p.z>220.){gl_FragColor=vec4(1.,1.,1.,1.);return;}
   vec3 r=vp(vUv+vec2(px.x,0.))-p,l=p-vp(vUv-vec2(px.x,0.)),u=vp(vUv+vec2(0.,px.y))-p,d=p-vp(vUv-vec2(0.,px.y));vec3 dx=abs(r.z)<abs(l.z)?r:l,dy=abs(u.z)<abs(d.z)?u:d;vec3 n=normalize(cross(dx,dy));
   float g=ign(gl_FragCoord.xy)*6.2832,o=0.,o2=0.;p+=n*(.004-p.z*.0012);
   for(int i=0;i<14;i++){float k=(float(i)+.5)/14.,an=g+float(i)*2.39996;vec2 q=vec2(cos(an),sin(an));{float R=.75;vec2 s=q*k*R*P[1][1]*.5/max(-p.z,.3)*vec2(px.x/px.y,1.);s=clamp(s,-.12,.12);vec3 v=vp(vUv+s)-p;float vv=dot(v,v);o+=max(0.,dot(v,n)-.012-.0015*-p.z)*max(0.,1.-vv/(R*R))/(vv+.012);}
    if(i<9){float R=5.5;vec2 s=q*(float(i)+.5)/9.*R*P[1][1]*.5/max(-p.z,.3)*vec2(px.x/px.y,1.);s=clamp(s,-.22,.22);vec3 v=vp(vUv+s)-p;float vv=dot(v,v);o2+=max(0.,dot(v,n)-.06-.003*-p.z)*max(0.,1.-vv/(R*R))/(vv+.5);}}
   float A=clamp(1.-o*.150,0.,1.),B=clamp(1.-o2*.42,0.,1.);float f=smoothstep(220.,90.,-p.z);gl_FragColor=vec4(mix(1.,A*mix(1.,B,.8),f),-p.z,0.,1.);}`);
  this.bl=M({t:{value:null},d:{value:new THREE.Vector2()}},`uniform sampler2D t;uniform vec2 d;void main(){vec2 c=texture2D(t,vUv).rg;float s=c.r*.24,w=.24;for(int i=1;i<5;i++){float k=exp(-float(i*i)*.11)*.24;for(int j=0;j<2;j++){vec2 q=texture2D(t,vUv+d*float(i)*(j==0?1.:-1.)).rg;float e=k*max(0.,1.-abs(q.g-c.g)/(.06*c.g+.05));s+=q.r*e;w+=e;}}gl_FragColor=vec4(s/w,c.g,0.,1.);}`);
  // отражения во льду и мокром асфальте: луч идёт по картинке
  this.sr=M({sU:{value:new THREE.Color()},sH:{value:new THREE.Color()},t:{value:null},iV:{value:new THREE.Matrix4()},Vw:{value:new THREE.Matrix4()}},`uniform sampler2D t;uniform mat4 iV,Vw;uniform vec3 sU,sH;
   void main(){float m=clamp(1.-texture2D(t,vUv).a,0.,1.);if(m<.04){gl_FragColor=vec4(0.);return;}vec3 p=vp(vUv);vec3 w=(iV*vec4(p,1.)).xyz;vec3 e=vec3(n3(vec3(w.xz*5.,1.))-.5,0.,n3(vec3(w.zx*5.,7.))-.5)*.030+vec3(n3(vec3(w.xz*31.,3.))-.5,0.,n3(vec3(w.zx*31.,9.))-.5)*.022;
   vec3 n=normalize((Vw*vec4(normalize(vec3(0.,1.,0.)+e),0.)).xyz),v=normalize(p),r=reflect(v,n);if(r.z>.55){gl_FragColor=vec4(0.);return;}float fr=.16+.84*pow(1.-max(dot(-v,n),0.),3.);
   float j=ign(gl_FragCoord.xy+fract(time)*61.),L=.10,hit=0.;vec2 uv=vUv;vec3 q=p;float pl=0.;
   for(int i=0;i<34;i++){L*=1.19;pl+=L*(i==0?j:1.);q=p+r*pl;vec4 c=P*vec4(q,1.);if(c.w<=0.)break;uv=c.xy/c.w*.5+.5;if(uv.x<0.||uv.x>1.||uv.y<0.||uv.y>1.)break;float z=vp(uv).z,d=z-q.z;if(d>.02&&d<L*1.6+.35){float a=pl-L,b=pl;for(int k=0;k<5;k++){float o=(a+b)*.5;q=p+r*o;vec4 c2=P*vec4(q,1.);uv=c2.xy/c2.w*.5+.5;if(vp(uv).z>q.z+.01)b=o;else a=o;}hit=1.;break;}if(pl>90.)break;}
   vec2 ed=smoothstep(0.,.10,uv)*smoothstep(0.,.10,1.-uv);vec3 wr=normalize((iV*vec4(r,0.)).xyz),sk=mix(sH*1.25,sU*1.15,clamp(wr.y*1.5,0.,1.));vec3 c=mix(sk,min(texture2D(t,uv).rgb,vec3(6.)),hit*ed.x*ed.y);gl_FragColor=vec4(c,fr*m);}`);
  // луч фонаря в пыли и снегу, с настоящей тенью
  this.vl=M({iV:{value:new THREE.Matrix4()},cp:{value:new THREE.Vector3()},L:{value:new THREE.Vector3()},Ld:{value:new THREE.Vector3()},LI:{value:0},LC:{value:new THREE.Vector2(.86,.97)},dn:{value:1},SM:{value:null},Sm:{value:new THREE.Matrix4()},hs:{value:0},sun:{value:new THREE.Vector4()},t:{value:null}},`uniform mat4 iV,Sm;uniform vec3 cp,L,Ld;uniform float LI,dn,hs;uniform vec2 LC;uniform vec4 sun;uniform sampler2D t;uniform highp sampler2DShadow SM;
   void main(){vec3 p=vp(vUv);float D=length(p);vec3 d=normalize((iV*vec4(p,0.)).xyz);float j=ign(gl_FragCoord.xy+fract(time*7.)*83.);float s=0.;
   if(LI>.01){float T=min(D,24.);for(int i=0;i<26;i++){float k=(float(i)+j)/26.;k=k*k;float t_=.18+T*k,dt=T*2.*(float(i)+j)/26./26.;if(t_>D)break;vec3 w=cp+d*t_,q=w-L;float l=length(q),c=smoothstep(LC.x,LC.y,dot(q/l,Ld));if(c<.002)continue;float v=1.;if(hs>.5){vec4 z=Sm*vec4(w,1.);z.xyz/=z.w;v=texture(SM,vec3(z.xy,z.z-.0006));}float fg=.35+1.3*n3(w*.75+vec3(time*.12,time*-.05,time*.09))*n3(w*2.6-vec3(time*.2,0.,0.))*1.6;s+=c*v*fg*dt/(1.+l*l*.16);}}
   vec3 g=vec3(1.,.93,.80)*s*LI*dn;
   if(sun.w>.01){vec2 e=(sun.xy-vUv),u=vUv;float a=0.;e*=.62/22.;u+=e*j;for(int i=0;i<22;i++){float z=textureLod(tD,u,0.).r;if(z>.99999){vec3 c=texture2D(t,u).rgb;a+=min(dot(c,vec3(.33)),3.)*(1.-float(i)/24.);}u+=e;}g+=vec3(1.,.72,.45)*a/22.*sun.w;}
   gl_FragColor=vec4(g,1.);}`);
  this.vb=M({t:{value:null},d:{value:new THREE.Vector2()}},`uniform sampler2D t;uniform vec2 d;void main(){vec3 s=texture2D(t,vUv).rgb*.22;for(int i=1;i<5;i++){float k=exp(-float(i*i)*.12)*.22;s+=(texture2D(t,vUv+d*float(i)).rgb+texture2D(t,vUv-d*float(i)).rgb)*k;}gl_FragColor=vec4(s/1.02,1.);}`);
  this.cm=M({t:{value:null},A:{value:null},S:{value:null},G:{value:null},dbg:{value:0}},`uniform sampler2D t,A,S,G;uniform float dbg;void main(){if(dbg>.5){gl_FragColor=dbg<1.5?vec4(vec3(1.-texture2D(t,vUv).a),1.):dbg<2.5?vec4(texture2D(S,vUv).rgb*texture2D(S,vUv).a,1.):vec4(vec3(texture2D(A,vUv).r),1.);return;}vec4 c4=texture2D(t,vUv);vec3 c=c4.rgb;float a=texture2D(A,vUv).r,l=max(c.r,max(c.g,c.b));a=mix(a,1.,smoothstep(.9,3.,l));c*=mix(vec3(a),vec3(1.),.0)*mix(vec3(1.,.985,.97),vec3(1.),a);vec2 q=px*1.3;vec4 s=(texture2D(S,vUv)*2.+texture2D(S,vUv+vec2(q.x,0.))+texture2D(S,vUv-vec2(q.x,0.))+texture2D(S,vUv+vec2(0.,q.y))+texture2D(S,vUv-vec2(0.,q.y)))/6.;c=mix(c,s.rgb,clamp(s.a,0.,.92));c+=texture2D(G,vUv).rgb;gl_FragColor=vec4(c,1.);}`)}
 size(w,h){this.rt.setSize(w,h);const a=w>>1,b=h>>1;for(const r of[...this.a,...this.v])r.setSize(a,b);this.s.setSize(w*.7|0,h*.7|0);this.w=w;this.h=h}
 pass(m,rt,w,h){m.uniforms.px.value.set(1/w,1/h);this.post.pass(m,rt)}
 // мир уже в this.rt; складываем в main, дальше поверх рисуются руки
 finish(cam,o){const u=[this.ao,this.sr,this.vl,this.bl,this.vb,this.cm];for(const m of u){m.uniforms.iP.value.copy(cam.projectionMatrixInverse);m.uniforms.P.value.copy(cam.projectionMatrix);m.uniforms.time.value=o.time%1000}const a=this.a,v=this.v,W=a[0].width,H=a[0].height,B=this.bl.uniforms,Q=this.vb.uniforms,T=this.rt.texture;
  this.pass(this.ao,a[0],W,H);B.t.value=a[0].texture;B.d.value.set(1/W,0);this.pass(this.bl,a[1],W,H);B.t.value=a[1].texture;B.d.value.set(0,1/H);this.pass(this.bl,a[0],W,H);
  const s=this.sr.uniforms;s.t.value=T;s.sU.value.copy(o.sU);s.sH.value.copy(o.sH);s.iV.value.copy(cam.matrixWorld);s.Vw.value.copy(cam.matrixWorldInverse);this.pass(this.sr,this.s,this.s.width,this.s.height);
  const l=this.vl.uniforms,L=o.spot;l.iV.value.copy(cam.matrixWorld);l.cp.value.setFromMatrixPosition(cam.matrixWorld);l.t.value=T;l.LI.value=L&&L.visible?Math.min(.09,L.intensity*o.beam):0;if(L){L.getWorldPosition(l.L.value);l.Ld.value.setFromMatrixPosition(L.target.matrixWorld).sub(l.L.value).normalize();l.LC.value.set(Math.cos(L.angle),Math.cos(L.angle*.45));const m=L.shadow.map,dt=m?.depthTexture;l.hs.value=L.castShadow&&dt?1:0;if(dt){l.SM.value=dt;l.Sm.value.copy(L.shadow.matrix)}}l.dn.value=o.dust;
  const S=o.sun,q=this._q||=new THREE.Vector3();q.copy(S).multiplyScalar(900).add(l.cp.value).project(cam);const f=q.z<1&&Math.abs(q.x)<1.7&&Math.abs(q.y)<1.7?1:0;l.sun.value.set(q.x*.5+.5,q.y*.5+.5,0,f*o.ray);
  if(!l.SM.value)l.SM.value=this.dummy();this.pass(this.vl,v[0],W,H);Q.t.value=v[0].texture;Q.d.value.set(1.4/W,0);this.pass(this.vb,v[1],W,H);Q.t.value=v[1].texture;Q.d.value.set(0,1.4/H);this.pass(this.vb,v[0],W,H);
  const c=this.cm.uniforms;c.t.value=T;c.A.value=a[0].texture;c.S.value=this.s.texture;c.G.value=v[0].texture;this.pass(this.cm,this.post.main,this.w,this.h)}
 dummy(){const t=new THREE.DepthTexture(1,1);t.compareFunction=THREE.LessEqualCompare;t.needsUpdate=true;return t}
}
