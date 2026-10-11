#!/usr/bin/env python3
"""Prepare sourced opening cribs from exact cached JSON; never read ciphertext.

All 28 current-English fields, NFC original and NFC uppercase, first <=19
code points. Preserve all source instances while deduplicating equal prefixes.
Only standard-library source preparation and fixed-alphabet membership checks.
"""
import argparse
import collections
import hashlib
import json
import pathlib
import platform
import sys
import unicodedata

DATE = '2026-10-11'
LIMIT = 19
FIELDS = 'results/tier1_final_tablet_keys_20261011/generated/CURRENT_EN_FIELDS.json'
REFERENCES = 'results/tier1_final_tablet_keys_20261011/generated/XML_REFERENCES.json'
ESCAPES = 'results/tier1_final_tablet_keys_20261011/generated/ESCAPE_AUDIT.json'
REGISTRY = 'results/plaintext_alphabets_20261011/ALPHABETS.json'
PINS = {
    FIELDS: (40192, '7ad3a4c81d6cc7934702479dcf70cf3ee6ae11e6601befd4aaa881a70293fe80'),
    REFERENCES: (22831, '496d78b105d83f3235847eb32213479efa470160c03c5931d518a2feb7f19755'),
    ESCAPES: (3708, 'f0d576a333eca4d43c3ceabf02353c600befc218ac50193941b442a41644e8dd'),
    REGISTRY: (78202, '1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
}
RECEIPTS = (
    'results/tier1_final_tablet_keys_20261011/INPUTS.json',
    'results/tier1_final_tablet_keys_20261011/RESULT.json',
)
CONTEXT = (
    'AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md',
    'notes/DEV_STATEMENTS.md', 'notes/GAME_MECHANISMS_LOCAL.md',
    'notes/CRIB_ATTACK_PLAN.md', 'notes/PLAINTEXT_ALPHABETS.md',
    'notes/DECRYPTION_ASSUMPTIONS.md', 'data/research-map.json',
)
CURRENT_CSV_SHA = '65bf2afded9ffaccb402eeae58685378448cf605c00ec0217d6da19869e9bc06'
VARIANTS = ('NFC_original_case', 'NFC_uppercase')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def text_sha(value):
    return sha(value.encode('utf-8'))


def pin(data, path=None):
    result = {'bytes': len(data), 'sha256': sha(data),
              'canonical_LF_sha256': sha(data.replace(b'\r\n', b'\n').replace(b'\r', b'\n'))}
    if path is not None:
        result['path'] = path
    return result


def variants(literal):
    original = unicodedata.normalize('NFC', literal)
    return ((VARIANTS[0], original),
            (VARIANTS[1], unicodedata.normalize('NFC', original.upper())))


def prefix(literal, variant):
    return dict(variants(literal))[variant][:LIMIT]


def membership(value, alphabet):
    supported = set(alphabet)
    missing = [{'index_zero_based': i, 'character': ch, 'codepoint': f'U+{ord(ch):04X}'}
               for i, ch in enumerate(value) if ch not in supported]
    return {'eligible': not missing, 'unsupported_positions': missing}


def fixtures():
    nfd = 'A\u0308bc, \\n  x'
    assert prefix(nfd, VARIANTS[0]) == '\u00c4bc, \\n  x'
    assert prefix(nfd, VARIANTS[1]) == '\u00c4BC, \\N  X'
    assert prefix('  a,b!  ', VARIANTS[0]) == '  a,b!  '
    assert prefix('abcdefghijklmnopqr ', VARIANTS[0]) == 'abcdefghijklmnopqr '
    assert len(prefix('x' * 25, VARIANTS[0])) == 19
    assert prefix('', VARIANTS[0]) == ''
    assert prefix('Map of Gnosis', VARIANTS[0]) == 'Map of Gnosis'
    assert dict(variants('\u00df'))[VARIANTS[1]] == 'SS'
    assert membership('a?\u00e4', 'ab?')['unsupported_positions'] == [
        {'index_zero_based': 2, 'character': '\u00e4', 'codepoint': 'U+00E4'}]
    assert membership('a a', 'a ')['eligible']
    return {'status': 'PASS', 'fixture_groups': 10,
            'checks': ['NFC before slicing', 'NFC uppercase after upper',
                       'literal backslash preserved; upper N expected',
                       'leading/trailing/repeated SPACE and punctuation preserved',
                       '19-codepoint limit without padding', 'empty input',
                       'short title unchanged', 'uppercase expansion length',
                       'unsupported position retained', 'SPACE membership'],
            'Eye_input_access': 0, 'cipher_operations': 0}


def read_json(root, relative, inputs, expected=None):
    data = (root / relative).read_bytes()
    p = pin(data, relative)
    if expected is not None:
        assert (len(data), sha(data)) == expected, ('Pinned source mismatch', relative, p)
    inputs[relative] = p
    return json.loads(data.decode('utf-8-sig'))


def write_json(path, obj):
    data = (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    path.write_bytes(data)
    return pin(data, path.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=pathlib.Path, default=pathlib.Path('.'))
    parser.add_argument('--out', type=pathlib.Path, required=True,
                        help='Fresh result folder; existing contents are never overwritten.')
    parser.add_argument('--note', type=pathlib.Path,
                        help='Fresh Markdown note path; default is <out>/SOURCED_OPENING_CRIBS.md.')
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    note = args.note.resolve() if args.note else out / 'SOURCED_OPENING_CRIBS.md'
    if out.exists() or note.exists():
        raise SystemExit('Use fresh --out and --note paths; historical packages are preserved.')
    checks = fixtures()
    source_bytes = pathlib.Path(__file__).read_bytes()
    source_pin = pin(source_bytes, 'scripts/tier1_prepare_sourced_opening_cribs.py')
    inputs = {}
    cache = read_json(root, FIELDS, inputs, PINS[FIELDS])
    refs = read_json(root, REFERENCES, inputs, PINS[REFERENCES])
    escapes = read_json(root, ESCAPES, inputs, PINS[ESCAPES])
    registry = read_json(root, REGISTRY, inputs, PINS[REGISTRY])
    prior_inputs = read_json(root, RECEIPTS[0], inputs)
    prior_result = read_json(root, RECEIPTS[1], inputs)
    for name in CONTEXT:
        inputs[name] = pin((root / name).read_bytes(), name)
    fields = cache['rows']
    expected_keys = {f'book{role}{i:02d}' for role in ('title', 'desc') for i in range(11)}
    expected_keys |= {f'book{role}_{kind}' for role in ('title', 'desc')
                      for kind in ('corpse', 'tree', 'allspells')}
    assert len(fields) == 28 and {row['localization_key'] for row in fields} == expected_keys
    assert len({row['localization_key'] for row in fields}) == 28
    assert cache['Finnish_column_present'] is False
    assert cache['source']['sha256'] == CURRENT_CSV_SHA
    assert cache['source']['bytes'] == 1538604
    assert len(refs) == 16
    assert escapes['escape_decoding_or_substitution_applied'] is False
    assert escapes['raw_forms'] == {'\\n': 78}
    assert registry['ordered_alphabet_count'] == 29
    alphabets = registry['alphabets']
    assert len(alphabets) == 29 and len({a['id'] for a in alphabets}) == 29
    for a in alphabets:
        assert a['size'] == len(a['characters']) == len(set(a['characters'])) == 83
        assert text_sha(a['characters']) == a['UTF8_sha256']
    xml_pins = {p['member']: {'bytes': p['bytes'], 'sha256': p['sha256'], 'offset': p['offset']}
                for p in prior_result['selected_member_pins']}
    reference_set = {json.dumps(r, sort_keys=True, ensure_ascii=False)
                     for entry in refs for r in entry['references']}
    source_instances, cribs, by_text, first_instance = [], [], {}, {}
    for field_ordinal, row in enumerate(fields, 1):
        literal = row['literal']
        assert isinstance(literal, str)
        assert row['column'] == 'en' and row['column_index_zero_based'] == 1
        assert text_sha(literal) == row['literal_UTF8_sha256']
        origins = []
        for origin in row['XML_origins']:
            assert json.dumps(origin, sort_keys=True, ensure_ascii=False) in reference_set
            assert origin['member'] in xml_pins
            origins.append(dict(origin, October_member_pin=xml_pins[origin['member']]))
        assert origins
        for variant, whole_variant in variants(literal):
            value = whole_variant[:LIMIT]
            instance_id = f'SOI{len(source_instances) + 1:03d}'
            if value not in by_text:
                crib_id = f'SOC{len(cribs) + 1:03d}'
                by_text[value] = crib_id
                first_instance[value] = instance_id
                eligibility = {a['id']: membership(value, a['characters']) for a in alphabets}
                cribs.append({'id': crib_id, 'text': value, 'length_codepoints': len(value),
                              'UTF8_sha256': text_sha(value), 'source_instance_ids': [],
                              'eligible_alphabet_ids': [a['id'] for a in alphabets
                                                        if eligibility[a['id']]['eligible']],
                              'ineligible_alphabets': {k: v['unsupported_positions']
                                                       for k, v in eligibility.items()
                                                       if not v['eligible']}})
            crib_id = by_text[value]
            cribs[int(crib_id[3:]) - 1]['source_instance_ids'].append(instance_id)
            source_instances.append({
                'id': instance_id, 'source_field_ordinal_one_based': field_ordinal,
                'source_key': row['localization_key'], 'column': row['column'],
                'column_index_zero_based': row['column_index_zero_based'],
                'CSV_data_record_ordinal_one_based': row['data_record_ordinal_one_based'],
                'CSV_physical_lines_one_based': row['CSV_physical_lines_one_based'],
                'source_byte_range': row['source_byte_range'],
                'source_record_bytes_sha256': row['source_record_bytes_sha256'],
                'literal_UTF8_sha256': row['literal_UTF8_sha256'],
                'NFC_literal_UTF8_sha256': text_sha(unicodedata.normalize('NFC', literal)),
                'whole_source_literal_length_codepoints': len(literal),
                'case_variant': variant, 'whole_variant_length_codepoints': len(whole_variant),
                'whole_variant_UTF8_sha256': text_sha(whole_variant),
                'window_index_zero_based': 0, 'N': LIMIT,
                'prefix_length_codepoints': len(value), 'crib_id': crib_id,
                'alias_of_source_instance': (None if first_instance[value] == instance_id
                                             else first_instance[value]),
                'current_CSV_pin_reference': 'current_CSV_attributed_from_cache',
                'October_XML_origins': origins,
            })
    assert len(source_instances) == 56
    assert sum(len(c['source_instance_ids']) for c in cribs) == 56
    assert len({c['text'] for c in cribs}) == len(cribs)
    source_by_id = {x['id']: x for x in source_instances}
    per_alphabet = []
    for a in alphabets:
        eligible_cribs = [c for c in cribs if a['id'] in c['eligible_alphabet_ids']]
        instances = [i for c in eligible_cribs for i in c['source_instance_ids']]
        per_alphabet.append({'alphabet_id': a['id'], 'ordering': a['ordering'],
                             'membership_id': a['membership_id'],
                             'eligible_distinct_prefixes': len(eligible_cribs),
                             'eligible_source_instances': len(instances),
                             'original_case_instances': sum(source_by_id[i]['case_variant'] == VARIANTS[0]
                                                            for i in instances),
                             'uppercase_instances': sum(source_by_id[i]['case_variant'] == VARIANTS[1]
                                                        for i in instances),
                             'eligible_crib_ids': [c['id'] for c in eligible_cribs]})
    assumptions = {
        'source': 'All 28 exact cached current English tablet title/description fields.',
        'selection': 'Complete cache row order; original NFC then NFC-uppercase for every row.',
        'case_variants': list(VARIANTS),
        'original_case': 'unicodedata.normalize(NFC, literal)',
        'uppercase': 'unicodedata.normalize(NFC, NFC_literal.upper())',
        'slice': 'variant[:19], Unicode code points; first min(19, variant length)',
        'window_index_zero_based': 0, 'N': LIMIT,
        'capacity_basis': '19 supplied from the shorter common transition capacity across declared c1/c2 frames; no Eye inputs read here.',
        'forbidden_repairs': ['strip', 'whitespace collapse', 'punctuation removal', 'padding',
                              'unsupported replacement', 'backslash escape interpretation',
                              'word-boundary selection', 'field compatibility selection'],
        'deduplication': 'Exact prefix string equality, first source occurrence is execution representative; all origins retained.',
        'alphabet_assumption': 'The exact pinned 29 ordered inventories each contain 83 unique characters; no changed inventory/order.',
        'eligibility_only': 'Every character must be in the fixed inventory. Ineligible prefixes remain recorded without modification.',
        'cipher_family_key_framing': 'UNASSIGNED: source packet preparation only; no key, cipher or actual framing execution.',
        'provenance_limit': 'Current English CSV literals with October XML-reference provenance, not authenticated October2020 wording.',
        'Finnish_source': 'No Finnish column in this selected current source.',
        'readability_or_solution_claim': False,
    }
    counts = {
        'source_fields': 28, 'case_variants': 2, 'source_instances': 56,
        'distinct_prefixes': len(cribs), 'duplicate_source_instances': 56 - len(cribs),
        'ordered_alphabets': 29,
        'distinct_prefix_alphabet_checks': len(cribs) * 29,
        'eligible_distinct_prefix_alphabet_pairs': sum(len(c['eligible_alphabet_ids']) for c in cribs),
        'source_instance_alphabet_checks': 56 * 29,
        'eligible_source_instance_alphabet_pairs': sum(x['eligible_source_instances'] for x in per_alphabet),
        'distinct_prefix_lengths': dict(sorted(collections.Counter(c['length_codepoints'] for c in cribs).items())),
        'source_instance_lengths': dict(sorted(collections.Counter(x['prefix_length_codepoints'] for x in source_instances).items())),
        'prefixes_eligible_in_at_least_one_alphabet': sum(bool(c['eligible_alphabet_ids']) for c in cribs),
        'Eye_inputs': 0, 'cipher_trials': 0, 'key_derivations': 0,
        'plaintext_decodings': 0, 'historical_supplied_word_pair_credit': 0,
    }
    out.mkdir(parents=True)
    generated = out / 'generated'
    generated.mkdir()
    snapshot = generated / 'EXECUTED_SOURCE.py'
    snapshot.write_bytes(source_bytes)
    control_pin = write_json(generated / 'CONTROLS.json', checks)
    manifest = [dict(pin(source_bytes), path='generated/EXECUTED_SOURCE.py'),
                dict(control_pin, path='generated/CONTROLS.json')]
    packet = {'schema': 'sourced_opening_crib_packet_v1', 'date': DATE,
              'status': 'READY_SOURCE_PACKET_NOT_SIGNAL', 'assumptions': assumptions,
              'source_cache_pin': inputs[FIELDS], 'alphabet_registry_pin': inputs[REGISTRY],
              'source_instances_file': 'SOURCE_INSTANCES.json',
              'alphabet_assumptions': [{'id': a['id'], 'characters': a['characters'], 'size': 83,
                                       'ordering': a['ordering'], 'membership_id': a['membership_id'],
                                       'UTF8_sha256': a['UTF8_sha256']} for a in alphabets],
              'counts': counts, 'cribs': cribs}
    packet_pin = write_json(out / 'COMPACT_PREFIXES.json', packet)
    instance_pin = write_json(out / 'SOURCE_INSTANCES.json', {
        'schema': 'sourced_opening_source_instances_v1',
        'current_CSV_attributed_from_cache': cache['source'],
        'current_CSV_opened_by_this_script': False,
        'October_XML_payloads_opened_by_this_script': False,
        'cache_pin': inputs[FIELDS], 'XML_reference_cache_pin': inputs[REFERENCES],
        'source_order': 'Exact CURRENT_EN_FIELDS.rows order; original variant then uppercase.',
        'source_instances': source_instances})
    commands = [
        'python scripts/tier1_prepare_sourced_opening_cribs.py --root . --out results/sourced_opening_cribs_FRESH_REGEN --note notes/SOURCED_OPENING_CRIBS_FRESH_REGEN.md',
    ]
    input_receipt = {'schema': 'sourced_opening_preparation_inputs_v1', 'date': DATE,
                     'assumptions_before_preparation': assumptions,
                     'input_allowlist_and_pins': inputs, 'current_CSV_attributed_from_cache': cache['source'],
                     'current_CSV_or_WAK_opened': False,
                     'owned_paths': ['scripts/tier1_prepare_sourced_opening_cribs.py',
                                     'results/sourced_opening_cribs_20261011/',
                                     'notes/SOURCED_OPENING_CRIBS.md'],
                     'executed_source': source_pin, 'controls': checks,
                     'dependencies': {'Python': platform.python_version(), 'standard_library_only': True,
                                      'unicodedata_version': unicodedata.unidata_version},
                     'regeneration': commands, 'seeds': [], 'Eye_input_access': 0,
                     'duplicate_disposition': 'Existing fields served older literal key recipes. This preparation retains every field as fixed opening text and adds no cipher trials.',
                     'guard': 'Only named cache/receipt/context/registry JSON or Markdown; no Eye/private/raw/scratch/truth/native/game/network reads.'}
    write_json(out / 'INPUTS.json', input_receipt)
    result = {'schema': 'sourced_opening_preparation_result_v1', 'date': DATE,
              'status': 'READY_SOURCE_PACKET_NOT_SIGNAL', 'is_SIGNAL': False,
              'counts': counts, 'per_alphabet_coverage': per_alphabet,
              'execution_source': source_pin,
              'compact_packet_pin': packet_pin, 'source_instances_pin': instance_pin,
              'generated_manifest': manifest, 'regeneration': commands,
              'limits': [assumptions['provenance_limit'], assumptions['Finnish_source'],
                         'First19 is a uniformly declared crib window, not independently established Eye plaintext.',
                         'Alphabet membership and prefix capacity are source eligibility only, not cipher or key evidence.',
                         'Literal backslash sequences are preserved; no display/runtime conversion is claimed.',
                         'All56 origins retained; alias prefixes are one execution candidate, not independent evidence.',
                         'No Eye ciphertext, cipher execution, key derivation or plaintext recovery occurred.'],
              'editing': 'No post-run numerical changes; exact executed source snapshot retained.'}
    write_json(out / 'RESULT.json', result)
    lines = ['# Sourced opening cribs - October 11, 2026', '',
             'This is a READY source packet, not a cipher result or SIGNAL. It uses all28 current English tablet fields linked by October book XML references. Current wording is not authenticated October2020 wording; this table has no Finnish column.', '',
             'For every field retain NFC original case and NFC uppercase, then take the first min(19,length) Unicode code points from index0. The19 bound was supplied from the shorter common transition capacity across declared c1/c2 frames before preparation. No Eye input was opened. No strip, whitespace collapse, punctuation change, padding, replacement, word-boundary selection or escape interpretation occurs. Literal backslash+n remains two source characters (and becomes backslash+N under uppercase).', '',
             f"The packet retains56 source instances and {len(cribs)} distinct prefix strings; {56-len(cribs)} duplicate instances link to their first exact prefix representative. Prefix length counts: {json.dumps(counts['source_instance_lengths'], sort_keys=True)}. All29 fixed83-character alphabets are retained with their original ordered character strings and registry pin.", '',
             'The [compact packet](../results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json) contains `cribs[]` with ID, exact `text`, length, UTF8 hash, all source-instance IDs and eligible alphabet IDs. [Source instances](../results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json) preserve all56 field/case origins, full-field hashes/lengths, currentCSV provenance and exact OctoberXML references/member pins without copying whole fields.', '',
             'The input caches are the exact prior `CURRENT_EN_FIELDS.json`, `XML_REFERENCES.json` and `ESCAPE_AUDIT.json` under `results/tier1_final_tablet_keys_20261011/generated/`; their raw pins are in INPUTS. The currentCSV and originalWAK/XML payloads were not reopened. The fixed registry is `results/plaintext_alphabets_20261011/ALPHABETS.json` (78202 bytes, SHA256 '+PINS[REGISTRY][1]+').', '',
             '## Exact source prefixes', '', '| ID | Prefix as JSON | Length | Source instances | Eligible ordered alphabets |', '|---|---|---:|---:|---:|']
    for c in cribs:
        shown = json.dumps(c['text'], ensure_ascii=True).replace('|', '&#124;')
        lines.append(f"| {c['id']} | `{shown}` | {c['length_codepoints']} | {len(c['source_instance_ids'])} | {len(c['eligible_alphabet_ids'])} |")
    lines += ['', '## Membership coverage', '', '| Alphabet | Eligible unique prefixes | Eligible origins (original / uppercase) |', '|---|---:|---:|']
    for coverage in per_alphabet:
        lines.append(f"| {coverage['alphabet_id']} | {coverage['eligible_distinct_prefixes']} | {coverage['eligible_source_instances']} ({coverage['original_case_instances']} / {coverage['uppercase_instances']}) |")
    lines += ['', 'Zero Eye inputs, cipher trials, key derivations, plaintext decodings and historical supplied-word-pair credit. Membership eligibility is not developer-selection evidence. No intended Eye opening or language is asserted.', '',
              '## Portable regeneration', '', 'Use a fresh destination; the helper rejects existing output/note paths. Restore only the exact pinned local caches and fixed registry already attested by the prior source receipts. Python standard library only; no network or old module execution is used.', '', '```text', commands[0], '```', '',
              'The executed source and source-only fixtures are in ignored generated/ with size/SHA256 manifests in RESULT. Root owns ledger/map/Git integration.']
    note.parent.mkdir(parents=True, exist_ok=True)
    note.write_bytes(('\n'.join(lines) + '\n').encode('utf-8'))
    print(json.dumps({'status': result['status'], 'counts': counts, 'script': source_pin,
                      'packet': packet_pin, 'source_instances': instance_pin,
                      'output': str(out), 'note': str(note)}, ensure_ascii=True))


if __name__ == '__main__':
    main()
