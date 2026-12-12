"""Run from repository root with python3 -B scripts/work/W530/screen.py."""
import csv, hashlib, json, math, random, sys, time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,'scripts')
import corpus

OUT = Path('results/work/W530')
names = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
train = tuple(range(5))
test = tuple(range(5,9))
def rng(arm,case):
    return random.Random(int.from_bytes(hashlib.sha256(f'W530|{arm}|{case}'.encode()).digest(),'big'))

def legal(x):
    return all(a!=b for a,b in zip(x,x[1:]))

def inputs():
    data=corpus.load()
    atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    layout=json.loads(Path('results/rowlayout_1824_20261126/LAYOUT.json').read_text())['messages']
    assert len(atlas['rows'])==18
    table=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            table[r['message']].append((int(r['index']),int(r['row_pair']),r['type'],r['digits_base5'],int(r['value'])))
    wires=[]; keep=[]; groups=[]; ends=[]
    for n,key,L in zip(names,corpus.NAMES,[98,102,117,101,136,123,118,119,113]):
        d=data[key]; rows=d['rows']
        assert key==('east' if n[0]=='E' else 'west')+n[1]
        assert corpus.triangles(rows)==d['trigrams']
        assert list(map(len,rows))==layout[key]['row_widths']
        wire=[]; intervals=[]
        for p,(u,v) in enumerate(zip(rows[::2],rows[1::2])):
            start=len(wire)
            for k in range(0,len(u),3):
                digits=u[k:k+2]+v[k:k+1]+v[k+1:k+3][::-1]+u[k+2:k+3]
                assert len(digits) in (3,6)
                for j in range(0,len(digits),3):
                    s=''.join(map(str,digits[j:j+3]))
                    t=(len(wire),p,'down' if j else 'up',s,int(s,5))
                    assert t==table[key][len(wire)]
                    wire.append(t[-1])
            intervals.append([max(0,start-1),len(wire)-1])
        assert intervals==[r['body_interval'] for r in layout[key]['pairs']]
        assert len(wire)==L+1==len(table[key]) and wire==d['values']
        assert wire[1]==66 and legal(wire[1:])
        wires.append(wire[1:])
        mask=set()
        for r in atlas['rows']:
            for b,(i,j) in zip(r['bodies'],r['coordinates']):
                if b==n:
                    assert 0<=i<j<=L
                    mask.update(range(i,j))
        assert len(mask)==atlas['overlap']['unique_endpoint_coverage'][n]
        q=sorted(set(range(24,L))-mask)
        keep.append(q)
        groups.append([[i for i in q if a<=i<b] for a,b in intervals])
        ends.append({i for a,b in intervals for i in (b-2,b-1) if i in q})
        assert ends[-1]=={i for i in q if i+3> L or table[key][i+1][1]!=table[key][i+3][1]}
    ranks=sorted(set().union(*wires))
    assert len(ranks)==83
    return [[ranks.index(a) for a in w] for w in wires],keep,groups,ends,ranks

X,K,G,F,R=inputs()
E=[[i for i in q if i+1 in q] for q in K]
B=[sum(1<<i for i in q) for q in K]
D=math.lcm(*(x for p in test for x in (len(F[p]),len(K[p])-len(F[p]))))
def select(x,details=False):
    edges=defaultdict(list)
    for p in train:
        for i in E[p]:
            edges[x[p][i]].append(x[p][i+1])
    order=sorted((Fraction(len(set(z)),len(z)),-len(z),a) for a,z in edges.items() if len(z)>=4)
    chosen=tuple(a for _,_,a in order[:6])
    # Independent sweep over full tapes with a two-bit validity window.
    hist=[0]*83; bits=[0]*83
    for p in train:
        prev=None
        for i,a in enumerate(x[p]):
            if not (B[p]>>i)&1:
                prev=None
                continue
            if prev is not None:
                hist[prev]+=1
                bits[prev]|=1<<a
            prev=a
    alt=sorted((Fraction(bin(bits[a]).count('1'),h),-h,a) for a,h in enumerate(hist) if h>=4)
    assert alt==order
    if details:
        return [[a,R[a],-h,len(set(edges[a])),sorted(edges[a])] for _,h,a in order]
    return chosen

def score(x,c,f):
    out=[]
    cm=sum(1<<a for a in c)
    for p in test:
        a=sum(x[p][i] in c for i in f[p])
        b=sum(x[p][i] in c for i in K[p] if i not in f[p])
        m=len(f[p]); n=len(K[p])-m
        t=a*(D//m)-b*(D//n)
        hits=sum(1<<i for i,v in enumerate(x[p]) if cm>>v&1)&B[p]
        fm=sum(1<<i for i in f[p])
        h=bin(hits&fm).count('1'); total=bin(hits).count('1')
        assert (h,total)==(a,a+b) and t==(h*(m+n)-total*m)*D//(m*n)
        out.append([a,m,b,n,t])
    return out

def shuffle(x,p,r):
    y=x.copy(); z=[x[i] for i in K[p]]
    while True:
        r.shuffle(z)
        for i,v in zip(K[p],z): y[i]=v
        if legal(y): return y

def flags(r):
    return F[:5]+[set(i for g in G[p] for i in r.sample(g,len(F[p].intersection(g)))) for p in test]

def evaluate(x,arm,case,reps=999):
    c=select(x)
    rows=score(x,c,F)
    s=sum(t[-1] for t in rows)
    pos=sum(t[-1]>0 for t in rows)
    tails=[]; miss=0; freq=Counter(); dist=[]
    for label in ('N','flags'):
        r=rng(arm+'-'+label,case)
        hist=Counter()
        for _ in range(reps):
            if label=='N':
                y=[shuffle(w,p,r) for p,w in enumerate(x)]
                chosen=select(y); f=F
                if len(chosen)<6:
                    miss+=1
                    continue
                freq.update(chosen)
            else:
                y=x; chosen=c; f=flags(r)
            hist[sum(v[-1] for v in score(y,chosen,f))]+=1
        tails.append((1+reps-sum(v for k,v in hist.items() if k<s))/(reps+1))
        dist.append(dict(sorted(hist.items())))
    call=len(c)==6 and pos>=3 and min(tails)<=.025 and max(tails)<=.05
    result=dict(selected=c,rows=rows,mean=s/(4*D),positive=pos,p=tails,undefined=miss,call=call)
    if arm=='eye':
        result.update(distributions=dist,refit_counts=freq,eligible=select(x,True))
    return result

def plant(case):
    r=rng('plant',case)
    chars=r.sample(range(83),12)
    c=chars[:6]; rest=sorted(set(range(83))-set(c))
    x=[]
    for p,w in enumerate(X):
        while True:
            y=w.copy()
            for i in K[p]: y[i]=r.choice(rest)
            if p in train:
                sites=r.sample(E[p],6)
                if any(i+1 in sites for i in sites): continue
                for j,i in enumerate(sites): y[i:i+2]=[c[j],chars[6+j]]
            else:
                k=min(6,len(F[p]))
                sites=r.sample(sorted(F[p]),k)+r.sample(sorted(set(K[p])-F[p]),6-k)
                r.shuffle(sites)
                for i,v in zip(sites,c): y[i]=v
            if legal(y): break
        x.append(y)
    z=x[:5]+[shuffle(x[p],p,rng('negative-'+names[p],case)) for p in test]
    assert all(Counter(a)==Counter(b) for a,b in zip(x,z))
    return c,x,z

if __name__=='__main__':
    start=time.monotonic()
    report=dict(scale=D,geometry={n:dict(retained=len(K[p]),edges=len(E[p]),flags=sorted(F[p]),pairs=[[len(g),len(F[p].intersection(g))] for g in G[p]]) for p,n in enumerate(names)})
    eye=report['eye']=evaluate(X,'eye',0)
    print({k:v for k,v in eye.items() if k not in ('distributions','refit_counts')},flush=True)
    report['eye_seconds']=time.monotonic()-start
    cases=[]
    for i in range(24):
        c,x,z=plant(i)
        cases.append(dict(target=c,positive=evaluate(x,'positive',i),negative=evaluate(z,'negative',i)))
    report.update(cases=cases,seconds=time.monotonic()-start)
    print([sum(t[k]['call'] for t in cases) for k in ('positive','negative')],report['seconds'])
    (OUT/'screen.json').write_text(json.dumps(report,indent=1)+'\n')
