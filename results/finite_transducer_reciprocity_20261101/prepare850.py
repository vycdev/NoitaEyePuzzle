print('ENTRY850_PREPARATION', flush=True)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import itertools
from schema850 import entry, Meter, write, ROOT
entry()


def words(a, n):
    return [list(w) for k in range(n+1) for w in itertools.product(range(a), repeat=k)]


def fixture(name, a=3):
    p = list(range(a))
    s = p.copy(); s[0], s[1] = 1, 0
    if name in ('GOOD', 'BAD', 'REDUNDANT'):
        pi = [p, s] if name != 'REDUNDANT' else [p, p.copy()]
        delta = [[(q ^ (x >= 2)) if name == 'GOOD' else int(x == 1)
                  if name == 'BAD' else x % 2 for x in range(a)] for q in range(2)]
    else:
        c = p.copy(); c[:3] = [1, 2, 0]
        d = p.copy(); d[:3] = [2, 0, 1]
        pi = [s, c, d]
        delta = [[1 if x == 0 else 2 if x == 1 else 0 for x in range(a)],
                 [1]*a, [2]*a]
    return dict(id=f'{name}_A{a}', A=a, Q=len(pi), reset=0,
                N=7 if a == 3 else 83, pi=pi, delta=delta,
                words=words(a, 3) if a == 3 else [[], [0], [1], [2], [1, 0, 0], [0, 1, 2, 2, 1, 0]],
                family=name, native=a != 3)


models = []
for ps in itertools.product(tuple(itertools.permutations(range(2))), repeat=2):
    for ds in itertools.product(range(2), repeat=4):
        for reset in range(2):
            models.append(dict(id=f'B{len(models):03}', A=2, Q=2, reset=reset, N=7,
                               pi=[list(p) for p in ps], delta=[list(ds[:2]), list(ds[2:])],
                               words=words(2, 2), family='ALL_Q2_A2', native=False))
for a in (2, 3):
    for i, p in enumerate(itertools.permutations(range(a))):
        models.append(dict(id=f'U{a}_{i}', A=a, Q=1, reset=0, N=7, pi=[list(p)],
                           delta=[[0]*a], words=words(a, 2), family=f'ALL_Q1_A{a}', native=False))
for a in (3, 27, 30):
    for name in ('GOOD', 'BAD', 'REDUNDANT', 'FORK'):
        models.append(fixture(name, a))
assert len(models) == 148
assert sum(len(m['words']) for m in models) == 1196
meter = Meter()
write(ROOT/'TABLES.json', models, meter)
write(ROOT/'PREPARATION.json', dict(stage='literal_input_only', models=len(models),
                                  base_traces=1196, meter=meter.n,
                                  corrections=['No scientific pilot or outcome used during preparation.']), meter)
