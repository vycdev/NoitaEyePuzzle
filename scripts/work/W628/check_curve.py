"""Independent, integer-only capacity checks from the stored tables and weights."""
from verify_flex import *
from intermediate import reduce
from bisect import bisect_left

def via_intervals(x,d):
    # Enumerate maximal independent sets of the conflict graph via the
    # complementary clique recursion, then explicitly include every subset.
    from packing import maximal
    g,p=graph(x)
    k=max(p)[0]+d.get('extra',0)
    assert set(d['bonus'])=={1} and 'cliques' not in d and len(g)==83
    cl={tuple(sorted(c)) for s in maximal(g) for n in range(len(s)+1) for c in itertools.combinations(s,n)}
    assert len(cl)==len(list(__import__('bound').schedules(g)))
    w=[{int(v):z for v,z in row.items()} for row in d['weights']]
    spans=[]
    for s,row in zip(x,w):
        spans.append(sorted((len(s)-1-s[::-1].index(v),s.index(v),v,row.get(v,0)) for v in set(s)))
    def score(c):
        value=sum(d['scale']-d['penalty'][v] for v in c)
        for span in spans:
            pin=[(a,b) for b,a,v,z in span if v in c]
            best=[0];ends=[]
            for b,a,v,z in span:
                if not z:continue
                if v in c:value+=z
                elif all(a>f or b<e for e,f in pin):
                    best.append(max(best[-1],z+best[bisect_left(ends,a)]))
                    ends.append(b)
            value+=best[-1]
        return value
    mx=max(map(score,cl))
    total=83*d['scale']-sum(d['penalty'])+sum(sum(row.values()) for row in w)
    return total-k*mx,d['scale'],mx

def check(frame,t,n):
    x=[s[t:] for s in inputs()]
    optimum=json.loads((OUT/'allocations.json').read_text())[frame+'_all']
    k=max(events(x)[1])[0]
    chi=len(optimum['clique'])
    verify(x,optimum['clique'],optimum['groups'])
    assert len(optimum['groups'])==chi
    for i in range(chi-k+1):
        if i<=n:
            stem='flex' if i==0 else f'at{i}'
            answer=json.loads((OUT/f'{frame}_{stem}.json').read_text())
            assert answer.get('extra',0)==i
            term='strong' if i==0 else f'plus{i}'
            d=reduce(json.loads((OUT/f'{frame}_{term}.json').read_text()))
            assert d.get('extra',0)==i
            a,b,c=exact_bound(x,d)
            assert via_intervals(x,d)==(a,b,c)
            print(frame,i,'bound',a,b,c,flush=True)
            lo=max(chi-k-i,-(-a//b))
        else:
            lo=chi-k-i
            # Give a changing rank the new private slot.
            v=min(int(v) for row in answer['tables'] for v in row)
            answer['fixed'][str(v)]=k+i-1
            for row in answer['tables']:row.pop(str(v),None)
            answer['extra']=i
            answer['r']-=1
        assert replay_tables(x,answer)==lo
    print(frame,'all capacities replayed')

if __name__=='__main__':
    check('body',0,3)
    check('payload',1,4)
