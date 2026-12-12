"""Recount sliding windows and independently certify the capacity maxima."""
import time
import json
from collections import Counter
from math import ceil
from test_screen import LANG, OUT
from screen import book


def assignment(a):
    # Shortest augmenting paths for min lost seats relative to five.
    seats = [min(5,ceil(f/3)) for f,d in a]
    cost = [[5-min(f,max(s,1+int(d>0))) for s in seats] for f,d in a]
    n = len(a)
    u,v,p,prev = [[0]*(n+1) for _ in range(4)]
    for i in range(1,n+1):
        p[0] = i
        j = 0
        seen = set()
        dist = [999]*(n+1)
        while p[j]:
            seen.add(j)
            row = p[j]
            delta = 999
            for k in range(1,n+1):
                if k in seen:
                    continue
                z = cost[row-1][k-1]-u[row]-v[k]
                if z<dist[k]:
                    dist[k],prev[k] = z,j
                if dist[k]<delta:
                    delta,t = dist[k],k
            for k in range(n+1):
                if k in seen:
                    u[p[k]] += delta
                    v[k] -= delta
                else:
                    dist[k] -= delta
            j = t
        while j:
            p[j] = p[prev[j]]
            j = prev[j]
    assert sorted(p[1:])==list(range(1,n+1))
    assert -v[0]==sum(cost[p[k]-1][k-1] for k in range(1,n+1))
    return 5*n+v[0]


def optimize(a):
    dp = [0]
    for f,d in a:
        nxt = [9999]*(len(dp)+min(5,f))
        for s in range(1,1+min(f,5)):
            required = 0 if s<=1+(d>0) else max(0,ceil(((s-1)*3081+1)/98)-f)
            for i,y in enumerate(dp):
                if y+required<nxt[i+s]:
                    nxt[i+s] = y+required
        dp = nxt
    return max(i for i,v in enumerate(dp) if v<=929)


def audit(text,r):
    a,b,p = r['maxima']
    first = [None]*3
    count = [0]*3
    freq = Counter(text[:98])
    dbl = Counter(x for x,y in zip(text[:97],text[1:98]) if x==y)
    for i in range(len(text)-97):
        if i:
            freq[text[i-1]] -= 1
            freq[text[i+97]] += 1
            if text[i-1]==text[i]:
                dbl[text[i]] -= 1
            if text[i+96]==text[i+97]:
                dbl[text[i+97]] += 1
        rows = [(f,dbl[x]) for x,f in freq.items() if f]
        seats = [1+sum(f>t for t in (3,6,9,12)) for f,d in rows]
        h = sum(d>0 for f,d in rows)
        v = sum(seats)+sum(d>0 and f<4 for f,d in rows)
        assert v<=a
        if v==a and first[0] is None:
            first[0] = i
        count[0] += 1
        for j,limit,upper,fn in [(1,b,sum(seats)+min(h,seats.count(1)),assignment),
                                 (2,p,len(rows)+h+32,optimize)]:
            if upper<limit or (upper==limit and first[j] is not None):
                continue
            count[j] += 1
            z = fn(rows)
            assert z<=limit and z<=upper
            if z==limit and first[j] is None:
                first[j] = i
    assert first==r['starts'] and count[0]==r['windows']
    return count


def main():
    start = time.perf_counter()
    saved = json.loads((OUT/'capacity.json').read_text())
    out = {}
    for lang in LANG:
        counts = [audit(t,r) for t,r in zip(book(lang)[0],saved[lang])]
        out[lang] = list(map(sum,zip(*counts)))
        print(lang,out[lang],flush=True)
    out['seconds'] = time.perf_counter()-start
    (OUT/'capacity_replay.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
