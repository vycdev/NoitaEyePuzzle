"""Follow-up B. Independent fair choices versus conditioning on individual counts."""
from screen import (OUT, load, control, screen, shuffle, rng, clean, certificate,
                    subset, itertools, Counter, time, json)


def sparse(bodies, labels, i):
    g = rng('sparse', i)
    while True:
        picked = g.sample([x for x in labels if x != 66], 14)
        pairs = sorted(tuple(sorted(p)) for p in zip(picked[::2],picked[1::2]))
        singles = sorted(set(labels)-set(picked))
        special = dict(pairs)
        counts = {a: g.sample([4,4,0,0,0,0],6) + g.sample([4,4,3],3) for a,b in pairs}
        packet = []
        for j, r in enumerate(bodies):
            head = [66]
            while len(head) < 24:
                x = g.choice(singles+list(special))
                if x != head[-1]:
                    head.append(x)
            fixed = [a for a in special for _ in range(counts[a][j])]
            tape = shuffle(head, fixed + g.choices(singles,k=len(r)-24-len(fixed)), g)
            for a,b in pairs:
                pos = [k for k,x in enumerate(tape) if x == a]
                for k in pos[g.randrange(2)::2]:
                    tape[k] = b
            packet.append(tape)
        if sorted(set(sum(packet,[]))) == labels:
            return pairs, packet


def balanced(packet, pairs, g):
    result = []
    for r in packet:
        s = r.copy()
        for e in pairs:
            idx = [j for j in range(24,len(r)) if r[j] in e]
            values = [r[j] for j in idx]
            g.shuffle(values)
            for j,x in zip(idx,values):
                s[j] = x
        assert clean(s) and Counter(r)==Counter(s) and r[:24]==s[:24]
        result.append(s)
    return result


def main():
    start = time.monotonic()
    edges = list(itertools.combinations(range(6),2))
    for mask in range(1<<15):
        graph = [e for j,e in enumerate(edges) if mask>>j & 1]
        assert certificate(graph)['size'] == subset(graph)
    bodies, labels = load()
    result = {}
    for kind in ['dense','sparse']:
        cases = []
        for i in range(24):
            if kind == 'dense':
                pairs, packets, _ = control(bodies, labels, i)
                packet = packets[0]
            else:
                pairs, packet = sparse(bodies, labels, i)
            compare = balanced(packet,pairs,rng('balanced',i + 24*(kind=='sparse')))
            row = dict(pairs=pairs)
            for name, p in [('alt',packet),('balanced',compare)]:
                stats, graph = screen(p,labels)
                assert set(pairs) <= set(graph['exposed'])
                row[name] = dict(retained=len(set(pairs)&set(graph['test'])),
                                 selected=len(set(pairs)&set(stats['test']['pairs'])),
                                 size=stats['test']['size'])
            cases.append(row)
        result[kind] = cases
        for arm in ['alt','balanced']:
            print(kind,arm,Counter(tuple(r[arm].values()) for r in cases))
    result['seconds'] = time.monotonic()-start
    print(result['seconds'])
    (OUT/'controls.json').write_text(json.dumps(result)+'\n')


if __name__ == '__main__':
    main()
