"""W706 tiny oracle for cert3 + vcert: 1,000 fresh toys (seed 70600), truth by enumerating every key."""
import json, random, sys, time
from verify import legal_actions
from toys706 import truth
from lib3 import run

def main(N=1000, seed=70600):
    rng = random.Random(seed)
    st = {'toys': 0, 'agree': 0, 'open': 0, 'closed': 0, 'verified': 0, 'replay_ok': 0, 'by_kind': {}, 'bad': []}
    while st['toys'] < N:
        n = rng.choice([5, 6, 7]); nr = rng.choice([2, 3]); na = rng.choice([2, 3])
        R = rng.sample(range(n), nr)
        menu = [rng.sample(range(n), n) for _ in range(na)]
        safe = rng.random() < 0.5
        doms = {r: legal_actions(r, menu, R, safe) for r in R}
        if any(not doms[r] for r in R):
            continue
        kind = rng.choice(['fixed', 'changing', 'random'])
        npan = rng.choice([2, 3])
        f = {r: rng.choice(doms[r]) for r in R}
        norm = []
        for _ in range(npan):
            L = rng.randint(3, 8); deck = list(range(n)); w = []
            for _ in range(L):
                if kind == 'random':
                    w.append(rng.randrange(n)); continue
                r = rng.choice(R); w.append(deck[r])
                a = f[r] if kind == 'fixed' else rng.choice(doms[r])
                q = menu[a]; deck = [deck[q[j]] for j in range(n)]
            norm.append(w)
        gt = truth(norm, R, menu, safe, n)
        res = run(n, R, menu, safe, norm, cap=10.0)
        st['toys'] += 1; st[gt] += 1
        k = st['by_kind'].setdefault(kind, {'open': 0, 'closed': 0}); k[gt] += 1
        ok = res['status'] == gt
        if res['status'] == 'open':
            good = res['replay'] and res['legal']; ok = ok and good; st['replay_ok'] += int(good)
        if res['status'] == 'closed':
            good = res.get('verify') == 'verified'; ok = ok and good; st['verified'] += int(good)
        st['agree'] += int(ok)
        if not ok and len(st['bad']) < 5:
            st['bad'].append(dict(gt=gt, res={x: y for x, y in res.items() if x != 'f'}, n=n, R=R, menu=menu, safe=safe, norm=norm))
    return st

if __name__ == '__main__':
    t = time.time()
    s = main(int(sys.argv[1]) if len(sys.argv) > 1 else 1000)
    s['seconds'] = round(time.time() - t, 1)
    print(json.dumps({k: v for k, v in s.items() if k != 'bad'}, indent=1), len(s['bad']))
    if s['bad']: print(s['bad'][:2])
    json.dump(s, open('out/toys3.json', 'w'), indent=1)
