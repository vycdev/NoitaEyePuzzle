"""Follow-up A. No stochastic selection."""
from screen import (OUT, load, graphs, project, pair_witness, certificate, subset,
                    itertools, Counter, time, json)


def supports(seq):
    return len(set(seq)) == 2 and min(Counter(seq).values()) >= 2


def features(seq):
    return (sum(len(r[1:]) for r in seq), sum(len(set(r)) == 2 for r in seq),
            sum(map(supports, seq)), min(Counter(sum(seq, [])).values())
            if len(set(sum(seq, []))) == 2 else 0)


def ceiling(edges, scores):
    for threshold in sorted(set(scores.values()), reverse=True):
        at = [e for e in edges if scores[e] >= threshold]
        c = certificate(at)
        if c['size'] >= 7:
            above = [e for e in at if scores[e] > threshold]
            assert subset(at) == c['size'] and subset(above) < 7
            return dict(threshold=threshold, at=at, cert=c, higher=certificate(above))
    raise AssertionError()


def main():
    start = time.monotonic()
    bodies, labels = load()
    rows = [r[24:] for r in bodies]
    g = graphs(rows, labels)
    pairs = list(itertools.combinations(labels, 2))
    seq = {e: project(rows, *e) for e in pairs}
    data = {}
    for e, streams in seq.items():
        a, b = e
        data[e] = [(abs(r.count(a)-r.count(b)) <= 1, supports(r),
                    len(set(r)) == 2, len(r[1:])) for r in streams]
    counts = {}
    for k, indices in [('dev',range(6)), ('held',range(6,9)), ('joint',range(9))]:
        good = [e for e in pairs if all(data[e][i][0] for i in indices)]
        if k == 'dev':
            ok = set(g['eligible'])
        elif k == 'joint':
            ok = set(g['exposed'])
        else:
            ok = {e for e in pairs if sum(r[2] for r in data[e][6:]) >= 2
                  and sum(r[3] for r in data[e][6:]) >= 8}
        strict = [e for e in pairs if pair_witness([rows[i] for i in indices], *e) is None]
        assert set(strict) <= set(good)
        counts[k] = dict(balance=certificate(good), balance_supported=certificate(sorted(ok.intersection(good))),
                         order=certificate(strict), order_supported=certificate(sorted(ok.intersection(strict))),
                         support=certificate(sorted(ok)))
    splits = []
    balanced = [e for e in pairs if all(r[0] for r in data[e])]
    for h in itertools.combinations(range(9), 3):
        d = sorted(set(range(9))-set(h))
        ok = [e for e in pairs if sum(data[e][i][1] for i in d) >= 2 and
              sum(data[e][i][2] for i in h) >= 2 and sum(data[e][i][3] for i in h) >= 8]
        strict = sorted(set(ok).intersection(g['strict']))
        c = certificate(strict)
        assert subset(strict) == c['size']
        splits.append(dict(held=h, support=certificate(ok),
                           balance=certificate(sorted(set(ok).intersection(balanced))), order=c))
    frontier = {}
    for i, k in enumerate(['forecasts','together','both_twice','minor']):
        frontier[k] = ceiling(g['strict'], {e:features(seq[e])[i] for e in g['strict']})
    cuts = []
    for first in range(25):
        sliced = [r[first:] for r in bodies]
        edges = graphs(sliced, labels)['strict']
        assert edges == [e for e in pairs if pair_witness(sliced,*e) is None]
        c = certificate(edges)
        assert c['size'] == subset(edges)
        cuts.append(c)
    result = dict(counts=counts, splits=splits, frontier=frontier, cuts=cuts,
                  strict=[(e, features(seq[e])) for e in g['strict']], seconds=time.monotonic()-start)
    (OUT/'bounds.json').write_text(json.dumps(result)+'\n')
    print({k:{a:(v['edges'],v['size']) for a,v in r.items()} for k,r in counts.items()})
    for k in ('support','balance','order'):
        print(k, Counter(r[k]['size'] for r in splits))
    print({k:(r['threshold'],r['cert']['size'],r['higher']['size']) for k,r in frontier.items()})
    print([(r['edges'],r['size']) for r in cuts],result['seconds'])


if __name__ == '__main__':
    main()
