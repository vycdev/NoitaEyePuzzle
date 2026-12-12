"""Condition the arbitrary-insertion comparison, retaining the whole menu."""
import json
from time import perf_counter
from subprocess import Popen,PIPE
from itertools import permutations
from collections import Counter
from scan import ROOT,OUT,PANELS,rng,text,WORDS,MODES,code,tokens,legal
from replay import raw,spelling,pairset
from skip import eligible,blocks


def masks(y):
    atlas = json.loads((ROOT/'results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    out = [set() for _ in y]
    assert len(atlas['rows'])==18
    for row in atlas['rows']:
        for panel,(i,k) in zip(row['bodies'],row['coordinates']):
            j = PANELS.index(panel)
            assert i>=24 and list(code(y[j][i:k]))==row['core_signature']
            out[j].update(range(i,k))
    assert dict(zip(PANELS,map(len,out)))==atlas['overlap']['unique_endpoint_coverage']
    return out


def draw(y,atlas,gen,keep):
    out = []
    for j,x in enumerate(y):
        indices = [i for i in range(24,len(x)) if not keep or i not in atlas[j]]
        bag = [x[i] for i in indices]
        z = bytearray(x)
        while True:
            gen.shuffle(bag)
            for i,v in zip(indices,bag):
                z[i] = v
            if legal(z):
                break
        assert Counter(z)==Counter(x) and z[:24]==x[:24]
        if keep:
            assert all(z[i]==x[i] for i in atlas[j])
        out.append(bytes(z))
    return out


def spectrum(words):
    return [sorted(Counter(tokens(words,*k)).values()) for k in MODES]


def witness(y,atlas,j,flush):
    t = spelling(WORDS,1,0)
    x = y[j][1:]
    slots = eligible(t)
    bounds = []
    best = None
    forced = []
    for seq in blocks(t,x):
        forced.append(set(q+1 for q in seq))
        pinned = dict(zip(slots,seq))
        bound = max((b-a-1)//(k-i) for a,b,i,k in zip(seq,seq[1:],slots,slots[1:]))
        bounds.append(bound)
        if flush:
            if j==5:
                pinned[21] = len(x)-1
            elif pinned[0]!=0:
                continue
        def extend(i,z):
            if i==len(t):
                return z
            lo = z[-1]+1 if z else 0
            hi = min([len(x)-len(t)+i]+[v-k+i for k,v in pinned.items() if k>=i])
            for q in [pinned[i]] if i in pinned else range(lo,hi+1):
                if q<lo or q>hi or (z and q-z[-1]>36):
                    continue
                if all((t[k]==t[i])==(x[v]==x[q]) for k,v in enumerate(z)):
                    ans = extend(i+1,z+[q])
                    if ans:
                        return ans
        candidate = extend(0,[])
        if candidate:
            score = candidate[-1]-candidate[0]+1-len(t)
            if best is None or score<best[0]:
                best = (score,[q+1 for q in candidate])
    cost,idx = best
    assert pairset(t)==pairset([y[j][i] for i in idx])
    required = sorted(set.intersection(*forced))
    return dict(cost=cost,positions=idx,bound=min(bounds),forced=required,
                forced_open=[q for q in required if q<24],
                forced_atlas=[q for q in required if q in atlas[j]])


def main():
    start = perf_counter()
    y = raw()
    mask = masks(y)
    witnesses = [[witness(y,mask,j,f) for j in (5,6)] for f in (False,True)]
    assert [sum(z['cost'] for z in row) for row in witnesses]==[128,155]
    assert max(z['bound'] for z in witnesses[0])==35
    print(witnesses,flush=True)
    proc = Popen([str(ROOT/'generated/work_W577/subseq')],stdin=PIPE,stdout=PIPE,text=True)
    def rate(z,w):
        lines = [code(tokens(w,*k)) for k in MODES]+[v[1:] for v in z]
        print(9,200,*[v for line in lines for v in (len(line),*line)],file=proc.stdin,flush=True)
        return tuple(map(int,proc.stdout.readline().split()))
    assert rate(y,WORDS)==(10000,128,155)
    orders = [(' '.join(w),rate(y,w)) for w in permutations(WORDS)]
    result = dict(witnesses=witnesses,orders=orders)
    spec = spectrum(WORDS)
    for arm in ('N','open24','matched'):
        dist = Counter()
        trials = 0
        for r in range(999):
            gen = rng(arm,r)
            if arm=='matched':
                while True:
                    trials += 1
                    w = text(gen)
                    if spectrum(w)==spec:
                        break
                score = rate(y,w)
            else:
                score = rate(draw(y,mask,gen,arm=='N'),WORDS)
            dist[score] += 1
        counts = [sum(v for k,v in dist.items() if test(k)) for test in
                  (lambda k:min(k)<10000,lambda k:min(k)<=128,lambda k:k[2]<10000)]
        print(arm,counts,trials,perf_counter()-start,flush=True)
        result[arm] = dict(tails=counts,text_proposals=trials,hist=sorted([*k,v] for k,v in dist.items()))
    proc.stdin.close()
    assert proc.wait()==0
    result['seconds'] = perf_counter()-start
    (OUT/'robust.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':
    main()
