"""Fixed first-eight screens of coordinate fractionation and graph-edge traces.

These are separate necessary-condition tests, not one compound cipher. No
plaintext is guessed. The ninth numeric record remains opaque.
"""
import argparse
import hashlib
import json
from pathlib import Path

import breadth_edge_trace as edge
import breadth_fractionation as fraction
import first_eight_reader as reader

ROOT = Path(__file__).resolve().parents[1]
PINS = {
    'scripts/breadth_edge_trace.py': '691709db03de3b7748ddefcadaf7e258a63c55ff71ae642ceaf5400f5053ebc5',
    'scripts/breadth_fractionation.py': '26df7d89578e259efcbfadf45094bac69c4df821e402669e9e864d2e86b0a46e',
    'scripts/first_eight_reader.py': '26e2fa0604f3888344a88c4b2fe9088459559e9fed321a94efcf927dcd0cc3f6',
}


def identity(path):
    raw = path.read_bytes()
    return {'path': str(path.relative_to(ROOT)), 'sha256': hashlib.sha256(raw).hexdigest(),
            'size_bytes': len(raw)}


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--started', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    started, output = args.started.resolve(), args.output.resolve()
    if started == output or started.exists() or output.exists():
        parser.error('distinct fresh marker and result paths required')
    authorities = {}
    for name, expected in PINS.items():
        authority = identity(ROOT / name)
        if authority['sha256'] != expected:
            raise ValueError('source differs from reviewed prototype: ' + name)
        authorities[name] = authority
    for stem, module, status in (
        ('edge_trace', 'breadth_edge_trace', 'PASS_SYNTHETIC_ONLY'),
        ('fractionation', 'breadth_fractionation', 'SYNTHETIC_CONTROLS_COMPLETED'),
    ):
        path = ROOT / ('results/breadth_' + stem + '_controls_v1.json')
        control = json.loads(path.read_text(encoding='utf-8'))
        if (control['status'] != status or
                control['source']['sha256'] != PINS['scripts/' + module + '.py']):
            raise ValueError('matching successful synthetic controls required')
        authorities[stem + '_controls'] = identity(path)
    authorities['driver'] = identity(Path(__file__).resolve())
    if fraction.PERIODS != tuple(range(1, 137)) or fraction.LENGTHS != reader.LENGTHS:
        raise ValueError('fixed periods and message lengths required')
    design = {
        'fractionation': {
            'periods': list(fraction.PERIODS),
            'directions': ['forward', 'reverse_complete_digit_stream'],
            'canonical_base5_digit_expansion': True,
            'each_body_resets_block_alignment': True,
            'final_short_block_uses_its_actual_length': True,
            'one_distinct_shared_coordinate_triple_per_plaintext_character': True,
            'reported_alphabet_caps': [27, 30],
            'periods_above_136_equivalent_to_whole_body': True,
        },
        'edge_trace': {
            'each_label_is_one_fixed_directed_edge': True,
            'tail_and_head_must_differ': True,
            'no_self_loop_is_an_additional_hypothesis': True,
            'parallel_edges_and_independent_body_entry_vertices_allowed': True,
            'test_combined_and_each_body_separately': True,
            'reversal_equivalent_by_swapping_each_edges_endpoints': True,
        },
        'initial_markers_omitted': True,
        'ninth_numeric_decode': False,
        'no_guessed_plaintext_or_language_scores': True,
    }
    save(started, {'schema': 'breadth-first-eight-start-v1', 'authorities': authorities,
                   'design': design, 'raw_read_follows_exclusive_marker': True})
    selected = reader.first_eight_edge_input((ROOT / reader.RAW).read_bytes())
    names = [name for name, body in selected['body_rows']]
    bodies = tuple(body for name, body in selected['body_rows'])
    digits = [fraction.expand(body) for body in bodies]
    coordinate_rows = fraction.screen(digits)
    traces = []
    for name, subset in [('combined', bodies)] + [(name, (body,)) for name, body in zip(names, bodies)]:
        result = edge.edge_trace(subset, 83)
        edge.check_record(subset, 83, result)
        traces.append({'scope': name, 'result': result})
    minimum = min(row['full_support'] for row in coordinate_rows)
    result = {
        'schema': 'breadth-first-eight-result-v1',
        'status': 'EXACT_SCOPED_SCREENS_COMPLETED_NO_DECODER',
        'authorities': authorities, 'design': design,
        'input_receipt': selected['input_receipt'], 'body_rows': selected['body_rows'],
        'fractionation': {
            'rows': coordinate_rows, 'minimum_shared_codeword_support': minimum,
            'passing27': fraction.passing(coordinate_rows, 27),
            'passing30': fraction.passing(coordinate_rows, 30),
            'unknown_character_key_recovered': False,
        },
        'edge_trace': traces,
        'ninth_numeric_decode': False, 'plaintext_or_generating_mechanism_recovered': False,
        'limits': [
            'No general fractionation, transposition or state-machine exclusion.',
            'The edge criterion does not cover labels acting on multiple graph edges or self-loops.',
            'Variable-length codewords and homophones per coordinate character are outside this fractionation model.',
        ],
    }
    save(output, result)
    print(json.dumps({'output': str(output), 'fractionation_settings': len(coordinate_rows),
                      'minimum_coordinate_support': minimum,
                      'edge_statuses': {r['scope']: r['result']['status'] for r in traces},
                      'ninth_numeric_decode': False}, sort_keys=True))


if __name__ == '__main__':
    main()
