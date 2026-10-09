"""Exact maximum character mass for fixed shuffled homophone pools."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import time

import shuffled_pool_pair_bound as pairs

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/pool_frequency_bound_v1'
INPUT = 'scratch/luna_first_eight_input_v1.json'
BRIEF = 'scratch/luna_breadth_brief_v3.md'
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    with Path(path).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write('\n')


def weighted_cliques(adj, weights, seconds=60):
    """Enumerate maximal cliques by pivoted Bron-Kerbosch; weights nonnegative."""
    assert len(adj) == len(weights) and all(w >= 0 for w in weights)
    end = time.monotonic() + seconds
    best, witness, count = 0, [], 0
    digest = hashlib.sha256()

    def visit(chosen, candidates, excluded, mass):
        nonlocal best, witness, count
        if time.monotonic() > end:
            raise TimeoutError('Incomplete enumeration supplies no upper bound')
        if not (candidates | excluded):
            count += 1
            clique = sorted(chosen)
            digest.update((','.join(map(str, clique)) + ':' + str(mass) + '\n').encode())
            if mass > best:
                best, witness = mass, clique
            return
        union = candidates | excluded
        pivot = max((v for v in range(len(weights)) if union >> v & 1),
                    key=lambda v: (candidates & adj[v]).bit_count())
        choices = candidates & ~adj[pivot]
        while choices:
            bit = choices & -choices
            v = bit.bit_length() - 1
            choices ^= bit
            visit(chosen + [v], candidates & adj[v], excluded & adj[v], mass + weights[v])
            candidates &= ~bit
            excluded |= bit

    visit([], (1 << len(weights)) - 1, 0, 0)
    return {'maximum_mass': best, 'attaining_clique': witness,
            'maximal_cliques': count, 'ordered_clique_sha256': digest.hexdigest()}


def graph(bodies, labels):
    adj = [0] * labels
    for a, b in itertools.combinations(range(labels), 2):
        if pairs.pair_conflict(bodies, a, b) is None:
            adj[a] |= 1 << b
            adj[b] |= 1 << a
    counts = Counter(x for row in bodies for x in row)
    return adj, [counts[x] for x in range(labels)]


def controls():
    OUT.mkdir(exist_ok=True)
    assert not (OUT / 'CONTROLS.json').exists(), 'Do not overwrite completed controls'
    edge_list = list(itertools.combinations(range(5), 2))
    cases = 0
    for mask in range(1 << len(edge_list)):
        adj = [0] * 5
        for i, (a, b) in enumerate(edge_list):
            if mask >> i & 1:
                adj[a] |= 1 << b
                adj[b] |= 1 << a
        weights = [1 + (mask * (v + 3) + v * 7) % 17 for v in range(5)]
        oracle = 0
        clique_count = 0
        for subset in range(1, 32):
            chosen = [v for v in range(5) if subset >> v & 1]
            if all(adj[a] >> b & 1 for a, b in itertools.combinations(chosen, 2)):
                outside = [v for v in range(5) if not subset >> v & 1]
                if not any(all(adj[v] >> a & 1 for a in chosen) for v in outside):
                    clique_count += 1
                oracle = max(oracle, sum(weights[v] for v in chosen))
        found = weighted_cliques(adj, weights)
        assert found['maximum_mass'] == oracle
        assert found['maximal_cliques'] == clique_count
        cases += 1
    plants = []
    for seed in (83091, 83092, 83093, 83094):
        rng = random.Random(seed)
        labels = list(range(83))
        rng.shuffle(labels)
        pools, offset = [], 0
        for size in [4, 4] + [3] * 25:
            pools.append(labels[offset:offset + size])
            offset += size
        bodies, class_counts = [], Counter()
        for n in LENGTHS:
            bags = [rng.sample(pool, len(pool)) for pool in pools]
            cursors = [rng.randrange(len(pool)) for pool in pools]
            body = []
            for _ in range(n):
                c = rng.randrange(len(pools))
                if cursors[c] == len(bags[c]):
                    bags[c] = rng.sample(pools[c], len(pools[c]))
                    cursors[c] = 0
                body.append(bags[c][cursors[c]])
                cursors[c] += 1
                class_counts[c] += 1
            bodies.append(body)
        adj, weights = graph(bodies, 83)
        assert all(adj[a] >> b & 1 for pool in pools for a, b in itertools.combinations(pool, 2))
        found = weighted_cliques(adj, weights)
        assert max(class_counts.values()) <= found['maximum_mass']
        assert sum(weights) == 914
        plants.append({'seed': seed, 'largest_true_class': max(class_counts.values()), **found})
    save(OUT / 'CONTROLS.json', {'status': 'PASS', 'complete_five_vertex_graphs': cases,
         'known_key_plants': plants, 'scope': 'Visible validation of a bound, not unknown-key recovery or blindness.'})
    print(json.dumps({'status': 'PASS', 'oracle_graphs': cases, 'known_key_plants': len(plants)}))


def freeze():
    protocol = json.loads((OUT / 'PROTOCOL.json').read_text())
    assert protocol['status'] == 'PRE_INPUT_PROTOCOL'
    assert json.loads((OUT / 'CONTROLS.json').read_text())['status'] == 'PASS'
    pins = {name: sha(ROOT / name) for name in [
        'scripts/pool_frequency_bound.py', 'scripts/shuffled_pool_pair_bound.py',
        'scripts/cyclic_pool_pair_bound.py', 'results/pool_frequency_bound_v1/PROTOCOL.json',
        'results/pool_frequency_bound_v1/CONTROLS.json', 'results/pool_frequency_bound_v1/SOURCE_REVIEW.json']}
    matches = re.findall(r'^SHA256:\s*([a-f0-9]{64})\s*$', (ROOT / BRIEF).read_text(encoding='utf-8-sig'), re.M)
    assert len(matches) == 1
    save(OUT / 'FROZEN.json', {'status': 'FROZEN_BEFORE_NEW_COUNT_TEST',
         'utc': datetime.now(timezone.utc).isoformat(), 'source_sha256': pins,
         'input_sha256_from_existing_brief': matches[0]})
    print('FROZEN')


def actual():
    frozen = json.loads((OUT / 'FROZEN.json').read_text())
    assert all(sha(ROOT / name) == value for name, value in frozen['source_sha256'].items())
    save(OUT / 'STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
         'freeze_sha256': sha(OUT / 'FROZEN.json'), 'input': INPUT,
         'scope': 'Reused first eight bodies, no new ninth input or held-out claim.'})
    blob = (ROOT / INPUT).read_bytes()
    assert hashlib.sha256(blob).hexdigest() == frozen['input_sha256_from_existing_brief']
    rows = json.loads(blob.decode('utf-8-sig'))['body_rows']
    assert [n for n, _ in rows] == NAMES and [len(r) for _, r in rows] == LENGTHS
    bodies = [r for _, r in rows]
    assert all(type(x) is int and 0 <= x < 83 for row in bodies for x in row)
    adj, weights = graph(bodies, 83)
    assert all(w > 0 for w in weights) and sum(weights) == 914
    try:
        result = weighted_cliques(adj, weights)
    except TimeoutError:
        save(OUT / 'RESULT.json', {'status': 'UNKNOWN_CAP', 'upper_bound': None})
        print('UNKNOWN_CAP; no upper bound')
        return
    m = result['maximum_mass']
    # L letters + S spaces = N; W words = S+B under ordinary spacing.
    # If L/W <= 8, then S >= ceil((N-8B)/9) = 95.
    threshold = (914 - 8 * len(bodies) + 8) // 9
    result.update(status='COMPLETE_BOUND', weights=weights,
        adjacency=[format(mask, 'x') for mask in adj],
        compatible_edges=sum(mask.bit_count() for mask in adj) // 2,
        events=914, bodies=8, input_sha256=hashlib.sha256(blob).hexdigest(),
        spaced_source_required_spaces=threshold,
        spaced_mean_word_length_at_most8_excluded=m < threshold,
        minimum_spaced_mean_word_length_fraction=[914-m, m+8],
        scope='One fixed character per class; shared disjoint pools, shuffled only after exhaustion. No key, text or language inferred.')
    save(OUT / 'RESULT.json', result)
    print(json.dumps({k: result[k] for k in ['status', 'maximum_mass', 'maximal_cliques', 'compatible_edges', 'spaced_source_required_spaces', 'spaced_mean_word_length_at_most8_excluded']}))


if __name__ == '__main__':
    assert __debug__, 'Assertions required'
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls', 'freeze', 'actual'])
    args = parser.parse_args()
    {'controls': controls, 'freeze': freeze, 'actual': actual}[args.mode]()
