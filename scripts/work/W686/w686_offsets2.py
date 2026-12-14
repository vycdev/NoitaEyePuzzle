"""Test 3b: common deck = identity (unshuffled) or D; body stream starts k = 0..1082 steps after S
(k=0: re-seeded S itself, k=82: H after the deal, k=83: loop down to i=0); rule U3; starts c1/c3; A=30.
Null: 30 random states in place of S with the same decks."""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location('r', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'w686_run.py'))
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
from w686lib import S0, P, step
def run(state):
    rows = []
    for name, deck in (('identity', list(range(83))), ('D', r.D)):
        s = state
        for k in range(0, 1083):
            for st in (1, 3):
                lp = []
                for j in range(9):
                    body, prev = r.body_of(j, st)
                    _, bad = r.decode(body, prev, deck, s, 'U3', A=30)
                    lp.append(len(body) if bad is None else bad)
                    if bad is not None: break
                rows.append((name, k, st, len(lp), lp[-1], len(lp) == 9 and bad is None))
            s = step(s)
    return rows
eye = run(S0)
rng = random.Random(6864); null = []
for _ in range(30): null += run(rng.randrange(1, P))
def summ(rows, deck=None):
    rr = [x for x in rows if deck is None or x[0] == deck]
    one = [x for x in rr if x[3] == 1]
    return dict(settings=len(rr), legal=sum(x[5] for x in rr), reached_second_panel=sum(x[3] >= 2 for x in rr),
                E1_longest_legal=max(x[4] for x in one), E1_mean=round(sum(x[4] for x in one) / len(one), 3))
out = dict(eye={d: summ(eye, d) for d in ('identity', 'D')}, null30={d: summ(null, d) for d in ('identity', 'D')})
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'publish', 'offsets_from_S.json'), 'w'), indent=1)
print(json.dumps(out))
