"""Check every carried vector and naming assignment against 98% accuracy."""

from pathlib import Path
import sys
import time

from method import ALPHABET, RESULTS, ROOT, check, load, pin, undertake
from packets import dump
from replay import naming_menu

sys.path.insert(0, str(ROOT / 'scripts/work'))
from W380.run import checked, manifest, open_manifest
from W380.diagnose import freeze
from W380.dose import popcount
from W380.equivalence import TARGET


def thresholds(item, answer, deadline):
    ring = answer['ring']['lambda_']
    truth = bytes.fromhex(answer['truth'])
    labels = bytes(ring[s] for s in truth)
    hidden, maps = naming_menu(item)
    sites = item['sites']
    known = [s for s in sites if item['mapping'][s] >= 0]
    names = item['hidden_names']
    gold, = (i for i, chart in enumerate(maps) if all(chart[s] == ring[s] for s in sites))
    name_masks = [sum(1 << i for i, name in enumerate(labels) if name == j) for j in range(len(ALPHABET))]
    choices = [tuple(chart[s] for s in hidden) for chart in maps]
    hit = dict(true_chart_pass=0, wrong_chart_pass=0, true_chart_minimum=len(truth), wrong_chart_maximum=0,
               counted=0, menu_vectors=len(item['vectors']))
    matrix = [[0] * len(ALPHABET) for _ in range(83)]
    for i, raw in enumerate(item['vectors']):
        if i % 16 == 0:
            check(deadline)
        sites_at = [0] * 83
        for pos, (s, n) in enumerate(zip(bytes.fromhex(raw), labels)):
            sites_at[s] |= 1 << pos
            matrix[s][n] += 1
        count = sum(matrix[s][item['mapping'][s]] for s in known)
        other = sum(popcount(sites_at[s] & name_masks[item['mapping'][s]]) for s in known)
        assert count == other
        mask_count = {s: {k: popcount(sites_at[s] & name_masks[k]) for k in names} for s in hidden}
        assert all(matrix[s][k] == mask_count[s][k] for s in hidden for k in names)
        for chart, order in enumerate(choices):
            value = count + sum(matrix[s][k] for s, k in zip(hidden, order))
            literal = other + sum(mask_count[s][k] for s, k in zip(hidden, order))
            assert value == literal
            if chart == gold:
                hit['true_chart_pass'] += value >= TARGET
                hit['true_chart_minimum'] = min(value, hit['true_chart_minimum'])
            else:
                hit['wrong_chart_pass'] += value >= TARGET
                hit['wrong_chart_maximum'] = max(value, hit['wrong_chart_maximum'])
        for col in matrix:
            col[:] = [0] * len(ALPHABET)
        hit['counted'] += len(choices)
    hit['naming_only'] = hit['true_chart_pass'] == hit['menu_vectors'] and hit['wrong_chart_pass'] == 0
    return hit


def run():
    start = time.monotonic()
    prior = RESULTS / 'equivalence.json'
    frozen = freeze('threshold', program=Path(__file__), parent=prior)
    comparisons = load(prior)
    primary = load(manifest('disclosures'))
    adaptive = load(manifest('adaptive_inputs'))
    options = dict(primary=(primary['inputs'], open_manifest('evaluator', primary['evaluator_commitment'])['answers']),
                   adaptive=(adaptive['inputs'], open_manifest('adaptive_evaluator', adaptive['evaluator_commitment'])['answers']))
    rows = []
    for previous in comparisons['rows']:
        row = dict(packet=previous['packet'], mode=previous['mode'], status=previous['status'], cpu=previous['cpu'])
        rows.append(row)
        if 'equivalence' not in previous:
            continue
        key = str(row['packet'])
        packet, answer = (checked(entries[key]) for entries in options[row['mode']])
        values = undertake(row, 'threshold', lambda deadline: thresholds(packet, answer, deadline))
        if values is not None:
            row['threshold'] = values
    dump(RESULTS / 'threshold.json', dict(rows=rows, freeze=frozen, target=TARGET,
                                        wall_seconds=time.monotonic()-start))
    print('threshold tally', sum(row['threshold']['counted'] for row in rows if 'threshold' in row), flush=True)


if __name__ == '__main__':
    run()
