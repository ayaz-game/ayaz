// Старые координаты сценария -> настоящие места на карте 1:1
export const TG=[-52,-1],KT=[31,-2];
// центр собран из кусков: улица с кафе и архив сдвинуты к настоящему проспекту, площадь на месте
const inC=(x,z)=>x>-150&&x<122&&z>-62&&z<62;
export const mp=(x,z)=>inC(x,z)&&(x<-45.8||x<-30&&z>8.2&&z<15.8)?[x-12,z]:[x,z];
const PT=[[-48,120,-60,8,0,0],[-48,120,16,56,0,0],[-28,120,8,16,0,0],[-160,-60,-60,28,-12,0],[-84,-60,28,56,-12,0],[-60,-40,8,16,-12,0],[-160,-84,32,60,-12,0]];
export const old=(x,z)=>{for(const p of PT)if(x>=p[0]&&x<=p[1]&&z>=p[2]&&z<=p[3])return[x-p[4],z-p[5]];return null};
// где раньше стояли «огни»; всё, что лежало рядом с ними, переезжает вместе
const P0={talan:[133.2,186.5],moscow:[247,150.2],beijing:[207.5,226.6],cordon:[404,3.5],adp:[4,316],lights:[-275,66],emerald:[-296,-30.5],kmg:[-676,-3],khan:[-985,16],mfa:[-4,219],park:[-2,-104],keruen:[-372,29.6]};
let poi=null,ST=null;const Q=[];
export function nw(x,z,core){if(inC(x,z))return mp(x,z);if(x>-1130&&x<-905&&Math.abs(z)<130)return[x+KT[0],z+KT[1],0];if(x>140&&x<163.6&&z>175.5&&z<194.5)return[x+TG[0],z+TG[1],0];if(core)return null;
 for(const[k,a]of[['A',62],['B',-520]])if(Math.abs(x-a-13)<62&&Math.abs(z-300)<32){const g=ST[k],u=x-a,v=z-300;return[g.gx+u*g.c-v*g.s,g.gz+u*g.s+v*g.c,0,-Math.atan2(g.s,g.c)]}
 let b=null,d=42;for(const k in P0){const q=Math.hypot(P0[k][0]-x,P0[k][1]-z);if(q<d){d=q;b=k}}if(!b)return null;const n=poi[b],o=P0[b];return[n[1]+x-o[0],n[2]+z-o[1],b==='khan'?0:n[3]]}
nw.rows=(L,ix,iz)=>{const o=[];Q.push([o,L,ix,iz]);return o};
export function setMap(J,SG){poi=Object.fromEntries(J.poi.map(p=>[p[0],p]));ST=SG;if(Math.hypot(J.talan[0]-TG[0],J.talan[1]-TG[1])>.6)console.warn('talan',J.talan);for(const[o,L,ix,iz]of Q){o.length=0;for(const r of L){const p=nw(r[ix],r[iz]);if(!p)continue;const q=[...r];q[ix]=p[0];q[iz]=p[1];if(p[2]&&ix===2&&iz===4&&q[3]<1)q[3]+=p[2];o.push(q)}}}
