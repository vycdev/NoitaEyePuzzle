"""Discovery screen: per-body stationary C->Unicode character, many-to-one allowed.

An exclusion concerns only these sources, normalizations, complete windows and
two cipher directions. A surviving window is a lead, not a recovered message.
Only --self-test uses synthetic input; actual mode consumes an exclusive marker.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import types
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = 'data/reference_texts/kalevala_manifest.json'
MANIFEST_SHA = '6b76f4f0c4193b28683bb2e35b9de187d2a81c87df04589acc4fbfaa1b51f9ee'
READER = 'scripts/first_eight_reader.py'
READER_SHA = '26e2fa0604f3888344a88c4b2fe9088459559e9fed321a94efcf927dcd0cc3f6'
RAW = 'data/raw/ngraham_trigrams.csv'
RAW_SHA = '2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4'
RAW_BYTES = 3714
REFS = (
    ('data/reference_texts/kalevala_finnish_pg7000.txt', 658382,
     '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
    ('data/reference_texts/kalevala_english_pg5186.txt', 870311,
     'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
)
POLICIES = ('nfc_letters', 'nfc_letters_spaces',
            'nfkd_letters', 'nfkd_letters_spaces')
SCOPE = {
    'model': 'stationary_cipher_label_to_one_normalized_unicode_codepoint',
    'maps_are_body_specific': True, 'many_cipher_labels_may_share_a_character': True,
    'one_cipher_label_per_normalized_character': True,
    'complete_body_contiguous_source_windows': True, 'all_offsets_scanned': True,
    'cipher_directions': ['forward', 'reverse'], 'initial_markers_omitted': True,
    'source_punctuation_deleted_not_replaced': True,
    'source_intro_and_headings_inside_pg_envelope_retained': True,
    'unicode_units': 'normalized codepoints, not grapheme clusters',
    'letters_definition': 'Unicode str.isalpha; remaining marks are not letters',
    'uppercase_definition': 'Unicode upper(), including any letter expansions',
    'nfc_definition': 'NFC before and after uppercase; retain alphabetic codepoints',
    'nfkd_definition': 'NFKD before and after uppercase; delete category M marks',
    'spaces_definition': 'retain original Unicode whitespace, collapse and trim',
    'whole_raw_hash_includes_opaque_ninth_bytes': True,
    'actual_ninth_numeric_decode': False, 'key_or_plaintext_recovered': False,
    'all_nine_Eye_messages_solved': False,
}


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def identity(path, blob):
    return {'path': str(path), 'sha256': digest(blob), 'size_bytes': len(blob)}


def publish(path, value):
    blob = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(blob)
    return identity(path, blob)


def pg_body(text):
    """Remove only the outer START/END marker lines and their outer envelopes."""
    starts = list(re.finditer(r'^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', text, re.M))
    ends = list(re.finditer(r'^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$', text, re.M))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        raise ValueError('exactly one ordered PG START/END envelope required')
    return text[starts[0].end():ends[0].start()]


def normalize(text, policy):
    if policy not in POLICIES:
        raise ValueError('fixed normalization policy required')
    form = 'NFKD' if policy.startswith('nfkd') else 'NFC'
    text = unicodedata.normalize(form, unicodedata.normalize(form, text).upper())
    if form == 'NFKD':
        text = ''.join(c for c in text if not unicodedata.category(c).startswith('M'))
    spaces = policy.endswith('_spaces')
    text = ''.join(c for c in text if c.isalpha() or (spaces and c.isspace()))
    return ' '.join(text.split()) if spaces else text


def equality_pairs(cipher):
    """Every repeated position must equal its label's earliest representative."""
    first, pairs = {}, []
    for i, label in enumerate(cipher):
        if label in first:
            pairs.append((first[label], i))
        else:
            first[label] = i
    return pairs


def scan(cipher, source):
    if not cipher:
        raise ValueError('nonempty complete body required')
    pairs = equality_pairs(cipher)
    count, examples = 0, []
    offsets = max(0, len(source) - len(cipher) + 1)
    for start in range(offsets):
        if all(source[start + a] == source[start + b] for a, b in pairs):
            count += 1
            if len(examples) < 3:
                window = source[start:start + len(cipher)]
                mapping = {str(label): window[i] for i, label in enumerate(cipher)}
                examples.append({'offset_codepoints': start, 'text': window, 'mapping': mapping})
    return {'offsets_scanned': offsets, 'equality_pair_count': len(pairs),
            'full_survivors': count, 'examples': examples}


def direct_mapping(cipher, window):
    """Independent literal oracle: no equality-pair construction or injectivity."""
    if len(cipher) != len(window):
        return False
    assignment = {}
    for label, character in zip(cipher, window):
        if label in assignment and assignment[label] != character:
            return False
        assignment[label] = character
    return True


def self_test():
    checks = 0
    for cipher in ((0, 1, 0), (0, 0, 1), (0, 1, 2), (2, 1, 2, 1)):
        for source in ('AAA', 'AAB', 'XXABA', 'ABAABBBAA', 'ÄBÄ AÉA'):
            expected = [i for i in range(max(0, len(source) - len(cipher) + 1))
                        if direct_mapping(cipher, source[i:i + len(cipher)])]
            result = scan(cipher, source)
            assert result['full_survivors'] == len(expected)
            assert [e['offset_codepoints'] for e in result['examples']] == expected[:3]
            checks += 1
    assert scan((0, 1, 0), 'AAA')['full_survivors'] == 1  # many-to-one
    assert scan((0, 1, 0), 'AAB')['full_survivors'] == 0  # repeated-label contradiction
    assert scan((0, 1, 0), 'XXABA')['examples'][0]['offset_codepoints'] == 2
    assert scan((0, 0, 1), 'BAA')['full_survivors'] == 0
    assert scan(tuple(reversed((0, 0, 1))), 'BAA')['full_survivors'] == 1
    assert normalize('äÉß', 'nfc_letters') == 'ÄÉSS'
    assert normalize('äÉß', 'nfkd_letters') == 'AESS'
    assert normalize('a\u0308', 'nfc_letters_spaces') == 'Ä'
    assert normalize('a\u0308', 'nfkd_letters_spaces') == 'A'
    assert normalize(' A,\n B--- C  ', 'nfc_letters_spaces') == 'A B C'
    assert normalize("D'OR", 'nfkd_letters') == 'DOR'
    envelope = 'outside\n*** START OF THE PROJECT GUTENBERG EBOOK TEST ***\nIntro\nA\n*** END OF THE PROJECT GUTENBERG EBOOK TEST ***\noutside'
    assert pg_body(envelope).strip() == 'Intro\nA'
    checks += 12
    cipher = tuple(i % 7 for i in range(119))
    source = 'ZZ' + 'ABACADA' * 17  # full body length; several labels map to A
    expected = [i for i in range(3) if direct_mapping(cipher, source[i:i + 119])]
    result = scan(cipher, source)
    assert expected == [2] and result['full_survivors'] == 1
    assert result['examples'][0]['text'] == source[2:]
    assert result['examples'][0]['offset_codepoints'] == 2
    checks += 1
    return {'status': 'SELF_TEST_PASS', 'synthetic_checks': checks,
            'actual_input_or_reference_files_used': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--started', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.self_test:
        if args.started is not None or args.output is not None:
            parser.error('--self-test takes no output paths')
        print(json.dumps(self_test(), sort_keys=True))
        return
    if args.started is None or args.output is None:
        parser.error('actual mode requires --started and --output')
    started, output = args.started.resolve(), args.output.resolve()
    if started == output or started.exists() or output.exists():
        raise FileExistsError('distinct fresh exclusive marker and result paths required')
    script_blob = Path(__file__).read_bytes()
    reader_blob = (ROOT / READER).read_bytes()
    manifest_blob = (ROOT / MANIFEST).read_bytes()
    if digest(reader_blob) != READER_SHA or digest(manifest_blob) != MANIFEST_SHA:
        raise ValueError('fixed reader and corpus manifest source identities required')
    manifest = json.loads(manifest_blob.decode('utf-8'))
    if len(manifest) != len(REFS):
        raise ValueError('exact two reference texts required')
    texts, corpus = [], []
    for entry, (path, size, expected_sha) in zip(manifest, REFS):
        if (entry['path'], entry['size_bytes'], entry['sha256']) != (path, size, expected_sha):
            raise ValueError('fixed reference descriptor required')
        blob = (ROOT / path).read_bytes()
        if len(blob) != size or digest(blob) != expected_sha:
            raise ValueError('fixed reference bytes required')
        texts.append(blob.decode('utf-8', errors='strict'))
        corpus.append(entry)
    authorities = {'script': identity(Path(__file__), script_blob),
                   'reader': identity(READER, reader_blob),
                   'corpus_manifest': identity(MANIFEST, manifest_blob), 'corpus': corpus}
    started_identity = publish(started, {
        'schema': 'homophonic-source-screen-started-v1', 'authorities': authorities,
        'policies': list(POLICIES), 'scope': SCOPE,
        'raw_read_hash_decode_and_science_follow_this_marker': True})
    texts = [pg_body(text) for text in texts]
    reader = types.ModuleType('fresh_homophonic_first_eight_reader')
    exec(compile(reader_blob, READER, 'exec'), reader.__dict__)
    raw_blob = (ROOT / RAW).read_bytes()
    if len(raw_blob) != RAW_BYTES or digest(raw_blob) != RAW_SHA:
        raise ValueError('fixed opaque whole raw envelope required')
    selected = reader.first_eight_edge_input(raw_blob)
    cases = []
    for entry, text in zip(corpus, texts):
        for policy in POLICIES:
            normalized = normalize(text, policy)
            for name, body in selected['body_rows']:
                for direction in ('forward', 'reverse'):
                    cipher = body if direction == 'forward' else tuple(reversed(body))
                    result = scan(cipher, normalized)
                    cases.append({'corpus_path': entry['path'], 'policy': policy,
                                  'normalized_codepoints': len(normalized), 'body': name,
                                  'body_length': len(body), 'direction': direction, **result})
    result_identity = publish(output, {
        'schema': 'homophonic-source-screen-result-v1', 'status': 'COMPLETED_SOURCE_SCREEN',
        'authorities': authorities, 'started': started_identity,
        'input': identity(RAW, raw_blob), 'input_receipt': selected['input_receipt'],
        'python_version': sys.version, 'unicode_version': unicodedata.unidata_version,
        'policies': list(POLICIES), 'scope': SCOPE, 'case_count': len(cases), 'cases': cases,
        'exclusion_scope': 'zero count excludes only that exact corpus/policy/direction/body under this stationary one-way model',
        'survivors_are_discovery_leads_not_verified_plaintexts': True})
    print(json.dumps({'status': 'COMPLETED_SOURCE_SCREEN', 'result': result_identity}, sort_keys=True))


if __name__ == '__main__':
    main()
