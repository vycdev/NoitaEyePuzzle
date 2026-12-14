"""W684 extension X1/X2: any-right support certificate for other generator decks, and a clique lower bound for
homophonic first-match right disks. Usage: python -I x.py messages.json outdir"""
import json, sys, importlib.util
from pathlib import Path
here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('w684', here / 'w684.py'); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)

def tape_with_ahead(vals, mode, L0, M):
    """Implementation 1 on slot-id lists. Returns list of (slot, ahead_slots_tuple) for events c3.., or None if reserved."""
    left, start, pre = w.start_state(mode, L0, vals[0]); right = list(range(82)); ev = []
    seq = pre + vals[start:]; pos = ([0] if pre else []) + list(range(start, len(vals)))
    for c, t in zip(seq, pos):
        j = left.index(c)
        if j == 0: return None, t
        r = j - 1
        if t >= 3: ev.append((right[r], tuple(right[:r])))
        left, right = w.update1(left, right, j, r, M)
    return ev, None

def greedy_clique(adj, verts):
    best = []
    order = sorted(verts, key=lambda v: -len(adj[v]))
    for s in order:
        cl = [s]; cand = set(adj[s])
        while cand:
            v = max(cand, key=lambda x: len(adj[x] & cand)); cl.append(v); cand &= adj[v]
        if len(cl) > len(best): best = cl
    return best

def main():
    msgs = json.load(open(sys.argv[1], encoding='utf-8'))['messages']; out = Path(sys.argv[2]); out.mkdir(exist_ok=True)
    vals = [msgs[nm]['values'] for nm in w.NAMES]
    decks = {}
    for n in range(9, 83):
        d, s, used = w.shuffle(83, w.S0, stop_after=n); assert used == n and d[74:] == w.DEALT; decks[f'D_{n}'] = d
    D, H, _ = w.shuffle(83, w.S0); assert H == 278659395 and decks['D_82'] == D
    P = [0] * 83
    for i, c in enumerate(D): P[c] = i
    N, _, _ = w.shuffle(83, H); Ni = [0] * 83
    for i, c in enumerate(N): Ni[c] = i
    decks.update({'P=D^-1': P, 'N': N, 'N^-1': Ni})
    rows = []; worst_sup = None; worst_clq = None; leads = []
    for dn, L0 in decks.items():
        for M in (41, 42):
            for mode in ('Z', 'B', 'C'):
                sups = []; clqs = []; inc = []
                for m, v in enumerate(vals):
                    ev, res = tape_with_ahead(v, mode, L0, M)
                    if ev is None:
                        inc.append((w.SHORT[m], res)); sups.append(None); clqs.append(None); continue
                    slots = [s for s, _ in ev]; readset = set(slots); sup = len(readset)
                    adj = {s: set() for s in readset}
                    for s, ahead in ev:
                        for a in ahead:
                            if a in readset and a != s: adj[s].add(a); adj[a].add(s)
                    cl = greedy_clique(adj, readset)
                    # verify the clique certificate independently
                    for i in range(len(cl)):
                        for k in range(i + 1, len(cl)): assert cl[k] in adj[cl[i]]
                    sups.append(sup); clqs.append(len(cl))
                    if sup <= 37: leads.append((dn, M, mode, w.SHORT[m], 'support', sup))
                    if len(cl) < 38: leads.append((dn, M, mode, w.SHORT[m], 'clique', len(cl)))
                good_s = [x for x in sups if x is not None]; good_c = [x for x in clqs if x is not None]
                row = dict(deck=dn, M=M, start=mode, incomplete=inc, support_c3=sups, clique_c3=clqs,
                           min_support=min(good_s) if good_s else None, min_clique=min(good_c) if good_c else None)
                rows.append(row)
                if good_s:
                    if worst_sup is None or row['min_support'] < worst_sup[0]: worst_sup = (row['min_support'], dn, M, mode)
                    if worst_clq is None or row['min_clique'] < worst_clq[0]: worst_clq = (row['min_clique'], dn, M, mode)
    summ = dict(families=len(rows), message_tapes=sum(9 - len(r['incomplete']) for r in rows),
                incomplete_messages=sum(len(r['incomplete']) for r in rows),
                min_support_overall=worst_sup, min_clique_overall=worst_clq, leads=leads,
                main_menu_rows=[r for r in rows if r['deck'] in ('D_9', 'D_82')])
    json.dump(dict(summary=summ, rows=rows), open(out / 'extension.json', 'w', encoding='utf-8'), separators=(',', ':'))
    print(json.dumps({k: v for k, v in summ.items() if k != 'main_menu_rows'}))
    for r in summ['main_menu_rows']: print(r['deck'], r['M'], r['start'], 'sup', r['support_c3'], 'clique', r['clique_c3'])
    import collections
    print('support histogram of per-family minima', sorted(collections.Counter(r['min_support'] for r in rows).items()))
    print('clique histogram of per-family minima', sorted(collections.Counter(r['min_clique'] for r in rows).items()))

if __name__ == "__main__":
    main()
