"""Multiplicity-only certificate. No source labeling of Eye signs."""
import itertools
import json
import time
from functools import lru_cache
from collections import Counter
from test_screen import LANG, OUT, eye, c


def matching(w):
    f = Counter(w)
    edges = {}
    prev,best = 0,0
    for a,b in zip(w,w[1:]):
        assert a!=b
        reward = max(0,4-f[a]-f[b])
        if reward:
            edges.setdefault(a,{})[b] = reward
            edges.setdefault(b,{})[a] = reward
        prev,best = best,max(best,prev+reward)
    # Exact weighted matching by connected components and vertex deletion.
    @lru_cache(None)
    def optimum(left):
        if not left:
            return 0
        x = min(left,key=lambda x:len(edges[x].keys() & left))
        rem = left-{x}
        return max([optimum(rem)]+[v+optimum(rem-{y}) for y,v in edges[x].items() if y in rem])
    unseen = set(edges)
    total = 0
    while unseen:
        stack = [unseen.pop()]
        component = set(stack)
        while stack:
            for y in edges[stack.pop()]:
                if y in unseen:
                    unseen.remove(y)
                    component.add(y)
                    stack.append(y)
        total += optimum(frozenset(component))
    return total,best


def by_runs(w):
    # Cover all even singleton runs internally. An odd run needs
    # one endpoint neighboring a twice-used symbol for full coverage.
    counts = [w.count(x) for x in w]
    adj = []
    even = 0
    i = 0
    while i<len(w):
        if counts[i]!=1:
            i += 1
            continue
        j = i+1
        while j<len(w) and counts[j]==1:
            j += 1
        even += (j-i)//2*2
        if (j-i)%2:
            adj.append({w[k] for k in (i-1,j) if 0<=k<len(w) and counts[k]==2})
        i = j
    owner = {}
    def augment(j,seen):
        for v in adj[j]:
            if v in seen:
                continue
            seen.add(v)
            if v not in owner or augment(owner[v],seen):
                owner[v] = j
                return True
        return False
    for j in range(len(adj)):
        augment(j,set())
    return even+len(owner),even,len(adj)


def certify(w):
    reward,position = matching(w)
    exact,even,odd = by_runs(w)
    assert exact==reward<=position<=even+odd
    d,n = len(set(w)),len(w)
    return dict(distinct=d,n=n,singletons=even+odd,internal=even,position=position,
                weight=exact,min_letters=(3*d-n-exact+1)//2)


def tiny():
    counts = Counter()
    # Enumerate equality patterns without neighbors equal.
    def visit(w):
        if w:
            certify(w)
            counts['patterns'] += 1
        if len(w)<9:
            for x in range(max(w,default=-1)+2):
                if not w or x!=w[-1]:
                    visit(w+[x])
    visit([])
    # Every ternary source through length 7, every no-double local emission.
    for n in range(1,8):
        for w in itertools.product(range(3),repeat=n):
            f = Counter(w)
            b = {x:max(1+int(any(a==b==x for a,b in zip(w,w[1:]))),(v+2)//3)
                 for x,v in f.items()}
            bonus = sum(4-f[x] for x in b if b[x]==2 and f[x]<=3)
            for y in itertools.product(*(range(5*x,5*x+b[x]) for x in w)):
                if any(a==b for a,b in zip(y,y[1:])):
                    continue
                q = certify(y)
                assert q['min_letters']<=len(f) and q['weight']>=bonus
                counts['draws'] += 1
                counts['tight'] += q['min_letters']==len(f)
    return counts


def controls(lang,arm):
    texts,par = c.parameters(lang)
    kept = stats = 0
    min_slack = 1027
    for i in range(10000):
        r = c.rng(f'{lang}-20261203552-W552-rare-{arm}',i)
        words,banks = c.design(r,texts[14:],'scaled',par)
        if arm=='apportioned':
            f = Counter(''.join(words))
            banks = [c.apportion(w,f,sum(b.values())) for w,b in zip(words,banks)]
        wires = [c.emit(r,w,b) for w,b in zip(words,banks)]
        if len(set(b''.join(wires)))!=83:
            continue
        for w,y in zip(words,wires):
            q = certify(y)
            extra = sum(4-k for x,k in Counter(w).items() if k<=3 and x+x in w)
            assert q['weight']>=extra and q['min_letters']<=len(set(w))
            min_slack = min(min_slack,len(set(w))-q['min_letters'])
            stats += extra
        kept += 1
        if kept==256:
            return dict(proposals=i+1,cases=kept,bonus=stats,min_slack=min_slack)
    raise RuntimeError('control cap')


def main():
    before = time.perf_counter()
    out = dict(tiny=tiny())
    print(out,flush=True)
    for lang in LANG:
        for arm in ['scaled','apportioned']:
            out[lang+'-'+arm] = controls(lang,arm)
    out['E'] = list(map(certify,eye()))
    print(out['E'])
    out['seconds'] = time.perf_counter()-before
    (OUT/'rare.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
