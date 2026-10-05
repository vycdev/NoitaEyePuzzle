import hashlib, itertools, json, random
from pathlib import Path

M = 83
OUT = Path(__file__).parent
Q = {0, *range(33, 59)}


def twosum_size(P, m):
    return len({(a+b) % m for a in P for b in P})


def twohop(edges):
    out = {}
    for u, v in edges:
        out.setdefault(u, set()).add(v)
    return {u: {w for v in out.get(u, ()) for w in out.get(v, ())}
            for u in out}


def degree_profile(edges):
    out, inc = {}, {}
    for u, v in edges:
        out.setdefault(u, set()).add(v)
        inc.setdefault(v, set()).add(u)
    vertices = set(out) | set(inc)
    return max((len(out.get(v, ())) for v in vertices), default=0), max((len(inc.get(v, ())) for v in vertices), default=0)


def check_interval_sumsets():
    rows = 0
    for k in range(1, M+1):
        bound = min(M, 2*k-1)
        for start in range(M):
            P = {(start+i) % M for i in range(k)}
            assert twosum_size(P, M) <= bound
            rows += 1
    # Check every nonempty subset of an interval for all starts and widths <= 5.
    subset_rows = 0
    for k in range(1, 6):
        bound = min(M, 2*k-1)
        for start in range(M):
            interval = [(start+i) % M for i in range(k)]
            for mask in range(1 << k):
                P = {interval[i] for i in range(k) if mask >> i & 1}
                if P:
                    assert twosum_size(P, M) <= bound
                subset_rows += 1
    return {'full_intervals': rows, 'nonempty_subsets_short_intervals': subset_rows}


def make_interval_plants():
    plants = []
    for seed, start, k, nwalks in [(2026100601, 4, 2, 5), (2026100602, 21, 3, 7),
                                    (2026100603, 70, 5, 6), (2026100604, 39, 9, 4)]:
        rng = random.Random(seed)
        P = {(start+i) % M for i in range(k)}
        coords = list(range(M)); rng.shuffle(coords)
        inv = {x: label for label, x in enumerate(coords)}
        edges = set(); paths = []
        for _ in range(nwalks):
            x = rng.randrange(M)
            row = [inv[x]]
            for _ in range(40):
                x = (x + rng.choice(sorted(P))) % M
                row.append(inv[x])
            paths.append(row)
            edges.update(zip(row, row[1:]))
        ends = twohop(edges)
        bound = min(M, 2*k-1)
        for u, ws in ends.items():
            assert len(ws) <= bound
            for w in ws:
                assert (coords[w]-coords[u]) % M in {(a+b) % M for a in P for b in P}
        # Cross-body pooling is valid because every occurrence uses the same label map.
        plants.append({'seed': seed, 'interval_start': start, 'width': k,
                       'edges': len(edges), 'max_twohop': max(map(len, ends.values()), default=0),
                       'bound': bound, 'paths': paths, 'coordinates': coords})
    return plants


def counterexamples():
    # Width 2: all in/out degrees are <=2 but the pooled two-hop neighborhood has 4 endpoints.
    graph = {(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)}
    maxout, maxin = degree_profile(graph)
    r2 = twohop(graph)[0]
    assert (maxout, maxin) == (2, 1)
    assert len(r2) == 4 > 3

    # Valid noninterval Cayley plant on Z11: Q={1,2,4} has |Q+Q|=6>2*3-1.
    m = 11; q = {1, 2, 4}
    cayley = {(x, (x+d) % m) for x in range(m) for d in q}
    r2c = twohop(cayley)
    assert len(q) == 3 and len({(a+b) % m for a in q for b in q}) == 6
    assert all((v-u) % m in q for u, v in cayley)
    assert all(len(ws) == 6 for ws in r2c.values())
    assert len(q) <= max((x-i) % m for x in q for i in range(m)) + 1 # explicit finite sanity only
    return {
        'degree_passing_width2_impossible': {'edges': sorted(graph), 'max_outdegree': maxout,
            'max_indegree': maxin, 'r2': sorted(r2), 'observed_r2': len(r2), 'bound': 3},
        'valid_noninterval_scope_counterexample': {'modulus': m, 'Q': sorted(q),
            'edges': len(cayley), 'Q_plus_Q': sorted({(a+b) % m for a in q for b in q}),
            'twohop_sizes': sorted({len(ws) for ws in r2c.values()}), 'interval_bound_for_k3': 5}
    }


def main():
    sumsets = check_interval_sumsets()
    plants = make_interval_plants()
    exceptions = counterexamples()
    result = {
        'status': 'PASS',
        'scope': 'Synthetic proof controls only; no actual input/result or corpus read.',
        'theorem': 'For shared injective x and all loop-free observed edges with differences in P subset of a cyclic interval of k residues, every exact two-edge endpoint w from u has x[w]-x[u] in P+P. Injectivity maps distinct endpoints to distinct residues, so |R2(u)|<=|P+P|<=min(m,2k-1). Optional zero in Q is irrelevant on loop-free edges. Multiplying coordinates by a nonzero scalar maps any scalar-multiple interval back to an interval and preserves injectivity.',
        'pooling_justification': 'Every occurrence of label v has the same coordinate x[v]. Thus each path u->v->w, even across separate bodies when edges are pooled, imposes the same coordinate sum. Body-specific starting states add no edge exception and no equal-plaintext assumption is used.',
        'interval_sumset_checks': sumsets,
        'positive_interval_plants': plants,
        'scope_counterexamples': exceptions,
        'limits': 'The bound needs one shared static injective map and a common Q contained in a cyclic interval. A passing bound is necessary only, not sufficient; arbitrary noninterval Q is not covered.'
    }
    (OUT/'review.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'status': result['status'], 'full_intervals': sumsets['full_intervals'],
                      'subset_checks': sumsets['nonempty_subsets_short_intervals'], 'plants': len(plants),
                      'counterexamples': 2}))

if __name__ == '__main__':
    main()
