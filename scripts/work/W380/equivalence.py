"""Recount full-message equivalence of already sealed W380 winners."""

from itertools import product
from pathlib import Path
import sys
import time

from method import FRAME, LENGTHS, RESULTS, ROOT, check, load, physical, pin, undertake
from packets import bodies, dump
from rank import CONDITIONS, MENUS
from replay import naming_menu

sys.path.insert(0, str(ROOT / 'scripts/work'))
from W380.run import checked, manifest, open_manifest
from W380.diagnose import freeze

TARGET = 1007


def recount(item, answer, report, deadline):
    vectors = list(map(bytes.fromhex, item['vectors']))
    truth = bytes.fromhex(answer['truth'])
    key, ring = answer['key'], answer['ring']
    known = ring['lambda_']
    expected = bytes(known[s] for s in truth)
    charts = naming_menu(item)[1]
    alternatives = {tuple(w) for tag, menu in product(CONDITIONS, MENUS)
                    for w in report['picks'][tag]['full'][menu]['winners']}
    accurate = {}
    for i, j in sorted(alternatives):
        if i % 16 == 0:
            check(deadline)
        named = bytes(charts[j][s] for s in vectors[i])
        primary = sum(a == b for a, b in zip(expected, named))
        independent = sum(charts[j][s] == known[t] for row, tokens in zip(bodies(vectors[i]), bodies(truth))
                          for s, t in zip(row, tokens))
        assert len(named) == len(expected) == sum(LENGTHS) and primary == independent
        accurate[(i, j)] = primary
    results = {}
    worsts = set()
    for tag, menu in product(CONDITIONS, MENUS):
        ranked = sorted((accurate[tuple(w)], tuple(w)) for w in report['picks'][tag]['full'][menu]['winners'])
        low, pair = ranked[0]
        worsts.add(pair)
        results.setdefault(tag, {})[menu] = dict(minimum=low, maximum=ranked[-1][0],
                                                 all_at_least_98=low >= TARGET, tied_winners=len(ranked))
    ciphertext = [[FRAME, *body] for body in answer['cipher']]
    for i, j in sorted(worsts):
        chart = charts[j]
        site_order = sorted(item['sites'], key=chart.__getitem__)
        old = [known[s] for s in site_order]
        changed_key = dict(key, read=[key['read'][p] for p in old],
                           transpositions=[key['transpositions'][p] for p in old])
        changed_ring = dict(ring, lambda_=[chart.get(s, -1) for s in range(83)])
        assert physical(changed_key, changed_ring, vectors[i], answer['retained_witnesses'][i]) == ciphertext
    return dict(accuracy=results, comparisons=len(accurate) * sum(LENGTHS), worst_replays=len(worsts))


def run():
    start = time.monotonic()
    p = manifest('sealed')
    a = manifest('adaptive_sealed')
    frozen = freeze('equivalence', primary=p, adaptive=a, program=Path(__file__))
    rows = []
    for mode, source, earlier in [('primary', p, RESULTS / 'fragments.json'),
                                  ('adaptive', a, RESULTS / 'adaptive.json')]:
        seal = load(source)
        parent = seal['disclosures'] if mode == 'primary' else seal['inputs']
        disclosure = checked(parent)
        evaluator = open_manifest('evaluator' if mode == 'primary' else 'adaptive_evaluator',
                                  disclosure['evaluator_commitment'])
        track = {row['packet']: row for row in load(earlier)['rows']}
        grading_rows = load(RESULTS / ('primary.json' if mode == 'primary' else 'adaptive.json'))['rows']
        for graded in grading_rows:
            n = graded['packet']
            key = str(n)
            row = dict(packet=n, mode=mode, status=graded['status'], cpu=track.get(n, graded)['cpu'])
            rows.append(row)
            if key not in seal['forecasts']:
                continue
            item = checked(disclosure['inputs'][key])
            answer = checked(evaluator['answers'][key])
            report = checked(seal['forecasts'][key])
            outcome = undertake(row, 'equivalence', lambda deadline: recount(item, answer, report, deadline))
            if outcome is not None:
                row['equivalence'] = outcome
    dump(RESULTS / 'equivalence.json', dict(rows=rows, freeze=frozen, target=TARGET,
                                          wall_seconds=time.monotonic()-start))
    print('full-message recount', sum('equivalence' in r for r in rows), 'sealed packets', flush=True)


if __name__ == '__main__':
    run()
