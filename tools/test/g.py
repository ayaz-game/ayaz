import sys;sys.path.insert(0,'/home/claude/ayaz3/test')
import h
from PIL import Image
def boot(w=960,hh=540,page='index.html',**k):
    p,b,pg=h.start(page,w,hh,**k);pg.add_init_script('window.__test=1')
    pg.evaluate('window.__test=1');pg.wait_for_function("window.ayaz&&ayaz.ok2||document.getElementById('load').textContent.startsWith('Ошибка')",timeout=400000,polling=500);print(pg.evaluate("[document.getElementById('load').textContent,ayaz?.mode]"),flush=True);return p,b,pg
SH='''([x,y,z,yaw,pitch,day,o])=>{const a=ayaz,P=a.P;if(a.mode!=='play'){a.newGame();a.mode='play'}o=o||{};Object.assign(P,{x,y,z,yaw,pitch,vx:0,vz:0},o.P||{});if(o.l2!=null){a.setL2(o.l2);if(o.l2)a.fl.add('gen')}a.day=day;for(let i=0;i<(o.n||4)+1;i++){if(o.upd)a.update(.033);else {a.ph.floor;}a.visuals(.033)}a.draw();a.visuals(.001);a.draw();return [a.ar,a.R.info.render.calls,a.R.info.render.triangles]}'''
def sheet(pg,S,out,W=960,H=540,c=2):
    im=[]
    for i,s in enumerate(S): print(s[:3],pg.evaluate(SH,s),flush=True);pg.screenshot(path=f'/tmp/g{i}.png');im.append(Image.open(f'/tmp/g{i}.png').convert('RGB'))
    r=(len(im)+c-1)//c;A=Image.new('RGB',(W*c,H*r))
    for i,a in enumerate(im): A.paste(a.resize((W,H)),((i%c)*W,(i//c)*H))
    A.save(out,quality=88)
