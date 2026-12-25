// Звук: записи из snd/ и синтез WebAudio
import {clamp,rng} from './util.js';
let C,out,gb,bd,vb,vU=0,verb,dry,nz,pink,vol=.8;const L={};export let ready=false;
const R=Math.random;
const VL=typeof matchMedia!=='undefined'&&matchMedia('(pointer:coarse)').matches?1.5:1.15;
const LOUD=typeof matchMedia!=='undefined'&&matchMedia('(pointer:coarse)').matches?1.7:1;
// Звук без наушников. На айфоне боковой переключатель «без звука» глушит WebAudio в динамике, но не в наушниках.
// Просим систему считать игру плеером; на старых версиях то же делает тихая дорожка в теге audio.
let tag=null;const phone=typeof matchMedia!=='undefined'&&matchMedia('(pointer:coarse)').matches;
function speaker(){try{if(navigator.audioSession&&navigator.audioSession.type!=='playback')navigator.audioSession.type='playback'}catch{}
 if(!phone)return;if(!tag){const n=4000,b=new Uint8Array(44+n*2),v=new DataView(b.buffer),w=(o,s)=>{for(let i=0;i<s.length;i++)b[o+i]=s.charCodeAt(i)};w(0,'RIFF');v.setUint32(4,36+n*2,true);w(8,'WAVEfmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,8000,true);v.setUint32(28,16000,true);v.setUint16(32,2,true);v.setUint16(34,16,true);w(36,'data');v.setUint32(40,n*2,true);
  tag=document.createElement('audio');tag.src=URL.createObjectURL(new Blob([b],{type:'audio/wav'}));tag.loop=true;tag.preload='auto';tag.setAttribute('playsinline','');tag.setAttribute('webkit-playsinline','');tag.disableRemotePlayback=true;tag.style.display='none';document.body.append(tag)}
 try{if(navigator.mediaSession&&!navigator.mediaSession.metadata)navigator.mediaSession.metadata=new MediaMetadata({title:'АЯЗ',artist:'Астана'})}catch{}
 if(tag.paused&&!document.hidden)tag.play()?.catch?.(()=>{})}
// звонок, блокировка или другой плеер останавливают звук: любое касание возвращает его
let held=false;const wake=()=>{if(!C||held)return;speaker();if(C.state!=='running')C.resume()?.catch?.(()=>{})};
if(typeof window!=='undefined'){for(const e of['pointerup','touchend','click','keydown'])addEventListener(e,wake,{capture:true,passive:true});document.addEventListener('visibilitychange',()=>{if(document.hidden)tag?.pause();else wake()})}
export function init(){speaker();if(C){C.resume();return}try{C=new(window.AudioContext||window.webkitAudioContext)()}catch{return}
 const comp=C.createDynamicsCompressor();comp.threshold.value=-16;comp.ratio.value=5;out=C.createGain();out.gain.value=vol*LOUD;const lim=C.createDynamicsCompressor();lim.threshold.value=-5;lim.knee.value=2;lim.ratio.value=20;lim.attack.value=.001;lim.release.value=.09;const fin=C.createGain();fin.gain.value=phone?.95:.82;if(phone){comp.threshold.value=-22;comp.ratio.value=6}{const gc=C.createDynamicsCompressor();gc.threshold.value=-9;gc.ratio.value=3;gc.attack.value=.007;gc.release.value=.12;gb=C.createGain();gb.gain.value=vol;gb.connect(gc).connect(lim)}bd=C.createGain();out.connect(bd).connect(comp).connect(lim).connect(fin).connect(C.destination);
 // речь идёт своей дорогой: выровнена, не давится шагами и музыкой
 {const vc=C.createDynamicsCompressor();vc.threshold.value=-22;vc.knee.value=8;vc.ratio.value=4;vc.attack.value=.004;vc.release.value=.16;const mk_=C.createGain();mk_.gain.value=1.5;vb=C.createGain();vb.gain.value=vol*VL;vb.connect(vc).connect(mk_).connect(lim);bd.tp=comp;vb.tp=mk_;bd.fin=fin}
 const mk=(s,f)=>{const b=C.createBuffer(1,C.sampleRate*s,C.sampleRate),d=b.getChannelData(0);f(d);return b};
 nz=mk(3,d=>{for(let i=0;i<d.length;i++)d[i]=R()*2-1});pink=mk(6,d=>{let a=0,b=0,c=0;for(let i=0;i<d.length;i++){const w=R()*2-1;a=.997*a+w*.03;b=.985*b+w*.05;c=.95*c+w*.09;d[i]=(a+b+c)*1.6}const f=4000;for(let i=0;i<f;i++)d[i]=d[i]*i/f+d[d.length-f+i]*(1-i/f)});
 verb=C.createConvolver();const n=C.sampleRate*3.4,ir=C.createBuffer(2,n,C.sampleRate);for(let c=0;c<2;c++){const d=ir.getChannelData(c);let lp=0;for(let i=0;i<n;i++){const t=i/n;lp+=((R()*2-1)-lp)*(.55-.42*t);d[i]=lp*Math.pow(1-t,3.2)*(i<500?i/500:1)+(i%2311===c*400&&i<20000?.6*(1-i/20000):0)}}verb.buffer=ir;const vg=C.createGain();vg.gain.value=.5;L.vg=vg;verb.connect(vg).connect(out);dry=out;
 // петли
 const loop=(buf,ft,f,q)=>{const s=C.createBufferSource();s.buffer=buf;s.loop=true;const b=C.createBiquadFilter();b.type=ft;b.frequency.value=f;b.Q.value=q||.7;const g=C.createGain();g.gain.value=0;s.connect(b).connect(g).connect(out);s.start(0,R()*3);return{s,b,g}};
 L.wind=loop(pink,'bandpass',420,.6);L.wind2=loop(pink,'bandpass',900,5);L.room=loop(pink,'lowpass',140);L.steam=loop(nz,'highpass',3200);L.static=loop(nz,'bandpass',1700,.8);L.fire=loop(pink,'lowpass',700);L.breathN=loop(nz,'bandpass',900,1.4);
 L.dr=[];const dg=C.createGain();dg.gain.value=0;const df=C.createBiquadFilter();df.type='lowpass';df.frequency.value=phone?620:240;dg.connect(df);df.connect(out);df.connect(verb);for(const f of[36.7,38.9,55.2,73.1]){const o=C.createOscillator();o.type='sawtooth';o.frequency.value=f;const g=C.createGain();g.gain.value=.25;o.connect(g).connect(dg);o.start();L.dr.push(o)}L.drone=dg;L.df=df;
 L.hunt=C.createGain();L.hunt.gain.value=0;const hf=C.createBiquadFilter();hf.type='bandpass';hf.frequency.value=520;hf.Q.value=.6;L.hunt.connect(hf);hf.connect(out);hf.connect(verb);for(const f of[415,440.5,466,622]){const o=C.createOscillator();o.type='sawtooth';o.frequency.value=f;const l=C.createOscillator();l.frequency.value=4+R()*4;const lg=C.createGain();lg.gain.value=9;l.connect(lg).connect(o.frequency);l.start();const g=C.createGain();g.gain.value=.12;o.connect(g).connect(L.hunt);o.start()}
 ready=true;fetchAll()}
// ——— записи: имя -> варианты ———
const SM={},WANT=[];export function want(list){WANT.push(...list);if(C)fetchAll()}
async function fetchAll(){while(WANT.length){const[n,u]=WANT.shift();fetch(window.AU?AU(u):u).then(r=>r.ok?r.arrayBuffer():Promise.reject()).then(b=>C.decodeAudioData(b)).then(b=>{if(VOX.test(n))b.vg=even(b);(SM[n]||=[]).push(b)}).catch(()=>{})}}
const VOX=/^(ru|kk)[a-z]/;
// у записей разная громкость: приводим речь к одному уровню
function even(b){const d=b.getChannelData(0),w=1024;let s=0,n=0;for(let i=0;i+w<d.length;i+=w){let q=0;for(let j=0;j<w;j+=4)q+=d[i+j]*d[i+j];q/=w/4;if(q>1.6e-4){s+=q;n++}}return n?Math.max(.6,Math.min(2.4,.17/Math.sqrt(s/n))):1}
// пока говорят, всё остальное тише
let hot=0;export const heat=v=>{hot=v};
function talk(d,soft){const t=C.currentTime;vU=Math.max(vU,t+d);const g=bd.gain,k=soft?.72:hot>.3?.5:.26;g.cancelScheduledValues(t);g.setTargetAtTime(k,t,.06);g.setTargetAtTime(1,vU+.05,.3)}
function vdest(pos,g,wet){const a=C.createGain();a.gain.value=g;let e=a;if(pos){const p=C.createPanner();p.panningModel='equalpower';p.distanceModel='inverse';p.refDistance=6;p.rolloffFactor=.35;if(p.positionX){p.positionX.value=pos[0];p.positionY.value=pos[1];p.positionZ.value=pos[2]}else p.setPosition(...pos);const m=C.createGain(),c=C.createGain(),d=Math.hypot(pos[0]-LP[0],pos[1]-LP[1],pos[2]-LP[2]);c.gain.value=.75/(1+.35*Math.max(0,d-6)/6);a.connect(p).connect(m);a.connect(c).connect(m);e=m}e.connect(vb);const w=C.createGain();w.gain.value=wet*.45;e.connect(w).connect(verb);e.connect(room_());return a}
// короткий отзвук комнаты: конец фразы затихает, а не обрывается
let RM_=null;function room_(){if(RM_)return RM_;const c=C.createConvolver(),n=C.sampleRate*.42|0,ir=C.createBuffer(2,n,C.sampleRate);for(let k=0;k<2;k++){const d=ir.getChannelData(k);let lp=0;for(let i=0;i<n;i++){const t=i/n;lp+=((R()*2-1)-lp)*(.42-.30*t);d[i]=i<300?0:lp*Math.pow(1-t,2.6)}for(const q of[.011,.017,.026,.041])d[(q+k*.0023)*C.sampleRate|0]+=.55-q*7}c.buffer=ir;c.normalize=true;const g=C.createGain();g.gain.value=.34;c.connect(g).connect(vb);return RM_=c}
export const probe=()=>{if(!C)return null;if(!bd.an)for(const n of[bd,vb]){n.an=C.createAnalyser();n.an.fftSize=8192;(n.tp||n).connect(n.an)}if(!bd.fin.an){const f=bd.fin;f.an=C.createAnalyser();f.an.fftSize=8192;f.connect(f.an)}const r=n=>{const a=new Float32Array(8192);n.an.getFloatTimeDomainData(a);let s=0,p=0;for(const x of a){s+=x*x;p=Math.max(p,Math.abs(x))}return[20*Math.log10(Math.sqrt(s/8192)+1e-6),p]};return[r(bd),r(vb),bd.gain.value,r(bd.fin)]};
// рация: узкая полоса, перегруз, «сплющенная» громкость, шипение несущей, щелчок тангенты и хвост шумоподавителя
let RC_=null;function curve(k,b=0){const c=new Float32Array(1025);for(let i=0;i<1025;i++){const x=i/512-1;c[i]=Math.tanh((x+b)*k)-Math.tanh(b*k)}return c}
function radio(b,rate,far,vg){const T=C.currentTime+.02,ON=.24,d=b.duration/rate,E=T+ON+d,O=C.createGain();O.gain.value=1;O.connect(vb);
 const F=(t,f,q=.7,g=0)=>{const n=C.createBiquadFilter();n.type=t;n.frequency.value=f;n.Q.value=q;n.gain.value=g;return n},G=v=>{const n=C.createGain();n.gain.value=v;return n};
 RC_||=[curve(3.2,.10),curve(6.5,.14)];const s=C.createBufferSource();s.buffer=b;s.playbackRate.value=rate;
 const pre=G(vg*(far?2.9:2.3)),w=C.createWaveShaper(),cp=C.createDynamicsCompressor(),fl=G(1),lv=G(far?.40:.46);w.curve=RC_[far?1:0];cp.threshold.value=-30;cp.knee.value=4;cp.ratio.value=12;cp.attack.value=.002;cp.release.value=.09;
 let e=s;for(const n of[F('highpass',far?560:430,.8),F('highpass',far?520:380,.7),F('peaking',1250,1.1,5),pre,w,F('lowpass',far?2350:2900,.9),F('lowpass',far?2500:3100,.7),F('peaking',1750,1.6,far?7:4),cp,fl,lv])e=e.connect(n);e.connect(O);
 // дрожь и короткие провалы слабого сигнала
 const g=fl.gain;g.setValueAtTime(1,T);for(let t=T+ON+.3;t<E-.25;){t+=far?.35+R()*1.1:1.3+R()*2.6;if(t>E-.2)break;const h=.03+R()*(far?.07:.03),v=far?.12+R()*.3:.5;g.setTargetAtTime(v,t,.006);g.setTargetAtTime(1,t+h,.012)}
 const lf=C.createOscillator(),lg=G(far?.10:.04);lf.frequency.value=far?7.3:5.1;lf.connect(lg).connect(g);lf.start(T);lf.stop(E+.1);
 // несущая: шипение всё время, пока нажата кнопка
 const nb=(f,q,v)=>{const n=C.createBufferSource(),q_=F('bandpass',f,q),a=C.createGain();n.buffer=nz;n.loop=true;a.gain.setValueAtTime(0,T);a.gain.linearRampToValueAtTime(v*2.6,T+.02);a.gain.setTargetAtTime(v,T+.05,.05);a.gain.setValueAtTime(v,E);a.gain.linearRampToValueAtTime(v*3.4,E+.05);a.gain.setValueAtTime(v*3.4,E+.20);a.gain.linearRampToValueAtTime(0,E+.215);n.connect(q_).connect(a).connect(O);n.start(T,R()*2);n.stop(E+.3);return a};
 nb(1650,.7,far?.060:.030);nb(2600,2.2,far?.034:.014);
 const wh=C.createOscillator(),wg=C.createGain();wh.type='sine';wh.frequency.setValueAtTime(far?1870:2140,T);wh.frequency.linearRampToValueAtTime(far?1790:2125,E);wg.gain.setValueAtTime(0,T);wg.gain.linearRampToValueAtTime(far?.011:.004,T+.05);wg.gain.setValueAtTime(far?.011:.004,E);wg.gain.linearRampToValueAtTime(0,E+.03);wh.connect(wg).connect(O);wh.start(T);wh.stop(E+.1);
 for(const[t,f]of[[T,1900],[T+.035,2700],[E+.02,1500]])noise(O,{t:t-C.currentTime,d:.018,f,q:3,g:.55,a:.0008});
 s.start(T+ON);s.onended=()=>setTimeout(()=>{try{O.disconnect()}catch{}},900);return ON+d+.24}
export function play(n,pos,{g=1,wet=.3,rate=1,radio:rd=false,far=false}={}){const L_=SM[n];if(!C||!L_)return 0;const b=L_[R()*L_.length|0],vx=VOX.test(n),soft=n.startsWith('fx_',2);if(rd){const d=radio(b,rate,far,b.vg||1);talk(d,false);return d}
 const s=C.createBufferSource();s.buffer=b;s.playbackRate.value=rate;let D;if(vx){talk(b.duration/rate,soft);D=vdest(pos,(b.vg||1)*(soft?.9:1),wet);s.onended=()=>{try{D.disconnect()}catch{}}}else{D=dest(pos,g,wet);keep(D,C.currentTime+b.duration/rate+.1)}s.connect(D);s.start();return b.duration/rate}
// домбра: щипок струны (Карплус — Стронг), мелодия складывается сама
function pluck(D,f,t,g=.5){const sr=C.sampleRate,n=sr*1.6|0,b=C.createBuffer(1,n,sr),d=b.getChannelData(0),p=Math.max(2,sr/f|0);for(let i=0;i<p;i++)d[i]=R()*2-1;for(let i=p;i<n;i++)d[i]=(d[i-p]+d[i-p+1])*.4982;const s=C.createBufferSource();s.buffer=b;const e=C.createGain();e.gain.value=g;const l=C.createBiquadFilter();l.type='lowpass';l.frequency.value=2600;s.connect(l).connect(e).connect(D);s.start(C.currentTime+t)}
export function dombra(pos,n=26){if(!C)return;const D=dest(pos,1.1,.5),S=[0,2,3,5,7,10,12,14,15],q=.21;let k=2,t=.1;for(let i=0;i<n;i++){k=Math.max(0,Math.min(S.length-1,k+[-2,-1,-1,0,1,1,2][R()*7|0]));if(i%8===7)k=i%16===15?0:4;pluck(D,146.8*2**(S[k]/12),t,.42);pluck(D,110,t+.012,.20);t+=q*(i%8===7?3:i%3===2?1.5:1)}}
export function crackle(d){if(!C)return;noise(dest(null,.35,.05),{d:.12,f:1800,g:.5});L.static.g.gain.setTargetAtTime(.07,C.currentTime,.03);noise(dest(null,.35,.05),{t:d,d:.18,f:1500,f2:900,g:.6});vEnd=C.currentTime+d}
export const has=n=>!!SM[n];
// мотор: частота вспышек и глушитель; k 0 тишина, 1 мотоцикл, 2 самолёт
let M_=null;export function motor(r,k){if(!C)return;if(!M_){if(!k||r<=.001)return;const a=C.createOscillator(),b=C.createOscillator(),f=C.createBiquadFilter(),g=C.createGain(),w=C.createWaveShaper(),c=new Float32Array(257),n=C.createBufferSource(),nf=C.createBiquadFilter(),ng=C.createGain();for(let i=0;i<257;i++)c[i]=Math.tanh((i/128-1)*3);w.curve=c;a.type='sawtooth';b.type='square';f.type='lowpass';g.gain.value=0;n.buffer=pink;n.loop=true;nf.type='bandpass';ng.gain.value=.4;const bg=C.createGain();bg.gain.value=.5;a.connect(w);b.connect(bg).connect(w);w.connect(f).connect(g);n.connect(nf).connect(ng).connect(g);g.connect(out);a.start();b.start();n.start();M_={a,b,f,g,nf}}
 const t=C.currentTime,s=(p,v)=>p.setTargetAtTime(v,t,.09),h=k===2?22+r*62:34+r*92;s(M_.a.frequency,h);s(M_.b.frequency,h*.503);s(M_.f.frequency,k===2?240+r*620:260+r*900);s(M_.nf.frequency,300+r*900);s(M_.g.gain,!k||k===2&&r<.03?0:k===2?.10+r*.13:.09+r*.09)}
export const setVol=v=>{vol=v;if(out)out.gain.setTargetAtTime(v*LOUD,C.currentTime,.05);if(gb)gb.gain.setTargetAtTime(v,C.currentTime,.05);if(vb)vb.gain.setTargetAtTime(v*VL,C.currentTime,.05)};
// звуковая дорожка мультика: идёт через тот же движок, поэтому слышна и там, где браузер не даёт видео играть со звуком
let FS=null,FB_=null,FU='';export function filmPre(u){if(!C||FU===u&&FB_)return;FU=u;FB_=fetch(window.AU?AU(u):u).then(r=>r.ok?r.arrayBuffer():Promise.reject()).then(b=>C.decodeAudioData(b)).catch(()=>{FU='';FB_=null})}
export async function filmOn(at){filmOff(false);if(!C||!FB_)return;const me=FS={};const T0=C.currentTime,b=await FB_;if(!b||FS!==me)return;const g=C.createGain(),s=C.createBufferSource();s.buffer=b;g.gain.value=vol*(phone?1.25:1);s.connect(g).connect(C.destination);const t=C.currentTime,o=at()+.03;if(o<b.duration)s.start(t+.03,o);me.s=s;me.g=g;me.t0=t+.03-o}
export const filmPos=()=>FS?.s&&C.state==='running'?C.currentTime-FS.t0:null;
export function filmOff(back=true){if(FS){const q=FS;FS=null;try{q.g?.gain.setTargetAtTime(0,C.currentTime,.12);q.s?.stop(C.currentTime+.6)}catch{}}if(back)FB_=null,FU=''}
export const duck=on=>{if(!C)return;for(const n of[out,gb,vb])if(n)n.gain.setTargetAtTime(on?0:n===out?vol*LOUD:n===vb?vol*VL:vol,C.currentTime,on?.25:.5)};
// музыка боя: готовая дорожка по кругу, громкость плавно идёт за напряжением
let bk_=0,bn=0,FT=null,FG=null,FW=0;const F0=60/132*4,FL=F0*16;
export function battle(k){hot=k;if(!C)return;bk_+=(k-bk_)*(k>bk_?.09:.02);if((k>0||C.currentTime>25)&&!FT&&!FW){FW=1;fetch((u=>window.AU?AU(u):u)(`snd/m_fight${phone?'_p':''}.mp3`)).then(r=>r.ok?r.arrayBuffer():Promise.reject()).then(b=>C.decodeAudioData(b)).then(b=>{FT=b;FW=0}).catch(()=>{setTimeout(()=>{FW=0},9e3)})}
 if(!FT)return;if(bk_>.03&&!(FG&&FG.c===C)){const s=C.createBufferSource(),g=C.createGain();s.buffer=FT;s.loop=true;s.loopStart=F0;s.loopEnd=F0+FL;g.gain.value=0;s.connect(g).connect(out);s.start(0,F0);FG={c:C,s,g}}
 if(FG?.c===C){FG.g.gain.setTargetAtTime(mv<=0?bk_*.45:bk_*(.42+.32*mv),C.currentTime,.12);if(bk_<.012&&k===0){try{FG.s.stop(C.currentTime+.1)}catch{}FG=null}}}
export const suspend=on=>{held=on;if(!C)return;if(on){C.suspend();tag?.pause()}else{speaker();C.resume()}};
const set=(n,v,k=.3)=>n&&n.gain.setTargetAtTime(v,C.currentTime,k);
const LP=[0,0,0];export function listener(x,y,z,fx,fz){if(!C)return;LP[0]=x;LP[1]=y;LP[2]=z;const l=C.listener,t=C.currentTime;if(l.positionX){l.positionX.setTargetAtTime(x,t,.03);l.positionY.setTargetAtTime(y,t,.03);l.positionZ.setTargetAtTime(z,t,.03);l.forwardX.setTargetAtTime(fx,t,.03);l.forwardY.value=0;l.forwardZ.setTargetAtTime(fz,t,.03);l.upY.value=1}else{l.setPosition(x,y,z);l.setOrientation(fx,0,fz,0,1,0)}}
// одновременно звучит ограниченное число источников: в бою их сотни, и браузер захлёбывается до полной тишины
let LIVE=[];const CAP=phone?26:54,keep=(D,t)=>{D.$u=Math.max(D.$u||0,t)};
function sweep(){const t=C.currentTime;if(LIVE.length<8)return;LIVE=LIVE.filter(q=>{if((q.a.$u||q.t+12)>t)return true;try{q.a.disconnect();q.e.disconnect();q.w.disconnect()}catch{}return false})}
export const live=()=>LIVE.length;
function dest(pos,g=1,wet=.5){sweep();const a=C.createGain();a.gain.value=g;let e=a;if(pos){const p=C.createPanner();p.panningModel='equalpower';p.distanceModel='inverse';p.refDistance=2.2;p.rolloffFactor=1.25;if(p.positionX){p.positionX.value=pos[0];p.positionY.value=pos[1];p.positionZ.value=pos[2]}else p.setPosition(...pos);a.connect(p);e=p}e.connect(dry);const w=C.createGain();w.gain.value=wet;e.connect(w).connect(verb);LIVE.push({a,e,w,t:C.currentTime});return a}
function noise(D,{t=0,d=.2,f=1000,f2=f,q=1,g=1,a=.002,type='bandpass',buf=nz}){const T=C.currentTime+t,s=C.createBufferSource();s.buffer=buf;const b=C.createBiquadFilter();b.type=type;b.Q.value=q;b.frequency.setValueAtTime(f,T);b.frequency.exponentialRampToValueAtTime(Math.max(20,f2),T+d);const e=C.createGain();e.gain.setValueAtTime(.0001,T);e.gain.linearRampToValueAtTime(g,T+a);e.gain.exponentialRampToValueAtTime(.0008,T+d);s.connect(b).connect(e).connect(D);s.start(T,R()*2);s.stop(T+d+.05);keep(D,T+d+.1)}
function tone(D,{t=0,d=.3,f=200,f2=f,g=.5,a=.004,type='sine',fm=0,fmr=1.4}){const T=C.currentTime+t,o=C.createOscillator();o.type=type;o.frequency.setValueAtTime(f,T);o.frequency.exponentialRampToValueAtTime(Math.max(15,f2),T+d);const e=C.createGain();e.gain.setValueAtTime(.0001,T);e.gain.linearRampToValueAtTime(g,T+a);e.gain.exponentialRampToValueAtTime(.0008,T+d);if(fm){const m=C.createOscillator(),mg=C.createGain();m.frequency.value=f*fmr;mg.gain.value=fm;m.connect(mg).connect(o.frequency);m.start(T);m.stop(T+d)}o.connect(e).connect(D);o.start(T);o.stop(T+d+.05);keep(D,T+d+.1)}
const F={а:[730,1150],о:[500,850],у:[320,700],ы:[380,1500],и:[290,2250],э:[540,1800],е:[480,1950],я:[680,1400],ю:[330,1400],ё:[480,1300],ә:[660,1700],ө:[440,1350],ұ:[360,900],ү:[320,1500],і:[340,1950]};
let vEnd=0;
// «речь»: формантный синтез по гласным текста
export function voice(text,{f0=108,radio=true,pos=null,g=1,slow=1,rough=0,twin=0}={}){if(!C)return text.length*.06;const T0=C.currentTime+.15;const D=C.createGain();D.gain.value=g*(radio?1.5:2.4);let e=D;if(radio){const h=C.createBiquadFilter();h.type='highpass';h.frequency.value=480;const l=C.createBiquadFilter();l.type='lowpass';l.frequency.value=2600;const w=C.createWaveShaper(),c=new Float32Array(257);for(let i=0;i<257;i++){const x=i/128-1;c[i]=Math.tanh(x*5)*.6}w.curve=c;D.connect(h).connect(w).connect(l);e=l;l.connect(dest(null,.95,.12))}else e.connect(dest(pos,1.3,1.1));
 let t=T0;const str=text.toLowerCase();let ph=0;for(let i=0;i<str.length;i++){const c=str[i],fm=F[c];if(' '===c){t+=.035*slow;continue}if('.,?!…:'.includes(c)){t+=(c===','?.16:.36)*slow;ph=0;continue}
  if(fm){const d=(.085+R()*.05+(str[i+1]&&'.,?!…'.includes(str[i+1])?.09:0))*slow;for(let q=0;q<=twin;q++){const o=C.createOscillator();o.type='sawtooth';const p=f0*(1.12-ph*.012+R()*.07)*(q?.507:1);o.frequency.setValueAtTime(p,t);o.frequency.linearRampToValueAtTime(p*(.94+R()*.06),t+d);if(rough){const m=C.createOscillator(),mg=C.createGain();m.frequency.value=33+R()*20;mg.gain.value=rough;m.connect(mg).connect(o.frequency);m.start(t);m.stop(t+d+.05)}const v=C.createGain();v.gain.setValueAtTime(0,t);v.gain.linearRampToValueAtTime(q?.5:.8,t+.018);v.gain.setValueAtTime(q?.5:.8,t+d*.65);v.gain.linearRampToValueAtTime(0,t+d);v.connect(D);[...fm,2600].forEach((f,k)=>{const b=C.createBiquadFilter();b.type='bandpass';b.frequency.value=f*(slow>1.2?.9:1);b.Q.value=[7,10,9][k];const bg=C.createGain();bg.gain.value=[1,.6,.22][k];o.connect(b).connect(bg).connect(v)});o.start(t);o.stop(t+d+.02)}t+=d;ph++}
  else{const s='сшщцчзжхһф'.includes(c),d=(s?.06:.028)*slow;const n=C.createBufferSource();n.buffer=nz;const b=C.createBiquadFilter();b.type='bandpass';b.frequency.value='сцз'.includes(c)?4200:'шщчж'.includes(c)?2300:1100;b.Q.value=1.2;const v=C.createGain();v.gain.setValueAtTime(0,t);v.gain.linearRampToValueAtTime(s?.16:.09,t+.006);v.gain.linearRampToValueAtTime(0,t+d);n.connect(b).connect(v).connect(D);n.start(t,R()*2,d+.02);t+=d*.8}}
 const dur=t-C.currentTime+.2;if(radio){noise(dest(null,.35,.05),{d:.12,f:1800,g:.5});L.static.g.gain.setTargetAtTime(.055,C.currentTime,.03);noise(dest(null,.35,.05),{t:dur,d:.18,f:1500,f2:900,g:.6});vEnd=C.currentTime+dur}return dur}
const QUIET={step:1.7,snow:1.9,dry:2.2,reload:2.6,click:2.4,pick:2.4,paper:2.6,mask:2.2,coat:2.4,pack:2,med:2,lclick:2.4,drip:1.4,knock:1.3,creak:1.2};
const FAR=new Set(['howl','siren','boom','train','gate','scream','lscream','shot','shotgun','shatter','power','door','alarm','blackout','growl','bark']);
export function sfx(n,pos,g=1){if(!C)return;if(pos){const d=Math.hypot(pos[0]-LP[0],pos[2]-LP[2]);if(!FAR.has(n)&&d>38||LIVE.length>CAP&&d>7||LIVE.length>CAP*1.6)return}else if(LIVE.length>CAP*2)return;g*=QUIET[n]||1;const D=(k=1,w=.5)=>dest(pos,g*k,w);
 if(SM[n]){play(n,pos,{g:g/(QUIET[n]||1),wet:n==='shot'||n==='shotgun'?.7:.35,rate:.94+R()*.12});return}
 switch(n){
 case'shotgun':sfx('shot',pos,1.4);break;
 case'train':{const d=D(.8,.6);tone(d,{d:3,f:90,f2:210,type:'sawtooth',fm:20,g:.10,a:1});noise(d,{d:3,f:300,f2:800,g:.8,a:1,buf:pink});break}
 case'chime':{const d=D(.7,.8);tone(d,{d:.7,f:880,g:.35});tone(d,{t:.28,d:.9,f:660,g:.35});break}
 case'step':{const d=D(.32,.35);noise(d,{d:.09,f:260+R()*120,f2:120,q:.8,g:1.1,buf:pink});noise(d,{t:.012,d:.05,f:2400+R()*900,g:.12});break}
 case'snow':{const d=D(.36,.02);for(let i=0;i<5;i++)noise(d,{t:i*.018+R()*.01,d:.05,f:1500+R()*1400,q:.9,g:.35});noise(d,{d:.12,f:380,g:.6,buf:pink});break}
 case'mstep':{const d=D(.7,.7);noise(d,{d:.12,f:300,f2:90,g:1.4,buf:pink});for(let i=0;i<3;i++)noise(d,{t:.02+R()*.06,d:.03,f:3000+R()*2500,q:4,g:.35});break}
 case'lstep':{const d=D(1.3,1);tone(d,{d:.32,f:58,f2:30,g:1.1});noise(d,{d:.2,f:200,f2:70,g:1.2,buf:pink});noise(d,{t:.09,d:.22,f:1900,f2:3200,q:7,g:.22});break}
 case'shot':{const d=D(1,1);noise(d,{d:.05,f:2600,q:.3,g:2.4,a:.0005});noise(d,{d:.4,f:900,f2:120,q:.4,g:1.9,a:.001,buf:pink});tone(d,{d:.18,f:150,f2:38,g:1.5});break}
 case'casing':{const d=D(.30,.35),b=3600+R()*900;for(const[t,a]of[[0,1],[.11+R()*.03,.55],[.19+R()*.03,.32],[.24+R()*.03,.16]]){tone(d,{t,d:.09,f:b*(1+R()*.03),g:.30*a,a:.0008});tone(d,{t,d:.05,f:b*1.62,g:.16*a,a:.0008})}break}
 case'hull':{const d=D(.36,.3);for(const[t,a]of[[0,1],[.12,.5],[.2,.3]]){noise(d,{t,d:.04,f:1500,q:3,g:.8*a});tone(d,{t,d:.05,f:820,f2:640,g:.18*a})}break}
 case'pump':{const d=D(.62,.25);noise(d,{d:.07,f:1500,f2:2600,q:2,g:.8});noise(d,{t:.055,d:.03,f:2900,q:5,g:1.6});tone(d,{t:.055,d:.05,f:240,f2:130,g:.5});noise(d,{t:.17,d:.06,f:2500,f2:1300,q:2,g:.8});noise(d,{t:.235,d:.035,f:2200,q:4,g:2});tone(d,{t:.235,d:.07,f:200,f2:95,g:.8});break}
 case'insert':{const d=D(.5,.2);noise(d,{d:.03,f:1900,q:4,g:1});noise(d,{t:.05,d:.05,f:1200,f2:2300,q:3,g:.7});tone(d,{t:.09,d:.04,f:300,f2:170,g:.4});noise(d,{t:.09,d:.025,f:3300,q:6,g:1.2});break}
 case'cylo':{const d=D(.5,.2);noise(d,{d:.025,f:3000,q:6,g:1.3});noise(d,{t:.07,d:.05,f:1700,q:3,g:.9});break}
 case'cylc':{const d=D(.6,.2);noise(d,{d:.03,f:2300,q:4,g:1.8});tone(d,{d:.05,f:260,f2:120,g:.6});for(let i=0;i<5;i++)noise(d,{t:.07+i*.028,d:.012,f:4200,q:8,g:.7});break}
 case'tick':noise(D(.20,0),{d:.022,f:3000,q:1.2,g:1,a:.0005});break;
 case'splat':{const d=D(1.1,.35);noise(d,{d:.16,f:520,f2:130,g:2,buf:pink});noise(d,{t:.01,d:.12,f:1500,f2:500,q:1,g:1});for(let i=0;i<6;i++)noise(d,{t:.02+R()*.16,d:.03,f:1800+R()*2200,q:6,g:.7});tone(d,{d:.12,f:130,f2:55,g:1});break}
 case'fall':{const d=D(1,.4);noise(d,{d:.16,f:240,f2:70,g:2,buf:pink});tone(d,{d:.16,f:80,f2:42,g:1.1});noise(d,{t:.05,d:.14,f:1300,f2:600,g:.35});break}
 case'dry':noise(D(.4),{d:.03,f:3600,q:6,g:1});break;
 case'pour':{const d=D(.8,.3);for(let i=0;i<16;i++)noise(d,{t:i*.13+R()*.05,d:.16,f:420+R()*500,f2:900+R()*700,q:5,g:.35});noise(d,{d:2.2,f:900,g:.18,a:.2,buf:pink});break}
 case'starter':{const d=D(1,.4);for(let i=0;i<11;i++){noise(d,{t:i*.115,d:.10,f:210+i*5,g:1,buf:pink});tone(d,{t:i*.115,d:.09,f:78,f2:62,type:'sawtooth',g:.35})}noise(d,{t:1.28,d:.35,f:700,f2:160,g:.7});break}
 case'reload':{const d=D(.4,.2);[0,.14,.5,.62,.74,.86,.98,1.1,1.36].forEach((t,i)=>noise(d,{t,d:.035,f:i%2?3300:2200,q:7,g:.9}));break}
 case'click':noise(D(.35,.2),{d:.025,f:2600,q:5,g:1});break;
 case'pick':{const d=D(.35,.2);noise(d,{d:.07,f:900,g:.7});noise(d,{t:.05,d:.05,f:2100,q:3,g:.6});break}
 case'paper':{const d=D(.35,.15);for(let i=0;i<5;i++)noise(d,{t:i*.045+R()*.03,d:.07,f:3500+R()*2500,g:.28});break}
 case'mask':{const d=D(.5,.1);noise(d,{d:.22,f:500,f2:1100,g:.6});noise(d,{t:.2,d:.06,f:1800,q:4,g:.5});break}
 case'coat':noise(D(.45,.1),{d:.3,f:1400,f2:3400,q:5,g:.5,a:.05});break;
 case'pack':{const d=D(.4,.1);noise(d,{d:.05,f:3000,q:5,g:1});noise(d,{t:.1,d:.6,f:5200,g:.16});break}
 case'med':{const d=D(.4,.1);noise(d,{d:.06,f:2400,q:4,g:.7});noise(d,{t:.18,d:.35,f:4800,f2:2500,g:.25});break}
 case'door':{const d=D(1,1);tone(d,{d:1.5,f:130,f2:88,type:'sawtooth',fm:46,fmr:3.7,g:.14,a:.2});noise(d,{d:.12,f:420,g:1.3,buf:pink});noise(d,{t:1.4,d:.4,f:190,f2:70,g:2,buf:pink});tone(d,{t:1.4,d:.5,f:70,f2:42,g:1});break}
 case'gate':{const d=D(1,1);for(let i=0;i<26;i++)noise(d,{t:i*.42,d:.16,f:260+R()*120,g:.8,buf:pink});tone(d,{d:11,f:47,f2:52,type:'sawtooth',g:.28,a:.6});tone(d,{d:11,f:360,f2:410,fm:120,fmr:2.3,type:'sawtooth',g:.03,a:1});break}
 case'alarm':{const d=D(.35,1);for(let i=0;i<7;i++){tone(d,{t:i*1.5,d:.7,f:392,type:'square',g:.12,a:.02});tone(d,{t:i*1.5+.72,d:.7,f:294,type:'square',g:.12,a:.02})}break}
 case'power':{const d=D(1,1);tone(d,{d:.5,f:72,f2:38,g:1.4});noise(d,{d:.18,f:1400,f2:300,g:1.2});tone(d,{t:.3,d:3,f:50,f2:100,type:'sawtooth',g:.14,a:.9});break}
 case'blackout':{const d=D(1.2,1);tone(d,{d:1.1,f:120,f2:22,g:1.5});noise(d,{d:.6,f:900,f2:60,g:1.5,buf:pink});break}
 case'crack':{const d=D(1,.8);for(let i=0;i<4;i++)noise(d,{t:R()*.16,d:.025+R()*.03,f:2600+R()*4200,q:8,g:1.3});tone(d,{d:.09,f:900,f2:300,g:.16});break}
 case'shatter':{const d=D(1.3,1);for(let i=0;i<22;i++)noise(d,{t:R()*.45*R()*2,d:.05+R()*.1,f:2000+R()*6000,q:9,g:.9});noise(d,{d:.35,f:700,f2:150,g:1.6,buf:pink});break}
 case'growl':{const d=D(1,.8);const f=70+R()*22;tone(d,{d:1.1,f,f2:f*.72,type:'sawtooth',fm:44,fmr:.47,g:.42,a:.12});noise(d,{d:1,f:620,f2:360,q:3,g:.7,a:.1});break}
 case'scream':{const d=D(1.5,1);const f=520+R()*160;for(const k of[1,1.06,1.51])tone(d,{d:1.25,f:f*k,f2:f*k*.52,type:'sawtooth',fm:260,fmr:.31,g:.19,a:.03});noise(d,{d:1.1,f:2100,f2:900,q:2,g:1,a:.02});break}
 case'lscream':{const d=D(2,1.4);for(const k of[1,1.02,.503,1.49])tone(d,{d:2.3,f:310*k,f2:122*k,type:'sawtooth',fm:190,fmr:.247,g:.22,a:.05});noise(d,{d:2,f:1500,f2:500,q:1.4,g:1,a:.05});tone(d,{d:1.6,f:44,f2:28,g:1.2});break}
 case'lclick':{const d=D(1.1,1);const m=5+R()*6|0;for(let i=0;i<m;i++)noise(d,{t:i*.055*(1+i*.05),d:.02,f:1300+i*70,q:14,g:2.2});break}
 case'hit':{const d=D(1.1,.3);noise(d,{d:.16,f:420,f2:110,g:2,buf:pink});tone(d,{d:.2,f:110,f2:40,g:1.2});noise(d,{t:.02,d:.09,f:1900,g:.6});break}
 case'flesh':{const d=D(.9,.5);noise(d,{d:.1,f:700,f2:200,g:1.5,buf:pink});for(let i=0;i<4;i++)noise(d,{t:R()*.08,d:.04,f:3000+R()*3000,q:8,g:.7});break}
 case'sting':{const d=D(1,1.2);for(const f of[61,65,92,97,740,784,831])tone(d,{d:2.4,f,f2:f*.97,type:'sawtooth',g:f<200?.3:.07,a:.008});noise(d,{d:.5,f:300,f2:60,g:1.5,buf:pink});break}
 case'boom':{const d=D(1,1.4);tone(d,{d:2.6,f:52,f2:24,g:1.3,a:.02});noise(d,{d:1.8,f:180,f2:50,g:1,buf:pink});break}
 case'creak':{const d=D(.8,1.3);const f=90+R()*170;tone(d,{d:.9+R()*1.3,f,f2:f*(.7+R()*.6),type:'sawtooth',fm:f*.5,fmr:2.6+R(),g:.09,a:.25});break}
 case'knock':{const d=D(1,1.3);const m=2+R()*3|0;for(let i=0;i<m;i++){tone(d,{t:i*.34,d:.3,f:210+R()*20,f2:180,g:.45});noise(d,{t:i*.34,d:.06,f:900,q:3,g:.7})}break}
 case'drip':tone(D(.3,1),{d:.09,f:900+R()*700,f2:1900,g:.4});break;
 case'breath':{const d=D(.9,.12);for(let i=0;i<3;i++){noise(d,{t:i*1.25,d:.55,f:1500,q:.8,g:.30});noise(d,{t:i*1.25+.62,d:.5,f:760,q:.8,g:.34})}break}
 case'fbin':{const d=D(1,1.6);noise(d,{d:.5,f:2600,q:.5,g:.9});tone(d,{d:2.6,f:1760,f2:1750,g:.10,a:.02});tone(d,{d:3.2,f:2637,g:.05,a:.05});tone(d,{d:.7,f:70,f2:38,g:.9});break}
 case'fbout':{const d=D(1,.9);noise(d,{d:.35,f:420,q:.6,g:.9});tone(d,{d:.9,f:58,f2:30,g:1});break}
 case'laugh':{const d=D(.34,.6);for(let k=0;k<2;k++){const b=560+R()*180;for(let i=0;i<5;i++)tone(d,{t:k*.8+i*.13+R()*.03,d:.10,f:b*(1.25-i*.06),f2:b*(1.05-i*.06),type:'triangle',g:.34,a:.01})}break}
 case'ring':{const d=D(.55,.25);for(let k=0;k<2;k++)[0,.13,.26,.45,.58].forEach((t,i)=>tone(d,{t:k*.85+t,d:.22,f:[1318,1568,2093,1568,2093][i],g:.20,a:.003}));break}
 case'buzz':{const d=D(.9,.05);for(const t of[0,.55,1.1])tone(d,{t,d:.36,f:148,f2:142,type:'square',g:.13,a:.01});break}
 case'siren':{const d=D(.5,1.2);for(let i=0;i<3;i++){tone(d,{t:i*3.4,d:1.9,f:210,f2:520,type:'sawtooth',g:.10,a:.5});tone(d,{t:i*3.4+1.7,d:1.8,f:520,f2:210,type:'sawtooth',g:.10,a:.3})}break}
 case'cricket':{const d=D(.16,.1),f=4100+R()*500;for(let i=0;i<9;i++)tone(d,{t:i*.055,d:.035,f,g:.22,a:.004});break}
 case'whoosh':noise(D(.8,.3),{d:.8,f:240,f2:900,q:.8,g:1.4,a:.3,buf:pink});break;
 case'ignite':{const d=D(1,.2);noise(d,{d:.9,f:320,f2:900,q:.6,g:1.6,a:.12,buf:pink});break}
 case'howl':{const d=D(1.3,1.6);const f=300+R()*70;for(const k of[1,1.004,2.01]){const T=C.currentTime,o=C.createOscillator(),e=C.createGain();o.type=k>2?'sine':'triangle';o.frequency.setValueAtTime(f*k*.7,T);o.frequency.linearRampToValueAtTime(f*k*1.25,T+.55);o.frequency.setValueAtTime(f*k*1.25,T+1.2);o.frequency.linearRampToValueAtTime(f*k*.62,T+2.5);e.gain.setValueAtTime(.0001,T);e.gain.linearRampToValueAtTime(k>2?.07:.22,T+.4);e.gain.setValueAtTime(k>2?.07:.22,T+1.5);e.gain.linearRampToValueAtTime(.0001,T+2.5);o.connect(e).connect(d);o.start(T);o.stop(T+2.6)}break}
 case'bark':{const d=D(1.3,.5);tone(d,{d:.16,f:310,f2:130,type:'sawtooth',fm:160,fmr:.6,g:.6,a:.006});noise(d,{d:.14,f:1200,f2:500,q:1.5,g:1.2});break}
 case'snarl':{const d=D(1,.5);tone(d,{d:.9,f:95,f2:78,type:'sawtooth',fm:62,fmr:.31,g:.4,a:.1});noise(d,{d:.85,f:900,f2:520,q:2.4,g:.6,a:.1});break}
 case'yelp':{const d=D(1,.6);tone(d,{d:.28,f:820,f2:420,type:'triangle',fm:90,fmr:1.7,g:.5,a:.01});tone(d,{t:.3,d:.22,f:640,f2:330,type:'triangle',g:.3,a:.01});break}
 case'heart':{const d=D(1,.05);tone(d,{d:.14,f:62,f2:40,g:1.1});tone(d,{t:.2,d:.16,f:52,f2:34,g:.8});break}
 case'gasp':noise(D(.7,.2),{d:.5,f:700,f2:1700,q:1.5,g:1,a:.18});break}}
// ——— выстрел: запись + удар в низах + щелчок механики + эхо от домов; всё остальное на миг глохнет ———
export function gun(sg,open=1,g=1,rf=false){if(!C)return;const T=C.currentTime,D=C.createGain();D.gain.value=g;D.connect(gb);const w=C.createGain();w.gain.value=open>.5?.35:.95;D.connect(w).connect(verb);
 const L_=SM[sg?'shotgun':'shot'];if(L_){const n=C.createBufferSource();n.buffer=L_[R()*L_.length|0];n.playbackRate.value=(rf?.72:sg?.90:.95)+R()*(rf?.04:.08);if(rf&&SM.shot){const c=C.createBufferSource();c.buffer=SM.shot[R()*SM.shot.length|0];c.playbackRate.value=.82;const v=C.createGain();v.gain.value=1.2;c.connect(v).connect(D);c.start()}const q=C.createGain();q.gain.value=sg?1.25:1.1;n.connect(q).connect(D);n.start()}
 noise(D,{d:sg?.035:.022,f:sg?2100:3200,q:.3,g:sg?1.5:1.3,a:.0004});noise(D,{d:sg?.34:.20,f:sg?620:900,f2:sg?70:120,q:.4,g:sg?1.7:1.1,a:.001,buf:pink});
 const k=phone?2.1:1;tone(D,{d:sg?.30:.17,f:(sg?120:150)*k,f2:(sg?30:42)*k,g:sg?1.5:1.0,a:.001});tone(D,{d:.05,f:sg?260:340,f2:110,type:'triangle',g:.6,a:.0006});
 if(rf){noise(D,{d:.018,f:5200,q:.4,g:1.7,a:.0002});if(open>.5)for(const[t,a,f]of[[.42,.30,900],[.88,.20,600],[1.45,.12,380],[2.1,.06,260]])noise(D,{t:t+R()*.04,d:.6+t*.4,f,f2:f*.3,q:.6,g:a*1.5,a:.05+t*.05,buf:pink})}
 if(open>.5)for(const[t,a,f]of sg?[[.17,.30,620],[.34,.20,430],[.60,.13,300],[.95,.07,220]]:[[.15,.22,760],[.31,.14,520],[.56,.08,360]])noise(D,{t:t+R()*.03,d:.34+t*.5,f,f2:f*.35,q:.5,g:a*1.5,a:.03+t*.05,buf:pink});
 const o=out.gain;o.cancelScheduledValues(T);o.setValueAtTime(vol*LOUD,T);o.linearRampToValueAtTime(vol*LOUD*(sg?.28:.42),T+.012);o.setTargetAtTime(vol*LOUD,T+(sg?.16:.08),sg?.22:.14)}
// ——— музыка: дорожка сама затихает к краям, следующая входит внахлёст; между повторами тишина ———
const MG={menu:.62,calm:.50,warm:.42,street:.36,dark:.42,hope:.60},GAP={street:20,dark:12,calm:5,warm:9},MB=new Map();let mg=null,mk='',mI=null,mN=0,mv=.7,mW='';
export const setMus=v=>{mv=v};
async function muLoad(k){if(MB.has(k))return MB.get(k);const p=fetch((u=>window.AU?AU(u):u)(`snd/m_${k}${phone?'_p':''}.mp3`)).then(r=>r.ok?r.arrayBuffer():Promise.reject()).then(b=>C.decodeAudioData(b)).catch(()=>{MB.delete(k);return null});MB.set(k,p);const M=phone?2:4;for(const q of MB.keys()){if(MB.size<=M)break;if(q!==k)MB.delete(q)}return p}
function muOff(i,tc=1.4){if(!i)return;try{i.g.gain.cancelScheduledValues(C.currentTime);i.g.gain.setTargetAtTime(0,C.currentTime,tc);i.s.stop(C.currentTime+tc*5)}catch{}}
export function music(k,dk=1){if(!C||C.state!=='running')return;const t=C.currentTime;if(!mg){mg=C.createGain();mg.gain.value=0;mg.connect(out)}if(k!==mk){mk=k;k&&muLoad(k);muOff(mI);mI=null;mN=t+(k?.6:0)}
 set(mg,mk?mv*mv*MG[mk]*dk*(phone?1.15:1):0,dk<.5?.25:.9);if(!mk||mv<=0||t<mN||mW)return;const me=mk;mW=me;muLoad(me).then(b=>{mW='';if(!b){mN=C.currentTime+20;return}if(mk!==me||C.currentTime<mN)return;const s=C.createBufferSource(),g=C.createGain();s.buffer=b;s.connect(g).connect(mg);s.start();mI={s,g};mN=C.currentTime+b.duration-(GAP[me]?-GAP[me]*(.7+R()*.6):4.2)})}
export const musNow=()=>[mk,mg?.gain.value,mN-(C?.currentTime||0),!!mI];
let bT=0,hT=0,aT=4,wT=0,wC=-1,wN=0,wB=null;export let revived=0;
function revive(){revived++;try{C.close()}catch{}C=null;mg=null;mI=null;mk='';mW='';mN=0;M_=null;LIVE=[];bn=0;vU=0;vEnd=0;wC=-1;wN=0;init()}
function watch(){const n=performance.now();if(n<wT)return;wT=n+700;if(held||document.hidden){wC=-1;return}if(C.state!=='running'){C.resume()?.catch?.(()=>{});wC=-1;return}
 if(!bd.fin.w){const a=bd.fin.w=C.createAnalyser();a.fftSize=256;bd.fin.connect(a)}wB||=new Float32Array(256);bd.fin.w.getFloatTimeDomainData(wB);let bad=false;for(const x of wB)if(!(x>-9&&x<9)){bad=true;break}
 if(wC===C.currentTime)wN++;else wN=0;wC=C.currentTime;if(bad||wN>3)revive()}
// непрерывная атмосфера: вызывается каждый кадр
export function ambience(dt,s){if(!C)return;watch();const t=C.currentTime,gust=.5+.5*Math.sin(t*.37)*Math.sin(t*.83+1);
 set(L.wind.g,s.wind*(.36+.36*gust)+.015,.4);L.wind.b.frequency.setTargetAtTime(280+gust*520,t,.5);set(L.wind2.g,s.wind*.16*gust,.5);L.wind2.b.frequency.setTargetAtTime(640+gust*720,t,.7);set(L.room.g,.15*(1-s.wind),.6);set(L.steam.g,s.steam*.1,.2);set(L.fire.g,s.fire*.35*(.7+R()*.5),.05);
 set(L.drone,(.03+s.tension*.19),1);L.df.frequency.setTargetAtTime((phone?360:130)+s.tension*420,t,1);set(L.hunt,s.hunt*.17,s.hunt?.35:1.4);set(L.vg,.12+s.rev*.75,.5);
 if(t>vEnd)set(L.static.g,s.static*.15,.12);
 // дыхание
 bT+=dt*(s.mask?1:.9)*(1+s.exert*1.2);const p=bT%3.4/3.4;const br=p<.4?Math.sin(p/.4*Math.PI):p>.5&&p<.92?Math.sin((p-.5)/.42*Math.PI)*.8:0;set(L.breathN.g,br*(s.mask?.26:.02+s.exert*.12+s.cold*.09),.04);L.breathN.b.frequency.setTargetAtTime(s.mask?(p<.45?1150:620):(p<.45?1500:1000),t,.05);
 hT-=dt;if(s.heart>.05&&hT<0){sfx('heart',null,s.heart);hT=1.05-s.heart*.5}
 aT-=dt;if(aT<0){aT=3+R()*8;if(s.wind<.5&&s.pos){const a=R()*6.28,d=6+R()*12,q=[s.pos[0]+Math.cos(a)*d,2,s.pos[2]+Math.sin(a)*d];sfx(['creak','drip','drip','knock','creak','drip'][R()*6|0],q,.8)}}}
