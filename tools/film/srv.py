# живая площадка: держит игру открытой и снимает пробные кадры по запросу
import sys,os,time,importlib,traceback;sys.path[:0]=['/home/claude/ayaz3/test','/home/claude/ayaz3/film']
import film,cv2,numpy as np;R=film.Rig(True);print('ready',flush=True);open('/tmp/srv.ok','w').write('0')
while 1:
    if not os.path.exists('/tmp/cmd'): time.sleep(.2);continue
    time.sleep(.05);c=open('/tmp/cmd').read().strip();os.remove('/tmp/cmd');log=''
    if c=='quit': break
    try:
        import shots;importlib.reload(shots);film.SHOTS=shots.SHOTS;R.cur=None
        if c.startswith('js '): log=str(R.pg.evaluate(c[3:]))
        else:
            im=[]
            for a in c.split(','):
                a=a.split(':')
                for t in a[1].split('/'):
                    T0=time.time();O=R.frame(a[0],float(t));im.append(cv2.resize(O,(960,443),interpolation=cv2.INTER_AREA));log+=f'{a[0]} {t} {time.time()-T0:.2f}c {getattr(film,"LL","")}; '
            n=(len(im)+1)//2;A=np.zeros((443*n,1920 if len(im)>1 else 960,3),np.uint8)
            for i,o in enumerate(im): A[i//2*443:i//2*443+443,i%2*960:i%2*960+960]=o
            cv2.imwrite('/tmp/a.jpg',A[:,:,::-1],[1,86])
    except Exception as e: log+=traceback.format_exc()[-900:];R.cur=None
    open('/tmp/res','w').write(log)
R.close()
