"""Prespecified 48 cells, 16 comparisons, direct literal checks and word graph."""
from time import monotonic
from model834 import Packet, base, cell, compare, prepare, save, L, Counter


def main():
    start = monotonic()
    w, split = prepare(True)
    totals, detail, comparisons, literal = {}, [], [], []
    for tag, wires, perm in compare(w):
        count = Counter()
        for cid in range(48):
            c = cell(cid, perm)
            d = Packet(c, wires, perm)
            count['settings'] += 1
            lit = []
            for word in L.KEYS:
                for e in (1, -1):
                    texts = d.literal(word, e)
                    complete = [base.PANELS[i] for i,t in enumerate(texts)
                                if len(t) == len(wires[i])-c.frame]
                    count['literals'] += 1
                    count['panels'] += len(complete)
                    count['longest'] = max(count['longest'], max(map(len, texts)))
                    if tag == 'eyes' or complete:
                        lit.append([word, e, texts, complete])
            if lit:
                literal.append([tag, cid, lit])
            if d.forbidden:
                count['forbidden'] += 1
                continue
            if not d.split_ok or not d.reset:
                count['split'] += 1
                continue
            count['pass'] += 1
            tests = {}
            for word in L.KEYS:
                tests[word] = d.solve(len(word), [ord(ch) % c.A for ch in word])
                count['fixed_'+tests[word]['status']] += 1
            for length in range(2, 13):
                tests[str(length)] = d.solve(length)
                count['word_'+tests[str(length)]['status']] += 1
            tests['clock'] = d.solve(None)
            count['clock_'+tests['clock']['status']] += 1
            info = dict(cid=cid, reset=sorted(d.reset), pairs=len({key for p,t,key,z in d.raw}),
                        observations=len(d.raw), tests=tests)
            if tag == 'eyes':
                detail.append(info)
                print(cid, ' '.join(k+'='+v['status'] for k,v in tests.items()), flush=True)
            else:
                comparisons.append([tag, cid, [v['status'] for v in tests.values()]])
        totals[tag] = count
        print(tag, count, round(monotonic()-start,2), flush=True)
    save('literal', literal)
    save('main', dict(wall=monotonic()-start, split=split, totals=totals, eyes=detail,
                      order=list(tests), comparisons=comparisons))


if __name__ == '__main__':
    main()
