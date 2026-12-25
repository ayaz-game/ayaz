// Постобработка: свечение, тон, резкость, иней по краям, зерно
import * as THREE from 'three';
const V='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Post{
 constructor(r,ms,lite,noise){this.r=r;this.lite=lite;this.cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);this.q=new THREE.Mesh(new THREE.PlaneGeometry(2,2));this.q.frustumCulled=false;this.sc=new THREE.Scene();this.sc.add(this.q);const fl=lite&&r.extensions.has('EXT_color_buffer_float')?{type:THREE.UnsignedInt101111Type,format:THREE.RGBFormat}:{type:THREE.HalfFloatType},rt=()=>new THREE.WebGLRenderTarget(4,4,{...fl,depthBuffer:false});
  this.main=new THREE.WebGLRenderTarget(4,4,{...fl,samples:ms});this.b=[0,1,2,3,4,5].map(rt);const m=(u,f)=>new THREE.ShaderMaterial({uniforms:u,vertexShader:V,fragmentShader:f,depthTest:false,depthWrite:false});
  this.bright=m({t:{value:null},px:{value:new THREE.Vector2()}},`varying vec2 vUv;uniform sampler2D t;uniform vec2 px;void main(){vec3 c=vec3(0.);float w=0.;for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,(i==0||i==2)?-1.:1.)*px;vec3 s=min(texture2D(t,vUv+o).rgb,vec3(24.));float k=1./(1.+max(s.r,max(s.g,s.b)));c+=s*k;w+=k;}c/=w;float l=max(c.r,max(c.g,c.b));c*=smoothstep(.7,2.2,l);gl_FragColor=vec4(c,1.);}`);
  this.blur=m({t:{value:null},d:{value:new THREE.Vector2()}},`varying vec2 vUv;uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,vUv).rgb*.227;c+=(texture2D(t,vUv+d*1.385).rgb+texture2D(t,vUv-d*1.385).rgb)*.316;c+=(texture2D(t,vUv+d*3.231).rgb+texture2D(t,vUv-d*3.231).rgb)*.0703;gl_FragColor=vec4(c,1.);}`);
  this.u={t:{value:null},b1:{value:null},b2:{value:null},b3:{value:null},px:{value:new THREE.Vector2()},time:{value:0},asp:{value:1},frost:{value:0},hurt:{value:0},gain:{value:1},fade:{value:1},stat:{value:0},sat:{value:1},sharp:{value:.35},aa:{value:0},nz:{value:noise}};
  this.comp=m(this.u,`varying vec2 vUv;uniform sampler2D t,b1,b2,b3;uniform vec2 px;uniform float time,asp,frost,hurt,gain,fade,stat,sat,sharp,aa;uniform sampler2D nz;
  float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
  float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
  float wor(vec2 p){vec2 i=floor(p),f=fract(p);float a=9.,b=9.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(float(x),float(y)),o=vec2(h21(i+g),h21(i+g+17.));float d=length(g+o-f);if(d<a){b=a;a=d;}else if(d<b)b=d;}return b-a;}
  float lu(vec3 c){float l=dot(c,vec3(.3,.59,.11))*gain;return sqrt(l/(1.+l));}
  vec3 fxaa(vec2 uv,vec3 m){float a=lu(texture2D(t,uv+vec2(-.5,-.5)*px).rgb),b=lu(texture2D(t,uv+vec2(.5,-.5)*px).rgb),c=lu(texture2D(t,uv+vec2(-.5,.5)*px).rgb),d=lu(texture2D(t,uv+vec2(.5,.5)*px).rgb),e=lu(m);float mn=min(e,min(min(a,b),min(c,d))),mx=max(e,max(max(a,b),max(c,d)));if(mx-mn<max(.02,mx*.09))return m;
   vec2 q=vec2(-((a+b)-(c+d)),(a+c)-(b+d));float k=1./(min(abs(q.x),abs(q.y))+max((a+b+c+d)*.03,.008));q=clamp(q*k,-8.,8.)*px;vec3 A=.5*(texture2D(t,uv-q*.1667).rgb+texture2D(t,uv+q*.1667).rgb),B=A*.5+.25*(texture2D(t,uv-q*.5).rgb+texture2D(t,uv+q*.5).rgb);float l=lu(B);return l<mn||l>mx?A:B;}
  vec3 tm(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
  void main(){vec2 uv=vUv,c=uv-.5;float e=1.-pow(pow(abs(c.x*2.),4.)+pow(abs(c.y*2.),4.),.25);float f=0.;
   if(frost>.01&&(e<.75||frost>.3)){vec2 fu=vec2(c.x*asp,c.y);float w=${lite?'(texture2D(nz,fu*.62).r*.75+texture2D(nz,fu*1.7).r*.55)*.92':'wor(fu*9.)*.5+wor(fu*23.)*.3+vn(fu*5.)*.4'};f=smoothstep(.0,.34,frost*.55-e*1.25+(w-.45)*.55*smoothstep(0.,.3,frost));uv+=(vec2(vn(fu*30.),vn(fu*30.+9.))-.5)*f*.03;}
   float tear=step(.985,h21(vec2(floor(uv.y*90.),floor(time*18.))))*stat;uv.x+=tear*.03*sin(time*90.);
   float ca=(.0005+.005*hurt+.004*stat)*dot(c,c)*3.;vec2 cd=c*ca;vec3 m=texture2D(t,uv).rgb;if(aa>.5)m=fxaa(uv,m);vec3 col=hurt+stat>.02?vec3(texture2D(t,uv+cd).r,m.g,texture2D(t,uv-cd).b):m;
   vec3 n=(texture2D(t,uv+vec2(px.x,0.)).rgb+texture2D(t,uv-vec2(px.x,0.)).rgb+texture2D(t,uv+vec2(0.,px.y)).rgb+texture2D(t,uv-vec2(0.,px.y)).rgb)*.25;
   vec3 mn=min(m,n),dl=clamp((m-n)*sharp,-.25*(m+.02),.35*(m+.02));col+=dl*(1.-f)*(1.-aa*.35);
   if(f>.02){vec3 q=n;${lite?'q+=texture2D(b1,uv).rgb*0.;for(int i=0;i<3;i++)':'for(int i=0;i<5;i++)'}{float a=float(i)*1.257;q+=texture2D(t,uv+vec2(cos(a),sin(a)*asp)*.008*f).rgb;}col=mix(col,q/${lite?'4.':'6.'},min(1.,f*1.4));}
   col+=texture2D(b1,uv).rgb*.22+texture2D(b2,uv).rgb*.20+texture2D(b3,uv).rgb*.16;
   float l=dot(col,vec3(.3,.5,.2));col+=f*vec3(.42,.55,.68)*(.03+l*.7);col*=gain;col*=1.-.42*smoothstep(.3,.95,length(c*vec2(1.1,1.))*1.3);
   col=mix(col,vec3(.30,.01,.0)*(.1+l),hurt*smoothstep(.12,.8,length(c)*1.5)*.85);
   col=tm(col*1.1);col=pow(col,vec3(1./2.2));float g=dot(col,vec3(.3,.59,.11));col=mix(vec3(g),col,sat);col=mix(col,col*col*(3.-2.*col),.22);
   float gr=fract(52.9829189*fract(dot(gl_FragCoord.xy+fract(time)*173.3,vec2(.06711056,.00583715))));gr=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+time)*43758.5453);col+=(gr-.5)*(.022+.15*stat)*(1.-g*.5);gl_FragColor=vec4(col*fade,1.);}`)}
 size(w,h){this.main.setSize(w,h);const a=[4,4,8,8,20,20];this.b.forEach((t,i)=>t.setSize(Math.max(2,w/a[i]|0),Math.max(2,h/a[i]|0)));this.u.asp.value=w/h;this.u.px.value.set(1/w,1/h);this.w=w;this.h=h}
 pass(mat,rt){this.q.material=mat;this.r.setRenderTarget(rt);this.r.render(this.sc,this.cam)}
 finish(){const b=this.b,B=this.blur;this.bright.uniforms.t.value=this.main.texture;this.bright.uniforms.px.value.set(1/this.w,1/this.h);this.pass(this.bright,b[0]);const bl=(s,d,x,y)=>{B.uniforms.t.value=s.texture;B.uniforms.d.value.set(x/s.width,y/s.height);this.pass(B,d)};
  if(this.lite){bl(b[0],b[2],1,0);bl(b[2],b[3],0,1);bl(b[3],b[4],1.2,0);bl(b[4],b[5],0,1.2);this.u.t.value=this.main.texture;this.u.b1.value=this.u.b2.value=b[3].texture;this.u.b3.value=b[5].texture;this.pass(this.comp,null);return}
  bl(b[0],b[1],1,0);bl(b[1],b[0],0,1);bl(b[0],b[2],1,0);bl(b[2],b[3],0,1);bl(b[3],b[2],1,0);bl(b[2],b[3],0,1);bl(b[3],b[4],1,0);bl(b[4],b[5],0,1);bl(b[5],b[4],1.5,0);bl(b[4],b[5],0,1.5);
  this.u.t.value=this.main.texture;this.u.b1.value=b[0].texture;this.u.b2.value=b[3].texture;this.u.b3.value=b[5].texture;this.pass(this.comp,null)}
}
