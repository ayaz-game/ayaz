"""Общий файл озвучки -> реплики. python3 gen/cut2.py файл.mp3 [папка]
Роли и порядок: /tmp/vx2/takes.json, /tmp/vx2/order.txt; тексты: /tmp/lines2.json"""
import sys,json,subprocess,re,os
import numpy as np
F=sys.argv[1];OUT=sys.argv[2] if len(sys.argv)>2 else '/tmp/vx2/out';os.makedirs(OUT,exist_ok=True)
SR=44100;X=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',F,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,dtype='f4').astype('f8')
T={t['n']:t for t in json.load(open('/tmp/vx2/takes.json'))['takes']};O=[(a,float(b)) for a,b in(l.split() for l in open('/tmp/vx2/order.txt'))];L=json.load(open('/tmp/lines2.json'))
tot=sum(b for _,b in O);print('длина',round(len(X)/SR,1),'ждём',round(tot,1));assert abs(len(X)/SR-tot)<1.5
SUB={l:[q[2] for q in v]+a for (l,v),a in zip(json.load(open('/tmp/vx2/subs.json')).items(),(['Началась одна война.','Потом вторая.','Потом третья.'],['Бір соғыс басталды.','Сосын екіншісі.','Сосын үшіншісі.']))}
# точное время слов есть у первых пяти записей
FIX={'kfilm':[(.05,2.54),(3.62,7.05),(8.71,11),(11.9,13.89),(14.91,16.82),(17.89,20.12),(21.36,22.64),(24.59,28.28),(29.4,31.27),(32.94,34.45),(35.8,37.38),(38.14,42.03),(42.6,45.5),(45.94,48.19),(49.03,50.35),(51.45,54.52),(55.1,55.95),(56.72,59.16),(59.72,60.99),(62.66,65),(65.7,66.53),(67.08,67.89),(68.5,70.24),(70.9,71.98),(72.55,73.68),(74.56,76.27),(77.02,79.55),(79.98,81.95),(82.63,84.4),(85.1,87.55),(88.15,90),(91.42,92.6),(93,94.65),(94.85,96.15),(96.6,98.3)],
'dam1':[(.15,4.16),(4.4,5.88),(6.77,9.24),(10,11.96),(12.54,14.96),(15.28,17.72),(17.84,23.86),(24.3,27.44)],
'damfx':[(.24,2.36),(2.8,5.04),(5.27,5.88),(6.16,8.44),(8.62,10.52),(10.71,12.33),(12.39,13.13),(13.2,15.54),(15.7,17.37),(17.44,18.8),(18.88,21.28)],
'kdam0':[(.15,4.52),(4.88,7.24),(7.6,13.64),(13.75,17.36)],
'erl':[(.22,8.4),(8.78,13.92),(14.16,18.44),(18.54,24.01),(24.08,31.05),(31.12,41.0)],
'kerl':[(.07,8.44),(8.8,13.68),(13.9,17.72),(17.82,23.04)]}
H=441
def env(x):
    n=len(x)//H;e=10*np.log10((x[:n*H].reshape(n,H)**2).mean(1)+1e-9);return np.convolve(e,np.ones(3)/3,'same')
def sil(e,th,d):
    q=e<th;S=[];i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if (j-i)*H/SR>=d: S.append((i*H/SR,j*H/SR))
            i=j
        else: i+=1
    M=[]
    for a,b in S:   # щелчок или вдох внутри паузы паузу не делит
        if M and a-M[-1][1]<.17: M[-1]=(M[-1][0],b)
        else: M.append((a,b))
    return M
pos=0;bad=[];res={}
for name,dur in O:
    x=X[int(pos*SR):int((pos+dur)*SR)];pos+=dur;t=T[name];D=dur-2;e=env(x)
    txt=SUB[t['l']] if t['ids']==['film35'] else [L[i][t['l']][1] for i in t['ids']]
    n=len(txt);pk=np.percentile(e[:int(D*SR/H)],95);th=pk-34
    ph=[i for i in range(len(e)) if e[i]>th and i*H/SR<D+.3];a0,a1=ph[0]*H/SR,min(D+.2,(ph[-1]+1)*H/SR)
    if name in FIX:
        C=FIX[name]
        if name!='kfilm':   # край уточняем по самому тихому месту между репликами
            J=[]
            for i in range(n-1):
                p,q=int((C[i][1]-.3)*SR/H),int((C[i+1][0]+.3)*SR/H);J.append((p+int(np.argmin(e[p:q])))*H/SR)
            K=[C[0][0]]+[q for j in J for q in(j-.01,j+.01)]+[C[-1][1]];C=[(K[2*i],K[2*i+1]) for i in range(n)]
    else:
        for th in(pk-34,pk-31,pk-28,pk-25,pk-22):
            if sum(1 for s in sil(e,th,.12) if s[0]>a0+.15 and s[1]<a1-.15)>=n-1+(3 if n>30 else 0): break
        S=[s for s in sil(e,th,.12) if s[0]>a0+.15 and s[1]<a1-.15];m=len(S);ln=[len(re.sub(r'[^\w]','',q))+3 for q in txt];INF=1e9
        # речь без пауз: положение считаем во «времени речи», чтобы паузы не сбивали
        cs=[0]
        for s in S: cs.append(cs[-1]+s[1]-s[0])
        sp=(a1-a0)-cs[-1];at=[S[j][0]-a0-cs[j] for j in range(m)];acc=np.cumsum(ln)/sum(ln)*sp
        best=[[INF]*(m+1) for _ in range(n)];pr=[[0]*(m+1) for _ in range(n)];best[0]=[0]*(m+1)
        for i in range(1,n):
            for j in range(1,m+1):
                c=best[i-1][j-1]+abs(at[j-1]-acc[i-1])*1.0-min(1.2,S[j-1][1]-S[j-1][0])*8
                if c<best[i][j-1]: best[i][j]=c;pr[i][j]=j
                else: best[i][j]=best[i][j-1];pr[i][j]=pr[i][j-1]
        J=[];j=m
        for i in range(n-1,0,-1): j=pr[i][j];J.append(S[j-1]);j-=1
        J=J[::-1];E_=[a0]+[q for s in J for q in s]+[a1];C=[(E_[2*i],E_[2*i+1]) for i in range(n)]
    r=[(c[1]-c[0])/(len(re.sub(r'[^\w]','',q))+2) for c,q in zip(C,txt)];md=np.median(r)
    ids=t['ids'] if t['ids']!=['film35'] else [f'film{i}' for i in range(n)]
    for i,(q,c) in enumerate(zip(ids,C)):
        lo=C[i-1][1] if i else 0;hi=C[i+1][0] if i<n-1 else dur-.5
        a=max(lo if i==0 else (lo+c[0])/2,c[0]-.12);b=min((hi+c[1])/2 if i<n-1 else hi,c[1]+.3)
        y=x[int(a*SR):int(b*SR)].copy();f1,f2=int(.015*SR),int(.06*SR);y[:f1]*=np.linspace(0,1,f1);y[-f2:]*=np.linspace(1,0,f2)
        k=f"{t['l']}_{q}";y.astype('f4').tofile(f'{OUT}/{k}.f32');res[k]=round(len(y)/SR,2)
        if not .5<r[i]/md<2 : bad.append((name,q,round(r[i]/md,2),round(c[1]-c[0],2),txt[i][:40]))
    if os.environ.get('DBG')==name: print('  тишина:',[(round(a,2),round(b-a,2)) for a,b in sil(e,th,.12)]);print('  реплики:',[(q,round(c[0],2),round(c[1],2)) for q,c in zip(ids,C)])
    g=[round(C[i+1][0]-C[i][1],2) for i in range(n-1)];print(name,n,'паузы между:',g[:20],'темп',round(md*1000))
json.dump(res,open(OUT+'/len.json','w'));print('всего',len(res));print('подозрительно:');[print(' ',*b) for b in bad]
