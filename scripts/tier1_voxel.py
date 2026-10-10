"""A25 cheap screen: consecutive trigrams as fixed base-5 voxel coordinates."""
import argparse
import hashlib
import json
from pathlib import Path
import random


def metrics(messages, labels):
    near = energy = positive = edges = turns = 0
    for message in messages.values():
        coords = [(labels[v] // 25, (labels[v] // 5) % 5, labels[v] % 5)
                  for v in message['values'][16:]]
        steps = [tuple(b[k] - a[k] for k in range(3))
                 for a, b in zip(coords, coords[1:])]
        for step in steps:
            near += sum(abs(x) for x in step) <= 1
            energy += sum(x*x for x in step)
        positive += sum(sum(a[k]*b[k] for k in range(3)) > 0
                        for a, b in zip(steps, steps[1:]))
        edges += len(steps)
        turns += max(0, len(steps)-1)
    return {'near_neighbor_steps': near, 'negative_squared_step_sum': -energy,
            'positive_consecutive_step_dots': positive}, edges, turns


def upper_ranks(rows, metric):
    # Every row, including observed, is processed identically. Ties are conservative.
    ordered = sorted(rows[i][metric] for i in range(len(rows)))
    import bisect
    return [len(rows)-bisect.bisect_left(ordered, row[metric]) for row in rows]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=202610100025)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    source = root/'data/derived/messages.json'
    messages = json.loads(source.read_text(encoding='utf8'))['messages']
    actual, edges, turns = metrics(messages, list(range(83)))
    rng = random.Random(args.seed)
    rows = [actual]
    for _ in range(args.nulls):
        labels = list(range(83)); rng.shuffle(labels)
        row, e, t = metrics(messages, labels)
        assert (e, t) == (edges, turns)
        rows.append(row)
    rank_columns = {name: upper_ranks(rows, name) for name in actual}
    best_ranks = [min(column[i] for column in rank_columns.values())
                  for i in range(len(rows))]
    exceedances = sum(rank <= best_ranks[0] for rank in best_ranks[1:])
    p = (exceedances+1)/len(rows)
    result = {
        'idea': 'A25', 'tier': 1,
        'status': 'SIGNAL' if p <= .01 else 'NOTHING',
        'hypothesis': 'Canonical trigram digits are coordinates of a smooth 3D path.',
        'expected': 'Unusually many near steps or aligned consecutive steps, or low total step energy.',
        'duplicate_check': 'No voxel/Manhattan/3D-path test found in the named research-map ledger; A25 was untested.',
        'input': {'path': 'data/derived/messages.json', 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()},
        'framing': 'All nine exposed canonical streams, first16 labels removed per message, no joins across messages.',
        'coordinates': '[v//25, (v//5)%5, v%5] without an optimized coordinate substitution.',
        'menu': 'Three fixed metrics. Axis permutations, rigid coordinate reflection and reversal give the same metrics and are deduplicated.',
        'retained_labels': sum(len(m['values'][16:]) for m in messages.values()),
        'edges': edges, 'consecutive_step_pairs': turns, 'observed': actual,
        'individual_add_one_tails': {name: rank_columns[name][0]/len(rows) for name in actual},
        'null_means': {name: sum(row[name] for row in rows[1:])/args.nulls for name in actual},
        'null': {'trials': args.nulls, 'seed': args.seed,
                 'policy': 'One common uniform permutation of labels0..82 across all messages; equality/no-repeats/shared headers preserved.',
                 'whole_menu_rule': 'Minimum upper-tail rank over three metrics, ranks formed symmetrically over observed and all null rows; calibrate that minimum against null minima.',
                 'exceedances': exceedances, 'add_one_tail': p},
        'limitations': ['No coordinate rule supplied by a developer or asset.',
                        'No point-cloud size/alphabet occupancy claim: the matched null preserves the known83-label restriction.',
                        'This screen does not exclude spatial encodings with other mappings, states or framing.'],
        'regeneration': f'python scripts/tier1_voxel.py --nulls {args.nulls} --seed {args.seed}',
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    output = root/'results/tier1_voxel_20261010'; output.mkdir(parents=True, exist_ok=True)
    generated = output/'generated'; generated.mkdir(exist_ok=True)
    bulk = generated/'metric_rows.json'; bulk.write_text(json.dumps(rows)+'\n', encoding='utf8')
    result['generated'] = {'path': str(bulk.relative_to(root)), 'size_bytes': bulk.stat().st_size,
                           'sha256': hashlib.sha256(bulk.read_bytes()).hexdigest()}
    (output/'RESULT.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf8', newline='\n')
    print(json.dumps({'idea': 'A25', 'status': result['status'], 'observed': actual,
                      'individual_tails': result['individual_add_one_tails'], 'p': p}))


if __name__ == '__main__':
    main()
