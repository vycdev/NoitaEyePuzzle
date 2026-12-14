"""W758F decision (fixed rule): per rule and cell F_f, T, Fisher-type p; corrected p per rule; calibration plants;
descriptive fork-length summaries. Reads results/hist.json and results/plants_raw.json; writes results/decision.json."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w758flib as L

H = json.load(open(L.OUT / 'hist.json'))
PL = json.load(open(L.OUT / 'plants_raw.json'))

eye = L.eyefork()
forks = [(lf, q) for (_, _, _, lf, q) in eye]
assert forks == [(lf, q) for (_, lf, q) in L.EYE_FORKS], (forks, L.EYE_FORKS)

idx = {(d['rule'], d['lang'], d['A'], d['alloc'], d['k']): d for d in H['cells']}
_cp = {}


def cp(c, n):
    if (c, n) not in _cp:
        _cp[(c, n)] = L.cp_upper(c, n)
    return _cp[(c, n)]


def F(rule, cell, Lf, Q, upper):
    """max over k <= min(Lf,4) of P(X_Q <= Lf | k)."""
    best, bestk = 0.0, None
    for k in range(1, min(Lf, 4) + 1):
        d = idx[(rule,) + cell + (k,)]
        c = sum(d['hist'][str(Q)][1:Lf + 1])
        v = cp(c, d['kept']) if upper else c / d['kept']
        if v > best:
            best, bestk = v, k
    return best, bestk


def median_x(h):
    n = sum(h)
    seq = [(r, h[r]) for r in range(1, len(h))] + [(10 ** 9, h[0])]
    acc = 0
    for r, c in seq:
        acc += c
        if 2 * acc >= n:
            return r if r < 10 ** 9 else None


out = {'eye_forks': eye, 'rules': {}, 'calibration': {}}
for rule in L.RULES:
    rows = []
    for cell in L.CELLS:
        Fu = [F(rule, cell, lf, q, True) for lf, q in forks]
        Fp = [F(rule, cell, lf, q, False) for lf, q in forks]
        Tu, Tp = 1.0, 1.0
        for (a, _), (b, _) in zip(Fu, Fp):
            Tu *= a
            Tp *= b
        desc = {}
        for k in (1, 4):
            d = idx[(rule,) + cell + (k,)]
            h = d['hist']['4']
            desc[f'k{k}'] = dict(median_X4=median_x(h), share_X4_le4=round(sum(h[1:5]) / d['kept'], 4),
                                 share_not_back=round(h[0] / d['kept'], 4))
        disc = sum(idx[(rule,) + cell + (k,)]['discarded'] for k in (1, 2, 3, 4))
        rows.append(dict(cell=list(cell), F_point=[round(a, 5) for a, _ in Fp], F_upper=[round(a, 5) for a, _ in Fu],
                         k_best=[k for _, k in Fp], T_point=Tp, T_upper=Tu, p_point=L.fisher_bound(Tp),
                         p_decision=L.fisher_bound(Tu), discarded=disc, **desc))
    pc = max(r['p_decision'] for r in rows)
    worst = max(rows, key=lambda r: r['p_decision'])
    verdict = 'excluded' if pc < 0.001 else ('compatible' if pc >= 0.05 else 'poorly supported')
    out['rules'][rule] = dict(name=L.RULE_NAMES[rule], corrected_p=pc, verdict=verdict, max_cell=worst['cell'],
                              min_p_decision=min(r['p_decision'] for r in rows), cells=rows)

# calibration: planted four-fork packets through the same procedure with their own X in place of L
tot = tot_bad = tot_bad_pt = 0
for pk in PL['plants']:
    rule, cell = pk['rule'], (pk['lang'], pk['A'], pk['alloc'])
    bad = bad_pt = 0
    ps = []
    for packet in pk['packets']:
        Tu = Tp = 1.0
        for (k, x), (_, q) in zip(packet, forks):
            if x == 0:
                continue  # censored: F = 1
            Tu *= F(rule, cell, x, q, True)[0]
            Tp *= F(rule, cell, x, q, False)[0]
        pu, pp = L.fisher_bound(Tu), L.fisher_bound(Tp)
        ps.append(pu)
        bad += pu < 0.001
        bad_pt += pp < 0.001
    n = len(pk['packets'])
    tot += n
    tot_bad += bad
    tot_bad_pt += bad_pt
    ps.sort()
    out['calibration'][f'{rule}/{cell[0]}/{cell[1]}/{cell[2]}'] = dict(
        n=n, decision_p_below_001=bad, point_p_below_001=bad_pt, share_below_05=sum(p < 0.05 for p in ps) / n,
        p_q10=ps[n // 10], p_median=ps[n // 2], discarded=pk['discarded'])
out['calibration_total'] = dict(n=tot, decision_p_below_001=tot_bad, point_p_below_001=tot_bad_pt,
                                share=tot_bad / tot,
                                max_cell_share=max(v['decision_p_below_001'] / v['n'] for v in out['calibration'].values()))
cal_ok = out['calibration_total']['share'] <= 0.002 and out['calibration_total']['max_cell_share'] <= 0.01
ctrl_ok = out['rules']['N1']['verdict'] == 'compatible'
out['checks'] = dict(calibration_ok=cal_ok, control_not_excluded=out['rules']['N1']['verdict'] != 'excluded',
                     control_compatible=ctrl_ok)
out['class_excluded'] = all(out['rules'][r]['verdict'] == 'excluded' for r in L.CLASS)
out['core_class_excluded'] = all(out['rules'][r]['verdict'] == 'excluded' for r in L.CORE)
json.dump(out, open(L.OUT / 'decision.json', 'w'), indent=1)

print('eye forks', eye)
print('checks', out['checks'], out['calibration_total'])
for rule in L.RULES:
    r = out['rules'][rule]
    print(f"{rule} {r['name'][:44]:44s} corrected p={r['corrected_p']:.3g} min p={r['min_p_decision']:.3g} {r['verdict']}")
print('class excluded', out['class_excluded'], 'core excluded', out['core_class_excluded'])
