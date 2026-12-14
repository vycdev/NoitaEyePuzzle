"""X2 aggregation: per family, (a) max over messages of the per-message clique, (b) clique of the union conflict graph
over all nine messages (one initial right disk for all nine under the common reset). Greedy + random restarts; every
reported clique is re-verified edge by edge. Usage: python -I x2u.py messages.json outdir"""
import json, sys, random, importlib.util, collections
from pathlib import Path
here = Path(__file__).resolve().parent
def load(name):
    spec = importlib.util.spec_from_file_location(name, here / f'{name}.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
w = load('w684'); X = load('x')
rng = random.Random(684)
def clique(adj, verts, restarts=200):
    best = X.greedy_clique(adj, verts); vl = list(verts)
    for _ in range(restarts):
        s = rng.choice(vl); cl = [s]; cand = set(adj[s])
        while cand:
            v = rng.choice(sorted(cand)); cl.append(v); cand &= adj[v]
        if len(cl) > len(best): best = cl
    for i in range(len(best)):
        for k in range(i + 1, len(best)): assert best[k] in adj[best[i]]
    return best
msgs = json.load(open(sys.argv[1], encoding='utf-8'))['messages']; vals = [msgs[nm]['values'] for nm in w.NAMES]
decks = {}
for n in range(9, 83): decks[f'D_{n}'] = w.shuffle(83, w.S0, stop_after=n)[0]
D, H, _ = w.shuffle(83, w.S0); P = [0] * 83
for i, c in enumerate(D): P[c] = i
N = w.shuffle(83, H)[0]; Ni = [0] * 83
for i, c in enumerate(N): Ni[c] = i
decks.update({'P=D^-1': P, 'N': N, 'N^-1': Ni})
rows = []
for dn, L0 in decks.items():
    for M in (41, 42):
        for mode in ('Z', 'B', 'C'):
            per = []; uadj = collections.defaultdict(set); uread = set()
            for v in vals:
                ev, res = X.tape_with_ahead(v, mode, L0, M); assert res is None
                rs = {s for s, _ in ev}; adj = {s: set() for s in rs}
                for s, ahead in ev:
                    for a in ahead:
                        if a in rs and a != s:
                            adj[s].add(a); adj[a].add(s)
                per.append(len(clique(adj, rs, 50)))
                uread |= rs
                for s, ahead in ev:
                    for a in ahead:
                        if a != s: uadj[s].add(a); uadj[a].add(s)
            # union: vertices = slots read in any message; ahead slots that are read somewhere also need letters
            adjU = {s: (uadj[s] & uread) for s in uread}
            u = clique(adjU, uread, 300)
            rows.append(dict(deck=dn, M=M, start=mode, per_message=per, max_message=max(per), union=len(u),
                             union_vertices=len(uread), union_clique=sorted(u)))
json.dump(rows, open(Path(sys.argv[2]) / 'extension_x2.json', 'w'), separators=(',', ':'))
print('families', len(rows))
print('max-over-messages clique histogram', sorted(collections.Counter(r['max_message'] for r in rows).items()))
print('union clique histogram', sorted(collections.Counter(r['union'] for r in rows).items()))
print('families with max_message < 38:', sum(r['max_message'] < 38 for r in rows), ' union < 38:', sum(r['union'] < 38 for r in rows))
for r in rows:
    if r['deck'] in ('D_9', 'D_82'): print(r['deck'], r['M'], r['start'], r['per_message'], 'union', r['union'], 'of', r['union_vertices'])
