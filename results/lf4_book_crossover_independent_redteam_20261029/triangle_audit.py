"""Independent, small triangle arithmetic audit; not a production finalizer."""
import collections
import importlib.util
import itertools
import json
import math
from pathlib import Path


def triangle_counts(bodies, spans):
    directed = collections.defaultdict(list)
    for h in spans:
        f = dict(h['arrows'])
        assert len(f) == len(set(f.values()))
        directed[h['i'], h['j']].append((h['start'], h['end'], h['offset'], f))
        directed[h['j'], h['i']].append((h['other_start'], h['other_end'], -h['offset'], {v: k for k, v in f.items()}))
    cycles = opportunities = agreements = conflicts = best = 0
    for a, b, c in itertools.permutations(range(len(bodies)), 3):
        for ab, bc, ca in itertools.product(directed[a, b], directed[b, c], directed[c, a]):
            lo1, hi1, d1, f = ab
            lo2, hi2, d2, g = bc
            lo3, hi3, d3, h = ca
            if d1 + d2 + d3:
                continue
            lo = max(lo1, lo2 - d1, lo3 - d1 - d2)
            hi = min(hi1, hi2 - d1, hi3 - d1 - d2)
            if lo >= hi:
                continue
            labels = set(bodies[a][lo:hi])
            outcomes = [h[g[f[x]]] == x for x in labels]
            cycles += 1
            opportunities += len(labels)
            agreements += sum(outcomes)
            conflicts += len(labels) - sum(outcomes)
            if all(outcomes):
                best = max(best, len(labels))
    return {'cycles': cycles, 'opportunities': opportunities, 'agreements': agreements,
            'conflicts': conflicts, 'best': best, 'hit_335': best >= 25 and conflicts == 0}


def paired(fi, en):
    assert len(fi) == len(en)
    a = sum(x and not y for x, y in zip(fi, en))
    b = sum(y and not x for x, y in zip(fi, en))
    both = sum(x and y for x, y in zip(fi, en))
    n = a + b
    return {'fi_only': a, 'en_only': b, 'both': both, 'neither': len(fi)-n-both,
            'discordant': n, 'p': sum(math.comb(n, k) for k in range(a, n+1)) / 2**n}


def fixture(n):
    # Nine-body, full-length arithmetic carrier, with explicit consistent span maps.
    lengths = [98,102,117,101,136,123,118,119,113]
    bodies = [[(j % n + 27*i) % 83 for j in range(length)] for i, length in enumerate(lengths)]
    spans = []
    for i, j in [(0,1),(1,2),(0,2)]:
        f = sorted({(bodies[i][k], bodies[j][k]) for k in range(n)})
        spans.append({'i':i,'j':j,'start':0,'end':n,'other_start':0,'other_end':n,
                      'offset':0,'length':n,'arrows':f})
    return bodies, spans


def run():
    refpath = Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029/counters.py')
    spec = importlib.util.spec_from_file_location('pinned_reference', refpath)
    ref = importlib.util.module_from_spec(spec); spec.loader.exec_module(ref)
    result = {}
    for n in (24, 25):
        bodies, spans = fixture(n)
        actual = triangle_counts(bodies, spans)
        expected = ref.structure_count(bodies, spans)
        assert actual['best'] == expected['triangle_agreements'] == n
        assert actual['conflicts'] == expected['triangle_failures'] == 0
        assert actual['hit_335'] == expected['hits']['triangle_agreements'] == (n == 25)
        assert actual['cycles'] == 6 and actual['opportunities'] == 6*n
        result[str(n)] = actual
    bodies, spans = fixture(25)
    broken = spans[:-1]
    assert triangle_counts(bodies, broken)['cycles'] == 0
    assert paired([True,False,True,False], [False,True,True,False]) == {'fi_only':1,'en_only':1,'both':1,'neither':1,'discordant':2,'p':.75}
    assert paired([False], [False])['p'] == 1
    for n in range(9):
        for k in range(n+1):
            exact = sum(sum(w) >= k for w in itertools.product((0,1), repeat=n)) / 2**n
            assert exact == sum(math.comb(n,j) for j in range(k,n+1))/2**n
    result['broken_cycles'] = 0
    result['tail_cases'] = 45
    result['scope'] = 'Hand-constructed span metadata; no disk finalizer, physical source, nulls, or prospective observations.'
    Path(__file__).with_name('TRIANGLE_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__ == '__main__': run()
