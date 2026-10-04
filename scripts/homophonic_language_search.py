"""Calibration only: shared-key randomized homophones with language scoring.

No Eye input, private fixture or ninth message is read. Fit winners are selected
without optimizer-holdout scores. Scores are heuristics, not likelihoods, and
must not be compared directly between the English and Finnish models.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import unicodedata

from homophonic_source_screen import pg_body

ROOT = Path(__file__).resolve().parents[1]
REFERENCES = (
    ('English', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'data/reference_texts/kalevala_english_pg5186.txt',
     'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017', 870311),
    ('Finnish', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ', 'data/reference_texts/kalevala_finnish_pg7000.txt',
     '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631', 658382),
)
LENGTHS = (110, 120, 100, 130, 115, 105, 125, 118)
MOVES = (('substitution', 0, 2, True), ('swap', 1, 2, True), ('substitution', 3, 1, False),
         ('swap', 4, 7, True), ('substitution', 82, 2, True), ('swap', 0, 6, False),
         ('substitution', 1, 0, True), ('substitution', 2, 2, False))


def identity(path, blob):
    return {'path': str(path), 'sha256': hashlib.sha256(blob).hexdigest(), 'size_bytes': len(blob)}


def normalized(text, alphabet):
    text = unicodedata.normalize('NFC', unicodedata.normalize('NFC', text).upper())
    deleted = Counter(c for c in text if c not in alphabet and not c.isspace())
    kept = ''.join(c if c in alphabet else ' ' if c.isspace() else '' for c in text)
    return ' '.join(kept.split()), dict(sorted(deleted.items()))


def full_score(bodies, key, weights, size):
    """Independent direct decoding and full rescore; no native delta state."""
    counts, total = [0] * size, 0.0
    for body in bodies:
        plain = [key[c] for c in body]
        for p in plain:
            counts[p] += 1
        for i in range(len(plain) - 3):
            a, b, c, d = plain[i:i + 4]
            total += weights[((a * size + b) * size + c) * size + d]
    n = sum(counts)
    entropy = -sum((c / n) * math.log(c / n) for c in counts if c) / math.log(size) if n else 0.0
    return {'quad_sum': total, 'entropy': entropy, 'score': total * entropy, 'counts': counts}


def check_snapshot(snapshot, expected_key, bodies, weights, size, prefix=''):
    if snapshot['map'] != expected_key:
        raise ValueError('native map differs from independently constructed map')
    expected = full_score(bodies, expected_key, weights, size)
    for field in ('quad_sum', 'entropy', 'score'):
        got = snapshot[prefix + field]
        if not math.isfinite(got) or not math.isclose(got, expected[field], rel_tol=1e-9, abs_tol=1e-8):
            raise ValueError('independent full-score mismatch: ' + field)
    if snapshot[prefix + 'counts'] != expected['counts']:
        raise ValueError('independent character-count mismatch')


def incremental_check(kernel):
    result = subprocess.run([str(kernel), '--incremental-check'], check=True, capture_output=True, text=True)
    value = json.loads(result.stdout)
    weights = [((37 * i + 11) % 101) + 0.25 * (i % 3) for i in range(81)]
    bodies = ((0, 1, 0, 2, 3, 4, 1, 5, 2), (6, 2, 6, 1, 7, 0))
    key = [i % 3 for i in range(83)]
    check_snapshot(value['initial'], key, bodies, weights, 3)
    if len(value['steps']) != len(MOVES):
        raise ValueError('eight fixed incremental-check moves required')
    for move, step in zip(MOVES, value['steps']):
        kind, c, arg, commit = move
        if (step['kind'], step['c'], step['arg'], step['commit']) != move:
            raise ValueError('fixed incremental-check move mismatch')
        proposed = key.copy()
        if kind == 'substitution':
            proposed[c] = arg
        else:
            proposed[c], proposed[arg] = proposed[arg], proposed[c]
        check_snapshot(step['proposed'], proposed, bodies, weights, 3)
        if commit:
            key = proposed
        check_snapshot(step['committed'], key, bodies, weights, 3)
    return {'status': 'INDEPENDENT_FULL_SCORE_PASS', 'moves': len(MOVES), 'snapshots': 17}


def model_and_passages(text, alphabet):
    """60/20/20 split before fitting, with four-character boundary buffers."""
    n, size = len(text), len(alphabet)
    cut1, cut2 = 3 * n // 5, 4 * n // 5
    lm, fitting, heldout = text[:cut1], text[cut1 + 4:cut2], text[cut2 + 4:]
    index = {c: i for i, c in enumerate(alphabet)}
    encoded = [index[c] for c in lm]
    counts = Counter()
    for i in range(len(encoded) - 3):
        a, b, c, d = encoded[i:i + 4]
        counts[((a * size + b) * size + c) * size + d] += 1
    weights = [math.log(counts[i] + 1.0) for i in range(size ** 4)]
    plain, offsets = [], []
    for part, lengths, partition in ((fitting, LENGTHS[:6], 'fit'), (heldout, LENGTHS[6:], 'holdout')):
        if len(part) < sum(lengths):
            raise ValueError('reference partition too short for fixed passages')
        at = 0
        for length in lengths:
            plain.append(part[at:at + length])
            offsets.append({'partition': partition, 'offset_in_partition': at, 'length': length})
            at += length
    return weights, plain, Counter(lm), {'cut1': cut1, 'cut2': cut2, 'buffer': 4,
        'lm_codepoints': len(lm), 'fit_partition_codepoints': len(fitting),
        'holdout_partition_codepoints': len(heldout), 'passages': offsets,
        'quad_weight': 'log(reference_count+1); unseen weight zero'}


def plant(plain, alphabet, frequencies, seed):
    """Min two homophones per character; remaining slots use largest remainders."""
    rng, size = random.Random(seed), len(alphabet)
    extra, total = 83 - 2 * size, sum(frequencies.values())
    quotas = [extra * frequencies[c] / total for c in alphabet]
    sizes = [2 + math.floor(q) for q in quotas]
    order = sorted(range(size), key=lambda i: (-(quotas[i] - math.floor(quotas[i])), i))
    for i in order[:83 - sum(sizes)]:
        sizes[i] += 1
    cards = list(range(83)); rng.shuffle(cards)
    pools, key, at = {}, [0] * 83, 0
    for i, c in enumerate(alphabet):
        pools[c] = cards[at:at + sizes[i]]
        for card in pools[c]:
            key[card] = i
        at += sizes[i]
    bodies = []
    for passage in plain:
        body, previous = [], None
        for c in passage:
            choices = [card for card in pools[c] if card != previous]
            previous = rng.choice(choices)
            body.append(previous)
        bodies.append(body)
    return bodies, key, sizes


def shuffled(bodies, seed):
    rng, output, attempts = random.Random(seed), [], []
    for body in bodies:
        for attempt in range(1, 10001):
            candidate = list(body); rng.shuffle(candidate)
            if all(a != b for a, b in zip(candidate, candidate[1:])):
                output.append(candidate); attempts.append(attempt); break
        else:
            raise ValueError('fixed constrained-shuffle rejection budget exceeded')
    return output, attempts


def native_search(kernel, alphabet, weights, bodies, args, seed):
    size = len(alphabet)
    header = f'HOMOPHONIC_ANNEAL_V1\n{size}\n{seed} {args.restarts} {args.proposals}\n20 0.05 0.2\n'
    wire = header + ' '.join(format(w, '.17g') for w in weights) + '\n6 2\n'
    wire += '\n'.join(str(len(b)) + ' ' + ' '.join(map(str, b)) for b in bodies) + '\n'
    process = subprocess.run([str(kernel)], input=wire, check=True, capture_output=True, text=True)
    result = json.loads(process.stdout)
    key = result['map']
    if len(key) != 83 or any(type(x) is not int or not 0 <= x < size for x in key):
        raise ValueError('native full 83-label map required')
    check_snapshot(result, key, bodies[:6], weights, size, 'train_')
    check_snapshot(result, key, bodies[6:], weights, size, 'holdout_')
    if len(result['restart_results']) != args.restarts:
        raise ValueError('all restart outcomes required')
    for restart in result['restart_results']:
        check_snapshot(restart, restart['map'], bodies[:6], weights, size, 'train_')
    winner = max(result['restart_results'], key=lambda r: r['train_score'])
    if winner['map'] != key:
        raise ValueError('selected map must be earliest best fitting-score restart')
    return result


def recovery(bodies, plain, true_key, found_key, alphabet):
    seen = set(c for body in bodies[:6] for c in body)
    held = set(c for body in bodies[6:] for c in body)
    decoded = [''.join(alphabet[found_key[c]] for c in body) for body in bodies]
    correct = sum(a == b for p, q in zip(plain[6:], decoded[6:]) for a, b in zip(p, q))
    positions = [(c, a == b) for body, p, q in zip(bodies[6:], plain[6:], decoded[6:])
                 for c, a, b in zip(body, p, q)]
    seen_positions = [(c, ok) for c, ok in positions if c in seen]
    return {'fit_distinct_labels': len(seen), 'holdout_distinct_labels': len(held),
        'all_distinct_labels': len(seen | held), 'holdout_only_labels': sorted(held - seen),
        'holdout_unseen_label_positions': sum(c not in seen for c, _ in positions),
        'holdout_character_accuracy': correct / len(positions),
        'holdout_seen_label_character_accuracy': sum(ok for _, ok in seen_positions) / len(seen_positions) if seen_positions else None,
        'fit_observed_label_key_accuracy': sum(found_key[c] == true_key[c] for c in seen) / len(seen),
        'all_observed_label_key_accuracy': sum(found_key[c] == true_key[c] for c in seen | held) / len(seen | held),
        'exact_holdout_plaintext': decoded[6:] == plain[6:], 'decoded': decoded}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kernel', '--native', type=Path, required=True)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--restarts', type=int, default=12)
    parser.add_argument('--proposals', type=int, default=200000)
    parser.add_argument('--seed', type=int, default=831004)
    args = parser.parse_args(); kernel = args.kernel.resolve()
    if not (1 <= args.restarts <= 256 and 1 <= args.proposals <= 10000000 and
            args.restarts * args.proposals <= 100000000 and 0 <= args.seed < 2 ** 64 - 1002):
        parser.error('bounded native budgets and unsigned seed required')
    check = incremental_check(kernel)
    if args.self_test:
        print(json.dumps(check, sort_keys=True)); return
    if args.output is None or args.output.exists():
        parser.error('calibration requires a fresh --output JSON path')
    result = {'schema': 'homophonic-language-calibration-v1', 'incremental_check': check,
        'settings': {'restarts': args.restarts, 'proposals': args.proposals, 'seed': args.seed,
                     'temperature_start': 20, 'temperature_end': 0.05, 'swap_probability': 0.2,
                     'objective': 'positive_quad_sum * Shannon_entropy/log(alphabet_size)'},
        'scope': {'calibration_only': True, 'Eye_input_used': False, 'private_fixture_used': False,
                  'actual_ninth_decoded': False, 'score_is_a_heuristic_not_likelihood': True,
                  'cross_language_raw_score_comparison_valid': False, 'actual_search_admitted': False},
        'script': identity(__file__, Path(__file__).read_bytes()),
        'kernel_source': identity('scripts/homophonic_anneal.cpp', (ROOT / 'scripts/homophonic_anneal.cpp').read_bytes()),
        'kernel_binary': identity(kernel, kernel.read_bytes()), 'cases': []}
    for ordinal, (language, alphabet, path, expected_sha, expected_bytes) in enumerate(REFERENCES):
        blob = (ROOT / path).read_bytes()
        if len(blob) != expected_bytes or hashlib.sha256(blob).hexdigest() != expected_sha:
            raise ValueError('fixed public reference bytes required')
        text, deletions = normalized(pg_body(blob.decode('utf-8')), alphabet)
        weights, plain, frequencies, split = model_and_passages(text, alphabet)
        bodies, true_key, sizes = plant(plain, alphabet, frequencies, args.seed + ordinal)
        null, attempts = shuffled(bodies, args.seed + ordinal + 1000)
        common = {'language': language, 'alphabet': alphabet, 'reference': identity(path, blob),
                  'split': split, 'deleted_out_of_alphabet_codepoints': deletions, 'pool_sizes': sizes,
                  'plaintext': plain, 'planted_key': true_key,
                  'planted_fit_score_not_supplied_to_search': full_score(bodies[:6], true_key, weights, len(alphabet))}
        for name, cipher in (('planted', bodies), ('count_preserving_no_repeat_shuffle', null)):
            fit = native_search(kernel, alphabet, weights, cipher, args, args.seed + ordinal)
            assessment = recovery(cipher, plain, true_key, fit['map'], alphabet) if name == 'planted' else None
            restart_recovery = []
            if name == 'planted':
                for restart in fit['restart_results']:
                    metrics = recovery(cipher, plain, true_key, restart['map'], alphabet)
                    metrics.pop('decoded')
                    restart_recovery.append({'restart': restart['restart'], **metrics})
            result['cases'].append({**common, 'control': name, 'ciphertext': cipher, 'native': fit,
                'recovery': assessment, 'restart_recovery_not_used_for_selection': restart_recovery,
                'shuffle_attempts': attempts if name != 'planted' else None})
    positives = [c['recovery'] for c in result['cases'] if c['control'] == 'planted']
    result['status'] = 'RECOVERY_THRESHOLD_MET' if all(p['holdout_character_accuracy'] >= 0.95 and
        p['fit_observed_label_key_accuracy'] >= 0.95 for p in positives) else 'RECOVERY_THRESHOLD_NOT_MET'
    result['exact_both_language_holdout_recovery'] = all(p['exact_holdout_plaintext'] for p in positives)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2); stream.write('\n')
    print(json.dumps({'status': result['status'], 'result': identity(args.output, args.output.read_bytes())}, sort_keys=True))


if __name__ == '__main__':
    main()
