"""Audit only the newly saved first-eight breadth result; never open RAW.

No producer modules/functions are imported. Coordinate codewords are rebuilt
as literal triples; edge conclusions are checked from their adjacency proofs.
Input byte hashes are checked as provenance metadata, not reconstructed bytes.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / 'results/breadth_first_eight_v1.json'
MARKER = ROOT / 'results/breadth_first_eight_v1_STARTED.json'
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4')
CSV_NAMES = ('East 1', 'West 1', 'East 2', 'West 2', 'East 3', 'West 3', 'East 4', 'West 4')
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)
PINS = {
    'scripts/breadth_first_eight_screen.py': '33fb5d4198f641d9cbca78d6974d0fdc98aed119b7bbb130923f44de4e075c79',
    'scripts/breadth_edge_trace.py': '691709db03de3b7748ddefcadaf7e258a63c55ff71ae642ceaf5400f5053ebc5',
    'scripts/breadth_fractionation.py': '26df7d89578e259efcbfadf45094bac69c4df821e402669e9e864d2e86b0a46e',
    'scripts/first_eight_reader.py': '26e2fa0604f3888344a88c4b2fe9088459559e9fed321a94efcf927dcd0cc3f6',
}


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def literal_counts(bodies, period, reverse):
    # For plaintext position i, calculate its three coordinate offsets directly.
    decoded = []
    for body in bodies:
        flat = tuple(d for c in body for d in (c // 25, (c // 5) % 5, c % 5))
        if reverse:
            flat = flat[::-1]
        word = []
        for i in range(len(body)):
            first = (i // period) * period
            width, j, at = min(period, len(body) - first), i - first, 3 * first
            word.append((flat[at + j], flat[at + width + j], flat[at + 2 * width + j]))
        decoded.append(word)
    fit = {q for word in decoded[:6] for q in word}
    held = {q for word in decoded[6:] for q in word}
    return len(fit), len(held), len(fit | held)


def check_chain(record, bodies):
    require(record['status'] == 'EXCLUDED_LOOP_FREE_EDGE_MODEL' and record['edges'] is None,
            'complete edge exclusion required')
    label = record['forced_loop_label']
    require(type(label) is int and 0 <= label < 83, 'fixed alphabet loop label')
    steps = record['equality_chain']
    require(type(steps) is list and steps, 'nonempty equality proof required')
    at = 2 * label
    for step in steps:
        b, i = step['body'], step['left_index']
        require(type(b) is int and 0 <= b < len(bodies) and type(i) is int and
                0 <= i < len(bodies[b]) - 1, 'within-body adjacency index')
        c, d = bodies[b][i:i + 2]
        require(step['left'] == c and step['right'] == d, 'literal cipher adjacency matches proof')
        u, v = step['from_endpoint'], step['to_endpoint']
        require(type(u) is int and type(v) is int and u == at and
                ((u == 2 * c + 1 and v == 2 * d) or (v == 2 * c + 1 and u == 2 * d)),
                'each equality is head(c)=tail(d), in either traversal direction')
        at = v
    require(at == 2 * label + 1, 'chain forces tail(label)=head(label)')
    return len(steps)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    raw_result, raw_marker = RESULT.read_bytes(), MARKER.read_bytes()
    result, marker = json.loads(raw_result), json.loads(raw_marker)
    require(result['schema'] == 'breadth-first-eight-result-v1' and
            result['status'] == 'EXACT_SCOPED_SCREENS_COMPLETED_NO_DECODER', 'result schema/status')
    require(marker['schema'] == 'breadth-first-eight-start-v1' and
            marker['raw_read_follows_exclusive_marker'] is True, 'marker metadata')
    require(result['authorities'] == marker['authorities'] and result['design'] == marker['design'],
            'saved source/design bindings match own marker')
    for path, expected in PINS.items():
        blob = (ROOT / path).read_bytes()
        ast.parse(blob)  # Syntax only; no imports or scientific source execution.
        require(sha(blob) == expected, 'reviewed source pin: ' + path)
        key = 'driver' if path.endswith('breadth_first_eight_screen.py') else path
        require(result['authorities'][key] == {'path': str(Path(path)), 'sha256': expected, 'size_bytes': len(blob)},
                'source identity agrees with captured metadata')
    rows = result['body_rows']
    require(len(rows) == 8 and tuple(row[0] for row in rows) == NAMES, 'first-eight order only')
    bodies = [row[1] for row in rows]
    require(tuple(map(len, bodies)) == LENGTHS and sum(map(len, bodies)) == 914, 'complete geometry')
    require(all(type(c) is int and 0 <= c < 83 for b in bodies for c in b), 'fixed label range')
    require(all(a != b for word in bodies for a, b in zip(word, word[1:])), 'reported no-repeat premise')
    receipt = result['input_receipt']
    require(receipt['decoded_records'] == 9 and receipt['whole_envelope_bytes'] == 3714 and
            receipt['whole_envelope_sha256'] == '2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4' and
            receipt['whole_envelope_includes_actual_ninth_raw_bytes'] is True and
            receipt['actual_ninth_UTF8_CSV_integer_decode'] is False, 'opaque input provenance')
    require(type(receipt['prefix_byte_length']) is int and 0 < receipt['prefix_byte_length'] < 3714 and
            len(receipt['prefix_sha256']) == 64 and all(c in '0123456789abcdef' for c in receipt['prefix_sha256']),
            'prefix metadata shape, not byte reconstruction')
    require(len(receipt['records']) == 8, 'eight selected record descriptors')
    for i, r in enumerate(receipt['records']):
        require((r['ordinal'], r['record_name'], r['name'], r['body_length']) ==
                (i, CSV_NAMES[i], NAMES[i], LENGTHS[i]), 'selected record identities')
        require(type(r['first_marker_as_text']) is str and r['first_marker_as_text'].isascii() and
                r['first_marker_as_text'].isdecimal(), 'marker stays text')
    coordinate_rows = result['fractionation']['rows']
    expected_settings = [(direction, period) for direction in ('forward', 'reverse') for period in range(1, 137)]
    require([(r['direction'], r['period']) for r in coordinate_rows] == expected_settings,
            'exact 272 ordered coordinate settings')
    counts = []
    for row in coordinate_rows:
        expected = literal_counts(bodies, row['period'], row['direction'] == 'reverse')
        require((row['fit_support'], row['holdout_support'], row['full_support']) == expected,
                'independent literal coordinate support')
        counts.append(expected[2])
    minimum = min(counts)
    require(result['fractionation']['minimum_shared_codeword_support'] == minimum and
            result['fractionation']['passing27'] == [] and result['fractionation']['passing30'] == [] and
            minimum > 30 and result['fractionation']['unknown_character_key_recovered'] is False,
            'minimum/cap conclusions')
    traces = result['edge_trace']
    require([t['scope'] for t in traces] == ['combined', *NAMES], 'exact nine edge scopes')
    chains = [check_chain(t['result'], bodies if i == 0 else [bodies[i - 1]]) for i, t in enumerate(traces)]
    design = result['design']
    require(design['fractionation']['periods'] == list(range(1, 137)) and
            design['fractionation']['reported_alphabet_caps'] == [27, 30] and
            design['fractionation']['each_body_resets_block_alignment'] is True and
            design['fractionation']['final_short_block_uses_its_actual_length'] is True,
            'fractionation scope')
    require(design['edge_trace']['no_self_loop_is_an_additional_hypothesis'] is True and
            design['initial_markers_omitted'] is True and design['ninth_numeric_decode'] is False and
            result['ninth_numeric_decode'] is False and result['plaintext_or_generating_mechanism_recovered'] is False,
            'no semantics/ninth/general-family promotion')
    audit = {'schema': 'breadth-independent-audit-v1', 'status': 'PASS_NEW_SAVED_FIRST_EIGHT_ONLY',
        'result_sha256': sha(raw_result), 'marker_sha256': sha(raw_marker),
        'coordinate_rows_checked': len(coordinate_rows), 'minimum_shared_codeword_support': minimum,
        'edge_certificates_checked': len(chains), 'equality_chain_lengths': chains,
        'RAW_opened': False, 'input_byte_hashes_reconstructed': False,
        'producer_functions_imported_or_called': False, 'actual_driver_rerun': False,
        'coordinate_math_recomputed_from_saved_arrays': True,
        'private_or_ninth_decoded': False, 'plaintext_recovered': False}
    source = Path(__file__).read_bytes()
    audit['source_sha256'] = sha(source)
    blob = (json.dumps(audit, indent=2) + '\n').encode('utf-8')
    if args.output is not None:
        with args.output.open('xb') as stream:
            stream.write(blob)
    print(json.dumps({**audit, 'audit_sha256': sha(blob), 'audit_bytes': len(blob)}, sort_keys=True))


if __name__ == '__main__':
    main()
