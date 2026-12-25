import sys,json;sys.path.insert(0,'/home/claude/ayaz3/test')
import h
from PIL import Image
S=json.loads(sys.argv[1]);out=sys.argv[2];W,H=(int(v) for v in(sys.argv[3] if len(sys.argv)>3 else '960x540').split('x'))
p,b,pg=h.start(w=W,h=H);pg.wait_for_function('window.ok',timeout=240000,polling=300);im=[]
for i,s in enumerate(S): print(s,pg.evaluate('a=>shot(...a)',s),flush=True);pg.screenshot(path=f'/tmp/v{i}.png');im.append(Image.open(f'/tmp/v{i}.png').convert('RGB'))
n=len(im);c=2 if n>1 else 1;r=(n+c-1)//c;A=Image.new('RGB',(W*c,H*r))
for i,a in enumerate(im): A.paste(a,((i%c)*W,(i//c)*H))
A.save(out,quality=88);b.close();p.stop()
