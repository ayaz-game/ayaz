"""Режем запись роли на реплики по времени слов. python3 gen/voicecut.py роль файл.mp3 (роли: /tmp/vx/batch.json, время слов: /tmp/vx/words.json)"""
import sys,json,subprocess,re,itertools
B='/home/claude/ayaz3/site/snd/';k,f=sys.argv[1:3];P=json.load(open('/tmp/vx/batch.json'))[k];W=[w for w in(json.load(open('/tmp/vx/words.json')).get(k,{}).get('words') or []) if w['type']=='word' and not re.fullmatch(r'\[.*\]?|.*\]',w['text'])]
N=[len([x for x in re.sub(r'\[[^\]]*\]','',l).split()]) for l in P['lines']];ok=sum(N)==len(W)
D=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout);i=0;C=[]
if ok:
    for n in N: C.append((W[i]['start'],W[i+n-1]['end']));i+=n
else:   # времени слов нет: ищем длинные паузы там, где по длине текста кончаются реплики
    ln=[len(re.sub(r'\[[^\]]*\]','',l)) for l in P['lines']];n=len(ln);tot=sum(ln);o=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=n=-36dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
    S=[(float(a),float(b)) for a,b in zip(re.findall(r'silence_start: ([\d.-]+)',o),re.findall(r'silence_end: ([\d.]+)',o))];S=[q for q in S if q[0]>.2 and q[1]<D-.2];acc=[sum(ln[:i+1])/tot*D for i in range(n-1)];m=len(S);INF=1e9
    best=[[INF]*(m+1) for _ in range(n)];pr=[[0]*(m+1) for _ in range(n)];best[0]=[0]*(m+1)   # порядок пауз сохраняем: динамика
    for i in range(1,n):
        for j in range(1,m+1):
            a,b=S[j-1];c=best[i-1][j-1]+abs((a+b)/2-acc[i-1])*.8-(b-a)*3.2
            if c<best[i][j-1]: best[i][j]=c;pr[i][j]=j
            else: best[i][j]=best[i][j-1];pr[i][j]=pr[i][j-1]
    J=[];j=m
    for i in range(n-1,0,-1): j=pr[i][j];J.append(S[j-1]);j-=1
    J=J[::-1];e=[0]+[q for a,b in J for q in(a,b)]+[D];C=[(e[2*i],e[2*i+1]) for i in range(n)]
PIT={'bk1':1.13,'v0':1.04,'v0m':1.04}
for j,q in enumerate(P['ids']):
    a=max(0,C[j][0]-(.12 if j==0 else min(.12,(C[j][0]-C[j-1][1])/2)));b=min(D,C[j][1]+(.30 if j==len(N)-1 else min(.30,(C[j+1][0]-C[j][1])*.6)))
    p=PIT.get(q,1);fl=(f'asetrate=44100*{p},aresample=44100,atempo={1/p:.4f},' if p!=1 else '')+'loudnorm=I=-17:TP=-1.5,afade=t=in:d=0.02,areverse,afade=t=in:d=0.06,areverse'
    subprocess.run(['ffmpeg','-y','-v','error','-ss',f'{a:.3f}','-t',f'{b-a:.3f}','-i',f,'-af','aresample=44100,'+fl,'-ac','1','-ar','44100','-b:a','80k',f"{B}{P['lang']}_{q}.mp3"],check=True);print(q,round(b-a,2))
    if q=='ya3' and ok:   # фразу «сколько человек ждёт» вырезаем: число в сюжете изменилось
        i0=sum(N[:j]);w=W[i0:i0+N[j]];x=next(i for i,t in enumerate(w) if t['text'] in('Он','Одиннадцать'));y=next(i for i,t in enumerate(w) if t['text'] in('отыр.','ждут.'));t0=(w[x-1]['end']+w[x]['start'])/2-a+.05;t1=(w[y]['end']+w[y+1]['start'])/2-a-.02;g=f"{B}{P['lang']}_{q}.mp3"
        subprocess.run(['ffmpeg','-y','-v','error','-i',g,'-filter_complex',f"[0]atrim=0:{t0:.3f},afade=t=out:st={t0-.05:.3f}:d=0.05,apad=pad_dur=0.22[a];[0]atrim={t1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03[b];[a][b]concat=n=2:v=0:a=1",'-ac','1','-ar','44100','-b:a','80k',g+'.t.mp3'],check=True);import os;os.replace(g+'.t.mp3',g)
V=json.load(open(B+'voices.json'));V[P['lang']]+=[q for q in P['ids'] if q not in V[P['lang']]];json.dump(V,open(B+'voices.json','w'))
