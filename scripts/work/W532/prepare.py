"""Run from repository root with python3 -B. Prepare K, controls and E/N1."""
import csv, hashlib, json, random, re, sys, unicodedata
from pathlib import Path
from time import perf_counter

sys.path.append('scripts')
import corpus

D=Path('generated/work_W532')
O=Path('results/work/W532')
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
lens=[97,101,116,100,135,122,117,118,112]
V='AEIOUYÄÖ'
def rng(arm,k):
    return random.Random(int.from_bytes(hashlib.sha256(f'W532|{arm}|{k}'.encode()).digest(),'big'))

def books():
    manifest=json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text())
    for row in reversed(manifest):
        lang=row['language'][:2].upper()
        data=Path(row['path']).read_bytes()
        assert hashlib.sha256(data).hexdigest()==row['sha256']
        raw=unicodedata.normalize('NFC',data.decode('utf-8-sig')).replace('\r','')
        stop='THE END' if lang=='EN' else '*** END OF'
        pat=r'^RUNE [IVXL]+\. *$' if lang=='EN' else r'^ +\w+ runo *$'
        sections=re.split(pat,raw,flags=re.M)[1:]
        sections[-1]=sections[-1].split(stop)[0]
        if lang=='EN':
            assert sections[23].strip().endswith('BOOK II')
            sections[23]=sections[23].split('BOOK II')[0]
            sections=[s.strip().split('\n',1)[1] for s in sections]
        runs=[''.join(c for c in s.upper() if c.isalpha()) for s in sections]
        # Independent line walk using stripped headings and an explicit title state.
        check=[]
        for line in raw.splitlines():
            z=line.strip()
            if not z: continue
            if (z.startswith('RUNE ') and z.endswith('.') and len(z.split())==2 and
                set(z.split()[1])<=set('IVXL.')) if lang=='EN' else (z.endswith(' runo') and len(z.split())==2):
                check.append([])
                title=lang=='EN'
            elif check:
                if z.startswith(stop): break
                if title: title=False
                elif z!='BOOK II':
                    check[-1].extend(re.findall(r'[^\W\d_]',z.upper()))
        assert len(runs)==50 and runs==list(map(''.join,check)),(lang,len(check),len(runs))
        yield lang,runs

def legal(x,head):
    return x[0]!=head and all(a!=b for a,b in zip(x,x[1:]))

def eyes():
    # Adapt W501/source.py. Independently address the triangle's top/bottom
    # characters from its ordinal rather than stepping through candidate cells.
    ms=corpus.load()
    with open('data/derived/trigrams.csv') as f: rows=list(csv.reader(f))[1:]
    out=[]
    k=0
    for name,n in zip(corpus.NAMES,lens):
        m=ms[name]
        assert corpus.triangles(m['rows'])==m['trigrams']
        seq=[]
        for r in range(0,len(m['rows']),2):
            a,b=m['rows'][r:r+2]
            for t in range((len(a)+len(b))//3):
                u=3*(t//2)
                ds=(b[u+2],b[u+1],a[u+2]) if t%2 else (a[u],a[u+1],b[u])
                s=''.join(map(str,ds))
                value=int(s,5)
                assert rows[k]==[name,str(len(seq)),str(r//2),('up','down')[t%2],s,str(value)]
                seq.append(value)
                k+=1
        assert seq==m['values']==[x['value'] for x in m['trigrams']]
        assert len(seq)==n+2 and seq[1]==66 and legal(seq[2:],66)
        out.append(seq[1:])
    assert k==len(rows)
    chart=sorted(set(sum(out,[])))
    assert len(chart)==83
    return chart,[[chart.index(x) for x in s[1:]] for s in out]

def steps(x,t):
    return t=='A' or (x in V)==(t=='V')

def witness(s,y,t,m):
    q=0
    seen={}
    for j,c in enumerate(s):
        for i in seen.setdefault(q,[]):
            if (c==s[i])!=(y[j]==y[i]): return j,i
        seen[q].append(j)
        q=(q+steps(c,t))%m
    return len(s),255

def plant(s,t,m,head,g):
    q=0
    tags=[]
    for c in s:
        tags.append((q,c))
        q=(q+steps(c,t))%m
    assert all(a!=b for a,b in zip(tags,tags[1:]))
    while True:
        maps=[g.sample(range(83),83) for _ in range(m)]
        keys=sorted(set(s))
        y=[maps[h][keys.index(c)] for h,c in tags]
        if legal(y,head): break
    assert witness(s,y,t,m)==(len(s),255)
    versions=[y]
    for same in (True,False):
        for j in reversed(range(1,len(s))):
            for i in range(j):
                if tags[i][0]!=tags[j][0] or (s[i]==s[j])!=same: continue
                z=y.copy()
                z[j]=next(k for k in range(83) if k not in y) if same else y[i]
                if legal(z,head) and witness(s,z,t,m)[0]==j: break
            else: continue
            versions.append(z)
            break
        else: raise AssertionError
    return versions

def write(f,x): print(*x,file=f)

def main():
    start=perf_counter()
    D.mkdir(parents=True,exist_ok=True)
    O.mkdir(parents=True,exist_ok=True)
    info={}
    books_k=dict(books())
    chart,targets=eyes()
    head=chart.index(66)
    info.update(chart=chart,head=head,panels=names,lengths=lens)
    controls=[]
    with (D/'input').open('w') as f,(D/'plants').open('w') as p:
        write(f,lens)
        for lang,runs in books_k.items():
            abc=sorted(set(''.join(runs)))
            assert len(abc)<=40
            info[lang]=dict(abc=''.join(abc),lengths=list(map(len,runs)),letters=sum(map(len,runs)))
            print(lang,len(abc),file=f)
            write(f,[int(c in V) for c in abc])
            for s in runs:
                print(len(s),file=f)
                write(f,[abc.index(c) for c in s])
            for t in 'VCA':
                for m in range(2,10):
                    case=len(controls)
                    g=rng('plant',case)
                    n=lens[case%9]
                    order=[(i,j) for i,r in enumerate(runs) for j in (0,len(r)-n)]
                    g.shuffle(order)
                    def ok(s): return all(a!=b or steps(a,t) for a,b in zip(s,s[1:]))
                    pick=next(((i,j) for i,j in order if ok(runs[i][j:j+n])),None)
                    if pick is None:
                        pick=next((i,j) for i,r in enumerate(runs) for j in range(len(r)-n+1) if ok(r[j:j+n]))
                    i,j=pick
                    s=runs[i][j:j+n]
                    versions=plant(s,t,m,head,g)
                    controls.append(dict(lang=lang,t=t,m=m,runo=i+1,start=j,n=n,edge=j==0 or j+n==len(runs[i]),
                                         checks=[witness(s,y,t,m) for y in versions]))
                    for y in versions:
                        write(p,[lang,t,m,n,*witness(s,y,t,m)])
                        write(p,[abc.index(c) for c in s])
                        write(p,y)
        trials=[]
        for k in range(1000):
            g=rng('N1',k)
            for x in targets:
                y=x.copy()
                if k:
                    a=0
                    while True:
                        g.shuffle(y)
                        a+=1
                        if legal(y,head): break
                    trials.append(a)
                write(f,y)
    info.update(controls=controls,shuffle_attempts=sum(trials),max_attempts=max(trials),seconds=perf_counter()-start)
    (O/'inputs.json').write_text(json.dumps(info,indent=1)+'\n')
    print({k:v for k,v in info.items() if k not in ('controls','chart')})
if __name__=='__main__': main()
