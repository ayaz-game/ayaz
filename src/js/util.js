// Общие функции: случайные числа, шум, интерполяция
export const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x;
export const lerp=(a,b,t)=>a+(b-a)*t;
export const smooth=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
export const damp=(a,b,k,dt)=>lerp(a,b,1-Math.exp(-k*dt));
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const P=new Uint8Array(512);{const r=rng(77),a=[...Array(256).keys()];for(let i=255;i>0;i--){const j=r()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}for(let i=0;i<512;i++)P[i]=a[i&255]}
const fade=t=>t*t*t*(t*(t*6-15)+10);
// трёхмерный value-noise, 0..1
export function n3(x,y,z){const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z);x-=X;y-=Y;z-=Z;const u=fade(x),v=fade(y),w=fade(z);
 const h=(i,j,k)=>P[P[P[(X+i)&255]+((Y+j)&255)]+((Z+k)&255)]/255;
 return lerp(lerp(lerp(h(0,0,0),h(1,0,0),u),lerp(h(0,1,0),h(1,1,0),u),v),lerp(lerp(h(0,0,1),h(1,0,1),u),lerp(h(0,1,1),h(1,1,1),u),v),w)}
export const fbm3=(x,y,z)=>n3(x,y,z)*.55+n3(x*2.1,y*2.1,z*2.1)*.3+n3(x*4.3,y*4.3,z*4.3)*.15;
// бесшовная таблица fbm: size×size, 0..1
export function tileFbm(size,period,oct,seed){const out=new Float32Array(size*size);let amp=1,sum=0;const r=rng(seed);
 for(let o=0;o<oct;o++){const p=period<<o;if(p>size/2)break;const g=new Float32Array(p*p);for(let i=0;i<g.length;i++)g[i]=r();const s=p/size;
  const xi=new Int32Array(size),xj=new Int32Array(size),xf=new Float32Array(size);for(let x=0;x<size;x++){const f=x*s,i=f|0;xi[x]=i;xj[x]=(i+1)%p;xf[x]=fade(f-i)}
  for(let y=0,k=0;y<size;y++){const a=xi[y]*p,b=xj[y]*p,v=xf[y];for(let x=0;x<size;x++,k++){const i=xi[x],j=xj[x],u=xf[x];const t=g[a+i]+(g[a+j]-g[a+i])*u,q=g[b+i]+(g[b+j]-g[b+i])*u;out[k]+=(t+(q-t)*v)*amp}}
  sum+=amp;amp*=.55}
 let mn=9,mx=-9;for(const v of out){if(v<mn)mn=v;if(v>mx)mx=v}for(let i=0;i<out.length;i++)out[i]=(out[i]-mn)/(mx-mn);return out}
// бесшовный worley: расстояние до границы ячейки (трещины, кристаллы)
export function tileWorley(size,cells,seed){const r=rng(seed),px=[],py=[];for(let i=0;i<cells*cells;i++){px.push(r());py.push(r())}
 const out=new Float32Array(size*size),s=cells/size;
 for(let y=0,k=0;y<size;y++)for(let x=0;x<size;x++,k++){const fx=x*s,fy=y*s,ix=fx|0,iy=fy|0;let a=9,b=9;
  for(let j=-1;j<2;j++)for(let i=-1;i<2;i++){const q=((iy+j+cells)%cells)*cells+(ix+i+cells)%cells,dx=ix+i+px[q]-fx,dy=iy+j+py[q]-fy,d=dx*dx+dy*dy;if(d<a){b=a;a=d}else if(d<b)b=d}
  out[k]=clamp(Math.sqrt(b)-Math.sqrt(a))}
 return out}
