"""Reconstruct packets and compare two-step path collisions to W589 Gram scores."""
import csv, hashlib, random, json, time, math
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
from statistics import mean
OUT=Path('results/work/W589')
K=range(83)

def recover():
    names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
    raw=[[] for _ in names]
    with open('data/derived/trigrams.csv') as fh:
        for t in csv.DictReader(fh):
            if int(t['index']):
                raw[names.index(t['message'][0].upper()+t['message'][-1])].append(int(t['digits_base5'],5))
    v=sorted(set(sum(raw,[])))
    x=[[v.index(a) for a in m] for m in raw]
    mask=[set(range(24,len(m))) for m in x]
    atlas=json.load(open('results/eye_passage_context_atlas_20261029/ATLAS.json'))
    for t in atlas['rows']:
        for name,(i,j) in zip(t['bodies'],t['coordinates']):
            mask[names.index(name)].difference_update(range(i,j))
    return x,list(map(sorted,mask))

def randomizer(arm,i):
    return random.Random(int(hashlib.sha256(('W589|%s|%d'%(arm,i)).encode()).hexdigest(),16))

def shuffle(x,f,r):
    z=[]
    for panel,idx in zip(x,f):
        a=panel.copy()
        while True:
            vals=[a[i] for i in idx]
            r.shuffle(vals)
            for i,t in zip(idx,vals): a[i]=t
            if all(a[j]!=a[j-1] for j in range(1,len(a))): break
        z.append(a)
    return z

def replay_swaps(y,f,records,n=16):
    occupied=set()
    keys=set()
    for key,swaps in records:
        p,a,b,s=key
        assert len(set(key))==4 and a<b and tuple(key) not in keys
        keys.add(tuple(key))
        for t,(k,i,j) in enumerate(swaps):
            m=y[k]
            assert k%2==t//2
            h=i+(-1 if k%2==0 else 1)
            assert all(l in f[k] and (k,l) not in occupied for l in [h,i,j])
            occupied.update([(k,h),(k,i)])
            m[i],m[j]=m[j],m[i]
            assert all(a!=b for a,b in zip(m,m[1:]))
            assert m[h]==(s if k%2 else p)
        assert [y[k][i] for k,i,j in swaps][:2]==[y[k][i] for k,i,j in swaps][2:]
        assert sorted(y[k][i] for k,i,j in swaps[:2])==[a,b]
    assert len(keys)==n

def digraphs(y,f):
    g=[[[set() for _ in K] for _ in range(2)] for _ in range(2)]
    for k,(m,idx) in enumerate(zip(y,f)):
        out,inc=g[k%2]
        for i,j in zip(idx,idx[1:]):
            if j==i+1:
                out[m[i]].add(m[j])
                inc[m[j]].add(m[i])
    return g

def paths(g,h=K):
    # For paths odd->even (or reverse), choose two middle vertices
    # sharing the same start and end. Outer names are immaterial.
    result=[]
    for d in [0,1]:
        n=0
        for fan in g[0][d]:
            if len(fan)<2: continue
            ends={}
            for middle in fan:
                for endpoint in g[1][d][h[middle]]:
                    n+=ends.get(endpoint,0)
                    ends[endpoint]=ends.get(endpoint,0)+1
        result.append(n)
    return result

def groupings(x,f):
    counts=[Counter(x[k][i] for k in range(s,9,2) for i in f[k]) for s in (0,1)]
    p,q=defaultdict(list),defaultdict(list)
    for i in K:
        if i==66: continue
        n=counts[0][i]+counts[1][i]
        b=sum(n>=j for j in [1,4,7])
        p[b].append(i)
        q[b,counts[1][i]].append(i)
    return [[g[k] for k in sorted(g)] for g in [p,q]],counts

def mapping(groups,r):
    h=list(K)
    for g in groups:
        a=g.copy()
        r.shuffle(a)
        for i,j in zip(g,a): h[i]=j
    return h

def expectation(groups,weights):
    # For each type of unordered pair, multiply totals and divide by orbit size.
    labels={a:j for j,g in enumerate(groups+[[66]]) for a in g}
    left,right,n=Counter(),Counter(),Counter()
    for a,b in combinations(K,2):
        t=tuple(sorted((labels[a],labels[b])))
        x,y=weights(a,b)
        left[t]+=x
        right[t]+=y
        n[t]+=1
    return sum(left[t]*right[t]/n[t] for t in n)

def expected(g,groups):
    return sum(expectation(groups,lambda a,b:(len(l[a]&l[b]),len(r[a]&r[b])))
               for l,r in zip(g[0],reversed(g[1])))

def main():
    start=time.monotonic()
    x,f=recover()
    (P,Q),counts=groupings(x,f)
    cases=json.load(open(OUT/'controls.json'))
    eye=json.load(open(OUT/'eye.json'))
    assert P==eye['bins']==cases['bins']
    def weights(a,b): return [c[a]*c[b] for c in counts]
    original=sum(math.prod(weights(a,b)) for a,b in combinations(K,2))
    assert expectation(Q,weights)==original
    report=dict(opportunity=[original,expectation(P,weights)],Q=Q)
    for arm in ['negative','positive','eye']:
        rows=[]
        for i,d in enumerate([eye] if arm=='eye' else cases[arm+'_cases']):
            y=x if arm=='eye' else shuffle(x,f,randomizer(arm,i))
            if arm=='positive': replay_swaps(y,f,d['records'])
            g=digraphs(y,f)
            assert paths(g)==d['obs']
            obs=sum(d['obs'])
            B=len(d['null'])
            q=[]
            for j,(n,p) in enumerate(d['null']):
                def stream(s): return randomizer(arm+'-'+s,B*i+j)
                assert paths(digraphs(shuffle(y,f,stream('N')),f))==n
                assert paths(g,mapping(P,stream('P')))==p
                q.append(sum(paths(g,mapping(Q,stream('Q')))))
            tails=[(1+sum(sum(z[k])>=obs for z in d['null']))/(B+1) for k in (0,1)]
            assert tails==d['p']
            assert d['call']==(max(tails)<=.05 and min(tails)<=.025)
            tail=(1+sum(t>=obs for t in q))/(B+1)
            rows.append(dict(obs=obs,exact=[expected(g,G) for G in [P,Q]],
                    means=[mean(sum(z[k]) for z in d['null']) for k in (0,1)]+[mean(q)],
                    p=tails+[tail],NQ=max(tail,tails[0])<=.05 and min(tail,tails[0])<=.025,
                    q=q))
        report[arm]=rows
        print(arm,sum(t['NQ'] for t in rows),[mean(v) for v in zip(*(t['exact'] for t in rows))],
              [mean(v) for v in zip(*(t['means'] for t in rows))],flush=True)
    report['seconds']=time.monotonic()-start
    print(report['opportunity'],report['seconds'])
    (OUT/'replay.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
if __name__=='__main__': main()
