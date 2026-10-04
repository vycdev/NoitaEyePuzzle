"""Fixed first-eight homophonic key search; ninth numerical record stays opaque."""
import argparse
import hashlib
import json
from pathlib import Path

import homophonic_language_search as search
import first_eight_reader as reader

ROOT = Path(__file__).resolve().parents[1]
MODULE_SHA = 'b1b0709a5581b4e75328901dda32ce861294ddc46714132fbf313ff0ad7ac1d4'
READER_SHA = '26e2fa0604f3888344a88c4b2fe9088459559e9fed321a94efcf927dcd0cc3f6'
KERNEL_SHA = '24834858b28b7e078175e46c03eee5c897c2a2314ffd25c2f24c9ea8874ec5d7'


def save(path, value):
    blob = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(blob)
    return search.identity(path, blob)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kernel', type=Path, required=True)
    parser.add_argument('--calibration', type=Path, default=ROOT / 'results/homophonic_language_calibration_v1.json')
    parser.add_argument('--started', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    kernel, started, output = args.kernel.resolve(), args.started.resolve(), args.output.resolve()
    if started == output or started.exists() or output.exists():
        parser.error('distinct fresh marker and result paths required')
    authorities = {}
    for name, path, expected in (
        ('language_module', Path(search.__file__), MODULE_SHA),
        ('reader', Path(reader.__file__), READER_SHA),
        ('kernel_source', ROOT / 'scripts/homophonic_anneal.cpp', KERNEL_SHA)):
        blob = path.read_bytes()
        if hashlib.sha256(blob).hexdigest() != expected:
            raise ValueError('fixed source/calibration required: ' + name)
        authorities[name] = search.identity(path, blob)
    calibration_blob = args.calibration.read_bytes()
    calibration = json.loads(calibration_blob)
    authorities['calibration'] = search.identity(args.calibration, calibration_blob)
    expected_settings = {'restarts': 12, 'proposals': 200000, 'seed': 831004,
        'temperature_start': 20, 'temperature_end': 0.05, 'swap_probability': 0.2,
        'objective': 'positive_quad_sum * Shannon_entropy/log(alphabet_size)'}
    if (calibration['script']['sha256'] != MODULE_SHA or
            calibration['kernel_source']['sha256'] != KERNEL_SHA or
            calibration['settings'] != expected_settings or
            calibration['status'] != 'RECOVERY_THRESHOLD_MET'):
        raise ValueError('successful calibration with the fixed sources/settings required')
    binary = kernel.read_bytes()
    if hashlib.sha256(binary).hexdigest() != calibration['kernel_binary']['sha256']:
        raise ValueError('same calibrated kernel binary required')
    authorities['kernel_binary'] = search.identity(kernel, binary)
    authorities['driver'] = search.identity(__file__, Path(__file__).read_bytes())
    settings = argparse.Namespace(restarts=12, proposals=200000, seed=831004)
    specification = {'fit_message_indices': list(range(6)), 'holdout_message_indices': [6, 7],
        'directions': ['forward', 'reverse'], 'languages': ['English', 'Finnish'],
        'restarts': 12, 'proposals_per_restart': 200000, 'seed': 831004,
        'shuffle_seed': 833004, 'shuffle_generated_once_then_reversed_with_real_bodies': True,
        'temperature_start': 20, 'temperature_end': 0.05, 'swap_probability': 0.2,
        'same_first_60_percent_reference_models_as_calibration': True,
        'heuristic_scores_not_cross_language_probabilities': True,
        'actual_ninth_numeric_decode': False, 'fit_only_winner_selection': True}
    marker = save(started, {'schema': 'homophonic-language-eye-start-v1',
        'authorities': authorities, 'specification': specification, 'raw_read_follows_marker': True})
    raw = (ROOT / reader.RAW).read_bytes()
    selected = reader.first_eight_edge_input(raw)
    names = [name for name, body in selected['body_rows']]
    bodies = [list(body) for name, body in selected['body_rows']]
    null, attempts = search.shuffled(bodies, 833004)
    cases = []
    for ordinal, (language, alphabet, path, expected_sha, expected_bytes) in enumerate(search.REFERENCES):
        blob = (ROOT / path).read_bytes()
        if len(blob) != expected_bytes or hashlib.sha256(blob).hexdigest() != expected_sha:
            raise ValueError('fixed reference required')
        text, deletions = search.normalized(search.pg_body(blob.decode('utf-8')), alphabet)
        weights, unused_plain, unused_frequencies, split = search.model_and_passages(text, alphabet)
        for direction in ('forward', 'reverse'):
            for control, source in (('eye', bodies), ('count_preserving_no_repeat_shuffle', null)):
                cipher = source if direction == 'forward' else [list(reversed(b)) for b in source]
                fit = search.native_search(kernel, alphabet, weights, cipher, settings, settings.seed + ordinal)
                seen = set(c for row in cipher[:6] for c in row)
                held = set(c for row in cipher[6:] for c in row)
                cases.append({'language': language, 'direction': direction, 'control': control,
                    'alphabet': alphabet, 'reference': search.identity(path, blob), 'split': split,
                    'deleted_out_of_alphabet_codepoints': deletions, 'native': fit,
                    'fit_distinct_labels': len(seen), 'holdout_distinct_labels': len(held),
                    'holdout_only_labels': sorted(held - seen),
                    'holdout_unseen_label_positions': sum(c not in seen for row in cipher[6:] for c in row),
                    'fit_score_per_quad': fit['train_score'] / fit['train_windows'],
                    'holdout_score_per_quad': fit['holdout_score'] / fit['holdout_windows'],
                    'decoded': [''.join(alphabet[fit['map'][c]] for c in row) for row in cipher]})
    result = save(output, {'schema': 'homophonic-language-eye-result-v1',
        'status': 'COMPLETED_HEURISTIC_SCREEN', 'authorities': authorities, 'started': marker,
        'specification': specification, 'input': search.identity(reader.RAW, raw),
        'input_receipt': selected['input_receipt'], 'body_names': names, 'body_lengths': list(map(len, bodies)),
        'shuffle_attempts': attempts, 'null_bodies': null, 'cases': cases,
        'verified_plaintext': False, 'language_or_cipher_family_excluded': False,
        'all_nine_Eye_messages_solved': False})
    print(json.dumps({'status': 'COMPLETED_HEURISTIC_SCREEN', 'result': result}, sort_keys=True))


if __name__ == '__main__':
    main()
