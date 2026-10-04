"""Known-answer calibration of a latent shared COPY opcode and character map.

This driver reads public references only, never Eye input or a private fixture.
Every winning opcode/map is selected by fitting score, without holdout feedback.
"""
import argparse
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import random
import subprocess

import homophonic_language_search as base

ROOT = Path(__file__).resolve().parents[1]
BASE_SHA = 'b1b0709a5581b4e75328901dda32ce861294ddc46714132fbf313ff0ad7ac1d4'
SETTINGS = {'temperature_start': 20, 'temperature_end': 0.05,
            'swap_probability': 0.2, 'opcode_move_probability': 0.02}


def collapse(bodies, opcode):
    transformed = []
    for body in bodies:
        out = []
        for label in body:
            if label == opcode:
                if not out:
                    return None
                out.append(out[-1])
            else:
                out.append(label)
        transformed.append(out)
    return transformed


def decode(bodies, key, opcode, alphabet):
    """Independent sequential plaintext decoder, not collapsed cipher labels."""
    result = []
    for body in bodies:
        out = []
        for label in body:
            if label == opcode:
                if not out:
                    return None
                out.append(out[-1])
            else:
                out.append(alphabet[key[label]])
        result.append(''.join(out))
    return result


def summary_from_text(texts, weights, alphabet):
    index = {c: i for i, c in enumerate(alphabet)}
    encoded = [[index[c] for c in text] for text in texts]
    return base.full_score(encoded, list(range(len(alphabet))), weights, len(alphabet))


def check_summary(record, bodies, weights, alphabet, prefix):
    key, opcode = record['map'], record['opcode']
    if len(key) != 83 or any(type(k) is not int or not 0 <= k < len(alphabet) for k in key):
        raise ValueError('complete 83-label map required')
    if opcode is not None and (type(opcode) is not int or not 0 <= opcode < 83):
        raise ValueError('opcode must be absent or in 0..82')
    text = decode(bodies, key, opcode, alphabet)
    if text is None:
        if prefix != 'holdout_' or record['holdout_valid'] is not False:
            raise ValueError('invalid initial COPY must be reported')
        if any(record[prefix + f] is not None for f in ('quad_sum', 'entropy', 'score', 'counts')):
            raise ValueError('invalid holdout must have null summary fields')
        return None
    if prefix == 'holdout_' and record['holdout_valid'] is not True:
        raise ValueError('valid holdout must be reported')
    expected = summary_from_text(text, weights, alphabet)
    for f in ('quad_sum', 'entropy', 'score'):
        if not math.isclose(record[prefix + f], expected[f], rel_tol=1e-9, abs_tol=1e-8):
            raise ValueError('independent decoded-string score mismatch: ' + prefix + f)
    if record[prefix + 'counts'] != expected['counts']:
        raise ValueError('independent decoded-string counts mismatch')
    return text


def transform_checks(kernel):
    native = json.loads(subprocess.check_output([str(kernel), '--copy-transform-check'], text=True))
    for case in native['cases']:
        expected = collapse(case['bodies'], case['opcode'])
        assert case['valid'] == (expected is not None)
        assert case['transformed'] == expected
    if len(native['cases']) < 6:
        raise ValueError('at least six literal native transform fixtures required')
    counts = [0, 0]
    single = [tuple(x) for n in range(1, 7) for x in product(range(3), repeat=n)]
    small = [tuple(x) for n in range(1, 4) for x in product(range(3), repeat=n)]
    for family, instances in enumerate(([ [b] for b in single ], ([a, b] for a in small for b in small))):
        for bodies in instances:
            for opcode in range(3):
                ordinary = [c for c in range(3) if c != opcode]
                for values in product(range(2), repeat=2):
                    key = [0] * 83
                    for c, value in zip(ordinary, values):
                        key[c] = value
                    seq = decode(bodies, key, opcode, 'AB')
                    transformed = collapse(bodies, opcode)
                    mapped = None if transformed is None else [''.join('AB'[key[c]] for c in row) for row in transformed]
                    assert seq == mapped
                    counts[family] += 1
    assert counts == [13104, 18252]
    return {'native_literal_cases': len(native['cases']), 'single_body_assignments': counts[0],
            'two_body_reset_assignments': counts[1], 'status': 'TRANSFORM_AND_SEQUENTIAL_DECODER_AGREE'}


def opcode_state_checks(kernel):
    value = json.loads(subprocess.check_output([str(kernel), '--copy-state-check'], text=True))
    bodies = [[0, 82, 82, 1, 82, 2, 82, 82], [3, 82, 4, 82]]
    steps = [('opcode', 0, 82, True), ('substitution', 0, 2, True), ('swap', 1, 2, False),
        ('opcode', 0, None, True), ('swap', 82, 3, True), ('opcode', 0, 1, True),
        ('substitution', 82, 2, True), ('opcode', 0, 82, False),
        ('substitution', 2, 0, False), ('swap', 1, 0, True)]
    if (value['schema'] != 'homophonic-copy-state-check-v1' or value['alphabet_size'] != 3 or
        value['bodies'] != bodies or len(value['steps']) != len(steps)):
        raise ValueError('fixed opcode/cache handoff fixture required')
    weights = [((37 * i + 11) % 101) + .25 * (i % 3) for i in range(81)]

    def check(snapshot, key, opcode):
        if snapshot['map'] != key or snapshot['opcode'] != opcode:
            raise ValueError('opcode snapshot differs from independently constructed state')
        texts = decode(bodies, key, opcode, 'ABC')
        expected = summary_from_text(texts, weights, 'ABC')
        if snapshot['counts'] != expected['counts']:
            raise ValueError('opcode handoff character counts mismatch')
        for field in ('quad_sum', 'entropy', 'score'):
            if not math.isclose(snapshot[field], expected[field], rel_tol=1e-9, abs_tol=1e-8):
                raise ValueError('opcode handoff fullscore mismatch: ' + field)

    key, opcode = [c % 3 for c in range(83)], None
    check(value['initial'], key, opcode)
    for (kind, c, arg, commit), step in zip(steps, value['steps']):
        if (step['kind'], step['c'], step['arg'], step['commit']) != (kind, c, arg, commit):
            raise ValueError('fixed opcode/cache handoff move mismatch')
        proposed_key, proposed_opcode = key.copy(), opcode
        if kind == 'opcode':
            proposed_opcode = arg
        elif kind == 'substitution':
            proposed_key[c] = arg
        else:
            proposed_key[c], proposed_key[arg] = proposed_key[arg], proposed_key[c]
        check(step['proposed'], proposed_key, proposed_opcode)
        if commit:
            key, opcode = proposed_key, proposed_opcode
        check(step['committed'], key, opcode)
    return {'status': 'INDEPENDENT_OPCODE_HANDOFF_FULL_SCORE_PASS', 'moves': len(steps), 'snapshots': 21}


def copy_plant(plain, alphabet, frequencies, seed):
    rng = random.Random(seed)
    cards = list(range(83)); rng.shuffle(cards)
    opcode, cards = cards[0], cards[1:]
    extra = 82 - 2 * len(alphabet)
    total = sum(frequencies.values())
    quotas = [extra * frequencies[c] / total for c in alphabet]
    sizes = [2 + math.floor(q) for q in quotas]
    order = sorted(range(len(alphabet)), key=lambda i: (-(quotas[i] - math.floor(quotas[i])), i))
    for i in order[:82 - sum(sizes)]:
        sizes[i] += 1
    key, pools, at = [0] * 83, {}, 0
    for i, c in enumerate(alphabet):
        pools[c] = cards[at:at + sizes[i]]
        for card in pools[c]:
            key[card] = i
        at += sizes[i]
    bodies = []
    for text in plain:
        body = []
        for i, c in enumerate(text):
            if i and c == text[i-1] and body[-1] != opcode:
                body.append(opcode)
            else:
                body.append(rng.choice([card for card in pools[c] if not body or card != body[-1]]))
        bodies.append(body)
    assert decode(bodies, key, opcode, alphabet) == plain
    return bodies, key, opcode, sizes


def run_search(kernel, alphabet, weights, bodies, args, seed):
    wire = f'HOMOPHONIC_COPY_ANNEAL_V1\n{len(alphabet)}\n{seed} {args.restarts} {args.proposals}\n20 0.05 0.2 0.02\n'
    wire += ' '.join(format(w, '.17g') for w in weights) + '\n6 2\n'
    wire += '\n'.join(str(len(row)) + ' ' + ' '.join(map(str, row)) for row in bodies) + '\n'
    native = json.loads(subprocess.check_output([str(kernel)], input=wire, text=True))
    check_summary(native, bodies[:6], weights, alphabet, 'train_')
    check_summary(native, bodies[6:], weights, alphabet, 'holdout_')
    if len(native['restart_results']) != args.restarts:
        raise ValueError('all restart outcomes required')
    for restart in native['restart_results']:
        check_summary(restart, bodies[:6], weights, alphabet, 'train_')
    winner = max(native['restart_results'], key=lambda r: r['train_score'])
    if (winner['opcode'], winner['map']) != (native['opcode'], native['map']):
        raise ValueError('winner must be earliest best fitting-only state')
    return native


def assess(bodies, plain, true_key, true_opcode, found, alphabet):
    text = decode(bodies, found['map'], found['opcode'], alphabet)
    seen = set(c for row in bodies[:6] for c in row)
    held = set(c for row in bodies[6:] for c in row)
    ordinary_seen = seen - {true_opcode}
    positions = sum(map(len, plain[6:]))
    correct = None if text is None else sum(a == b for p, q in zip(plain[6:], text[6:]) for a, b in zip(p, q))
    return {'holdout_valid': text is not None, 'holdout_character_accuracy': None if correct is None else correct / positions,
        'fit_observed_ordinary_key_accuracy': sum(c != found['opcode'] and found['map'][c] == true_key[c] for c in ordinary_seen) / len(ordinary_seen),
        'ordinary_key_accuracy_denominator': len(ordinary_seen),
        'true_opcode': true_opcode, 'found_opcode': found['opcode'], 'opcode_recovered': found['opcode'] == true_opcode,
        'fit_distinct_labels': len(seen), 'holdout_distinct_labels': len(held), 'all_distinct_labels': len(seen | held),
        'holdout_only_labels': sorted(held - seen),
        'fit_copy_emissions': sum(c == true_opcode for row in bodies[:6] for c in row),
        'holdout_copy_emissions': sum(c == true_opcode for row in bodies[6:] for c in row),
        'fit_distinct_copied_characters': sorted({plain[i][j] for i, row in enumerate(bodies[:6]) for j, c in enumerate(row) if c == true_opcode}),
        'holdout_distinct_copied_characters': sorted({plain[i + 6][j] for i, row in enumerate(bodies[6:]) for j, c in enumerate(row) if c == true_opcode}),
        'exact_holdout_plaintext': text is not None and text[6:] == plain[6:], 'decoded': text}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kernel', type=Path, required=True)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--restarts', type=int, default=12)
    parser.add_argument('--proposals', type=int, default=200000)
    parser.add_argument('--seed', type=int, default=831005)
    args = parser.parse_args(); kernel = args.kernel.resolve()
    if not (1 <= args.restarts <= 256 and 1 <= args.proposals <= 10000000 and args.restarts * args.proposals <= 100000000 and 0 <= args.seed < 2**64 - 10000):
        parser.error('bounded budgets and unsigned seed required')
    base_blob = Path(base.__file__).read_bytes()
    if hashlib.sha256(base_blob).hexdigest() != BASE_SHA:
        raise ValueError('unchanged baseline reference and fullscore routines required')
    checks = {'incremental': base.incremental_check(kernel), 'transform': transform_checks(kernel),
              'opcode_handoff': opcode_state_checks(kernel)}
    if args.self_test:
        print(json.dumps(checks, sort_keys=True)); return
    if args.output is None or args.output.exists():
        parser.error('fresh calibration output required')
    result = {'schema': 'homophonic-copy-calibration-v1', 'checks': checks,
        'settings': {**SETTINGS, 'restarts': args.restarts, 'proposals': args.proposals, 'seed': args.seed},
        'script': base.identity(__file__, Path(__file__).read_bytes()),
        'base_module': base.identity(base.__file__, base_blob),
        'kernel_source': base.identity('scripts/homophonic_copy_anneal.cpp', (ROOT / 'scripts/homophonic_copy_anneal.cpp').read_bytes()),
        'kernel_binary': base.identity(kernel, kernel.read_bytes()),
        'scope': {'Eye_input_used': False, 'private_fixture_used': False, 'actual_search_admitted': False,
            'opcode_and_map_selected_by_fitting_score_only': True, 'all_scores_are_within_language_heuristics': True}, 'cases': []}
    for ordinal, (language, alphabet, path, expected_sha, expected_size) in enumerate(base.REFERENCES):
        blob = (ROOT / path).read_bytes()
        if len(blob) != expected_size or hashlib.sha256(blob).hexdigest() != expected_sha:
            raise ValueError('fixed public reference required')
        text, deletions = base.normalized(base.pg_body(blob.decode('utf-8')), alphabet)
        weights, plain, frequencies, split = base.model_and_passages(text, alphabet)
        for mode_index, mode in enumerate(('copy', 'no_copy')):
            seed = args.seed + 100 * ordinal + 10 * mode_index
            if mode == 'copy':
                bodies, key, opcode, sizes = copy_plant(plain, alphabet, frequencies, seed)
            else:
                bodies, key, sizes = base.plant(plain, alphabet, frequencies, seed); opcode = None
            null, attempts = base.shuffled(bodies, seed + 1000)
            for control, cipher in (('planted', bodies), ('matched_shuffle', null)):
                found = run_search(kernel, alphabet, weights, cipher, args, seed)
                metrics = assess(cipher, plain, key, opcode, found, alphabet) if control == 'planted' else None
                result['cases'].append({'language': language, 'mode': mode, 'control': control,
                    'reference': base.identity(path, blob), 'alphabet': alphabet, 'split': split,
                    'deleted_codepoints': deletions, 'pool_sizes': sizes, 'true_key': key, 'true_opcode': opcode,
                    'plaintext': plain, 'ciphertext': cipher, 'native': found, 'recovery': metrics,
                    'shuffle_attempts': attempts if control == 'matched_shuffle' else None})
                print(json.dumps({'event': 'case_complete', 'language': language, 'mode': mode,
                    'control': control, 'holdout_valid': found['holdout_valid'],
                    'holdout_character_accuracy': metrics['holdout_character_accuracy'] if metrics else None}), flush=True)
    positives = [c for c in result['cases'] if c['control'] == 'planted']
    passed = all(c['recovery']['holdout_valid'] and c['recovery']['holdout_character_accuracy'] >= .95 and
        c['recovery']['fit_observed_ordinary_key_accuracy'] >= .95 and
        (c['mode'] != 'copy' or c['recovery']['opcode_recovered']) for c in positives)
    result['status'] = 'RECOVERY_THRESHOLD_MET' if passed else 'RECOVERY_THRESHOLD_NOT_MET'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2); stream.write('\n')
    print(json.dumps({'status': result['status'], 'result': base.identity(args.output, args.output.read_bytes())}, sort_keys=True))


if __name__ == '__main__':
    main()
