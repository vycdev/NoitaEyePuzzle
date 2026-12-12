"""Supply the missing literal forks, while leaving all allocation laws alone."""
import hashlib
import json
import time
from collections import Counter
from test_screen import Check, LANG, L, ARMS, OUT, D, c, forks, layers

PARENT = [None]+[max(range(j),key=lambda i:D[i,j]) for j in range(1,9)]
DEPTH = [0]+[D[i,j] for j,i in enumerate(PARENT) if j]
CHILDREN = {(i,k):[j for j in range(i+1,9) if D[i,j]>k] for i in range(9) for k in range(24)}


def coupled(r,words,banks):
    ids = []
    wires = []
    for i,w in enumerate(words):
        d = DEPTH[i]
        p = PARENT[i]
        signs = ids[p][:d] if d else []
        names = {sign:wires[p][k] for k,sign in enumerate(signs)}
        if not i:
            # First rank is random. The name is pinned in the loop.
            names = {}
        free = [x for x in range(83) if x!=66 and x not in names.values()]
        r.shuffle(free)
        for k in range(d,len(w)):
            x = w[k]
            limit = banks[i][x]
            if k<24:
                for j in CHILDREN[i,k]:
                    limit = min(limit,banks[j][x])
            avoid = signs[-1][1] if signs and signs[-1][0]==x else -1
            rank = r.randrange(limit-int(avoid>=0))
            if 0<=avoid<=rank:
                rank += 1
            sign = (x,rank)
            if sign not in names:
                names[sign] = free.pop() if k else 66
            signs.append(sign)
        ids.append(signs)
        wires.append(bytes(names[s] for s in signs))
    return wires


def verify(wires,words,banks):
    for w,b,y in zip(words,banks,wires):
        assert len(w)==len(y) and y[0]==66 and all(a!=b for a,b in zip(y,y[1:]))
        values = {}
        for x,v in zip(w,y):
            assert values.setdefault(v,x)==x
        assert all(m<=b[x] for x,m in Counter(values.values()).items())
    # Exact ordinal of first inequality, independent of parent selection.
    depths = {(i,j):next((k for k,(a,b) in enumerate(zip(wires[i],wires[j])) if a!=b),None)
              for i,j in D}
    return depths==D


def run(lang,arm):
    tag = f'{lang}-20261203552-W552-literal-{arm}'
    texts,par = c.parameters(lang)
    h = hashlib.sha256()
    ck = Check(lang)
    outcomes = []
    distinct = []
    bad = 0
    for i in range(10000):
        r = c.rng(tag,i)
        words,banks = c.design(r,texts[14:],'scaled' if arm=='apportioned' else arm,par)
        if arm=='apportioned':
            f = Counter(''.join(words))
            banks = [c.apportion(w,f,sum(b.values())) for w,b in zip(words,banks)]
        wires = coupled(r,words,banks)
        blob = b''.join(wires)
        h.update(blob)
        exact = verify(wires,words,banks)
        assert exact==(forks(wires)==36)
        if not exact:
            bad += 1
            continue
        if len(set(blob))!=83:
            continue
        rows = list(map(c.bins,wires))
        score = ck.score(rows,list(map(layers,wires)),c.features(wires)[0])
        outcomes.append(score['call'])
        distinct.append(sum(map(sum,rows)))
        if len(outcomes)==1024:
            print(tag,i+1,sum(outcomes),max(distinct),flush=True)
            return dict(attempts=i+1,calls=sum(outcomes),max_distinct=max(distinct),
                        fork_rejections=bad,coverage_rejections=i+1-bad-1024,
                        sha256=h.hexdigest(),max_error=ck.err)
    raise RuntimeError('attempt cap')


def main():
    before = time.perf_counter()
    out = {l+'-'+a:run(l,a) for l in LANG for a in ARMS}
    out['seconds'] = time.perf_counter()-before
    (OUT/'literal.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
