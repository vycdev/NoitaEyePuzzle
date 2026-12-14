"""Exhaustive toy oracle for checkers C and C' (5-7 cards, 2-3 readers, 2-3 actions)."""
import itertools, json, random, sys
from w685lib import check_C, check_Cphys, domains, replay, Cap


def truth(norm, R, menu, dom, n, injective=False):
    keys = list(dom)
    for combo in itertools.product(*[dom[r] for r in keys]):
        f = dict(zip(keys, combo))
        good = True
        visited = set()
        for w in norm:
            deck = list(range(n))
            for x in w:
                r = deck.index(x)
                if r not in f:
                    good = False
                    break
                visited.add(r)
                q = menu[f[r]]
                deck = [deck[q[j]] for j in range(n)]
            if not good:
                break
        if good and injective and len(set(f[r] for r in visited)) < len(visited):
            good = False
        if good:
            return 'open'
    return 'closed'


def main(N=3000, seed=68501):
    rng = random.Random(seed)
    stats = {'toys': 0, 'agree_C': 0, 'agree_Cp': 0, 'open': 0, 'closed': 0, 'by_kind': {},
             'injective_toys': 0, 'injective_agree': 0}
    bad = []
    while stats['toys'] < N:
        n = rng.choice([5, 6, 7])
        nr = rng.choice([2, 3])
        na = rng.choice([2, 3])
        R = rng.sample(range(n), nr)
        menu = [rng.sample(range(n), n) for _ in range(na)]
        safe = rng.random() < 0.5
        dom = domains(R, menu, safe)
        if any(not dom[r] for r in R):
            continue
        kind = rng.choice(['fixed', 'changing', 'random'])
        npan = rng.choice([2, 3])
        norm = []
        f = {r: rng.choice(dom[r]) for r in R}
        for _ in range(npan):
            L = rng.randint(3, 8)
            deck = list(range(n))
            w = []
            for _ in range(L):
                if kind == 'random':
                    w.append(rng.randrange(n))
                    continue
                r = rng.choice(R)
                w.append(deck[r])
                a = f[r] if kind == 'fixed' else rng.choice(dom[r])
                q = menu[a]
                deck = [deck[q[j]] for j in range(n)]
            norm.append(w)
        inj = rng.random() < 0.3
        gt = truth(norm, R, menu, dom, n, injective=inj)
        c, fc, _ = check_C(norm, R, menu, dom, n=n, injective=inj)
        cp, fp, _ = check_Cphys(norm, R, menu, dom, n=n, injective=inj)
        stats['toys'] += 1
        stats[gt] += 1
        k = stats['by_kind'].setdefault(kind, {'open': 0, 'closed': 0})
        k[gt] += 1
        if inj:
            stats['injective_toys'] += 1
        if c == gt:
            stats['agree_C'] += 1
        if cp == gt:
            stats['agree_Cp'] += 1
        if inj and c == gt and cp == gt:
            stats['injective_agree'] += 1
        if c == 'open':
            fd = {r: a for r, a in enumerate(fc) if a >= 0}
            if replay(norm, R, menu, fd, n=n) is None:
                bad.append(('replayC', n, R, menu, norm))
        if cp == 'open' and replay(norm, R, menu, fp, n=n) is None:
            bad.append(('replayCp', n, R, menu, norm))
        if c != gt or cp != gt:
            bad.append((gt, c, cp, n, R, menu, safe, inj, norm))
        if kind == 'fixed' and not inj and gt != 'open':
            bad.append(('fixed_not_open', n, R, menu, norm))
    stats['bad'] = bad[:5]
    stats['n_bad'] = len(bad)
    return stats


if __name__ == '__main__':
    s = main()
    print(json.dumps(s, indent=1))
    json.dump(s, open(sys.argv[1] if len(sys.argv) > 1 else 'toys.json', 'w'), indent=1)
