// Столкновения, полы, лучи и поиск пути на нескольких этажах
import {clamp} from './util.js';
const CS=.5;
export class Phys{
 // hp — подробные сетки земли в центре; остальное даёт плитка города (this.tile); дальше 9400 — аэропорт и долина, там ровно
 constructor(J){this.hp=J.hp.map(h=>{const b=atob(h.d),D=new Int8Array(b.length);for(let i=0;i<b.length;i++)D[i]=b.charCodeAt(i)<<24>>24;return{...h,D}});this.tile=()=>0;this.holes=J.holes;this.on={};this.C=[];this.T=[];this.tx=0;this.tz=0;this.tc=1;this.ts=0;this.H=new Map();this.B=[-7000,4000,-5000,18000];
  const tr=J.col.filter(c=>c[7]===40||c[7]===41);this.add(J.col.filter(c=>c[7]!==40&&c[7]!==41));for(const c of tr)this.T.push(this.box(c));this.trainFloor={x:0,z:0,hx:14.4,hz:1.44,c:1,s:0,y0:7.8,y1:8,f:42};this.T.push(this.trainFloor);this.on[40]=this.on[41]=true}
 box(c){const a=c[4];return{x:c[0],z:c[1],hx:c[2],hz:c[3],c:Math.cos(a),s:Math.sin(a),y0:c[5],y1:c[6],f:c[7]||0}}
 cells(o,f){const ex=Math.abs(o.c)*o.hx+Math.abs(o.s)*o.hz,ez=Math.abs(o.s)*o.hx+Math.abs(o.c)*o.hz;for(let i=Math.floor((o.x-ex-.6)/4);i<=(o.x+ex+.6)/4;i++)for(let j=Math.floor((o.z-ez-.6)/4);j<=(o.z+ez+.6)/4;j++)f(i*4096+j)}
 put(o){this.cells(o,k=>{const a=this.H.get(k);if(a)a.push(o);else this.H.set(k,[o])})}
 add(col){for(const c of col){const o=this.box(c);if(o.f)this.on[o.f]=true;this.C.push(o);this.put(o)}}
 // столкновения плитки: добавляются и убираются вместе с ней
 addT(col){const L=col.map(c=>this.box(c));for(const o of L)this.put(o);return L}
 delT(L){const s=new Set(L);for(const o of L)this.cells(o,k=>{const a=this.H.get(k);if(!a)return;for(let i=a.length-1;i>=0;i--)if(s.has(a[i]))a.splice(i,1);if(!a.length)this.H.delete(k)})}
 // точка в системе вагона
 tl(x,z){const a=x-this.tx,b=z-this.tz;return[a*this.tc+b*this.ts,b*this.tc-a*this.ts]}
 tw(x,z){return[this.tx+x*this.tc-z*this.ts,this.tz+x*this.ts+z*this.tc]}
 near(x,z){return this.H.get(Math.floor(x/4)*4096+Math.floor(z/4))||[]}
 ground(x,z){for(const[a,b,c,d]of this.holes)if(x>a&&x<b&&z>c&&z<d)return-99;if(z>9400)return 0;for(const h of this.hp){const u=x-h.x0,v=z-h.z0;if(u<0||v<0||u>h.nx-1||v>h.nz-1)continue;const i=Math.min(u|0,h.nx-2),j=Math.min(v|0,h.nz-2),f=u-i,g=v-j,D=h.D,k=j*h.nx+i;return((D[k]*(1-f)+D[k+1]*f)*(1-g)+(D[k+h.nx]*(1-f)+D[k+h.nx+1]*f)*g)/100}return this.tile(x,z)}
 inside(o,x,z,r=0){const dx=x-o.x,dz=z-o.z,a=dx*o.c-dz*o.s,b=dx*o.s+dz*o.c;return Math.abs(a)<o.hx+r&&Math.abs(b)<o.hz+r}
 // самый высокий пол не выше y+step
 floor(x,z,y,step=.6,re){let b=this.ground(x,z);if(b>y+step+.4)b=-99;for(const o of this.near(x,z))if(o.y1<=y+step&&o.y1>b&&(!o.f||this.on[o.f])&&this.inside(o,x,z,.12))b=o.y1;if(y>6&&Math.abs(x-this.tx)<17&&Math.abs(z-this.tz)<17){const[lx,lz]=this.tl(x,z);for(const o of this.T){if(o.f===41&&!this.on[41])continue;if(o.y1<=y+step&&o.y1>b&&this.inside(o,lx,lz,.12))b=o.y1}}if(b<-60&&!re)for(const[i,j]of[[.2,0],[-.2,0],[0,.2],[0,-.2]])b=Math.max(b,this.floor(x+i,z+j,y,step,1));return b}
 // точная высота пола без запаса по краю: для следов, которые ложатся на ступени
 surf(x,z,y,step=.35){let b=this.ground(x,z);if(b>y+step+.4)b=-99;for(const o of this.near(x,z))if(o.y1<=y+step&&o.y1>b&&(!o.f||this.on[o.f])&&this.inside(o,x,z,0))b=o.y1;return b}
 push(o,p,r,ox=0,oz=0){const dx=p.x-ox-o.x,dz=p.z-oz-o.z;let a=dx*o.c-dz*o.s,b=dx*o.s+dz*o.c;const qa=clamp(a,-o.hx,o.hx),qb=clamp(b,-o.hz,o.hz);let da=a-qa,db=b-qb,d=Math.hypot(da,db);if(d>=r)return false;if(d<1e-5){const ea=o.hx-Math.abs(a),eb=o.hz-Math.abs(b);if(ea<eb){da=Math.sign(a)||1;db=0;d=-ea}else{da=0;db=Math.sign(b)||1;d=-eb}const m=r-d;a+=da*m;b+=db*m}else{const m=(r-d)/d;a+=da*m;b+=db*m}p.x=o.x+ox+a*o.c+b*o.s;p.z=o.z+oz-a*o.s+b*o.c;return true}
 collide(p,r,y,h=1.7,step=.6){let hit=false;for(let k=0;k<3;k++){let n=false;for(const o of this.near(p.x,p.z))if(o.y1>y+step&&o.y0<y+h&&(!o.f||this.on[o.f]))n=this.push(o,p,r)||n;if(y>6.5&&y<12&&Math.abs(p.x-this.tx)<18&&Math.abs(p.z-this.tz)<18){const[lx,lz]=this.tl(p.x,p.z),q={x:lx,z:lz};let m=false;for(const o of this.T)if(o.f!==42&&o.y1>y+step&&o.y0<y+h&&this.on[o.f])m=this.push(o,q,r)||m;if(m){[p.x,p.z]=this.tw(q.x,q.z);n=true}}hit=hit||n;if(!n)break}return hit}
 // шаг не должен перескочить через тонкую стену
 free(x0,z0,x,z,y){const dx=x-x0,dz=z-z0,d=Math.hypot(dx,dz);if(d<.05)return true;for(const o of this.near(x,z)){if(o.y1<=y+.6||o.y0>=y+1.5||o.f&&!this.on[o.f])continue;if(o.y0<y+.9&&o.y1>y+.9){const t=this.rb(o,x0,y+.9,z0,dx/d,0,dz/d,d);if(t>1e-4&&t<d-1e-4)return false}}return true}
 // пересечение луча с коробкой
 rb(o,x,y,z,dx,dy,dz,mx,ox=0,oz=0){const px=x-ox-o.x,pz=z-oz-o.z,a=px*o.c-pz*o.s,b=px*o.s+pz*o.c,da=dx*o.c-dz*o.s,db=dx*o.s+dz*o.c;let t0=0,t1=mx;for(const[p,d,l,h]of[[a,da,-o.hx,o.hx],[b,db,-o.hz,o.hz],[y,dy,o.y0,o.y1]]){if(Math.abs(d)<1e-7){if(p<l||p>h)return mx;continue}let u=(l-p)/d,v=(h-p)/d;if(u>v)[u,v]=[v,u];if(u>t0)t0=u;if(v<t1)t1=v;if(t0>t1)return mx}return t0}
 ray(x,y,z,dx,dy,dz,mx=60){let t=mx,seen=new Set();for(let s=0;s<=mx+2;s+=1.9){if(s>t+3)break;for(const o of this.near(x+dx*s,z+dz*s)){if(seen.has(o))continue;seen.add(o);if(o.f&&!this.on[o.f])continue;const q=this.rb(o,x,y,z,dx,dy,dz,t);if(q<t)t=q}}if(y>5&&y<14&&Math.abs(x-this.tx)<90&&Math.abs(z-this.tz)<90){const[lx,lz]=this.tl(x,z),ux=dx*this.tc+dz*this.ts,uz=dz*this.tc-dx*this.ts;for(const o of this.T)if(this.on[o.f]!==false){const q=this.rb(o,lx,y,lz,ux,dy,uz,t);if(q<t)t=q}}
  if(dy<-.01&&y>this.ground(x,z)-.3)for(let s=.5;s<t;s+=.7)if(y+dy*s<this.ground(x+dx*s,z+dz*s)){t=s;break}return t}
 los(a,b){const dx=b.x-a.x,dy=b.y-a.y,dz=b.z-a.z,d=Math.hypot(dx,dy,dz);return d<.3||this.ray(a.x,a.y,a.z,dx/d,dy/d,dz/d,d)>=d-.35}
 // ——— граф проходимости: в каждой клетке список полов ———
 // граф строится окном вокруг игрока: карта большая, целиком считать долго
 build(cx=0,cz=0,half=1e9){const g=this.make(cx,cz,half);let r;while(!(r=g.next()).done);this.use(r.value)}
 use(w){Object.assign(this,w);this.fields={}}
 // следит за игроком и готовит следующее окно понемногу
 follow(x,z,budget=26){if(this.full)return;if(this.stale&&!this.gen_){this.stale=0;this.gen_=this.make(x,z,84)}if(this.gen_){for(let k=0;k<budget;k++){const r=this.gen_.next();if(r.done){this.use(r.value);this.gen_=null;return true}}return}if(Math.max(Math.abs(x-this.wx),Math.abs(z-this.wz))>34)this.gen_=this.make(x,z,84)}
 *make(cx,cz,half){const[bx,mx,bz,mz]=this.B,X0=Math.max(bx,Math.floor(cx-half)),Z0=Math.max(bz,Math.floor(cz-half)),W=Math.floor((Math.min(mx,cx+half)-X0)/CS),HH=Math.floor((Math.min(mz,cz+half)-Z0)/CS);const st=new Int32Array(W*HH+1),Y=[],G=[],cell=[];
  for(let j=0;j<HH;j++){for(let i=0;i<W;i++){const c=j*W+i;st[c]=Y.length;const x=X0+(i+.5)*CS,z=Z0+(j+.5)*CS,N=this.near(x,z),g=this.ground(x,z);if(!N.length){Y.push(g);G.push(0);cell.push(c);continue}const F=[];if(g>-90)F.push(g);for(const o of N)if(!o.f&&this.inside(o,x,z,.02))F.push(o.y1);F.sort((a,b)=>a-b);for(let q=0;q<F.length;q++){const y=F[q];if(q+1<F.length&&F[q+1]-y<=.6)continue;let ok=true,gr=0;for(const o of N){if(o.y1<=y+.55||o.y0>=y+1.6||!this.inside(o,x,z,.26))continue;if(o.f)gr=o.f;else{ok=false;break}}if(ok){Y.push(y);G.push(gr);cell.push(c)}}}yield}
  st[W*HH]=Y.length;return{X0,Z0,W,HH,st,Y:Float32Array.from(Y),G:Uint8Array.from(G),cell:Int32Array.from(cell),n:Y.length,wx:cx,wz:cz}}
 field(k){return this.fields[k]||(this.fields[k]={D:new Int16Array(this.n).fill(-1),Q:new Int32Array(k==='bot'?this.n+8:26000),qn:0})}
 node(x,z,y){const i=Math.floor((x-this.X0)/CS),j=Math.floor((z-this.Z0)/CS);if(i<0||j<0||i>=this.W||j>=this.HH)return-1;const c=j*this.W+i;let b=-1,bd=.9;for(let n=this.st[c];n<this.st[c+1];n++){const d=Math.abs(this.Y[n]-y);if(d<bd){bd=d;b=n}}return b}
 nodeNear(x,z,y){let n=this.node(x,z,y);if(n>=0)return n;for(const r of[.5,1,1.5])for(let a=0;a<8;a++){n=this.node(x+Math.cos(a*.785)*r,z+Math.sin(a*.785)*r,y);if(n>=0)return n}return-1}
 step(n,d){const c=this.cell[n]+d,y=this.Y[n];if(c<0||c>=this.W*this.HH)return-1;for(let m=this.st[c];m<this.st[c+1];m++)if(Math.abs(this.Y[m]-y)<.52&&(!this.G[m]||!this.on[this.G[m]]))return m;return-1}
 bfs(k,x,z,y,max=25000){const f=this.field(k),D=f.D,Q=f.Q;for(let i=0;i<f.qn;i++)D[Q[i]]=-1;let h=0,n=0;const s=this.nodeNear(x,z,y);if(s<0){f.qn=0;return}Q[n++]=s;D[s]=0;const W=this.W;while(h<n&&n<max){const c=Q[h++],d=D[c]+1;for(const o of[1,-1,W,-W]){const q=this.step(c,o);if(q>=0&&D[q]<0){D[q]=d;Q[n++]=q}}}f.qn=n}
 // направление к игроку по полю расстояний
 dir(e,k='p'){const D=this.field(k).D,n=this.nodeNear(e.x,e.z,e.y);if(n<0||D[n]<0)return null;let b=D[n],m=-1;const W=this.W;for(let j=-1;j<2;j++)for(let i=-1;i<2;i++){if(!i&&!j)continue;const q=this.step(n,j*W+i);if(q<0||D[q]<0)continue;if(i&&j){const a=this.step(n,i),c=this.step(n,j*W);if(a<0||c<0)continue}const v=D[q]+(i&&j?.4:0);if(v<b){b=v;m=q}}if(m<0)return[0,0,D[n]];const c=this.cell[m];return[this.X0+(c%W+.5)*CS-e.x,this.Z0+((c/W|0)+.5)*CS-e.z,D[n]]}
}
