"""Independent generated checks and a length-only historical framing proof."""
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import random
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def get(relative):
    return json.loads((ROOT / relative).read_bytes())


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write('\n')


def sparse_consistency(events, modulus, cipher_count, body_count):
    basis, consistent = {}, True
    for body, position, cipher, plain in events:
        row = {cipher: 1, cipher_count + body: modulus-1,
               cipher_count + body_count + plain: modulus-1}
        rhs = position % modulus
        while row:
            pivot = max(row)
            if pivot not in basis:
                inv = pow(row[pivot], -1, modulus)
                basis[pivot] = ({k: v*inv % modulus for k, v in row.items()}, rhs*inv % modulus)
                break
            other, value = basis[pivot]
            multiple = row[pivot]
            rhs = (rhs - multiple*value) % modulus
            for k, v in other.items():
                row[k] = (row.get(k, 0) - multiple*v) % modulus
                if row[k] == 0:
                    del row[k]
        else:
            if rhs:
                consistent = False
    return consistent, len(basis)


def main():
    if sys.flags.optimize:
        raise RuntimeError('Assertions must be enabled')
    dependencies = [Path(__file__), ROOT / 'results/historical_fractionation_rule_v1/synthetic_control.py',
        ROOT / 'results/recency_plaintext_runs_v1/forced_run_controls.py',
        ROOT / 'results/offset_rotor_coupling_corrected_v1/structural_condition_corrected.py']
    save('CONTROL_REVIEW_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'source_pins': {p.relative_to(ROOT).as_posix(): sha(p) for p in dependencies},
        'menu': 'Independent triple-implies-equality oracle on all three-label words lengths1..6 and five partitions; all historical column permutations widths1..5 and lengths0..25; sparse linear algebra replay of corrected83label/24class rotor plant atseed2026100708 and its fixed mutation; strict pair/triple parity from previously published eight body lengths for common marker inclusion0or1.',
        'scope': 'Generated controls and archived length metadata only. No actual or derived message sequences, public book, private fixture or ninth read. Historical and forced-run producer directories lack separate pre-execution source-pin markers; this independent review pins their current source before checking it.'})
    save('CONTROL_REVIEW_EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat()})
    # Independent physical projection and fixed list of all partitions.
    partitions = [(0,0,0), (0,0,1), (0,1,0), (0,1,1), (0,1,2)]
    total, legal, implications = 0, 0, 0
    for length in range(1, 7):
        for word in itertools.product(range(3), repeat=length):
            for mapping in partitions:
                total += 1
                projections = defaultdict(list)
                for c in word:
                    projections[mapping[c]].append(c)
                if any(a == b for seq in projections.values() for a,b in zip(seq, seq[1:])):
                    continue
                legal += 1
                for i in range(length-2):
                    if word[i] == word[i+2] and word[i] != word[i+1]:
                        assert len({mapping[c] for c in word[i:i+3]}) == 1
                        implications += 1
    reported = get('results/recency_plaintext_runs_v1/FORCED_RUN_RESULT.json')['exhaustive_controls']
    assert legal == reported['legal_word_partition_cases'] == 363
    assert implications == reported['aba_implication_checks'] == 474
    # Historical transformation compared with an independent index permutation.
    p = ROOT / 'results/historical_fractionation_rule_v1/synthetic_control.py'
    spec = importlib.util.spec_from_file_location('historical_control', p)
    historical = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(historical)
    transpositions = 0
    for width in range(1, 6):
        for order in itertools.permutations(range(width)):
            column_rank = {col: rank for rank, col in enumerate(order)}
            for length in range(26):
                digits = [i % 5 for i in range(length)]
                permutation = sorted(range(length), key=lambda i: (column_rank[i % width], i // width))
                expected = [digits[i] for i in permutation]
                assert historical.columnar_write(digits, order) == expected
                assert historical.columnar_read(expected, order, width) == digits
                transpositions += 1
    assert historical.pack_trigrams(historical.unpack_trigrams(list(range(125)))) == list(range(125))
    hreport = get('results/historical_fractionation_rule_v1/report.json')['synthetic_control']['result']
    square = historical.keyed_square('ZEBRA')
    cipher = historical.encode('ABCDEF', (2,0,1), square)
    assert cipher == hreport['cipher_trigrams'] and historical.decode(cipher, (2,0,1), square) == 'ABCDEF'
    dimensions = get('results/eye_context_exploration_v1/STARTED.json')
    lengths = dimensions['body_lengths']
    assert lengths == [98,102,117,101,136,123,118,119]
    parity = [{'included_initial_trigrams': k,
               'odd_body_names': [name for name,n in zip(dimensions['body_names'], lengths) if (n+k)%2],
               'strict_two_coordinate_no_padding_model': 'EXCLUDED'} for k in [0,1]]
    assert all(len(r['odd_body_names']) == 4 for r in parity)
    # Corrected valid injective-Q plant, rebuilt without importing its generator.
    rng = random.Random(2026100708)
    x = list(range(83))
    rng.shuffle(x)
    inverse = {coordinate: label for label, coordinate in enumerate(x)}
    q = rng.sample(range(83), 24)
    offsets = [rng.randrange(83) for _ in lengths]
    plain = [[rng.randrange(24) for _ in range(length)] for length in lengths]
    events = [(b,i,inverse[(i+offsets[b]+q[p])%83],p) for b,row in enumerate(plain) for i,p in enumerate(row)]
    assert all((x[c]-offsets[b]-q[p]-i)%83 == 0 for b,i,c,p in events)
    positive = sparse_consistency(events,83,83,8)
    changed = list(events)
    b,i,c,p = changed[0]
    changed[0] = (b,i,(c+1)%83,p)
    negative = sparse_consistency(changed,83,83,8)
    expected = get('results/offset_rotor_coupling_corrected_v1/RESULT.json')['synthetic_83_label']
    assert offsets == expected['positive_offsets']
    assert positive == (True,113) and negative == (False,113)
    assert positive[1] == expected['positive_elimination_rank'] == expected['negative_elimination_rank']
    cycle = [(0,0,0,0),(0,1,0,1),(0,2,1,0),(0,4,1,1)]
    assert sparse_consistency(cycle,83,2,1) == (False,3)
    result = {'status': 'PASS', 'previous_goal_turn': 'PROGRESS',
        'forced_plaintext_runs': {'assignments_checked': total, 'legal': legal, 'implications': implications,
             'disposition': 'New conditional predicate, but repeating already-empty stationary source menus would add no exclusion. No corpus scan authorized.'},
        'historical_fractionation': {'columnar_cases': transpositions, 'all_125_trigrams_roundtrip': True,
             'historical_example_matches': True, 'length_only_cases': parity,
             'scope': 'Only independently framed two-coordinate substitution, length-preserving columnar transposition and complete triple packing, with no padding, nulls, omissions or cross-body carry. A common decision to include/exclude one initial trigram is allowed here; arbitrary body-specific marker handling is outside scope. Padded variants and other historical methods remain open.',
             'length_metadata_source': 'results/eye_context_exploration_v1/STARTED.json',
             'length_metadata_sha256': sha(ROOT / 'results/eye_context_exploration_v1/STARTED.json')},
        'rotor': {'positive_consistent_and_rank': positive, 'negative_consistent_and_rank': negative,
             'observed_generated_cipher_labels': len({c for _,_,c,_ in events}), 'q_injective_size': len(set(q)),
             'explicit_cycle_residual': 1,
             'scope': 'Independent sparse elimination confirms the corrected generated result. Requires candidate plaintext, not a ciphertext-only Eye exclusion. Original noninjective positive remains withdrawn for the stronger model.'},
        'eye_sequence_access': False, 'eye_solution': False}
    save('CONTROL_REVIEW_RESULT.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
