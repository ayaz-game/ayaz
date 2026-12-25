import sys,json;sys.path.insert(0,'/home/claude/ayaz3/test')
import g
import h;h.R='/tmp/vt'
p,b,pg=h.start('index.html',640,360);pg.add_init_script('window.__test=1;window.__full=1');pg.reload();pg.wait_for_function("window.ayaz&&ayaz.ok3",timeout=500000,polling=500)
errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
# Бот: идёт по цели через карту путей; без отрисовки
print(pg.evaluate("""()=>{const a=ayaz;a.newGame();a.mode='play';
window.log=[];const P=a.P;let T=0;
window.step=(n,cb)=>{for(let i=0;i<n;i++){if(a.mode==='note'||a.mode==='journal')a.mode='play';if(a.mode!=='play')return a.mode;cb&&cb();a.update(.033);if(i%8===0)a.visuals(.033);T+=.033;if(window.god){if(!window.keep)for(const e of a.en)if(!e.tr&&e.st!=='dead'&&Math.hypot(e.x-P.x,e.z-P.z)<2.6&&Math.abs(e.y-P.y)<2){e.st='dead';e.t=0;window.kills=(window.kills||0)+1}for(const q of a.statues)if(q.on&&Math.hypot(q.x-P.x,q.z-P.z)<2)q.gone=true;P.hp=100;P.heat=90}}return 'ok'};
// идти к точке
window.goto_=(x,z,y,o={})=>{let s=0,best=1e9,bt=0,lx=P.x,lz=P.z,stuck=0;while(s<(o.max||4500)){s+=2;const d=Math.hypot(P.x-x,P.z-z);if(d<(o.r||1.1)&&Math.abs(P.y-y)<1.3)break;
 if(s===2||s%400===2)a.ph.bfs('bot',x,z,y,1e9);const q=a.ph.dir({x:P.x,y:P.y,z:P.z},'bot');let dx,dz;if(q){dx=q[0];dz=q[1]}else{dx=x-P.x;dz=z-P.z;o.np=(o.np||0)+1}if(d<1.6&&Math.abs(P.y-y)<.8){dx=x-P.x;dz=z-P.z}
 P.yaw=Math.atan2(-dx,-dz);a.K.KeyW=1;a.K.ShiftLeft=o.run===false?0:1;if(o.crouch!=null)P.crouch=o.crouch;const m=window.step(2);if(m!=='ok')return m;if(s%60===0){if(Math.hypot(P.x-lx,P.z-lz)<.3)stuck++;lx=P.x;lz=P.z;if(stuck>4)break}}a.K.KeyW=0;const r=[Math.hypot(P.x-x,P.z-z).toFixed(1),P.x.toFixed(1),P.y.toFixed(1),P.z.toFixed(1),a.ar,'t='+T.toFixed(0),'hp='+P.hp.toFixed(0),'np='+(o.np||0),'stuck='+stuck];return r.join(' ')};
window.use=(l)=>{const c=a.cands().filter(c=>!l||c.l===l);let b=null,bd=9;for(const q of c){const d=Math.hypot(q.x-P.x,q.z-P.z);if(d<q.r&&d<bd){bd=d;b=q}}if(!b)return 'нет '+l+' '+a.cands().map(c=>c.l+':'+Math.hypot(c.x-P.x,c.z-P.z).toFixed(1));const dx=b.x-P.x,dy=b.y-P.y-P.eye,dz=b.z-P.z;P.yaw=Math.atan2(-dx,-dz);P.pitch=Math.atan2(dy,Math.hypot(dx,dz));window.step(2);const seen=a.tgt?.l;b.fn();window.step(2);return b.l+' (прицел: '+seen+')'};return 'готово'}"""))
def ev(s):
    r=pg.evaluate(s);print(s[:95],'→',r,flush=True);return r
STEPS=json.load(open(sys.argv[1])) if len(sys.argv)>1 else []
for s in STEPS:
    if "WAIT" in s: pg.evaluate("ayaz.air();1");pg.wait_for_function("ayaz.ok4",timeout=300000,polling=500);print("аэропорт загружен");continue
    ev(s)
    if 'back' in str(STEPS[0]) and pg.evaluate('ayaz.mode')=='dead': print('  СМЕРТЬ:',pg.evaluate('back()'));ev(s)
print('ошибки',errs);b.close();p.stop()
