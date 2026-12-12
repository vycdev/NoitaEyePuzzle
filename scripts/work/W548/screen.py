"""W548. Run from repository root with python3 -B."""
import csv, json, random, re, sys, time
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from fractions import Fraction

sys.path.insert(0,'scripts')
import corpus

OUT = Path('results/work/W548')
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
TRAIN = tuple(range(5))
TEST = tuple(range(5,9))

def rng(arm, case):
    return random.Random(int.from_bytes(sha256(f'W548|{arm}|{case}'.encode()).digest(),'big'))

def load():
    src = corpus.load()
    with open('data/derived/trigrams.csv') as f:
        csvrows = iter(list(csv.DictReader(f)))
    bodies = []
    for key,n in zip(NAMES,[98,102,117,101,136,123,118,119,113]):
        k = ('east' if key[0]=='E' else 'west') + key[1]
        rec = src[k]
        tri = corpus.triangles(rec['rows'])
        assert tri == rec['trigrams'] and len(tri)==n+1
        values = []
        for i,t in enumerate(tri):
            c = next(csvrows)
            # Locate the physical strip independently from the row widths.
            j=i
            for r,(a,b) in enumerate(zip(rec['rows'][::2],rec['rows'][1::2])):
                size = (len(a)+len(b))//3
                if j<size: break
                j-=size
            h = j//2*3
            digits = [b[h+2],b[h+1],a[h+2]] if j%2 else [a[h],a[h+1],b[h]]
            s = ''.join(map(str,digits))
            assert (k,i,r,t['type'],s,int(s,5)) == (c['message'],int(c['index']),int(c['row_pair']),c['type'],c['digits_base5'],int(c['value']))
            assert digits==t['digits'] and int(s,5)==t['value']
            values.append(int(c['value']))
        assert rec['values']==values and values[1]==66
        bodies.append(values[1:])
    assert next(csvrows,None) is None
    chart = sorted(set().union(*bodies))
    assert len(chart)==83
    x = [[chart.index(v) for v in b] for b in bodies]
    atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    table=re.findall(r'^\| (P\d\d) \| (\w+) \[(\d+),(\d+)\) / (\w+) \[(\d+),(\d+)\) \|',
                     Path('notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md').read_text(),re.M)
    assert len(table)==len(atlas['rows'])==18
    fixed=[set(range(24)) for _ in x]
    for row,(pid,a,s,e,b,t,u) in zip(atlas['rows'],table):
        assert (pid,[a,b],[[int(s),int(e)],[int(t),int(u)]])==(row['id'],row['bodies'],row['coordinates'])
        for name,(lo,hi) in zip(row['bodies'],row['coordinates']):
            i=NAMES.index(name)
            segment=x[i][lo:hi]
            assert 24<=lo<hi<=len(x[i])
            names=list(dict.fromkeys(segment))
            assert [names.index(v) for v in segment]==row['core_signature']
            fixed[i].update(range(lo,hi))
    assert sum(map(len,fixed))==579
    return x,fixed

def eligible(x,fixed):
    return [sorted(set(w)-{w[j] for j in m}) for w,m in zip(x,fixed)]

def setup(x,fixed):
    return [(w,[i for i in range(len(w)) if i not in m]) for w,m in zip(x,fixed)]

def draw(plan,g):
    result=[]
    for w,free in plan:
        y=w.copy()
        p=[w[j] for j in free]
        while True:
            g.shuffle(p)
            for i,v in zip(free,p): y[i]=v
            if all(a!=b for a,b in zip(y,y[1:])): break
        result.append(y)
    return result

def plant(plan,sets,g,common):
    packet=draw(plan,g)
    if common: order=g.sample(range(83),83)
    for i,(w,names) in enumerate(zip(packet,sets)):
        if not common: order=g.sample(range(83),83)
        mapping=dict(zip(sorted(names,key=w.index),filter(set(names).__contains__,order)))
        packet[i]=[mapping.get(v,v) for v in w]
    return packet

def project(x,sets):
    proj=[]
    for w,names in zip(x,sets):
        first={v:w.index(v) for v in names}
        last={v:j for j,v in enumerate(w) if v in first}
        proj.append({(a,b):(1 if first[a]<first[b] else -1,1 if last[a]<last[b] else -1)
                     for a,b in combinations(names,2)})
    return proj

def score(proj,train=TRAIN,test=TEST,minimum=2):
    votes=Counter()
    counts=Counter()
    for i in train:
        for p,(v,_) in proj[i].items():
            votes[p]+=v
            counts[p]+=1
    forecast={p:1 if v>0 else -1 for p,v in votes.items() if v and counts[p]>=minimum}
    rows=[]
    for i in test:
        hits=[(p,forecast[p]*a,forecast[p]*b) for p,(a,b) in proj[i].items() if p in forecast]
        rows.append([len(hits),sum(a for _,a,b in hits),sum(b for _,a,b in hits)])
    return len(forecast),rows

def replay(x,fixed,train=TRAIN,test=TEST,minimum=2):
    # Build words on each two-letter subalphabet directly, without timing arrays.
    pairs={}
    for i,w in enumerate(x):
        allowed=set(v for v,n in Counter(w).items() if n>=2)
        for j in fixed[i]: allowed.discard(w[j])
        for pair in combinations(sorted(allowed),2):
            sub=[v for v in w if v in pair]
            pairs.setdefault(pair,{})[i]=(sub[0],sub[-1])
    rows=[[0,0,0] for _ in test]
    forecasts=0
    for (a,b),d in pairs.items():
        ballot=[d[i][0] for i in train if i in d]
        if len(ballot)<minimum or ballot.count(a)==ballot.count(b): continue
        forecasts+=1
        earlier=max((a,b),key=ballot.count)
        for row,i in zip(rows,test):
            if i in d:
                row[0]+=1
                row[1]+=1 if d[i][0]==earlier else -1
                row[2]+=1 if d[i][1]!=earlier else -1
    return forecasts,rows

def totals(result):
    n,f,l=map(sum,zip(*result[1]))
    return n,f,f-l

def holm(k,m):
    p,q=[(1+t)/(1+m) for t in k]
    return [min(1,max(v,2*min(p,q))) for v in (p,q)]

def run():
    start=time.monotonic()
    x,fixed=load()
    sets=[[v for v in names if w.count(v)>=2] for names,w in zip(eligible(x,fixed),x)]
    plan=setup(x,fixed)
    def evaluate(w,train=TRAIN):
        for a,b,m,names in zip(w,x,fixed,sets):
            assert all(a[t]==b[t] for t in m) and all(j!=k for j,k in zip(a,a[1:]))
            assert sorted(v for v,n in Counter(a).items() if n>=2 and v not in {a[j] for j in m})==names
        val=score(project(w,sets),train)
        assert val==replay(w,fixed,train)
        return val
    def trial(w,arm,m):
        actual=evaluate(w)
        n,f,d=totals(actual)
        hits=[0,0]
        hist=Counter()
        for j in range(m):
            y=draw(plan,rng(arm,j))
            z,a,b=totals(evaluate(y))
            hist[z,a,b]+=1
            hits[0]+=not z or a*n>=f*z
            hits[1]+=not z or b*n>=d*z
        adj=holm(hits,m)
        return dict(actual=actual,totals=[n,f,d],hits=hits,holm=adj,
                    call=n>0 and f>0 and d>0 and max(adj)<=.05,
                    hist=[[*k,v] for k,v in sorted(hist.items())])
    eye=trial(x,'eye',999)
    drops=[evaluate(x,tuple(j for j in TRAIN if j!=i)) for i in TRAIN]
    out=dict(names=sets,fixed=list(map(len,fixed)),eye=eye,drops=drops)
    print(out,flush=True)
    for arm in ['common','independent']:
        cases=[]
        for i in range(24):
            y=plant(plan,sets,rng(arm,i),arm=='common')
            # Control surrogates must preserve the renamed counts of their own wire.
            plan=setup(y,fixed)
            cases.append(trial(y,f'{arm}-{i}',199))
            plan=setup(x,fixed)
        out[arm]=cases
        print(arm,sum(c['call'] for c in cases),flush=True)
    out['seconds']=time.monotonic()-start
    (OUT/'screen.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['seconds'])

if __name__=='__main__': run()
