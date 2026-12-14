"""Part B: consistency requirement on W675's 282 relaxed-walk rows (eye data, supplied tables, no fitting)."""
import json, sys, time, hashlib
from collections import Counter
from multiprocessing import Pool
from w685lib import (seeded_deck, domains, check_C, check_C2, check_C2phys, replay, ioc, NAMES)

EN_RANK = ' ETAOINSHRDLCUMWFGYPBVKJXQZ'
FI_RANK = ' AINTESLOKÄUMVRJHYPDÖGFBWCÅQXZ'


def parse(path):
    toks = open(path).read().split()
    i = 0
    rows = []
    while i < len(toks):
        group, tag, deck, frame = toks[i:i + 4]
        n, m, safe = map(int, toks[i + 4:i + 7])
        i += 7
        R = list(map(int, toks[i:i + n])); i += n
        menu = []
        for _ in range(m):
            menu.append(list(map(int, toks[i:i + 83]))); i += 83
        panels = []
        for _ in range(9):
            L = int(toks[i]); i += 1
            panels.append(list(map(int, toks[i:i + L]))); i += L
        rows.append(dict(group=group, tag=tag, deck=deck, frame=frame, safe=safe, R=R, menu=menu, panels=panels))
    return rows


def w675_status():
    st = {}
    for line in open('w675/trie.txt').read().splitlines()[1:]:
        g, tag, d, fr, short, s12, full, sall = line.split()
        st[(g, tag, d, fr)] = full if short != 'closed' else 'closed12'
    for line in open('w675/contradictions.txt').read().splitlines()[1:]:
        g, tag, d, fr, status = line.split()[:5]
        st[(g, tag, d, fr)] = {'closed': 'closed9b', 'open': 'open9b', 'cap': 'cap9b'}[status]
    return st


def render(tokens, rank_order):
    cnt = Counter(t for body in tokens for t in body)
    order = [r for r, _ in cnt.most_common()]
    name = {r: (rank_order[i] if i < len(rank_order) else '#') for i, r in enumerate(order)}
    return [''.join(name[t] for t in body) for body in tokens]


def run_row(arg):
    idx, row = arg
    R, menu, norm = row['R'], row['menu'], row['panels']
    dom = domains(R, menu, bool(row['safe']))
    out = dict(idx=idx, group=row['group'], tag=row['tag'], deck=row['deck'], frame=row['frame'],
               safe=row['safe'], readers=len(R), actions=len(menu),
               dom_mean=round(sum(len(dom[r]) for r in R) / len(R), 2))
    t = time.perf_counter()
    c, f, nodes = check_C2(norm, R, menu, dom)
    out.update(C2=c, C2_nodes=nodes, C2_sec=round(time.perf_counter() - t, 3))
    t = time.perf_counter()
    c1, _, n1 = check_C(norm, R, menu, dom)
    out.update(C1=c1, C1_nodes=n1)
    if c != 'open':
        cp, fp, n2 = check_C2phys(norm, R, menu, dom)
        out.update(C2p=cp, C2p_nodes=n2)
        if cp == 'open':
            out['C2p_replay'] = replay(norm, R, menu, fp) is not None
    else:
        fd = {r: a for r, a in enumerate(f) if a >= 0}
        toks = replay(norm, R, menu, fd)
        out['replay_ok'] = toks is not None
        status, sols, ns = check_C2(norm, R, menu, dom, cap_nodes=400000, cap_sec=20.0, limit=50, want_sols=True)
        out['n_maps'] = len(sols)
        out['n_maps_status'] = status
        ci, fi, ni = check_C2(norm, R, menu, dom, injective=True)
        out['injective'] = ci
        reads = []
        for s in sols[:5]:
            fd2 = {r: a for r, a in enumerate(s) if a >= 0}
            tk = replay(norm, R, menu, fd2)
            assert tk is not None
            reads.append(dict(map={str(r): a for r, a in sorted(fd2.items())},
                              readers_used=len(set(x for b in tk for x in b)),
                              distinct_per_body=[len(set(b)) for b in tk],
                              ioc=[round(ioc(b), 4) for b in tk],
                              EN=render(tk, EN_RANK), FI=render(tk, FI_RANK)))
        out['reads'] = reads
    return out


if __name__ == '__main__':
    D, H = seeded_deck()
    raw = open('w675/trie0.in', 'rb').read()
    print('trie0.in sha256', hashlib.sha256(raw).hexdigest())
    rows = parse('w675/trie0.in')
    assert len(rows) == 282
    msgs = json.load(open('messages.json'))['messages']
    vals = [None] * 9
    for k, m in (msgs.items() if isinstance(msgs, dict) else enumerate(msgs)):
        pass
    # independent rebuild of D-skip normalized panels
    order = []
    md = msgs if isinstance(msgs, dict) else {str(i): x for i, x in enumerate(msgs)}
    byname = {}
    for key, m in md.items():
        side = m.get('side')
        name = ('E' if side == 'east' else 'W') + str(m.get('ordinal'))
        byname[name] = m['values']
    panels_ref = [[D.index(c) for c in byname[nm][1:]] for nm in NAMES]
    assert [byname[nm][0] for nm in NAMES] == [50, 80, 36, 76, 63, 34, 27, 77, 33]
    nskip = 0
    for row in rows:
        for q in row['menu']:
            assert sorted(q) == list(range(83))
        if row['deck'] == 'D' and row['frame'] == 'skip':
            assert row['panels'] == panels_ref, row['tag']
            nskip += 1
        if row['deck'] == 'D' and row['frame'] == 'swap':
            ref = []
            for nm in NAMES:
                d = list(D)
                i = d.index(byname[nm][0]); d[0], d[i] = d[i], d[0]
                ref.append([d.index(c) for c in byname[nm][1:]])
            assert row['panels'] == ref, row['tag']
    print('D skip rows rebuilt independently:', nskip)
    w = w675_status()
    for row in rows:
        row['w675'] = w[(row['group'], row['tag'], row['deck'], row['frame'])]
    t0 = time.time()
    res = []
    with Pool(2) as pool:
        for i, r in enumerate(pool.imap(run_row, list(enumerate(rows)), chunksize=1)):
            r['w675'] = rows[r['idx']]['w675']
            res.append(r)
            if i % 20 == 19:
                print(i + 1, round(time.time() - t0, 1), flush=True)
    json.dump(res, open('out/partB.json', 'w'), indent=0, ensure_ascii=False)
    print('done', round(time.time() - t0, 1))
