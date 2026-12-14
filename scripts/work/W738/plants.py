"""Controls (b) and (c): full-size planted packets on the ten cell machines.
(b) letter-level selector and two tables (the W738 family), exactly as W713 selector.plants;
(c) rank-level selector and tables (passes W713's relaxation only)."""
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from random import Random

import w738lib as L
import controls  # W713, unchanged (mirror)
import frames


def make(cell, lang, seed, kind):
    b, f, u, q, lag = cell
    rng = Random(seed)
    books = controls.load()
    bases = frames.decks()
    x, pos, _ = controls.draw(books, rng, f, q, lang)
    n = max(map(len, x))
    m = 82 // q
    p = [rng.randrange(2) for _ in range(m)]
    h = [rng.randrange(q) for _ in range(2 * m)]
    k = [rng.randrange(q) for _ in range(n)]
    if kind == 'letter':
        tags = [[(k[t] + (h[m * p[r[t - lag]] + r[t - 3 + lag]] if t >= 2 else 0)) % q for t in range(len(r))]
                for r in x]
        table, y = controls.table_and_ranks(rng, x, tags, q)
        controls.roundtrip(bases[b], f, u, y, table, x)
        selector = [p[c] for c, t in table]
        return y, selector, sum(map(len, x))
    # rank-level: draw a spelling table first, then selector/tables per RANK (W713 relaxation only)
    table = [(c, t) for c in range(m) for t in range(q)]
    if q == 3:
        table.append((rng.randrange(m), rng.randrange(3)))
    rng.shuffle(table)
    P = [rng.randrange(2) for _ in range(82)]
    H = [rng.randrange(q) for _ in range(2 * 82)]
    spell = {}
    for i, pr in enumerate(table):
        spell.setdefault(pr, []).append(i)
    y = []
    for r in x:
        z = []
        for t, c in enumerate(r):
            tag = (k[t] + (H[82 * P[z[t - lag]] + z[t - 3 + lag]] if t >= 2 else 0)) % q
            z.append(rng.choice(spell[(c, tag)]))
        y.append(z)
    return y, P, sum(map(len, x))


def one(args):
    cell, lang, seed, kind = args
    b, f, u, q, lag = cell
    y, sel, nchar = make(cell, lang, seed, kind)
    out = dict(cell=L.cell_key(cell), lang=lang, seed=seed, kind=kind, chars=nchar)
    if kind == 'letter':
        out['fixed'] = L.solve(y, q, lag, audit=0, fixed=sel, cap=100000, secs=300)
        out['fixed_audit'] = L.solve(y, q, lag, audit=1, fixed=sel, cap=100000, secs=600)
        out['free'] = L.solve(y, q, lag, audit=0, cap=300000, secs=300)
    else:
        out['free'] = L.solve(y, q, lag, audit=0, cap=300000, secs=300)
    return out


def main():
    jobs = []
    seed = 738000
    for cell in L.CELLS:
        q = cell[3]
        for lang in (['EN'] if q == 3 else ['EN', 'FI']):
            for kind in ('letter', 'rank'):
                jobs.append((cell, lang, seed, kind))
                seed += 1
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 16) as ex:
        res = list(ex.map(one, jobs))
    c = Counter()
    for r in res:
        if r['kind'] == 'letter':
            c['letter_fixed_' + r['fixed']['status']] += 1
            c['letter_fixed_audit_' + r['fixed_audit']['status']] += 1
            c['letter_free_' + r['free']['status']] += 1
            c['letter_chars'] += r['chars']
            c['letter_fixed_same'] += all(r['fixed'][k] == r['fixed_audit'][k]
                                          for k in ('status', 'nodes', 'closed', 'leaves', 'digest'))
        else:
            c['rank_free_' + r['free']['status']] += 1
    print(json.dumps(c))
    json.dump(dict(counts=c, runs=res), open('plants_out.json', 'w'))


if __name__ == '__main__':
    main()
