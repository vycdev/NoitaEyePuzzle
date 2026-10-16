"""Exhaust the finite affine punctured-rank actions; no actual messages."""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/punctured_affine_rank_preflight_20261016/RESULT.json'


def main():
    removed = []
    for x in range(83):
        cards = list(range(83))
        cards.remove(x)
        removed.append(cards)
    valid = []
    images = Counter()
    oracle_checks = 0
    no_self = 0
    witness_digest = hashlib.sha256()
    for a in range(82):
        for b in range(82):
            outputs = []
            for x in range(83):
                q = (a * x + b) % 82
                y = q + int(q >= x)
                assert y == removed[x][q]
                assert y != x
                oracle_checks += 1
                no_self += 1
                outputs.append(y)
            size = len(set(outputs))
            images[size] += 1
            if size == 83:
                assert a == 1
                assert all(y == (x + b + 1) % 83 for x, y in enumerate(outputs))
                valid.append((a, b))
            else:
                seen = {}
                for x, y in enumerate(outputs):
                    if y in seen:
                        witness_digest.update(bytes((a, b, seen[y], x, y)))
                        break
                    seen[y] = x
    assert valid == [(1, b) for b in range(82)]
    source = Path(__file__).read_bytes()
    result = {
        'status': 'NO_NEW_PERMUTATION_ACTION_ONLY_CYCLIC_WHEEL_ALIAS',
        'pairs_exhausted': 82 * 82, 'states_per_pair': 83,
        'literal_removed_list_oracle_checks': oracle_checks,
        'no_self_checks': no_self, 'bijective_pairs': len(valid),
        'bijective_multipliers': [1], 'all_82_biases_bijective_for_a1': True,
        'invalid_pairs': 82 * 81,
        'image_size_histogram': dict(sorted(images.items())),
        'first_collision_stream_sha256': witness_digest.hexdigest(),
        'cyclic_identity': 'f_b(x) = (x+b+1) mod83 for a=1, every b and x',
        'actual_or_source_inputs_read': 0, 'actual_key_trials': 0,
        'actual_plaintext': 0, 'fitted_key_recovery_credit': 0,
        'scope': 'Complete a,b in0..81 for the fixed83-state punctured affine rank formula.',
        'limits': ['Nonbijective state-merging versions remain untested as a different transducer family.',
                   'The cyclic alias inherits only prior exact wheel-test scopes; this is no new blanket cyclic-cipher exclusion.'],
        'executed_source': {'path': Path(__file__).relative_to(ROOT).as_posix(),
                            'bytes': len(source), 'sha256': hashlib.sha256(source).hexdigest()},
        'command_used': 'python scripts/punctured_affine_rank_preflight.py',
    }
    if OUT.exists():
        raise SystemExit('Preserve existing receipt; use a fresh output destination for reproduction.')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
