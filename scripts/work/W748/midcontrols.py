"""Mid-size controls (31-card decks, capacity 8..12, four panels with the E1/W1 copy layout): the certificate
search must agree with an independent SAT decision (CaDiCaL, RUP-checked proofs) wherever both decide; every
search certificate is checked by both checkers (Python and C++); witnesses are re-encrypted."""
import json
import random
import subprocess
import sys
import time

from w748lib import Instance, GEN, certcheck
import satrun
import sat_controls as sc
from check import replay_witness

SEED = 7481


N_RANKS, CAPS, EXTRA = 30, (8, 10, 12), 0


def make(rng, kind):
    n = N_RANKS
    B = list(range(n + 1)); rng.shuffle(B)
    raw = []
    for _ in range(2):
        r = list(range(n)); rng.shuffle(r); raw.append(r)
    direction = rng.choice('gs')
    cap = rng.choice(CAPS)
    base = Instance(B, raw, direction, B[0], 3, [[], []], [], cap)
    ph = base.phys
    k = cap if kind != 'split' else cap + 4
    ranks = rng.sample(range(n), k)
    key = {x: (ranks[x], rng.randrange(2)) for x in range(k)}
    lo = cap - 3 if kind == 'split' else k   # split: prefix letters < lo, tails use the rest
    pick = lambda: rng.randrange(lo)
    E1 = [pick() for _ in range(24)]
    W1 = E1[:]
    for t in (12, 13, 16, 17):
        W1[t] = rng.choice([x for x in range(lo) if x != E1[t]])
    if kind == 'split':
        E1 += [rng.choice(range(lo, lo + 3)) for _ in range(16 + EXTRA)]
        W1 += [rng.choice(range(lo + 3, k)) for _ in range(18 + EXTRA)]
    else:
        E1 += [pick() for _ in range(16 + EXTRA)]
        W1 += [pick() for _ in range(18 + EXTRA)]
    E2 = E1[:12] + [pick() for _ in range(24 + EXTRA)]
    W2 = [pick() for _ in range(34 + EXTRA)]
    wires = [ph.encode([key[x] for x in tx]) for tx in (E1, W1, E2, W2)]
    if kind == 'noisy':
        p = rng.randrange(4)
        w = wires[p]
        t = rng.randrange(26, len(w)) if p < 2 else rng.randrange(14, len(w))
        nxt = w[t + 1] if t + 1 < len(w) else None
        w[t] = rng.choice([c for c in B if c != w[t - 1] and c != nxt and c != w[t]])
    copies = [(0, 1, t) for t in (14, 15, *range(18, 24))]
    return Instance(B, raw, direction, B[0], 3, wires, copies, cap)


def main(count, secs):
    rng = random.Random(SEED)
    st = dict(cases=0, both_decided=0, agree=0, dfs_empty=0, dfs_witness=0, dfs_capped=0, sat_unsat=0,
              sat_sat=0, sat_timeout=0, py_checked=0, cpp_checked=0, proofs=0, kinds={})
    for i in range(count):
        kind = ['plant', 'noisy', 'split'][i % 3]
        inst = make(rng, kind)
        cert = str(GEN / 'mid.cert')
        r = inst.run(10**12, secs, cert)
        dfs = {0: 'UNSAT', 1: 'SAT', -1: 'CAP'}[r['status']]
        if r['status'] == 1:
            replay_witness(inst.phys, inst.wires, inst.copies,
                           {k: b for k, b in enumerate(r['bits']) if b >= 0}, inst.cap)
        if r['status'] in (0, 1):
            v = inst.checker().check(open(cert).read().splitlines())
            assert v == ('WITNESS' if r['status'] == 1 else 'EMPTY'), v
            st['py_checked'] += 1
            c = certcheck(inst, cert)
            assert c.split()[0] == ('WITNESS' if r['status'] == 1 else 'EMPTY'), c
            st['cpp_checked'] += 1
        pp = str(GEN / 'mid.drup')
        s = satrun.solve(inst, 'A', 'cadical195', secs, pp)
        sat = s['status']
        if sat == 'SAT':
            replay_witness(inst.phys, inst.wires, inst.copies, s['bits'], inst.cap)
        if sat == 'UNSAT':
            v = sc.rup(pp)
            assert v.startswith('VERIFIED'), v
            st['proofs'] += 1
        st['cases'] += 1
        st['dfs_' + {'UNSAT': 'empty', 'SAT': 'witness', 'CAP': 'capped'}[dfs]] += 1
        st['sat_' + {'UNSAT': 'unsat', 'SAT': 'sat', 'TIMEOUT': 'timeout'}[sat]] += 1
        if dfs != 'CAP' and sat in ('SAT', 'UNSAT'):
            st['both_decided'] += 1
            assert dfs == sat, ('DISAGREE', i, kind, dfs, sat)
            st['agree'] += 1
        st['kinds'][kind] = st['kinds'].get(kind, 0) + 1
        print(i, kind, dfs, sat, r['nodes'], r['cpu'], flush=True)
    return st


if __name__ == '__main__':
    if len(sys.argv) > 3:
        N_RANKS = int(sys.argv[3]); CAPS = tuple(map(int, sys.argv[4].split(','))); EXTRA = int(sys.argv[5])
        SEED += N_RANKS
    t0 = time.time()
    s = main(int(sys.argv[1]), float(sys.argv[2]))
    s['seconds'] = round(time.time() - t0, 1)
    print(json.dumps(s))
    (GEN / f'midcontrols_{N_RANKS}.json').write_text(json.dumps(s) + '\n')
