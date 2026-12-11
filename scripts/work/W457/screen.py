"""Run from repository root with python3 -B. No external dependencies."""
from collections import Counter, defaultdict
from itertools import combinations
from math import lcm
from pathlib import Path
from random import Random
from time import perf_counter
import csv, json

OUT = Path('results/work/W457')
JSON = Path('data/derived/messages.json')
CSV = Path('data/derived/trigrams.csv')
ATLAS = Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
ORDER = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
DEPTHS = [2,5,9,20,24]
def dump(name, data):
    (OUT/name).write_text(json.dumps(data, separators=(',',':'))+'\n')

def clean(x):
    return all(a!=b for a,b in zip(x,x[1:]))

def load():
    raw = json.loads(JSON.read_text())['messages']
    b = {n[0].upper()+n[-1]:bytes(m['values'][1:]) for n,m in raw.items()}
    assert list(b)==ORDER and sum(map(len,b.values()))==1027
    assert all(map(clean,b.values()))
    return b

def atlas(b):
    doc=json.loads(ATLAS.read_text())
    mask={k:set() for k in b}
    for r in doc['rows']:
        for k,(i,j) in zip(r['bodies'],r['coordinates']):
            ren={}
            assert [ren.setdefault(x,len(ren)) for x in b[k][i:j]]==r['core_signature']
            mask[k].update(range(i,j))
    assert {k:len(v) for k,v in mask.items()}==doc['overlap']['unique_endpoint_coverage']
    assert [k for k in mask if not mask[k]]==['W2','W3']
    return mask

def trie(b):
    nodes=defaultdict(lambda:defaultdict(list))
    for k,s in b.items():
        for i,x in enumerate(s):
            nodes[s[:i]][x].append(k)
    forks={s:dict(v) for s,v in nodes.items() if len(v)>1}
    assert sorted(map(len,forks))==DEPTHS
    return dict(sorted(forks.items(),key=lambda z:len(z[0])))

def address(a,b):
    bad=[i for i in range(48) if a[i]!=b[i]]
    d=bad[0]
    widths=[w for w in range(1,9) if a[d+w:48]==b[d+w:48]]
    return dict(d=d,bad=bad,widths=widths,second=next((i for i in bad if i>d+8),None))

def plants():
    rng=Random(457001)
    rows=[]
    for i in range(24):
        d,w=DEPTHS[i%5],i%8+1
        a=bytearray()
        for _ in range(48):
            a.append(rng.choice([x for x in range(83) if x not in a[-1:]]))
        b=a.copy()
        for j in (d,d+10):
            for h in range(j,j+w):
                b[h]=rng.choice([x for x in range(83) if x not in b[h-1:h+2]])
            r=address(a,b)
            assert clean(b) and r['d']==d
            assert r['widths']==(list(range(w,9)) if j==d else [])
            assert (r['second'] is None)==(j==d)
            rows.append([d,w,j==d,r])
    return rows

def control(b,rng):
    out={}
    for k,s in b.items():
        t=list(s[25:])
        while True:
            rng.shuffle(t)
            if t[0]!=s[24] and clean(t):
                out[k]=s[:25]+bytes(t)
                assert Counter(out[k])==Counter(s)
                break
    return out

def windows(b,n):
    for k,s in b.items():
        for i in range(24,len(s)-n+1):
            yield k,i,s[i:i+n]

def score(b,words,mask,detail=False):
    freq=Counter(x for s in b.values() for x in s[24:])
    stats=[]
    reports=[]
    for word in words:
        n=len(word)
        scale=lcm(*range(1,n+1))
        def feature(s):
            u=set(s)
            return len(u),sum(freq[x] for x in u)*(scale//len(u))
        d,f=feature(word)
        hits=[]
        sd=sf=count=0
        counts=Counter()
        low=[0,0]
        equal=[0,0]
        for k,i,v in windows(b,n):
            x,y=feature(v)
            sd+=x
            sf+=y
            count+=1
            if v==word:
                hits.append([k,i,mask[k].isdisjoint(range(i,i+n))])
            if detail:
                counts[v]+=1
                for j,(a,c) in enumerate(((x,d),(y,f))):
                    low[j]+=a<c
                    equal[j]+=a==c
        non=len({k for k,i,m in hits if not mask[k]})
        stats.extend([len(hits),non,abs(count*d-sd),abs(count*f-sf)])
        if detail:
            reports.append(dict(word=list(word),starts=count,hits=hits,bodies=len({k for k,i,m in hits}),
                nonatlas=non,distinct=d,mean_distinct=sd/count,frequency=f/scale,
                mean_frequency=sf/scale/count,less=low,equal=equal,
                window_multiplicities=dict(Counter(counts[v] for k,i,v in windows(b,n)))))
    return stats,reports

def adjust(rows):
    ranks=[]
    for col in zip(*rows):
        c=Counter(col)
        running=0
        rank={}
        for x in sorted(c,reverse=True):
            running+=c[x]
            rank[x]=running
        ranks.append([rank[x] for x in col])
    minima=list(map(min,zip(*ranks)))
    return [[v[0],sum(m<=v[0] for m in minima)] for v in ranks]

def main():
    start=perf_counter()
    b=load()
    mask=atlas(b)
    forks=trie(b)
    words=sorted({w for s in forks for w in (s,s[:-1])},key=len)
    pairs=[]
    for u,v in combinations(b,2):
        r=address(b[u],b[v])
        assert b[u][:r['d']] in forks
        pairs.append(dict(pair=[u,v],**r))
    witness=min((p for p in pairs if p['second'] is not None),key=lambda p:p['second'],default=None)
    pos=plants()
    rows=[]
    obs,reports=score(b,words,mask,True)
    rows.append(obs)
    rng=Random(457)
    for _ in range(999):
        rows.append(score(control(b,rng),words,mask)[0])
    ranks=adjust(rows)
    for i,r in enumerate(reports):
        r['ranks']=ranks[4*i:4*i+4]
        r['supported']=len(r['word'])>=5 and r['nonatlas']>=2 and r['ranks'][1][1]<=50
    dump('scores.json',rows)
    dump('screen.json',dict(forks=[[list(w),v] for w,v in forks.items()],pairs=pairs,
         witness=witness,plants=pos,words=reports))
    print(witness,Counter(p['d'] for p in pairs),sum(bool(p['widths']) for p in pairs))
    for r in reports:print(len(r['word']),r['starts'],r['hits'],r['ranks'])
    print('seconds',perf_counter()-start)
if __name__=='__main__':
    main()
