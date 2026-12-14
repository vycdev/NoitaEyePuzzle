"""Test 3: common deck from 234899046 (identity shuffled -> D, or D shuffled again), body stream continuing
after k = 0..1000 extra draws (k=1 is a loop written down to i=0), rule U3 (exchange with slot R(83)),
start c1/c3, legality A=30. Matched null: same with 300 random start states."""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location('r', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'w686_run.py'))
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
from w686lib import S0, P, step
def run(state, tag):
    rows = []
    for base in ('I', 'D'):
        for ix in ('R', 'F'):
            deck, s = r.keydeck(state, base, ix)
            for k in range(0, 1001):
                for st in (1, 3):
                    lp = []
                    for j in range(9):
                        body, prev = r.body_of(j, st)
                        _, bad = r.decode(body, prev, deck, s, 'U3', A=30)
                        lp.append(len(body) if bad is None else bad)
                        if bad is not None: break
                    rows.append((base, ix, k, st, len(lp), lp[-1], all(x == len(r.body_of(i, st)[0]) for i, x in enumerate(lp))))
                s = step(s)
    return rows
eye = run(S0, 'eye')
rng = random.Random(6863)
null = []
for _ in range(30):
    null += run(rng.randrange(1, P), 'null')
def summ(rows):
    return dict(settings=len(rows), legal=sum(x[6] for x in rows), reached_second_panel=sum(x[4] >= 2 for x in rows),
                E1_longest_legal=max(x[5] for x in rows if x[4] == 1), E1_mean=round(sum(x[5] for x in rows if x[4] == 1) / max(1, sum(1 for x in rows if x[4] == 1)), 3))
out = dict(eye=summ(eye), null30=summ(null), k1_eye=[x for x in eye if x[2] == 1])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'publish', 'offsets.json'), 'w'), indent=1)
print(json.dumps(out, indent=0)[:1500])
