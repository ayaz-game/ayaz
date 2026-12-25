"""Оставить в старых файлах тварей только то, чего нет среди настоящих моделей"""
import gzip,json,struct,sys
KEEP=dict(l=('wolf',),h=('wolf',),x=('beast','flyer'))
for f,k in KEEP.items():
    p=f'/home/claude/ayaz3/site/w/cr_{f}.bin';z=gzip.decompress(open(p,'rb').read());n=struct.unpack('<I',z[:4])[0];J=json.loads(z[4:4+n]);o=4+n;H=[];B=[]
    for d in J:
        s=sum(a[1]*a[2] for a in d['A'])*d['n']+d['t']*d['w']
        if d['k'].startswith(k): H.append(d);B.append(z[o:o+s])
        o+=s
    assert o==len(z),(o,len(z));j=json.dumps(H,separators=(',',':')).encode();q=gzip.compress(struct.pack('<I',len(j))+j+b''.join(B),9,mtime=0);open(p,'wb').write(q);print(f,len(q),[d['k'] for d in H])
