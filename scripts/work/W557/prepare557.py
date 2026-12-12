"""Generate compact integer word lists, independent tokens, and matched controls."""
from pathlib import Path
import csv, hashlib, json, random, re, sys, unicodedata
from collections import Counter, defaultdict
from time import perf_counter
sys.path.insert(0,'scripts/work/W532')
from prepare import eyes, legal, names, lens
D=Path('generated/work_W557')
O=Path('results/work/W557')
V='AEIOUYÄÖ'
def rng(a,k):
    return random.Random(int.from_bytes(hashlib.sha256(f'W557|{a}|{k}'.encode()).digest(),'big'))
def read():
    row=next(x for x in json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text()) if x['language']=='Finnish')
    b=Path(row['path']).read_bytes()
    assert hashlib.sha256(b).hexdigest()==row['sha256']
    raw=unicodedata.normalize('NFC',b.decode('utf-8-sig')).replace('\r','')
    parts=re.split(r'^ +\w+ runo *$',raw,flags=re.M)[1:]
    parts[-1]=parts[-1].split('*** END OF')[0]
    words=[re.findall(r'[^\W\d_]+',p.upper()) for p in parts]
    check=[]
    for line in raw.splitlines():
        if line.startswith('*** END OF'): break
        if line.strip().endswith(' runo') and len(line.split())==2:
            check.append([])
        elif check:
            check[-1].extend(''.join(c if c.isalpha() else ' ' for c in line.upper()).split())
    assert len(words)==50 and words==check
    return words
def cls(w):
    return {(False,False):0,(True,True):0,(True,False):1,(False,True):2}[bool(set(w)&set('AOU')),bool(set(w)&set('ÄÖY'))]
def tags(words,classes=None):
    prev=None
    for i,w in enumerate(words):
        c=cls(w) if classes is None else classes[i]
        for x in w:
            t=(x,0 if x in V else c)
            mark=int(prev==(t,0))
            prev=(t,mark)
            yield prev
def generate():
    t=perf_counter()
    runs=read()
    chart,y=eyes()
    h=chart.index(66)
    abc=V+''.join(sorted(set(''.join(map(''.join,runs)))-set(V)))
    print(abc,h,flush=True)
    words=sum(runs,[])
    classes=list(map(cls,words))
    groups=defaultdict(list)
    i=0
    with (D/'book').open('w') as f:
        print(len(abc),h,file=f)
        for r,ws in enumerate(runs):
            print(len(ws),file=f)
            for w in ws:
                groups[r,len(w)].append(i)
                print(len(w),*(abc.index(x) for x in w),file=f)
                i+=1
    diag=dict(alphabet=abc,head=h,words=i,letters=sum(map(len,words)),counts=Counter(classes),
              strata=len(groups),movable=sum(len(ix) for ix in groups.values() if len({classes[j] for j in ix})>1))
    with (D/'tokens').open('wb') as f, (D/'plants').open('w') as p:
        for mode in [0,1]:
            seqs=[list(tags(ws,None if mode==0 else [0]*len(ws))) for ws in runs]
            ids={x:i for i,x in enumerate(sorted({x for z in seqs for x in z}))}
            diag[str(mode)]=dict(types=len(ids),marked=sum(m for z in seqs for _,m in z))
            for z in seqs:
                f.write(bytes(ids[x] for x in z))
            for k in range(1,25):
                g=rng('plant'+str(mode),k)
                r=g.randrange(50)
                n=lens[(k-1)%9]
                end=len(seqs[r])-n
                a=[0,end,g.randrange(end+1)][(k-1)%3]
                s=seqs[r][a:a+n]
                while True:
                    key=dict(zip(sorted(set(s)),g.sample(range(83),len(set(s)))))
                    q=list(map(key.get,s))
                    if legal(q,h): break
                for j in range(n-1,0,-1):
                    for b in range(j):
                        if (q[b]==q[j])!=(k%2==1): continue
                        d=q.copy()
                        d[j]=next(x for x in range(83) if x not in q) if k%2 else q[b]
                        if legal(d,h) and d!=q: break
                    else: continue
                    break
                else: raise ValueError
                print(mode,r,a,n,j,*q,*d,file=p)
    (O/'book.json').write_text(json.dumps(diag,indent=2)+'\n')
    print(diag,flush=True)
    with (D/'wire').open('w') as f:
        for k in range(1000):
            g=rng('N1',k)
            for s in y:
                z=s[:]
                if k:
                    while True:
                        g.shuffle(z)
                        if legal(z,h): break
                print(len(z),*z,file=f)
    print('wire',perf_counter()-t,flush=True)
    with (D/'classes').open('wb') as f:
        for k in range(1000):
            c=classes[:]
            if k:
                g=rng('T',k)
                for key in sorted(groups):
                    ix=groups[key]
                    v=[classes[j] for j in ix]
                    g.shuffle(v)
                    for j,x in zip(ix,v): c[j]=x
            f.write(bytes(c))
    print('all',perf_counter()-t)
if __name__=='__main__': generate()
