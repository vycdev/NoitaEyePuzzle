"""Common-prefix criterion for arbitrary deterministic reset schedules."""
from itertools import chain,combinations,product
from collections import Counter
import json
import time
import header as h


def criterion(rows,a,b,distinct=True):
    tapes = [tuple(x for x in r if x==a or x==b) for r in rows]
    witness = None
    for i,seq in enumerate(tapes):
        if seq[0]!=a or (distinct and len(seq)>1 and seq[1]!=b):
            witness = ['start',h.P[i],seq[:2]]
            break
    if not witness:
        for i,j in combinations(range(len(rows)),2):
            for k,(x,y) in enumerate(zip(tapes[i],tapes[j])):
                if x!=y:
                    witness = ['split',h.P[i],h.P[j],k,x,y]
                    break
            if witness:
                break
    # Insert labeled occurrences into the trie by their projected depth.
    trie = {}
    trie.setdefault(a,{})
    if distinct:
        trie[a][b] = {}
    support = 0
    for r in rows:
        at = trie
        support += b in r
        for sign in r:
            if sign in (a,b):
                at = at.setdefault(sign,{})
    while len(trie)==1:
        trie = next(iter(trie.values()))
    assert bool(witness)==bool(trie)
    return dict(support=support,fail=witness,longest=max(tapes,key=len) if not witness else None)


def controls():
    for i in range(128):
        g = h.rng('schedule',i)
        a,b = g.sample(range(10),2)
        word = [a,b]+g.choices([a,b],k=20)
        rows = [tuple(x for y in word[:g.randrange(3,23)] for x in (y,g.randrange(10,30))) for _ in h.P]
        assert criterion(rows,a,b)['fail'] is None
        q = list(rows)
        q[0] = q[0][:2]+(a,)+q[0][3:]
        assert criterion(q,a,b)['fail'][0]=='start'
        q[0] = rows[0][:4]+(a if word[2]==b else b,)+rows[0][5:]
        assert criterion(q,a,b)['fail'][0]=='split'


def main():
    start = time.perf_counter()
    controls()
    rows,_,_ = h.inputs()
    alphabet = sorted(set(chain.from_iterable(rows)))
    results = {}
    candidates = []
    for a in h.HEAD:
        results[a] = {b:criterion(rows,a,b) for b in alphabet if a!=b}
        good = [b for b,c in results[a].items() if c['fail'] is None]
        candidates.append([b for b in good if b not in h.HEAD and results[a][b]['support']>=3])
        print(a,good,candidates[-1],Counter(c['fail'][0] for c in results[a].values() if c['fail']))
    pairs = [(x,y) for x,y in product(*candidates) if x!=y]
    results.update(pairs=pairs,seconds=time.perf_counter()-start)
    print(pairs,results['seconds'])
    (h.OUT/'schedule.json').write_text(json.dumps(results,indent=1)+'\n')


if __name__ == '__main__':
    main()
