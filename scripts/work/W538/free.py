"""Enumerate free placements and bound deterministic letter context."""
from collections import Counter, defaultdict
from itertools import combinations
import json,time
from screen import OUT,PH,tags,canon,conflict,data,NAMES,rng,prepare

def runs(words):
    # Each edge records the common suffix ending at two source positions.
    edges=[]
    for a,s in enumerate(words):
        for i,c in enumerate(s):
            for b in range(a+1):
                for j in range(i if a==b else len(words[b])):
                    k=0
                    while k<=min(i,j) and s[i-k]==words[b][j-k]:k+=1
                    if k:edges.append((k,a,i,b,j))
    return sorted(edges,reverse=True)

def groups(words):
    for d in range(max(map(len,words))+1):
        m=defaultdict(list)
        for a,w in enumerate(words):
            for i in range(len(w)-d):m[w[i:i+d+1]].append((a,i+d))
        yield [g for g in m.values() if len(g)>1]
        if all(len(g)==1 for g in m.values()):return

def minimum(edges,tests,ys):
    d=next((k for k,a,i,b,j in edges if ys[a][i]!=ys[b][j]),0)
    check=next(i for i,gs in enumerate(tests) if all(len({ys[a][j] for a,j in g})==1 for g in gs))
    assert check==d
    return d

def analyze(p,ends,order,short=False):
    words=[PH[i].replace(' ','') for i in order]
    if short:words=['SALAISUU']*2
    edges=runs(words)
    tests=list(groups(words))
    off=[w.index('SALAISUU') for w in words]
    n,m=map(len,words)
    N=len(p)
    stats=defaultdict(Counter)
    hits=Counter()
    witness={}
    if not short:
        for t in 'VI':
            x,z=[tags(PH[i],t) for i in order]
            for label,a in [('left',x),('right',z)]:
                w=[conflict(a,p[j:j+len(a)]) for j in range(N-len(a)+1)]
                hits[t+label]=w.count(None)
                witness[t+label]=w
    seen=defaultdict(list)
    for i in range(N-7):seen[tuple(p[i:i+8])].append(i)
    literal={(a-off[0],b-off[1]) for g in seen.values() for a,b in combinations(g,2)
             if 0<=a-off[0]<=b-off[1]-n and b-off[1]<=N-m}
    found=set()
    for i in range(N-m-n+1):
        for j in range(i+n,N-m+1):
            ys=(p[i:i+n],p[j:j+m])
            if not short:
                for t in 'VI':
                    if witness[t+'left'][i] is None and witness[t+'right'][j] is None:
                        a,b=[tags(PH[k],t) for k in order]
                        if conflict(a+b,ys[0]+ys[1]) is None:hits[t+'joint']+=1
            d=minimum(edges,tests,ys)
            eq=[ys[0][off[0]+k]==ys[1][off[1]+k] for k in range(8)]
            suffix=next((k for k,v in enumerate(eq[::-1]) if not v),8)
            assert d>=8-suffix
            if all(eq):found.add((i,j))
            keys=['free']+[l for l,e in ends.items() if not i and j+m==e-1]
            for l in keys:
                stats[l]['d'+str(d)]+=1
                stats[l]['equal'+str(sum(eq))]+=1
                stats[l]['suffix'+str(suffix)]+=1
                stats[l]['pairs']+=1
    assert literal==found and stats['free']['pairs']==(N-n-m+1)*(N-n-m+2)//2
    return dict(counts=stats,single_fail=witness,hits=hits,stem=sorted(found))

def main():
    start=time.perf_counter()
    h,seqs,ends=data()
    for k in range(24):
        g=rng('free',k)
        order=[k%2,1-k%2]
        x,z=[tags(PH[i],'V') for i in order]
        u=g.sample([i for i in range(83) if i!=h],80)
        a,b,c=k%4,(k//4)%3,k%3
        p=[u[70+i%2] for i in range(a)]+[u[i] for i in canon(x+z)]
        p[a+len(x):a+len(x)]=[u[72+i%2] for i in range(b)]
        p.extend(u[74+i%2] for i in range(c))
        assert prepare.legal(p,h)
        r=analyze(p,{},order)
        assert r['hits']['Vjoint'] and (a,a+len(x)+b) in r['stem']
        assert r['single_fail']['Vleft'][a] is None and r['single_fail']['Vright'][a+len(x)+b] is None
    results={}
    for o,order in [('AB',[0,1]),('BA',[1,0]),('stem',[0,1])]:
        bypanel={name:analyze(p,e if o!='stem' else {},order,o=='stem') for name,p,e in zip(NAMES,seqs,ends)}
        sums=defaultdict(Counter)
        for v in bypanel.values():
            for l,c in v['counts'].items():sums[l].update(c)
            sums['hits'].update(v['hits'])
        print(o,dict(sums))
        results[o]=dict(sums=sums,panels=bypanel)
    results['seconds']=time.perf_counter()-start
    print(results['seconds'])
    (OUT/'free.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
if __name__=='__main__':main()
