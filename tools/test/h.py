import http.server,threading,functools,re
from playwright.sync_api import sync_playwright
R='/home/claude/ayaz3';OLD='/home/claude/ayaz'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def start(page='view.html',w=1280,h=720,raf=False,**kw):
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=R+'/site'));threading.Thread(target=srv.serve_forever,daemon=True).start()
    p=sync_playwright().start();b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']);cx=b.new_context(viewport={'width':w,'height':h},**kw);pg=cx.new_page();seen={}
    def lg(m):
        if m.type not in('error','warning') or 'GPU stall' in m.text:return
        k=m.text[:120];seen[k]=seen.get(k,0)+1
        if seen[k]<2:print('LOG',m.type,m.text[:1500],flush=True)
    pg.on('console',lg);pg.on('pageerror',lambda e:print('ERR',e.message,(e.stack or '')[:700],flush=True))
    pg.route('**/three@0.186.1/**',lambda r:r.fulfill(path=R+'/node_modules/three/'+r.request.url.split('three@0.186.1/')[1].split('?')[0],content_type='text/javascript',headers={'access-control-allow-origin':'*'}))
    F=OLD+'/node_modules/@fontsource/'
    def css(r):
        o=''
        for d,ws in(('fira-sans-extra-condensed',(500,700,900)),('golos-text',(400,500)),('caveat',(500,700))):
            for w_ in ws: o+=re.sub(r'url\(\./files/',f'url(https://fonts.gstatic.com/{d}/',open(f'{F}{d}/{w_}.css').read())
        r.fulfill(body=o,content_type='text/css',headers={'access-control-allow-origin':'*'})
    pg.route('**/fonts.googleapis.com/**',css);pg.route('**/fonts.gstatic.com/**',lambda r:r.fulfill(path=F+r.request.url.split('gstatic.com/')[1].replace('/','/files/',1),headers={'access-control-allow-origin':'*'}))
    if not raf: pg.add_init_script("window.__raf=[];window.requestAnimationFrame=f=>{window.__raf=[f];return 1};")
    pg.goto(f'http://127.0.0.1:{srv.server_port}/{page}');return p,b,pg
