"""Control (b): full-size EN27 planted packets under the W762 rule (letter-level selector, two tables, spare
twin, clock k[t] = d[t] + w[t mod m_true] from a matched continuation), physical round trip through the machine.
Positive: true clock at the true period (period columns) and the true literal word -> must not be excluded.
Negative (power): other digit function at the true period; a period not divisible by m_true -> expected excluded.
Every excluded run's certificates are replayed independently."""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from random import Random

import w762lib as W
import checkcert

sys.path.insert(0, str(W.REPO / 'scripts' / 'work' / 'W713'))
import controls  # noqa: E402  W713, unchanged
import frames  # noqa: E402

WRONG_PERIOD = {1: None, 2: 3, 3: 5, 4: 5, 5: 7, 7: 6, 9: 10, 12: 11, 24: 25, 60: 61}


def verify_witness(ev, d, wit, mode, m, word=None):
    """Independent replay: one word value per residue (or the literal word), and an explicit grouping."""
    L, T, H0, H1 = wit['L'], wit['T'], wit['H0'], wit['H1']
    seen = {}
    for t, a, s, o in ev:
        v = (T[a] - (H1 if L[s] else H0)[o] - d[t]) % 3
        if mode == 0:
            assert v == word[t % m] % 3
        else:
            assert seen.setdefault(t % m, v) == v
    used = sorted({x for e in ev for x in (e[1], e[2], e[3])})
    cls = {}
    for r in used:
        cls.setdefault((L[r], H0[r], H1[r]), [[], [], []])[T[r]].append(r)
    free = 82 - len(used)
    base, save = 0, 0
    for b in cls.values():
        c = sorted(map(len, b), reverse=True)
        base += 3 * c[0] - sum(c)
        if c[0] > c[1] and c[0] >= 2:
            save = 3      # this class can hold the quartet: (n+1, n, n) with n >= 1
    need = base + 1 - save
    assert free >= need, (free, need)
    return dict(classes=len(cls), wildcards=free, fill_needed=need)


def make(cellidx, m_true, seed):
    deck, frame, j = W.CELLS[cellidx]
    stopname, stop = W.STOPS[deck][seed % len(W.STOPS[deck])]
    fn = W.FNS[seed % 2]
    rng = Random(seed)
    books = controls.load()
    bases = frames.decks()
    x, pos, _ = controls.draw(books, rng, frame, 3, 'EN')
    n = max(map(len, x))
    nl = 27
    p = [rng.randrange(2) for _ in range(nl)]
    h = [rng.randrange(3) for _ in range(2 * nl)]
    w = [rng.randrange(3) for _ in range(m_true)]
    d = W.stream(stop, fn, n)
    k = [(d[t] + w[t % m_true]) % 3 for t in range(n)]
    tags = [[(k[t] + (h[nl * p[r[t - j]] + r[t - 3 + j]] if t >= 2 else 0)) % 3 for t in range(len(r))] for r in x]
    table, y = controls.table_and_ranks(rng, x, tags, 3)
    controls.roundtrip(bases[deck], frame, 1, y, table, x)
    return y, dict(deck=deck, frame=frame, j=j, stop=stopname, fn=fn, m_true=m_true, seed=seed, word=w,
                   chars=sum(map(len, x)), offsets=pos), d, stop


def one(args):
    cellidx, m_true, seed = args
    y, info, d, stop = make(cellidx, m_true, seed)
    j = info['j']
    ev = W.events(y, j)
    order = W.order_of(ev)
    res = dict(info)
    res['events'] = len(ev)
    res['unseen_ranks'] = 82 - len({v for e in ev for v in (e[1], e[2], e[3])})
    cf = f'certs/plant_{seed}.txt'
    runs = {}
    runs['true_period'] = W.solve(ev, d, period=m_true, cap=5_000_000, secs=600)
    runs['true_word'] = W.solve(ev, d, word=info['word'], cap=5_000_000, secs=600)
    other = W.FNS[1 - W.FNS.index(info['fn'])]
    d2 = W.stream(stop, other, len(d))
    runs['wrong_fn'] = W.solve(ev, d2, period=m_true, cap=5_000_000, secs=600, cert=cf)
    if runs['wrong_fn']['status'] == 'EXCLUDED':
        runs['wrong_fn']['cert'] = checkcert.check(cf, ev, d2, order, 1, m_true)
    mw = WRONG_PERIOD[m_true]
    if mw:
        runs['wrong_period'] = W.solve(ev, d, period=mw, cap=5_000_000, secs=600, cert=cf)
        runs['wrong_period']['m'] = mw
        if runs['wrong_period']['status'] == 'EXCLUDED':
            runs['wrong_period']['cert'] = checkcert.check(cf, ev, d, order, 1, mw)
    for key in ('true_period', 'true_word'):
        wit = runs[key].pop('witness', None)
        if wit is not None:
            runs[key]['witness_replay'] = verify_witness(ev, d, wit, 1 if key == 'true_period' else 0,
                                                         m_true, info['word'])
    for key in runs:
        runs[key].pop('witness', None)
    res['runs'] = runs
    os.remove(cf) if os.path.exists(cf) else None
    return res


def main():
    os.makedirs('certs', exist_ok=True)
    periods = [1, 4, 7, 12, 3, 9, 5, 2, 12, 7, 24, 60]
    jobs = [(i % 5, periods[i], 762100 + i) for i in range(int(sys.argv[1]) if len(sys.argv) > 1 else 10)]
    out = sys.argv[2] if len(sys.argv) > 2 else 'plants_out.json'
    with ProcessPoolExecutor(2) as ex:
        res = list(ex.map(one, jobs))
    for r in res:
        print(json.dumps({k: (v if k != 'runs' else {a: b['status'] for a, b in v.items()}) for k, v in r.items()
                          if k not in ('offsets', 'word')}), flush=True)
    json.dump(res, open(out, 'w'), indent=0)


if __name__ == '__main__':
    main()
