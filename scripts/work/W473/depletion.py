"""Full finite assignment reference conditional on suffixes."""
from collections import Counter, defaultdict
from itertools import chain, permutations
from time import perf_counter
import json
import header as h


def census(rows,masks,frames,external):
    alphabet = sorted(set(chain.from_iterable(rows)))
    bigrams = Counter()
    sites = defaultdict(list)
    for j,r in enumerate(rows):
        for i in range(2,len(r)):
            sites[r[i]].append((j,i))
            if i+1 < len(r):
                bigrams[r[i:i+2]] += 1
    counts = {}
    for x in alphabet:
        counts[x] = []
        for v in (sites[x],[(j,i) for j,i in sites[x] if i>=24],
                  [(j,i) for j,i in sites[x] if i>=24 and i not in masks[j]]):
            counts[x].extend([len(v),len({j for j,i in v})])
        counts[x].append(sum(i<24 for j,i in sites[x]))
        direct = []
        for q in ([r[2:] for r in rows],[r[24:] for r in rows],
                  [[r[i] for i in range(24,len(r)) if i not in m] for m,r in zip(masks,rows)]):
            direct.extend([sum(r.count(x) for r in q),sum(x in r for r in q)])
        direct.append(sum(r[2:24].count(x) for r in rows))
        assert direct == counts[x]
    samples = {}
    for a,b in permutations(alphabet,2):
        if (external and a in frames) or any(r[2]==b for r in rows):
            continue
        direct = [(j,i) for j,i in sites[a] if rows[j][i+1:i+2] == (b,)]
        assert len(direct) == bigrams[a,b]
        samples[a,b] = counts[a]+counts[b]+[len(direct)]
    n = len(samples)
    target = samples[h.HEAD]
    tables = []
    summary = []
    # Compare squared z by cross multiplication through rational numbers.
    from fractions import Fraction
    for v,col in zip(target,zip(*samples.values())):
        m = sum(col)
        d = n*sum(x*x for x in col)-m*m
        table = {x: Fraction((n*x-m)**2,d) if d else Fraction(0) for x in set(col)}
        tables.append(table)
        summary.append(dict(value=v,mean=m/n,lo=sum(x<=v for x in col),hi=sum(x>=v for x in col),
                            z=(v*n-m)/d**.5 if d else 0))
    maxima = Counter(max(t[x] for t,x in zip(tables,s)) for s in samples.values())
    for item,t,x in zip(summary,tables,target):
        item['adjusted'] = sum(w for k,w in maxima.items() if k>=t[x])
    return dict(n=n,tail=min(t['adjusted'] for t in summary),columns=summary,
                occurrences=[(h.P[j],i) for j,i in sites[h.HEAD[0]] if rows[j][i:i+2]==h.HEAD])


def main():
    start = perf_counter()
    rows,masks,frames = h.inputs()
    free = sorted(set(chain.from_iterable(rows))-set(h.HEAD))
    g = h.rng('absent',0)
    q = []
    for r in rows:
        t = list(h.HEAD)
        while len(t)<len(r):
            x = g.choice(free)
            if x!=t[-1]:
                t.append(x)
        q.append(tuple(t))
    added = [q[0][:28]+h.HEAD+q[0][30:]]+q[1:]
    out = {}
    for name,r in [('absent',q),('added',added),('eye',rows)]:
        out[name] = [census(r,masks,frames,flag) for flag in (True,False)]
        for t in out[name]:
            print(name,t['n'],t['tail'],t['occurrences'],[x['value'] for x in t['columns']])
            if name != 'eye':
                assert len(t['occurrences']) == int(name=='added')
                assert t['columns'][0]['value'] == t['columns'][7]['value'] == int(name=='added')
    out['seconds'] = perf_counter()-start
    print(out['seconds'])
    (h.OUT/'depletion.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__ == '__main__':
    main()
