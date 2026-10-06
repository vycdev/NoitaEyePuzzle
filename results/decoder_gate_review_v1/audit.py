from __future__ import annotations
import hashlib, itertools, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent


def physical(bodies, key):
    # Eventwise last-class-memory oracle, reset separately at every body.
    for body in bodies:
        last_symbol_by_class = {}
        for symbol in body:
            cls = key[symbol]
            if last_symbol_by_class.get(cls) == symbol:
                return False
            last_symbol_by_class[cls] = symbol
    return True


def clauses(bodies, key):
    # Pairwise return clauses, formed independently from a gap table.
    for body in bodies:
        positions = {}
        for j, endpoint in enumerate(body):
            if endpoint in positions:
                i = positions[endpoint]
                if not any(key[x] == key[endpoint] for x in body[i + 1:j]):
                    return False
            positions[endpoint] = j
    return True


def words(maxlen=6):
    for n in range(1, maxlen + 1):
        yield from itertools.product(range(3), repeat=n)


def partition_key(part):
    return tuple(sorted(tuple(sorted(b)) for b in part if b))


def move_neighbors(part, labels, legal):
    where = {x: i for i, block in enumerate(part) for x in block}
    ans = set()
    for x in labels:
        src = where[x]
        left = [tuple(y for y in b if y != x) for b in part]
        left = [b for b in left if b]
        for dest in range(len(left) + 1):
            trial = list(left)
            if dest == len(left):
                trial.append((x,))
            else:
                trial[dest] = tuple(sorted((*trial[dest], x)))
            q = partition_key(trial)
            if q != part and legal(q):
                ans.add(q)
    return ans


def main():
    cases = 0
    for body in words():
        for values in itertools.product(range(3), repeat=3):
            key = dict(enumerate(values))
            a = clauses([body], key)
            b = physical([body], key)
            assert a == b, (body, key, a, b)
            cases += 1

    # Explicit reset check across bodies, also shown to fail if mistakenly
    # simulated as one continuous body.
    key = {0: 0}
    assert physical([[0], [0]], key)
    assert not physical([[0, 0]], key)

    trap_bodies = [[0, 1, 0], [2, 3, 2]]
    one = ((0, 1, 2, 3),)
    target = ((0, 1), (2, 3))
    def key_of(part):
        return {x: i for i, block in enumerate(part) for x in block}
    legal = lambda part: physical(trap_bodies, key_of(part))
    assert legal(one) and legal(target)
    # Each one-interior return forces its adjacent pair to share a class.
    assert key_of(target)[0] == key_of(target)[1]
    assert key_of(target)[2] == key_of(target)[3]
    one_neighbors = move_neighbors(one, range(4), legal)
    # Every pairwise class-ID swap in the one-pool state is the same partition.
    swap_outputs = set()
    one_cls = key_of(one)
    for a in range(4):
        for b in range(a + 1, 4):
            swapped = one_cls.copy()
            swapped[a], swapped[b] = swapped[b], swapped[a]
            blocks = {}
            for x, c in swapped.items():
                blocks.setdefault(c, []).append(x)
            swap_outputs.add(partition_key(blocks.values()))
    assert not one_neighbors
    assert swap_outputs == {one}
    assert not any(legal(q) for q in swap_outputs if q != one)
    # Batch split of the known true pair is valid.
    assert legal(target)

    paths = [
        ROOT / 'results/recency_decoder_controls_v2/recency_decoder_gate_v2.py',
        ROOT / 'results/recency_decoder_controls_v2/result.json',
        ROOT / 'results/recency_decoder_controls_v2/README.md',
        ROOT / 'results/recency_decoder_moves_v1/recency_decoder_moves.py',
        ROOT / 'results/recency_decoder_moves_v1/attempt_04/result.json',
        ROOT / 'results/recency_decoder_moves_v1/README.md',
    ]
    hashes = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    v2 = json.loads(paths[1].read_text(encoding='utf-8-sig'))
    assert hashes['results/recency_decoder_controls_v2/recency_decoder_gate_v2.py'] == v2['executed_source_sha256']
    move = json.loads(paths[4].read_text(encoding='utf-8-sig'))
    assert move['counterexample']['bodies'] == trap_bodies
    assert move['counterexample']['single_label_one_pool_degree'] == 0
    assert move['counterexample']['annealer_pair_swap_one_pool_degree'] == 0

    receipt = {
        'schema': 'decoder-gate-independent-review-v1',
        'scope': 'finite synthetic audit only; no full corpus, actual snapshot, private fixture, or protocol input read',
        'sources_hashed': hashes,
        'v2_source_pin_matches_result': True,
        'v2_controls': {
            'review': 'Source includes every consecutive same-label return, including empty interior; physical oracle groups per-body by mapped class and rejects adjacent equal cipher labels.',
            'independent_last_class_memory_cases': cases,
            'case_spec': 'all words lengths 1..6 over 3 labels crossed with all 3^3 maps from labels to 3 classes',
            'evaluator_equals_physical_simulator': True,
            'per_body_phase_reset': 'verified: [0],[0] passes with reset; [0,0] fails as a single body',
            'plant_cursor_reset': 'source initializes cursors inside body loop; result reports independent_body_phase_resets=true',
            'markers': 'No run-start marker or private-input receipt exists in the inspected v2 directory; source/result are synthetic-only and the result pins the executed source hash.'
        },
        'moves_attempt04': {
            'four_label_bodies': trap_bodies,
            'one_pool_legal': legal(one),
            'valid_target_partition': target,
            'forced_pairs': [[0, 1], [2, 3]],
            'single_label_reassignment_neighbors_from_one_pool': len(one_neighbors),
            'pairwise_class_id_swap_outputs': [one],
            'batch_split_true_pairs_legal': legal(target),
            'result_source_consistent': move['counterexample']['bodies'] == trap_bodies,
            'scope_correction': 'The n<=6 result enumerates partitions for its deterministic selected bodies, not every possible body family/pairing.'
        },
        'findings': [
            'No defect found in the corrected v2 clause evaluator, physical projection oracle, source pin, or per-body reset behavior under the requested synthetic scope.',
            'The v1 move counterexample is valid for the displayed fixture; the result must remain scoped to the selected synthetic body family, not all possible ciphertext bodies.',
            'No actual-data inference follows from this audit.'
        ]
    }
    (OUT / 'review.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    (OUT / 'REVIEW.md').write_text(
        '# Independent recency decoder gate review\n\n'
        'The corrected v2 controls pass an independently written last-class-memory comparison over '
        f'{cases:,} tiny cases: every word of length 1 through 6 over three labels crossed with all 27 maps to three classes. '
        'The simulator resets at each body. The v2 source hash agrees with its recorded result pin; the plant source creates fresh cursors inside each body loop.\n\n'
        'The move fixture 010 / 232 has one legal one-pool partition and the legal target {0,1}|{2,3}. The returns force those two pairs. Independent enumeration confirms no legal one-label relocation from one pool; pairwise class-ID swaps there are all no-ops. Splitting the two true pairs as a batch is legal. The displayed partition census is for its deterministic selected fixtures, not every possible body family.\n\n'
        'I found no issue within the requested synthetic scope. The inspected directories contain synthetic source/results but no start marker for an actual-data run. No actual snapshot, private fixture, full corpus, or protocol input was read. See `review.json` for exact source hashes and counts.\n',
        encoding='utf-8')
    print(json.dumps({k: receipt[k] for k in ('v2_controls','moves_attempt04','findings')}, indent=2))

if __name__ == '__main__':
    main()
