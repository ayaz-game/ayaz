"""Реплики из /tmp/vx2/out -> site/snd, мультик -> site/film, субтитры по новым временам"""
import json,subprocess,os,re,numpy as np
from concurrent.futures import ThreadPoolExecutor as P
B='/home/claude/ayaz3/site/';D='/tmp/vx2/out/';SR=44100
META=['-metadata','title=AYAZ game voice, elevenlabs.io','-metadata','comment=AI-generated voice (ElevenLabs). digitalSourceType=trainedAlgorithmicMedia']
PIT={'kk_bk1':1.12,'kk_bt0':1.12,'kk_rl_khan':1.1}
N=[k for k in json.load(open(D+'len.json')) if '_film' not in k]
def one(k):
    p=PIT.get(k,1);fl=(f'asetrate=44100*{p},aresample=44100,atempo={1/p:.4f},' if p!=1 else '')+'highpass=f=60,loudnorm=I=-17:TP=-1.5'
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','44100','-ac','1','-i',D+k+'.f32','-af',fl,'-ac','1','-ar','44100','-b:a','80k',*META,B+f'snd/{k}.mp3'],check=True)
with P(2) as e: list(e.map(one,N))
V=json.load(open(B+'snd/voices.json'))
for k in N:
    l,q=k.split('_',1)
    if q not in V[l]: V[l].append(q)
json.dump(V,open(B+'snd/voices.json','w'));print({k:len(v) for k,v in V.items()})
# мультик
rd=lambda f,ch:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar','44100','-f','f32le','-'],capture_output=True).stdout,dtype='f4').reshape(-1,ch).astype('f8')
SUB=json.load(open('/tmp/vx2/subs.json'));FEND=105.6;W='/tmp/vx2/film/';new={}
bed,bede=rd(W+'bed1.wav',2),rd(W+'bed1e.wav',2);rms=lambda x:np.sqrt((x**2).mean())
def act(x):   # громкость только там, где говорят
    h=2205;m=len(x)//h;e=np.sqrt((x[:m*h].reshape(m,h)**2).mean(1));return np.sqrt((e[e>e.max()*.12]**2).mean())
for l in('ru','kk'):
    old=rd(W+f'{l}1.mp3',2);n=min(len(old),len(bed));ov=(old[:n]-bed[:n]).mean(1);tgt=np.median([act(ov[int(a*SR):int(b*SR)]) for a,b,_ in SUB[l][:31]])
    vo=np.zeros(len(bed));ve=np.zeros(len(bede));S=[]
    for i,(a,b,t) in enumerate(SUB[l]):
        x=np.fromfile(D+f'{l}_film{i}.f32',dtype='f4').astype('f8');lim=(SUB[l][i+1][0] if i<31 else 112.2)-a-.08
        if i==30: lim=103.7-a
        d=len(x)/SR;k=1
        if S and a<S[-1][1]+.05: a=round(S[-1][1]+.05,2)
        if d>lim:
            k=min(1.18,d/lim);x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','44100','-ac','1','-i','-','-af',f'atempo={k:.4f}','-f','f32le','-'],input=x.astype('f4').tobytes(),capture_output=True).stdout,dtype='f4').astype('f8');d=len(x)/SR
        x=x*tgt/act(x)*(.8 if i in(23,) else 1);pk=abs(x).max();x=np.tanh(x/.85)*.85 if pk>.8 else x
        A0=max(0,a-.1);buf,p=(vo,int(A0*SR)) if i<31 else (ve,int((A0-FEND)*SR));q=min(len(x),len(buf)-p);buf[p:p+q]+=x[:q]
        S.append([round(a,2),round(A0+d-.15,2),t]);print(l,i,round(a,2),round(d,2),'лимит',round(lim,2),f'x{k:.2f}' if k>1 else '')
    if True:
        full=vo.copy();p=int(FEND*SR);q=min(len(ve),len(full)-p);full[p:p+q]+=ve[:q]
    for bd,v,o in((bed,full,f'{l}1.mp3'),(bede,ve,f'{l}1e.mp3')):
        e=np.convolve(np.abs(v),np.ones(8820)/8820,'same');g=1-.28*np.clip(e/.03,0,1);g=np.convolve(g,np.ones(6615)/6615,'same')
        g=np.where(g<.3,1,g);m=bd*g[:,None]+v[:,None];pk=np.abs(m).max();m*=min(1,.93/pk)
        subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','44100','-ac','2','-i','-','-b:a','128k',*META,B+'film/'+o],input=m.astype('f4').tobytes(),check=True);print(o,'пик',round(pk,2))
    new[l]=S
s=open(B+'js/tale.js').read();i=s.find('SUBS=')+5;_,j=json.JSONDecoder().raw_decode(s[i:]);s=s[:i]+json.dumps(new,ensure_ascii=False,separators=(',',':'))+s[i+j:];open(B+'js/tale.js','w').write(s)
