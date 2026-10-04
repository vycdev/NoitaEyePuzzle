"""First-eight heuristic search for a shared homophonic map and optional COPY.

Six bodies fit the opcode/map; the last two validate that frozen winner.
COPY cannot start a body without a seed. Invalid validation remains invalid:
this driver does not refit, choose a different restart, or invent a seed.
"""
import argparse
import hashlib
import json
from pathlib import Path

import homophonic_copy_language_search as search
import homophonic_language_search as base
import first_eight_reader as reader

ROOT = Path(__file__).resolve().parents[1]
COPY_MODULE_SHA = '512252f649ad8206f8640f9c6cd16a9890afcd2188d29f7db623439c612206ae'
BASE_SHA = 'b1b0709a5581b4e75328901dda32ce861294ddc46714132fbf313ff0ad7ac1d4'
READER_SHA = '26e2fa0604f3888344a88c4b2fe9088459559e9fed321a94efcf927dcd0cc3f6'
KERNEL_SHA = '1637210d9e0d71af56a60a224c72eddd58d5ab477b399335f75d5dcad074fc42'
SETTINGS = {'temperature_start': 20, 'temperature_end': 0.05,
            'swap_probability': 0.2, 'opcode_move_probability': 0.02,
            'restarts': 12, 'proposals': 200000, 'seed': 831005}


def save(path, value):
    blob = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(blob)
    return base.identity(path, blob)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kernel', type=Path, required=True)
    parser.add_argument('--calibration', type=Path,
                        default=ROOT / 'results/homophonic_copy_calibration_v1.json')
    parser.add_argument('--started', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    kernel, started, output = args.kernel.resolve(), args.started.resolve(), args.output.resolve()
    if started == output or started.exists() or output.exists():
        parser.error('distinct fresh marker and result paths required')
    authorities = {}
    for name, path, expected in (
        ('copy_language_module', Path(search.__file__), COPY_MODULE_SHA),
        ('base_language_module', Path(base.__file__), BASE_SHA),
        ('reader', Path(reader.__file__), READER_SHA),
        ('kernel_source', ROOT / 'scripts/homophonic_copy_anneal.cpp', KERNEL_SHA)):
        blob = path.read_bytes()
        if hashlib.sha256(blob).hexdigest() != expected:
            raise ValueError('fixed source required: ' + name)
        authorities[name] = base.identity(path, blob)
    calibration_blob = args.calibration.read_bytes()
    calibration = json.loads(calibration_blob)
    if (calibration['schema'] != 'homophonic-copy-calibration-v1' or
            calibration['script']['sha256'] != COPY_MODULE_SHA or
            calibration['base_module']['sha256'] != BASE_SHA or
            calibration['kernel_source']['sha256'] != KERNEL_SHA or
            calibration['settings'] != SETTINGS or
            calibration['status'] != 'RECOVERY_THRESHOLD_MET'):
        raise ValueError('successful COPY calibration with fixed sources/settings required')
    authorities['calibration'] = base.identity(args.calibration, calibration_blob)
    binary = kernel.read_bytes()
    if hashlib.sha256(binary).hexdigest() != calibration['kernel_binary']['sha256']:
        raise ValueError('same calibrated COPY kernel binary required')
    authorities['kernel_binary'] = base.identity(kernel, binary)
    authorities['driver'] = base.identity(__file__, Path(__file__).read_bytes())
    settings = argparse.Namespace(restarts=12, proposals=200000, seed=831005)
    specification = {'fit_message_indices': list(range(6)), 'holdout_message_indices': [6, 7],
        'directions': ['forward', 'reverse'], 'languages': ['English', 'Finnish'],
        'restarts': 12, 'proposals_per_restart': 200000, 'seed': 831005,
        'shuffle_seed': 833005, 'shuffle_generated_once_then_reversed_with_real_bodies': True,
        'temperature_start': 20, 'temperature_end': 0.05,
        'swap_probability': 0.2, 'opcode_move_probability': 0.02,
        'same_first_60_percent_reference_models_as_calibration': True,
        'one_global_optional_copy_opcode_and_one_shared_map': True,
        'opcode_initialization': 'uniform_fit_admissible_choices_including_none',
        'opcode_at_body_first_forbidden_without_external_seed': True,
        'invalid_holdout_not_refitted_or_used_to_select_another_winner': True,
        'heuristic_scores_not_cross_language_probabilities': True,
        'initial_markers_omitted': True, 'actual_ninth_numeric_decode': False,
        'fit_only_winner_selection': True}
    marker = save(started, {'schema': 'homophonic-copy-language-eye-start-v1',
        'authorities': authorities, 'specification': specification, 'raw_read_follows_marker': True})
    raw = (ROOT / reader.RAW).read_bytes()
    selected = reader.first_eight_edge_input(raw)
    names = [name for name, body in selected['body_rows']]
    bodies = [list(body) for name, body in selected['body_rows']]
    null, attempts = base.shuffled(bodies, 833005)
    cases = []
    for ordinal, (language, alphabet, path, expected_sha, expected_bytes) in enumerate(base.REFERENCES):
        blob = (ROOT / path).read_bytes()
        if len(blob) != expected_bytes or hashlib.sha256(blob).hexdigest() != expected_sha:
            raise ValueError('fixed reference required')
        text, deletions = base.normalized(base.pg_body(blob.decode('utf-8')), alphabet)
        weights, unused_plain, unused_frequencies, split = base.model_and_passages(text, alphabet)
        for direction in ('forward', 'reverse'):
            for control, source in (('eye', bodies), ('count_preserving_no_repeat_shuffle', null)):
                cipher = source if direction == 'forward' else [list(reversed(row)) for row in source]
                fit = search.run_search(kernel, alphabet, weights, cipher, settings, settings.seed + ordinal)
                decoded_fit = search.decode(cipher[:6], fit['map'], fit['opcode'], alphabet)
                decoded_holdout = search.decode(cipher[6:], fit['map'], fit['opcode'], alphabet)
                if decoded_fit is None or (decoded_holdout is not None) != fit['holdout_valid']:
                    raise ValueError('independent COPY validity differs from fitting-only winner')
                seen = set(c for row in cipher[:6] for c in row)
                held = set(c for row in cipher[6:] for c in row)
                effective_fit = search.collapse(cipher[:6], fit['opcode'])
                effective_holdout = search.collapse(cipher[6:], fit['opcode'])
                effective_seen = set(c for row in effective_fit for c in row)
                effective_held = None if effective_holdout is None else set(c for row in effective_holdout for c in row)
                holdout_per_quad = fit['holdout_score'] / fit['holdout_windows'] if fit['holdout_valid'] else None
                cases.append({'language': language, 'direction': direction, 'control': control,
                    'alphabet': alphabet, 'reference': base.identity(path, blob), 'split': split,
                    'deleted_out_of_alphabet_codepoints': deletions, 'native': fit,
                    'fit_distinct_labels': len(seen), 'holdout_distinct_labels': len(held),
                    'holdout_only_labels': sorted(held - seen),
                    'holdout_unseen_label_positions': sum(c not in seen for row in cipher[6:] for c in row),
                    'fit_effective_distinct_labels': len(effective_seen),
                    'holdout_effective_distinct_labels': None if effective_held is None else len(effective_held),
                    'effective_holdout_only_labels': None if effective_held is None else sorted(effective_held - effective_seen),
                    'effective_holdout_unseen_label_positions': None if effective_holdout is None else
                        sum(c not in effective_seen for row in effective_holdout for c in row),
                    'fit_score_per_quad': fit['train_score'] / fit['train_windows'],
                    'holdout_score_per_quad': holdout_per_quad,
                    'decoded_fit': decoded_fit, 'decoded_holdout': decoded_holdout})
                print(json.dumps({'event': 'case_complete', 'language': language,
                    'direction': direction, 'control': control, 'opcode': fit['opcode'],
                    'holdout_valid': fit['holdout_valid'],
                    'fit_score_per_quad': fit['train_score'] / fit['train_windows'],
                    'holdout_score_per_quad': holdout_per_quad}, sort_keys=True), flush=True)
    if len(cases) != 8:
        raise ValueError('exactly eight fixed paired search cases required')
    result = save(output, {'schema': 'homophonic-copy-language-eye-result-v1',
        'status': 'COMPLETED_HEURISTIC_SCREEN',
        'interpretation': 'INCONCLUSIVE_WITHOUT_INDEPENDENT_PLAINTEXT_VALIDATION',
        'authorities': authorities, 'started': marker, 'specification': specification,
        'input': base.identity(reader.RAW, raw), 'input_receipt': selected['input_receipt'],
        'body_names': names, 'body_lengths': list(map(len, bodies)), 'bodies': bodies,
        'shuffle_attempts': attempts, 'null_bodies': null, 'cases': cases,
        'verified_plaintext': False, 'language_or_cipher_family_excluded': False,
        'all_nine_Eye_messages_solved': False})
    print(json.dumps({'status': 'COMPLETED_HEURISTIC_SCREEN', 'result': result}, sort_keys=True))


if __name__ == '__main__':
    main()
