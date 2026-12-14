"""Tiny exhaustive controls: solver + certificate checker vs brute force over all rank states."""
import json
import random
import sys
import time

from w748lib import Instance, GEN
from check import replay_witness

SEED = 748


def layout_texts(rng, k, eq_tail=False):
    """E1 len 14, W1 len 15. Shared 0..3, forks 4..5 and 8..9, copies 6..7 and 10..11, tails after."""
    e = [rng.randrange(k) for _ in range(14)]
    w = e[:12] + [rng.randrange(k) for _ in range(3)]
    for t in (4, 5, 8, 9):
        w[t] = rng.choice([x for x in range(k) if x != e[t]]) if k > 1 else e[t]
    if eq_tail:
        w[12:14] = e[12:14]
    return e, w


def make(rng, kind):
    B = list(range(8)); rng.shuffle(B)
    raw = []
    for _ in range(2):
        r = list(range(7)); rng.shuffle(r); raw.append(r)
    direction = rng.choice('gs')
    cap = rng.randrange(2, 6)
    inst0 = Instance(B, raw, direction, B[0], 3, [[], []], [], cap)
    ph = inst0.phys
    k = cap
    ranks = rng.sample(range(7), k)
    key = {x: (ranks[x], rng.randrange(2)) for x in range(k)}
    e, w = layout_texts(rng, k, eq_tail=rng.random() < 0.2)
    ge = ph.encode([key[x] for x in e])
    if kind == 'plant':
        gw = ph.encode([key[x] for x in w])
    elif kind == 'twokeys':
        # W1 tail encoded under a key that differs on a letter used only after the copies
        key2 = dict(key)
        x = rng.randrange(k)
        r2 = rng.choice([r for r in range(7) if r not in ranks] or [key[x][0]])
        key2[x] = (r2 if rng.random() < 0.5 else key[x][0], rng.randrange(2))
        seq = [key[c] for c in w[:12]] + [key2[c] for c in w[12:]]
        gw = ph.encode(seq)
    elif kind == 'split':
        # prefix letters 0..1, E1 tail letters 2..3, W1 tail letters 4..5 (6 ranks); cap 4
        inst0.cap = 4
        ranks = rng.sample(range(7), 6)
        key = {x: (ranks[x], rng.randrange(2)) for x in range(6)}
        e = [rng.randrange(2) for _ in range(12)] + [rng.choice((2, 3)) for _ in range(2)]
        w = e[:12] + [rng.choice((4, 5)) for _ in range(3)]
        for t in (4, 5, 8, 9):
            w[t] = 1 - e[t]
        ge = ph.encode([key[x] for x in e])
        gw = ph.encode([key[x] for x in w])
        cap = 4
    else:  # random wire with the same prefix as the plant
        gw = ph.encode([key[x] for x in w])
        prev = gw[3]
        for t in range(4, 15):
            if rng.random() < 0.3:
                gw[t] = rng.choice([c for c in B if c != (gw[t - 1] if t else B[0])])
        for t in range(1, 15):
            if gw[t] == gw[t - 1]:
                gw[t] = rng.choice([c for c in B if c != gw[t - 1] and (t + 1 >= 15 or c != gw[t + 1])])
    copies = [(0, 1, t) for t in (6, 7, 10, 11)]
    arms = {'A': [ge, gw], 'E': [ge, gw[:12]], 'W': [ge[:12], gw]}
    return {a: Instance(B, raw, direction, B[0], 3, p, copies, cap) for a, p in arms.items()}


def main(n=150):
    rng = random.Random(SEED)
    stats = dict(cases=0, agree=0, feasible=0, infeasible=0, certs_checked=0, witness_replayed=0,
                 incompatible_tails=0, kinds={})
    t0 = time.time()
    for i in range(n):
        kind = ['plant', 'twokeys', 'noise', 'split'][i % 4]
        arms = make(rng, kind)
        truth = {}
        for a, inst in arms.items():
            exact = inst.brute()
            cert = str(GEN / 'tiny.cert')
            res = inst.run(10**7, 60, cert)
            assert res['status'] in (0, 1), res
            got = res['status'] == 1
            assert got == exact, (i, kind, a, res, exact)
            chk = inst.checker()
            verdict = chk.check(open(cert).read().splitlines())
            assert verdict == ('WITNESS' if exact else 'EMPTY')
            stats['certs_checked'] += 1
            if got:
                bits = {r: b for r, b in enumerate(res['bits']) if b >= 0}
                replay_witness(inst.phys, inst.wires, inst.copies, bits, inst.cap)
                stats['witness_replayed'] += 1
            truth[a] = exact
            stats['cases'] += 1
            stats['agree'] += 1
            stats['feasible' if exact else 'infeasible'] += 1
        if truth['E'] and truth['W'] and not truth['A']:
            stats['incompatible_tails'] += 1
        stats['kinds'][kind] = stats['kinds'].get(kind, 0) + 1
    stats['seconds'] = round(time.time() - t0, 2)
    return stats


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    s = main(n)
    print(json.dumps(s))
    (GEN / 'controls_tiny.json').write_text(json.dumps(s) + '\n')
