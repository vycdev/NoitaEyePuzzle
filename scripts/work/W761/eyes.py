"""W761 Eye run: literal arm (768 settings) and decision arm (108 cells). Run after controls.py."""
import json
import sys
import time
from collections import Counter

import w761lib as V

OUT = V.TR.ROOT / 'results/work/W761'
M = V.M


def literal(conf, wires, mat, ev, lang, rule, word, use_k):
    B, Fi, J, start = mat['B'], mat['Fi'], mat['J'], mat['start']
    n = len(Fi)
    alpha = V.L.keyed(word, lang)
    A = len(alpha)
    cols = V.L.colmap(rule, A)
    inv = dict(zip(cols, alpha))
    H = V.hkey(word, B)
    k = V.kstream(word if use_k else None, n)
    firsts, complete = [], {}
    for p, seq in enumerate(ev):
        text = ''
        prev = mat['fp']
        out = list(wires[p][:start])
        for g, t, y in seq:
            x = inv.get(int(Fi[t][(y - H[g] - k[t]) % M]))
            row = [c for c in B if c != prev]
            legal = {row[(int(J[t][c]) + H[prev] + k[t]) % M] for c in cols}
            if x is None:
                assert wires[p][t + start] not in legal
                break
            card = row[(int(J[t][cols[alpha.index(x)]]) + H[prev] + k[t]) % M]  # forward replay
            assert card == wires[p][t + start] and card in legal
            out.append(card)
            prev = card
            text += x
        full = len(out) == len(wires[p])
        firsts.append(None if full else len(out))
        if full:
            complete[p] = text
    return firsts, complete


def main():
    wires = V.TR.inputs()
    pins = V.TR.pins()
    t0 = time.process_time()
    lit = {}
    complete_any = {}
    prefix = Counter()
    for conf in V.TR.configs():
        mat, ev = V.events(conf, wires)
        assert ev == V.events_physical(mat, wires)
        for lang in ('EN27', 'FI30'):
            for rule in ('id', 'spread'):
                for word in V.WORDS:
                    for use_k in (0, 1):
                        key = '/'.join((V.TR.label(conf), lang, rule, word, 'k' if use_k else 'k0'))
                        firsts, complete = literal(conf, wires, mat, ev, lang, rule, word, use_k)
                        lit[key] = firsts
                        for p, f in enumerate(firsts):
                            prefix[(f if f is not None else len(wires[p])) - conf[1]] += 1
                        if complete:
                            complete_any[key] = complete
    t_lit = time.process_time() - t0
    print('literal settings', len(lit), 'complete', len(complete_any), 'longest prefix', max(prefix),
          'seconds', round(t_lit, 1), flush=True)
    # decision arm
    cells = {}
    t1 = time.process_time()
    wall = time.perf_counter()
    for conf in V.TR.configs():
        mat, ev = V.events(conf, wires)
        fam = V.families(ev)
        evl = [e for seq in V.events_physical(mat, wires) for e in seq]
        n = len(mat['Fi'])
        for word in [None] + list(V.WORDS):
            k = V.kstream(word, n)
            m1 = V.masks_inverse(fam, mat['Fi'], k)
            assert m1 == V.masks_forward(fam, mat['J'], k)
            key = V.TR.label(conf) + '/' + (word or 'k0')
            rec = dict(families=len(fam), events=sum(map(len, ev)),
                       largest=max(len(v) for v in fam.values()),
                       min_option_max=max(min(V.U.popcount(v) for v in r) for r in m1.values()))
            for A in (37, 30, 27):
                s1 = time.process_time()
                r1, nodes1, depth, sizes, used = V.bfs(m1, A)
                s2 = time.process_time()
                w0 = time.perf_counter()
                r2, nodes2, wit = V.decide_cpp(mat['J'], k, evl, A)
                rec[A] = dict(impl1=r1, nodes1=nodes1, depth1=depth, layers1=sizes, impl2=r2, nodes2=nodes2,
                              sec1=round(s2 - s1, 3), sec2=round(time.perf_counter() - w0, 3))
                if r1 == 'REJECT' and r2 == 'UNKNOWN':  # second pass: impl 1's families only
                    sub = set(used)
                    r2b, n2b, _ = V.decide_cpp(mat['J'], k, [e for e in evl if e[0] in sub], A)
                    rec[A]['impl2_subset'] = dict(families=len(sub), verdict=r2b, nodes=n2b)
                    if r2b == 'REJECT':
                        r2 = 'REJECT'
                if 'UNKNOWN' not in (r1, r2) and r1 != r2:
                    print('DISAGREEMENT', key, A, r1, r2)
                    sys.exit(1)
                if wit is not None:
                    H = dict(wit)
                    for g in range(83):
                        H.setdefault(g, 0)
                    S = V.replay_witness(mat, wires, k, H, ev)
                    rec[A]['witness_union'] = len(S)
                if r1 == 'REJECT' and r2 == 'REJECT':
                    break
            cells[key] = rec
            print(key, {A: (rec[A]['impl1'], rec[A]['impl2']) for A in (37, 30, 27) if A in rec}, flush=True)
    t_dec = time.process_time() - t1
    verdicts = Counter((v[37]['impl1'], v[37]['impl2']) for v in cells.values())
    res = dict(pins=pins, literal_settings=len(lit), literal_complete=complete_any,
               literal_prefix_hist={str(a): b for a, b in sorted(prefix.items())},
               literal_first_illegal=lit, decision=cells,
               verdicts37={'/'.join(a): b for a, b in verdicts.items()},
               seconds=dict(literal=round(t_lit, 1), decision_cpu_py=round(t_dec, 1),
                            decision_wall=round(time.perf_counter() - wall, 1)))
    (OUT / 'eyes.json').write_text(json.dumps(res, ensure_ascii=False, separators=(',', ':')) + '\n')
    print(json.dumps(res['verdicts37']), res['seconds'])


if __name__ == '__main__':
    main()
