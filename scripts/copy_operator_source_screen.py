"""Exact source windows: stationary characters plus zero or one COPY opcode.

COPY emits the immediately preceding plaintext character, with no external seed.
Maps and the optional opcode may differ between complete bodies. Output examples
can contain restricted Newton reference text: keep actual full output local.
"""
import argparse
from pathlib import Path
import json
import sys

import homophonic_source_screen as base
import first_eight_reader as reader

ROOT = Path(__file__).resolve().parents[1]
BASE_SHA = '741d8fd10ddacc81ae6f2608509ceabafc81b8d7fc54c6c45adf1ae63aa55b74'
READER_SHA = '26e2fa0604f3888344a88c4b2fe9088459559e9fed321a94efcf927dcd0cc3f6'
NEWTON_MANIFEST = 'data/reference_texts/newton_ms28_manifest.json'
NEWTON_SHA = 'cb242bc85187e4682f57fc6b75a5f9c83f5718ddcaefab12266411bc4cce4965'
SCOPE = {
    'model': 'stationary_characters_plus_at_most_one_copy_previous_character_label',
    'maps_and_opcode_are_body_specific': True,
    'many_labels_may_map_to_same_character': True,
    'one_output_character_per_cipher_label': True,
    'opcode_at_position_zero_forbidden_without_external_seed': True,
    'copy_applies_to_any_immediately_preceding_character': True,
    'consecutive_copy_operations_permitted': True,
    'complete_contiguous_source_windows_only': True,
    'no_subtext_concatenation': True,
    'initial_markers_omitted': True,
    'actual_ninth_numeric_decode': False,
    'all_nine_Eye_messages_solved': False,
    'not_a_full_Copiale_cipher_model': True,
    'examples_are_local_reference_material': True,
}


def prepared(cipher):
    if not cipher or any(type(c) is not int or not 0 <= c < 83 for c in cipher):
        raise ValueError('nonempty body of integer labels 0..82 required')
    positions, pairs = {}, []
    for i, label in enumerate(cipher):
        if label in positions:
            pairs.append((positions[label][0], i, label))
        positions.setdefault(label, []).append(i)
    return positions, pairs


def classify_at(positions, pairs, source, start):
    """Return (passes, required_opcode); None denotes a stationary witness."""
    bad = None
    for a, b, label in pairs:
        if source[start + a] != source[start + b]:
            if bad is not None and bad != label:
                return False, None
            bad = label
    if bad is None:
        return True, None
    occurrences = positions[bad]
    if occurrences[0] == 0:
        return False, None
    for i in occurrences:
        if source[start + i] != source[start + i - 1]:
            return False, None
    return True, bad


def scan(cipher, source):
    positions, pairs = prepared(cipher)
    offsets = max(0, len(source) - len(cipher) + 1)
    stationary, copy_required, examples = 0, 0, []
    for start in range(offsets):
        accepted, opcode = classify_at(positions, pairs, source, start)
        if not accepted:
            continue
        if opcode is None:
            stationary += 1
        else:
            copy_required += 1
        if len(examples) < 3:
            window = source[start:start + len(cipher)]
            examples.append({'offset_codepoints': start, 'text': window,
                'required_copy_label': opcode,
                'ordinary_mapping': {str(c): window[at[0]] for c, at in positions.items() if c != opcode}})
    return {'offsets_scanned': offsets, 'equality_pair_count': len(pairs),
        'stationary_survivors': stationary, 'copy_required_survivors': copy_required,
        'full_survivors': stationary + copy_required, 'examples': examples}


def sources():
    result = []
    for path, size, expected_sha in base.REFS:
        blob = (ROOT / path).read_bytes()
        if len(blob) != size or base.digest(blob) != expected_sha:
            raise ValueError('fixed Kalevala reference bytes required')
        result.append(({'name': Path(path).stem, **base.identity(path, blob),
                        'gutenberg_outer_envelope_removed': True}, base.pg_body(blob.decode('utf-8'))))
    manifest_blob = (ROOT / NEWTON_MANIFEST).read_bytes()
    if base.digest(manifest_blob) != NEWTON_SHA:
        raise ValueError('fixed Newton manifest required')
    for section in json.loads(manifest_blob)['sections']:
        blob = (ROOT / section['path']).read_bytes()
        if len(blob) != section['size_bytes'] or base.digest(blob) != section['sha256']:
            raise ValueError('fixed Newton section bytes required')
        result.append(({'name': section['name'], **base.identity(section['path'], blob),
                        'gutenberg_outer_envelope_removed': False}, blob.decode('utf-8')))
    if len(result) != 5:
        raise ValueError('exactly five separate sources required')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--started', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    started, output = args.started.resolve(), args.output.resolve()
    if started == output or started.exists() or output.exists():
        parser.error('distinct fresh marker and result paths required')
    authorities = {'script': base.identity(__file__, Path(__file__).read_bytes())}
    for name, module, expected_sha in (('normalization', base, BASE_SHA), ('reader', reader, READER_SHA)):
        blob = Path(module.__file__).read_bytes()
        if base.digest(blob) != expected_sha:
            raise ValueError('unchanged normalization and first-eight reader required')
        authorities[name] = base.identity(module.__file__, blob)
    corpora = sources()
    marker = base.publish(started, {'schema': 'copy-operator-screen-start-v1',
        'authorities': authorities, 'corpora': [entry for entry, text in corpora],
        'policies': list(base.POLICIES), 'directions': ['forward', 'reverse'],
        'scope': SCOPE, 'raw_read_follows_marker': True})
    raw = (ROOT / reader.RAW).read_bytes()
    selected = reader.first_eight_edge_input(raw)
    cases = []
    for entry, text in corpora:
        for policy in base.POLICIES:
            source = base.normalize(text, policy)
            for name, body in selected['body_rows']:
                for direction in ('forward', 'reverse'):
                    cipher = body if direction == 'forward' else tuple(reversed(body))
                    cases.append({'corpus': entry['name'], 'body': name, 'body_length': len(body),
                        'policy': policy, 'direction': direction, 'normalized_codepoints': len(source),
                        **scan(cipher, source)})
    assert len(cases) == 320
    result = base.publish(output, {'schema': 'copy-operator-source-screen-result-v1',
        'status': 'COMPLETED_EXACT_SOURCE_SCREEN', 'authorities': authorities, 'started': marker,
        'input': base.identity(reader.RAW, raw), 'input_receipt': selected['input_receipt'],
        'corpora': [entry for entry, text in corpora], 'policies': list(base.POLICIES),
        'python_version': sys.version, 'unicode_version': base.unicodedata.unidata_version,
        'scope': SCOPE, 'case_count': len(cases), 'cases': cases,
        'exclusion_scope': 'only exact source/policy/direction/body with at most one unseeded COPY label',
        'survivors_are_leads_not_verified_plaintext': True})
    print(json.dumps({'status': 'COMPLETED_EXACT_SOURCE_SCREEN', 'result': result}, sort_keys=True))


if __name__ == '__main__':
    main()
