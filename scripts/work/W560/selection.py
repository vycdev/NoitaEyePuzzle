"""Inject in realistic per-panel multisets. Full selection across all word orders."""
import itertools as it
import json
from time import monotonic
from collections import Counter
from screen import OUT, data, rng, WORDS, forms, spans, legal, menu, mismatch, code


def inject(b,g,case):
    ps,e,d,ws,ss = g
    r = rng('selection',case)
    common = sorted(set.intersection(*(set(b[p][1:]) for p in ps))-{66})
    assert len(common)>=len(set(''.join(ws)))
    chart = dict(zip(sorted(set(''.join(ws))),r.sample(common,len(set(''.join(ws))))))
    # The repeated E in PLEASE needs two copies.
    while b[ps[0]][1:].count(chart['E'])<2:
        chart = dict(zip(sorted(set(''.join(ws))),r.sample(common,len(set(''.join(ws))))))
    packet = []
    for p,a in enumerate(b):
        rest = list(a[1:])
        if p in ps:
            j = ps.index(p)
            fixed = [chart[c] for c in ws[j]]
            for v in fixed:
                rest.remove(v)
            cut = ss[j]-1
        else:
            fixed,cut = [],0
        while True:
            r.shuffle(rest)
            new = [66]+rest[:cut]+fixed+rest[cut:]
            if legal(new):
                break
        assert Counter(new)==Counter(a)
        packet.append(tuple(new))
    p = ps[-1]
    end = ss[-1]+3
    for i,c in enumerate(packet[p]):
        if not i or c in chart.values() or ss[-1]<=i<=end:
            continue
        row = list(packet[p])
        row[i],row[end] = row[end],row[i]
        if legal(row):
            bad = packet.copy()
            bad[p] = tuple(row)
            return packet,bad
    raise AssertionError('no legal corruption')


def full_scan(b,patterns):
    hits = []
    checked = 0
    for ps,e,d in it.product(spans(),('start','end'),range(13)):
        # Skip exactly those permutations putting PLEASE over unequal E positions.
        a = [b[p][1+d:7+d] if e=='start' else b[p][len(b[p])-6-d:len(b[p])-d] for p in ps]
        for j,x in enumerate(a):
            if x[2]!=x[5]:
                continue
            for ws,expected in patterns[j]:
                y = sum((row[:len(w)] if e=='start' else row[-len(w):]
                         for row,w in zip(a,ws)),())
                checked+=1
                if code(y)==expected:
                    assert not mismatch(''.join(ws),y)
                    hits.append((ps,e,d,ws))
    return hits,checked


def main():
    start = monotonic()
    gs = list(menu())
    b = data()
    patterns = [[] for _ in range(6)]
    for order in it.permutations(WORDS):
        for ws in forms(order):
            patterns[ws.index('PLEASE')].append((ws,code(''.join(ws))))
    assert all(len(a)==240 for a in patterns)
    result = []
    for case in range(24):
        k = (case%16)*52+26*((case//2)%2)+24*((case//4)%2)+case%2
        g = gs[k]
        entry = dict(index=k)
        for tag,packet in zip(('plant','error'),inject(b,g,case)):
            hits,n = full_scan(packet,patterns)
            assert (g[:4] in hits)==(tag=='plant')
            entry[tag] = dict(hits=hits,after_E=n)
        result.append(entry)
    print(Counter((len(r['plant']['hits']),len(r['error']['hits'])) for r in result))
    print(sum(r[t]['after_E'] for r in result for t in ('plant','error')))
    elapsed = monotonic()-start
    print(elapsed)
    (OUT/'selection.json').write_text(json.dumps(dict(cases=result,elapsed=elapsed),indent=2)+'\n')


if __name__=='__main__':
    main()
