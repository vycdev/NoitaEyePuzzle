"""Run from repository root with python3 -B."""
import hashlib, json, random, statistics, sys, time
from pathlib import Path
from bisect import bisect_left
from itertools import combinations
from collections import Counter, defaultdict

sys.path.insert(0,'scripts/work/W536')
from screen import load, runs, NAMES
from replay import physical

OUT = Path('results/work/W624')
KEYS = 'score recurring disjoint overlap inversions deletions'.split()

def rng(arm, case):
    return random.Random(int.from_bytes(hashlib.sha256(
        f'W624|{arm}|{case}'.encode()).digest(),'big'))

def clean(m):
    return all(a!=b for a,b in zip(m,m[1:]))

def setup():
    x, mask, _ = load()
    assert physical()[:2] == (x,mask)
    assert all(map(clean,x))
    spans = list(runs(x,mask))
    assert [(p,i) for p,l,h in spans for i in range(l,h)] == [
        (p,i) for p,m in enumerate(x) for i in range(len(m)) if i not in mask[p]]
    return x,mask,spans

def sample(x,mask,arm,case):
    r = rng(arm,case)
    out = []
    for m,fixed in zip(x,mask):
        free = [i for i in range(len(m)) if i not in fixed]
        bag = [m[i] for i in free]
        y = m.copy()
        while True:
            r.shuffle(bag)
            for i,a in zip(free,bag):
                y[i] = a
            if clean(y):
                break
        out.append(y)
    return out

def visits(m):
    v = defaultdict(list)
    for i,a in enumerate(m):
        v[a].append(i)
    return {a:q for a,q in v.items() if len(q)>1}

def count(m):
    v = visits(m)
    tails = []
    d = c = n = 0
    for q in v.values():
        k = bisect_left(tails,q[-1])
        tails[k:k+1] = [q[-1]]
    for a,b in combinations(v.values(),2):
        if a[-1]<b[0]:
            d += 1
        elif a[-1]<b[-1]:
            c += 1
        else:
            n += 1
    return d+c-n,len(v),d,c,n,len(v)-len(tails)

def enumerate_ends(m):
    ends = []
    for i,a in enumerate(m):
        for j in range(i+1,len(m)):
            if a==m[j] and a not in m[:i] and a not in m[j+1:]:
                ends.append((i,j))
    d = c = n = 0
    for (i,j),(k,l) in combinations(ends,2):
        word = [m[t] for t in sorted([i,j,k,l])]
        if word[0]==word[1]:
            d += 1
        elif word[0]==word[2]:
            c += 1
        else:
            assert word[0]==word[3]
            n += 1
    dp = {}
    for i,j in sorted(ends,key=lambda e:e[1]):
        dp[i] = 1+max((s for k,s in dp.items() if k<i),default=0)
    r = len(ends)
    assert d+c+n==r*(r-1)//2
    return r*(r-1)//2-2*n,r,d,c,n,r-max(dp.values(),default=0)

def evaluate(x,spans):
    rows = []
    for p,l,h in spans:
        m = x[p][l:h]
        row = count(m)
        assert row==enumerate_ends(m)
        rows.append(row)
    return tuple(map(sum,zip(*rows))),rows

def plant(x,spans):
    out = [m.copy() for m in x]
    tries = swaps = 0
    for p,l,h in spans:
        m = out[p]
        v = visits(m[l:h])
        slots = sorted(l+q[-1] for q in v.values())
        while True:
            for i,j in combinations(slots,2):
                a,b = m[i],m[j]
                if v[a][0]<v[b][0]:
                    continue
                tries += 1
                assert tries<=10000
                if i<=l+v[b][-2]:
                    continue
                m[i],m[j] = b,a
                if clean(m):
                    swaps += 1
                    break
                m[i],m[j] = a,b
            else:
                break
        w = visits(m[l:h])
        assert {k:q[:-1] for k,q in w.items()}=={k:q[:-1] for k,q in v.items()}
        for i,j in combinations(slots,2):
            t = m.copy()
            t[i],t[j] = t[j],t[i]
            z = visits(t[l:h])
            if clean(t) and all(z[k][:-1]==q[:-1] for k,q in v.items()):
                assert count(t[l:h])[0]<=count(m[l:h])[0]
    assert all(clean(m) and Counter(m)==Counter(o) for m,o in zip(out,x))
    return out,dict(attempts=tries,swaps=swaps)

def summary(vals):
    return dict(mean=statistics.mean(vals),sd=statistics.stdev(vals),
                q=[sorted(vals)[round(t*(len(vals)-1))] for t in (0,.025,.5,.975,1)])

def main():
    start = time.perf_counter()
    x,mask,spans = setup()
    result = {}
    for arm in ['positive','negative','eye']:
        cases = []
        for i in range(1 if arm=='eye' else 24):
            y = x if arm=='eye' else sample(x,mask,arm,i)
            rec = {}
            if arm=='positive':
                rec['before'] = evaluate(y,spans)[0]
                y,rec['edit'] = plant(y,spans)
            obs,rows = evaluate(y,spans)
            null = [evaluate(sample(x,mask,f'{arm}-{i}',j),spans)
                    for j in range(999 if arm=='eye' else 199)]
            ge = sum(t[0]>=obs[0] for t,_ in null)
            rec.update(observed=obs,ge=ge,p=(1+ge)/(1+len(null)))
            if arm=='eye':
                rec['null'] = dict(zip(KEYS,map(summary,zip(*(t for t,_ in null)))))
                rec['spans'] = [[NAMES[p],l,h,row,summary([u[k][0] for _,u in null])]
                                for k,((p,l,h),row) in enumerate(zip(spans,rows))]
                rec['hist'] = Counter(t[0] for t,_ in null)
            cases.append(rec)
        result[arm] = cases
        print(arm,sum(r['p']<=.05 for r in cases),cases[0] if arm=='eye' else '',flush=True)
    result.update(columns=KEYS,seconds=time.perf_counter()-start)
    (OUT/'primary.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    main()
