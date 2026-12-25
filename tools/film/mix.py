# голос + музыка + титры. python3 mix.py  (голос берётся из /tmp/vo/ru.wav и kk.wav, если они есть)
import os,sys,json,subprocess,numpy as np,soundfile as sf;sys.path.insert(0,'/home/claude/ayaz3/film')
from order import AT,TOTAL
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000
L=[('A1',.7,'Меня зовут Дамир. Я пилот.','Менің атым Дамир. Мен ұшқышпын.'),
('A1',3.5,'Двенадцатого сентября у всех сразу зазвонили телефоны.','Он екінші қыркүйекте барлығының телефоны бірден шырылдады.'),
('B1',.7,'Началось с войны НАТО и России.','Бәрі НАТО мен Ресейдің соғысынан басталды.'),
('B1',4.6,'Потом Индия и Пакистан.','Сосын Үндістан мен Пәкістан.'),
('B1',6.6,'Потом Израиль и Иран.','Сосын Израиль мен Иран.'),
('B1',8.6,'Кто выстрелил первым, уже не узнать.','Алғаш кім атқанын енді ешкім білмейді.'),
('B1',10.9,'Хватило девяти дней.','Тоғыз күн жеткілікті болды.'),
('C1',.7,'Той же ночью я увёз сестру на Алтай, к горячим источникам.','Сол түні қарындасымды Алтайға, ыстық бұлақтарға апардым.'),
('C2',.9,'Сказал: заберу остальных и вернусь.','Қалғандарын алып, қайтып келемін дедім.'),
('D1',.5,'Я вернулся за соседями.','Мен көршілерім үшін қайтып келдім.'),
('D1',2.8,'А следом пришла сажа.','Ал артымнан күйе келді.'),
('D2',.5,'Она закрыла солнце, и больше никто не взлетел.','Ол күнді жауып тастады, содан кейін ешкім ұша алмады.'),
('E1',.6,'Двор у башни был моим домом.','Мұнараның жанындағы аула менің үйім еді.'),
('E1',3.4,'Подвал открыл Марат, мой сосед.','Жертөлені көршім Марат ашты.'),
('E2',1.3,'Нас набилось сорок человек.','Ішіне қырық адам сыйдық.'),
('F1',.6,'Отключили тепло, потом свет.','Алдымен жылуды өшірді, сосын жарықты.'),
('F2',.5,'Кончилась еда.','Тамақ таусылды.'),
('F2',2.7,'Солдаты держали порядок девяносто шесть дней.','Сарбаздар тоқсан алты күн тәртіп сақтады.'),
('F3',2.7,'Потом открыли ворота и ушли.','Сосын қақпаны ашып, кетіп қалды.'),
('G1',.6,'Люди топили чёрный снег и пили.','Адамдар қара қарды ерітіп ішті.'),
('G1',3.5,'Сначала жар.','Әуелі қызу.'),('G1',5.1,'Потом холод.','Сосын тоңу.'),
('G2',.9,'Потом белые глаза.','Сосын ағарған көз.'),
('G3',.4,'Они не умерли.','Олар өлген жоқ.'),('G3',2.4,'Они перестали нас узнавать.','Олар бізді танымай қалды.'),
('H1',2.6,'Мы брали лёд из-под реки.','Біз өзен астынан мұз алдық.'),
('H2',1.3,'Жгли стулья, потом книги.','Орындықтарды жақтық, сосын кітаптарды.'),
('H3',.7,'Наверх ходили вдвоём, Марат и я.','Жоғарыға Марат екеуміз шығатынбыз.'),
('H4',.5,'Из сорока осталось одиннадцать.','Қырық адамнан он бірі қалды.'),
('I1',1.0,'Каждый вечер я искал её голос.','Күн сайын кешке оның даусын іздедім.'),
('I1',5.2,'Три года рация молчала.','Рация үш жыл үнсіз болды.'),
('J1',4.0,'Сегодня она ответила.','Бүгін ол жауап берді.')]
def split(x,txt):
    """режет запись на фразы по паузам: длина фразы должна подходить к числу букв"""
    n=int(.01*SR);e=np.sqrt(np.convolve(x**2,np.ones(3*n)/(3*n),'same')[::n]);th=max(.0045,np.percentile(e,96)*.055);q=e<th;P=[];i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if j-i>=12: P.append((i*.01,j*.01))
            i=j
        else: i+=1
    if not P or P[0][0]>.02: P.insert(0,(0,.0))
    if P[-1][1]<len(x)/SR-.03: P.append((len(x)/SR,len(x)/SR))
    ch=[len(t)+3 for t in txt];rate=(P[-1][0]-P[0][1]-sum(b-a for a,b in P[1:-1])*.55)/sum(ch);m=len(P);K=len(txt);INF=1e9;C=np.full((K+1,m),INF);B=np.zeros((K+1,m),int);C[0,0]=0
    for k in range(1,K+1):
        for j in range(k,m):
            for i in range(k-1,j):
                if C[k-1,i]>=INF: continue
                d=P[j][0]-P[i][1];w=ch[k-1]*rate;c=C[k-1,i]+((d-w)/(.35+.22*w))**2-min(1.4,P[j][1]-P[j][0])*2.2*(k<K)
                if c<C[k,j]: C[k,j]=c;B[k,j]=i
    j=m-1;R=[]
    for k in range(K,0,-1): i=B[k,j];R.append((P[i][1],P[j][0]));j=i
    return R[::-1]
bed,_=sf.read('/tmp/snd/bed.wav');SUB={}
for li,l in enumerate(('ru','kk')):
    f=f'/tmp/vo/{l}.wav';txt=[r[2+li] for r in L];have=os.path.exists(f);V=np.zeros(len(bed));S=[];pe=0;seg=None
    if have:
        x,_=sf.read(f);x=x if x.ndim==1 else x.mean(1);x=x/np.percentile(np.abs(x[np.abs(x)>.01]),99)*.62;seg=split(x,txt)
    for i,(a,o,*_) in enumerate(L):
        t0=AT[a]+o;d=len(txt[i])/15+.55
        if have: b,c=seg[i];b=max(0,b-.06);c+=.14;d=c-b
        t0=max(t0,pe+.10);nx=AT[L[i+1][0]]+L[i+1][1] if i+1<len(L) else TOTAL
        if have:
            y=x[int(b*SR):int(c*SR)].copy();k=int(.02*SR);y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);y*=np.clip(.135/np.sqrt((y**2).mean()),.75,2.6);y=np.tanh(y*1.15)/1.05;p=int(t0*SR);y=y[:len(V)-p];V[p:p+len(y)]+=y
        pe=t0+d;S.append([round(t0,2),round(min(max(pe+.35,t0+1.3),max(nx,pe)-.05),2),txt[i]])
        if pe>nx+.3: print('тесно',l,i,round(pe-nx,2),txt[i][:30])
    SUB[l]=S;Y=bed.copy()
    if have:
        e=np.convolve(np.abs(V),np.ones(SR//10)/(SR//10),'same');g=np.convolve((e>.012).astype(float),np.ones(SR//4)/(SR//4),'same');g=1-.68*np.clip(g*1.6,0,1);Y=Y*g[:,None]
        v=sosfilt(butter(2,85,'high',fs=SR,output='sos'),V);v=v+.18*sosfilt(butter(2,[2500,6500],'band',fs=SR,output='sos'),v);t=np.arange(int(.5*SR))/SR;r=np.random.default_rng(1);w=np.stack([fftconvolve(v,r.standard_normal(len(t))*np.exp(-t*13)*.012)[:len(v)] for _ in(0,1)],1);Y=Y+v[:,None]*1.0+w*.5
        print(l,'пауз/фраз',len(seg),' '.join(f'{b-a:.1f}' for a,b in seg))
    Y=np.tanh(Y*1.05)*.92;sf.write(f'/tmp/snd/{l}.wav',Y,SR,subtype='PCM_16')
json.dump(SUB,open('/tmp/snd/subs.json','w'),ensure_ascii=False)
import re;p='/home/claude/ayaz3/site/js/tale.js';s=open(p).read();s=re.sub(r'export const SUBS=.*;?\n','export const SUBS='+json.dumps(SUB,ensure_ascii=False,separators=(',',':'))+';\n',s,count=1);open(p,'w').write(s)
