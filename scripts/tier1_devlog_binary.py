"""A59 Tier1: official devlog's one-based five-bit A-Z convention.

python scripts/tier1_devlog_binary.py --prepare
python scripts/tier1_devlog_binary.py --nulls 199 --seed 2026101059
Static exact post text only, in memory; no saved HTML/media or game execution.
The one-based table is not called Bacon's historical alphabet.
"""
import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import html
import itertools
import json
import math
from pathlib import Path
import random
import re
import time
import unicodedata
import urllib.request

WORK = Path(__file__).resolve().parents[1]
ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
OUT = WORK / 'results/tier1_devlog_binary_20261010'
POST = 'https://devlog.noitagame.com/post/188006360798/huge-thanks-to-all-of-you-for-your-support-and-the'
BITLINE = '00010-00001-00011-01011-00111-10010-01111-10101-01110-00100'
EXPECTED_CODES = [2, 1, 3, 11, 7, 18, 15, 21, 14, 4]
EXPECTED_PLAIN = 'BACKGROUND'
FRAMINGS = ('canonical_digits', 'physical_rows')
MASKS = tuple(range(1, 31))
TABLE_NAME = 'official_devlog_one_based26'
CORPORA = {
    'English Kalevala': 'data/reference_texts/kalevala_english_pg5186.txt',
    'Finnish Kalevala': 'data/reference_texts/kalevala_finnish_pg7000.txt',
}
PRIOR = WORK / 'scripts/tier1_bacon.py'
PRIOR_RECEIPTS = ('INPUTS.json', 'RESULT.json', 'SOURCE_TABLE.json')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    normalized = data.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')
    return {'path': str(path.resolve()), 'bytes': len(data), 'sha256': sha(data),
            'normalized_utf8_lf_sha256': sha(normalized)}


def write_json(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write('\n')


def guarded_function(path, name, namespace):
    source = path.read_text('utf-8-sig')
    tree = ast.parse(source, filename=str(path))
    selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(selected) == 1 and not selected[0].decorator_list
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal))
                   for n in ast.walk(selected[0]))
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), namespace)
    segment = ast.get_source_segment(source, selected[0]).replace('\r\n', '\n').replace('\r', '\n')
    return namespace[name], {'path': str(path.resolve()), 'function': name,
                             'normalized_function_source_sha256': sha(segment.encode('utf-8')),
                             'scope': 'Exactly this FunctionDef; no imports, other module definitions or experiment/main execution.'}


def load_block_helpers():
    namespace = {'Counter': Counter}
    descriptions = []
    for name in ('group_tokens', 'frame_statistics', 'candidate_setting'):
        _, desc = guarded_function(PRIOR, name, namespace)
        descriptions.append(desc)
    return namespace, descriptions


def table_character(code):
    return chr(64 + code) if 1 <= code <= 26 else None


def fixture_checks(namespace):
    groups = BITLINE.split('-')
    codes = [int(group, 2) for group in groups]
    plain = ''.join(table_character(n) for n in codes)
    assert all(len(group) == 5 and set(group) <= {'0', '1'} for group in groups)
    assert codes == EXPECTED_CODES and plain == EXPECTED_PLAIN and 0 not in codes
    assert '-'.join(format(ord(letter) - 64, '05b') for letter in plain) == BITLINE
    bits = tuple(int(c) for group in groups for c in group)
    decoded, diagnostic = namespace['group_tokens'](bits, 2, 0, False)
    assert decoded == EXPECTED_CODES and diagnostic['complete_groups'] == 10
    assert diagnostic['UNKNOWN_slots'] == 0
    assert table_character(0) is None and table_character(27) is None and table_character(31) is None
    assert table_character(1) == 'A' and table_character(26) == 'Z'
    edges, _, counts, _, _ = namespace['frame_statistics'](
        [('fixture', 0, (0, 0, 0, 0, 1)), ('fixture', 1, (0,))], 2, 0, False, True)
    assert edges == {(-1, -1): 2} and counts['singleton_frame_floor_units'] == 2
    return {'literal_source_roundtrip': True, 'source_fixture_through_unchanged_A57_grouping': True,
            'source_codes': codes, 'source_plain': plain, 'zero_and_27_to31_no_letter': True,
            'singleton_floor_rule': True, 'performed_before_actual_evaluation': True}


def prepare():
    assert not (OUT / 'SOURCE_FIXTURE.json').exists(), 'Preserve the exact source receipt'
    namespace, helpers = load_block_helpers()
    checks = fixture_checks(namespace)
    request = urllib.request.Request(POST, headers={'User-Agent': 'Mozilla/5.0 Tier1 static source verification'})
    with urllib.request.urlopen(request, timeout=30) as response:
        raw = response.read(1048577)
        final_url = response.geturl()
    assert len(raw) <= 1048576 and final_url == POST
    source = raw.decode('utf-8')
    assert BITLINE in html.unescape(source)
    metadata = []
    for script in re.findall(r'<script[^>]*type=["\x27]application/ld\+json["\x27][^>]*>(.*?)</script>',
                             source, re.I | re.S):
        try:
            value = json.loads(html.unescape(script))
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict) and value.get('@type') == 'SocialMediaPosting':
            metadata.append(value)
    assert len(metadata) == 1
    value = metadata[0]
    assert value['author']['name'] == 'nollagames'
    assert value['datePublished'] == '2019-09-28T18:43:53+00:00'
    record = {
        'idea': 'A59', 'url': POST, 'final_url': final_url,
        'retrieved_UTC': datetime.now(timezone.utc).isoformat(),
        'source_type': 'Official Noita Dev Log public post, static HTML read in memory only.',
        'author_JSON_LD_name': value['author']['name'],
        'author_JSON_LD_url': value['author'].get('url'),
        'datePublished': value['datePublished'], 'literal_bitline': BITLINE,
        'literal_bitline_utf8_sha256': sha(BITLINE.encode('utf-8')),
        'codes_MSB_first': EXPECTED_CODES, 'decoded_chr64plusn': EXPECTED_PLAIN,
        'source_fixture_checks': checks,
        'in_memory_HTML_bytes': len(raw), 'in_memory_HTML_sha256': sha(raw),
        'earlier_parent_supplied_HTML_sha256': '12aeb14447816b1eeba87785257d8b946cdfe3b2c00aeac0e9ed670da0b95030',
        'HTML_hash_limit': 'Dynamic Tumblr markup may change; HTML hash is provenance only, not an equality guard. No full HTML or media was saved.',
        'source_attribution_limit': 'Organizational nollagames author; no individual author attribution and no claim this post is an Eye hint.',
        'officiality': 'Exact devlog.noitagame.com post; root developer-source agent separately verified the official homepage DevLog link. This script accesses only the exact post.',
        'table': {'name': TABLE_NAME, 'rule': 'Complete five-bit integer1..26 maps to chr(64+n) A..Z.',
                  'code0': 'UNKNOWN_UNATTESTED_ZERO; no source space rule.',
                  'codes27_to31': 'INVALID_UNUSED; no character expansion.',
                  'provenance_limit': 'The ten source values verify this literal one-based ordinal convention. Applying all1..26 to eyes is the declared exploratory hypothesis, not an authenticated Eye rule or historical Bacon table.'},
        'guarded_A57_fixture_helpers': helpers,
        'prepared_before_any_A59_Eye_evaluation': True,
        'generated_manifest': [],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / 'SOURCE_FIXTURE.json', record)
    print(json.dumps({'prepared': True, 'fixture': EXPECTED_PLAIN,
                      'html_sha256': record['in_memory_HTML_sha256'],
                      'literal_bitline_sha256': record['literal_bitline_utf8_sha256']}, ensure_ascii=True), flush=True)


def verify_packet(packet):
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    for message in packet['messages'].values():
        seen = set()
        for j, trigram in enumerate(message['trigrams']):
            value = trigram['value']
            assert 0 <= value < 83 and trigram['index'] == j
            assert message['values'][j] == value
            digits = [value // 25, value // 5 % 5, value % 5]
            assert trigram['digits'] == digits and len(trigram['coordinates']) == 3
            for (row, column), digit in zip(trigram['coordinates'], digits):
                assert message['rows'][row][column] == digit
                assert (row, column) not in seen
                seen.add((row, column))
        assert len(seen) == sum(len(row) for row in message['rows'])
    assert len(packet['messages']) == 9


def framed_messages(messages, permutation, streams):
    framed = {name: [] for name in FRAMINGS}
    for name, message in messages.items():
        values = streams({name: message}, permutation)
        for framing in FRAMINGS:
            assert sum(map(len, values[framing])) == 3 * (len(message['values']) - 16)
            framed[framing].extend((name, j, tuple(int(c) for c in text))
                                   for j, text in enumerate(values[framing]) if text)
    return framed


def details(decoded):
    counts, per_message, samples = Counter(), {}, []
    for name, ordinal, tokens in decoded:
        summary, text = per_message.setdefault(name, Counter()), []
        for code in tokens:
            character = table_character(code)
            if code < 0:
                state, preview = 'UNKNOWN_PARTIAL', '?'
            elif code == 0:
                state, preview = 'UNKNOWN_UNATTESTED_ZERO', '<0>'
            elif code > 26:
                state, preview = 'INVALID_UNUSED', f'<{code}>'
            else:
                state, preview = 'LETTER', character
            counts[state] += 1
            summary[state] += 1
            text.append(preview)
        summary['slots'] += len(tokens)
        if len(samples) < 12:
            samples.append({'message': name, 'frame': ordinal,
                            'first80_slots': ''.join(text[:80]), 'slots': len(tokens)})
    return {'totals': dict(counts), 'per_message': {n: dict(c) for n, c in per_message.items()},
            'samples': samples, 'complete_decoder': all(counts[n] == 0 for n in
                ('UNKNOWN_PARTIAL', 'UNKNOWN_UNATTESTED_ZERO', 'INVALID_UNUSED'))}


def evaluate(framed, models, names, helpers, retain=False):
    best, eligible = None, 0
    for framing, reverse, phase, mask in itertools.product(FRAMINGS, (False, True), range(5), MASKS):
        edges, frequencies, diagnostic, by_message, decoded = helpers['frame_statistics'](
            framed[framing], mask, phase, reverse, retain)
        distinct = {table_character(code) for code in frequencies if table_character(code) is not None}
        if (diagnostic['score_units'] <= 0 or len(distinct) < 2 or
                any(by_message.get(n, {}).get('complete_groups', 0) < 2 for n in names)):
            continue
        eligible += 1
        characters = {code: table_character(code) for code in frequencies}
        characters[-1] = None
        for language, (scores, floor) in models.items():
            value = math.fsum(n * scores.get((characters[a], characters[b]), floor)
                              for (a, b), n in edges.items()) / diagnostic['score_units']
            if best is None or value > best['score']:
                best = {'score': value, 'setting': helpers['candidate_setting'](
                    mask, framing, reverse, phase, TABLE_NAME, language)}
                if retain:
                    best['diagnostic'] = dict(diagnostic)
                    best['message_diagnostic'] = {n: dict(c) for n, c in by_message.items()}
                    best['decoded'] = details(decoded)
                    best['floor_score_units'] = sum(n for (a, b), n in edges.items()
                                                    if characters[a] is None or characters[b] is None)
                    best['distinct_valid_letters'] = len(distinct)
    if best is None:
        raise ValueError('No eligible five-bit readings; do not substitute a new menu.')
    best['eligible_readings'] = eligible
    best['scored_columns'] = 2 * eligible
    if retain:
        best['frame_counts'] = {n: len(v) for n, v in framed.items()}
    return best


def run(args):
    assert args.nulls == 199
    assert not any((OUT / n).exists() for n in ('INPUTS.json', 'RESULT.json')), 'Preserve existing receipts'
    started = time.monotonic()
    source = json.loads((OUT / 'SOURCE_FIXTURE.json').read_text('utf-8-sig'))
    helpers, helper_receipts = load_block_helpers()
    checks = fixture_checks(helpers)
    assert source['literal_bitline'] == BITLINE and source['codes_MSB_first'] == EXPECTED_CODES
    assert source['decoded_chr64plusn'] == EXPECTED_PLAIN and source['prepared_before_any_A59_Eye_evaluation']
    namespace = {'Counter': Counter, 'math': math, 'unicodedata': unicodedata}
    streams, stream_receipt = guarded_function(ROOT / 'scripts/tier1_music.py', 'streams', namespace)
    model, model_receipt = guarded_function(ROOT / 'scripts/tier1_themes.py', 'model', namespace)
    inputs = {name: receipt(ROOT / name) for name in
              ('notes/IDEAS.md', 'data/research-map.json', 'scripts/tier1_music.py', 'scripts/tier1_themes.py')}
    inputs[str(PRIOR)] = receipt(PRIOR)
    prior_objects = {}
    for name in PRIOR_RECEIPTS:
        path = WORK / 'results/tier1_bacon_20261010' / name
        inputs[str(path)] = receipt(path)
        prior_objects[name] = json.loads(path.read_text('utf-8-sig'))
    assert prior_objects['INPUTS.json']['menu']['alphabets'] == {
        'supplied_24_IJ_UV_merged': 'ABCDEFGHIKLMNOPQRSTUWXYZ', 'conventional_26': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'}
    assert prior_objects['SOURCE_TABLE.json']['experimental_tables']['conventional_26']['entries'][0]['letter'] == 'A'
    packet_path = WORK / 'data/derived/messages.json'
    inputs['data/derived/messages.json'] = receipt(packet_path)
    for name, path in CORPORA.items():
        inputs[path] = receipt(WORK / path)
    menu = {
        'one_masks': list(MASKS), 'classifier': '(mask>>orientation)&1, all30 nonconstant masks including complements',
        'phases': list(range(5)), 'directions': ['forward_each_frame', 'reverse_each_frame'],
        'framings': list(FRAMINGS), 'mapping_readings': 600, 'corpora': 2, 'maximum_scored_columns': 1200,
        'alphabet_rule': 'Only complete integer1..26 ->chr(64+n). Code0 UNKNOWN_UNATTESTED_ZERO;27..31 INVALID_UNUSED. No space/offset alternatives.',
        'bit_order': 'MSB_first', 'header': 'First16 canonical labels removed at their physical coordinates before framing.',
        'boundaries': 'Canonical body per message or contiguous physical row fragment; never join rows/gaps/messages.',
        'incomplete': 'Exact A57 group_tokens: one UNKNOWN per nonempty phase-prefix segment and incomplete final block; count all unmatched cells.',
        'eligibility': 'Exact A57 rule: >=2 complete five-bit groups per original message, >=2 distinct valid letters globally, positive score denominator.',
        'score': 'Unchanged S07 joint add-one corpus bigram model. Mean within-frame adjacent token score; unknown/invalid neighbors use floor. A singleton frame contributes one floor unit regardless of validity.',
        'primary': 'Maximum language score over the whole600-reading/two-corpus menu; add-one matched-null p<=.01 is SIGNAL.',
        'no_extensions': 'No alternate decoder offset/table, zero-as-space, bit reversal, fitted key/classifier, per-message phase or score tuning.',
    }
    record = {
        'tier': 1, 'idea': 'A59', 'owned_paths': [str(Path(__file__).resolve()), str(OUT)],
        'exact_local_input_allowlist': inputs, 'guarded_helpers': helper_receipts + [stream_receipt, model_receipt],
        'A57_source_location': 'Explicitly allowed current owned-worktree script and exact three receipts; root integration paths were absent at scope check. No fallback elsewhere.',
        'source_fixture': receipt(OUT / 'SOURCE_FIXTURE.json'), 'source_fixture_checks_before_actual_evaluation': checks,
        'duplicate_check': {'A57_result': prior_objects['RESULT.json']['result'],
                            'A57_p': prior_objects['RESULT.json']['p_add_one'],
                            'A57_decoder': 'Zero-based24/26 tables; no one-based alphabet in the exact menu.',
                            'new_rule': 'Literal one-based1..26 ordinal convention derived from the official devlog example, with the same group/frame/classifier/scorer menu.'},
        'menu': menu,
        'null': {'count': args.nulls, 'seed': args.seed,
                 'definition': 'Common uniform permutation of labels0..82, same in all nine messages; reconstruct three base5 digits at original trigram coordinates, identical H16 mask and full menu.',
                 'preserves': ['message lengths', 'label equality and no adjacent label repeats',
                               'shared header equality before identical removal', 'ragged geometry and masked physical gaps'],
                 'does_not_preserve': 'Original marginal eye-direction counts.'},
        'limits': ['Tier1 exploratory screen, all-nine exposed input; no fresh held-out recovery, independent review or cipher-family exclusion.',
                   'Official organizational post provides a source convention and general design context, not a stated Eye hint or individual-author attribution.',
                   'The source fixture has no zero value; zero is never mapped to a space.',
                   'This is a one-based ordinal binary alphabet, not Bacon historical24/26 table.',
                   'Invalid and incomplete groups remain in the scored denominator; no complete decoder is claimed.',
                   'Only the exact post was fetched as static public text in memory; no full HTML/media/source execution or broader audit.'],
        'source_script': receipt(Path(__file__)), 'generated_manifest': [],
        'dependencies': 'Python standard library, exact guarded A57 block/music stream/S07 model definitions.',
        'source_prepare_command': 'python scripts/tier1_devlog_binary.py --prepare',
        'regenerate': f'python scripts/tier1_devlog_binary.py --nulls {args.nulls} --seed {args.seed}',
    }
    write_json(OUT / 'INPUTS.json', record)
    packet = json.loads(packet_path.read_text('utf-8-sig'))
    verify_packet(packet)
    messages = packet['messages']
    models = {name: model(WORK / path) for name, path in CORPORA.items()}
    actual_frames = framed_messages(messages, list(range(83)), streams)
    actual = evaluate(actual_frames, models, tuple(messages), helpers, retain=True)
    rng, null_results = random.Random(args.seed), []
    for trial in range(args.nulls):
        permutation = list(range(83))
        rng.shuffle(permutation)
        null_results.append(evaluate(framed_messages(messages, permutation, streams), models,
                                     tuple(messages), helpers))
        if (trial + 1) % 20 == 0:
            print(f'null {trial + 1}/{args.nulls}', flush=True)
    values = [n['score'] for n in null_results]
    exceedances = sum(n >= actual['score'] for n in values)
    p_value = (exceedances + 1) / (args.nulls + 1)
    result = {
        'tier': 1, 'idea': 'A59', 'result': 'SIGNAL' if p_value <= .01 else 'NOTHING',
        'best_score': actual['score'], 'exceedances': exceedances, 'nulls': args.nulls,
        'p_add_one': p_value, 'seed': args.seed, 'null_mean': sum(values) / len(values),
        'null_min': min(values), 'null_max': max(values),
        'tested_readings': 600, 'corpus_models': 2, 'maximum_scored_columns': 1200,
        'actual': actual, 'null_menu_maxima': null_results,
        'coverage': {'messages': len(messages), 'body16_cells': sum(len(s) for _, _, s in actual_frames['canonical_digits']),
                     'canonical_frames': len(actual_frames['canonical_digits']), 'physical_fragments': len(actual_frames['physical_rows'])},
        'menu': menu, 'null_definition': record['null'], 'duplicate_scope': record['duplicate_check'],
        'source_fixture_checks': checks, 'source_fixture_sha256': sha((OUT / 'SOURCE_FIXTURE.json').read_bytes()),
        'input_receipt_sha256': sha((OUT / 'INPUTS.json').read_bytes()),
        'source_script': record['source_script'], 'limits': record['limits'], 'generated_manifest': [],
        'dependencies': record['dependencies'], 'source_prepare_command': record['source_prepare_command'],
        'regenerate': record['regenerate'], 'elapsed_seconds': time.monotonic() - started,
    }
    write_json(OUT / 'RESULT.json', result)
    print(json.dumps({k: result[k] for k in ('idea', 'result', 'best_score', 'exceedances', 'nulls',
                                            'p_add_one', 'elapsed_seconds')}, ensure_ascii=True), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=2026101059)
    args = parser.parse_args()
    if args.prepare:
        prepare()
    else:
        run(args)


if __name__ == '__main__':
    main()
