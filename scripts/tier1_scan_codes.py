"""A48 Tier1 literal83-key PC/XT set1 scan-code legend codebook.

Prepare source-fixed transcription before messages; downloaded C/header text is
parsed as numeric data only, never compiled/executed. No modifier/break state.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import html
import json
import math
from pathlib import Path
import random
import re
import time
import unicodedata
import urllib.request

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
SCRIPT = 'scripts/tier1_scan_codes.py'
OUTPUT = 'results/tier1_scan_codes_20261010'
SEED = 2026101048
NULLS = 199
ROOT_FILES = ('notes/IDEAS.md', 'data/research-map.json', 'scripts/tier1_themes.py',
              'scripts/tier1_keyboard.py', 'results/tier1_keyboard_20261010/INPUTS.json',
              'results/tier1_keyboard_20261010/RESULT.json')
CORPORA = {'english': 'data/reference_texts/kalevala_english_pg5186.txt',
           'finnish': 'data/reference_texts/kalevala_finnish_pg7000.txt'}
PUBLIC_FILES = (
    ('q37617.html', 'https://helparchive.huntertur.net/document/36294',
     'a5100fa9301f060772d6ee9ebbdbc278988342565c1685b81ba19fcae4320a62',
     'Reproduced Microsoft KB Q37617, last reviewed1997-08-26; table credits Norton. Third-party reproduction, not a primary IBM table.'),
    ('atkbd.c.txt', 'https://raw.githubusercontent.com/torvalds/linux/master/drivers/input/keyboard/atkbd.c',
     '97e49e011aef59bbd2065109fb23b27faefee33a7d91000745bedce452d1ae7a',
     'Primary Linux source. atkbd_unxlate_table maps translated/set1 code to set2; atkbd_set2_keycode maps to Linux KEY numeric code.'),
    ('input-event-codes.h.txt', 'https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/linux/input-event-codes.h',
     'c51a642306313045e83b853c729902eadf50856c3af5e260bbfc762e54e798ae',
     'Primary Linux KEY_* constant definitions; numeric data parsed only.'),
)
IBM_URL = 'https://www.manualslib.com/manual/4563968/Ibm-Personal-Computer-Xt.html?page=75'
IBM_TRANSCRIPTION = ('The keyboard has 83 keys arranged in three major groupings.\n'
                     'Break codes are formed by adding hex 80 to make codes.\n')
MENU = {
    'offsets': [0, 1], 'literal_arithmetic': 'scan_code = relabelled_canonical_label + offset, no modulo, sorting or substitution.',
    'framings': ['full', 'body16'], 'directions': ['forward', 'reverse'],
    'mapping_cases': 8, 'corpus_cases': 2,
    'frame_rule': 'One canonical numeric label sequence per original message; full includes known shared prefix, body16 suppresses first16 canonical labels. Reverse each entire selected message when specified. No physical grid/navigation.',
    'transcription': 'Reproduced83-key PC/PC-XT column codes01..53hex only, corroborated for26 letter codes and SPACE with primary Linux numeric tables.',
    'valid': 'Only single literal US A-Z legends and case-normalized Space give one scored character; Space becomes ASCII space.',
    'special_keys': 'Digits, punctuation, keypad, ESC, modifiers, function keys, RETURN and TAB emit one INVALID_NONTEXT None slot. No initial-letter expansion, shifted legend, NumLock interpretation, editing action or whitespace expansion.',
    'unknown': 'Unassigned scan0 emits one UNKNOWN_SCAN None slot. No slots dropped.',
    'primary': 'Sole primary maximum mean fixed S07 themes.model joint-bigram log probability over all within-message adjacent character slots, all8 mappings and both corpora.',
    'scorer': 'Unchanged NFC-uppercase space+A-Z+ÅÄÖ add-one joint bigram model; corpus spaces collapsed, candidate spaces retained. Every edge involving INVALID/UNKNOWN receives the corpus floor and stays in the denominator.',
    'eligibility': 'Every original message contributes at least2 slots and the pooled within-message pair denominator is nonzero; same actual/null rule.',
    'decision': 'SIGNAL only if sole primary whole-menu p<=.01. Letter density is reported descriptively, not another significance gate.',
    'null': '199 uniform common permutations of labels0..82 shared across all nine messages, both offsets, header policies and directions; full menu/both corpora rescored.',
    'limits': 'Literal key legends interpreted as plaintext, not a real BIOS text decoder: no break codes or shift state exist in this stream.83/101 keyboard counts are thematic observations, not independent Noita evidence.',
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def receipt(path, b):
    return {'path': str(path), 'bytes': len(b), 'sha256': sha(b),
            'normalized_utf8_lf_sha256': sha(b.decode('utf8').replace('\r\n', '\n').replace('\r', '\n').encode('utf8'))}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


def c_numeric_array(source, name):
    match = re.search(r'\b' + name + r'\[[^]]+\]\s*=\s*\{([^}]+)\}', source, re.S)
    assert match is not None
    body = re.sub(r'/\*.*?\*/|//[^\n]*', '', match[1], flags=re.S)
    assert re.fullmatch(r'[\s,0-9]+', body)
    return list(map(int, re.findall(r'\d+', body)))


def character(legend):
    if re.fullmatch('[A-Z]', legend):
        return legend
    if legend.upper() == 'SPACE':
        return ' '
    return None


def prepare(output):
    generated = output / 'generated'; generated.mkdir(parents=True, exist_ok=True)
    source_receipts, public_bytes = [], {}
    for name, url, expected, provenance in PUBLIC_FILES:
        path = generated / name
        if not path.exists():
            request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (source verification)', 'Accept-Encoding': 'identity'})
            with urllib.request.urlopen(request, timeout=20) as response:
                data = response.read(1048577)
            assert len(data) <= 1048576 and sha(data) == expected, 'Source snapshot changed; do not silently change transcription.'
            path.write_bytes(data)
        data = path.read_bytes()
        assert sha(data) == expected
        public_bytes[name] = data
        source_receipts.append(receipt(path, data) | {'url': url, 'provenance': provenance,
                                                      'accessed_UTC_date': '2026-10-10'})
    # Raw public files are never imported, evaluated or compiled.
    pre_blocks = re.findall(r'<pre[^>]*>(.*?)</pre>', public_bytes['q37617.html'].decode('utf8'), flags=re.I | re.S)
    tables = [html.unescape(re.sub('<[^>]+>', '', block)) for block in pre_blocks
              if re.match(r'\s*ESC\s+01\s', html.unescape(re.sub('<[^>]+>', '', block)))]
    assert len(tables) == 1
    table_text = tables[0]
    rows = []
    for line in table_text.splitlines():
        # Original fixed-width left column only; enhanced-keyboard rows have
        # blank left cells and must not be imported from later table columns.
        match = re.match(r'^\s*(.*?)\s+([0-9A-F]{2})(?:\s{2,}|$)', line[:23])
        if match and 1 <= int(match[2], 16) <= 83:
            code, legend = int(match[2], 16), match[1]
            rows.append({'scan_code_decimal': code, 'scan_code_hex': f'{code:02X}', 'legend': legend,
                         'scored_character': character(legend)})
    assert [row['scan_code_decimal'] for row in rows] == list(range(1, 84))
    assert sum(row['scored_character'] is not None for row in rows) == 27
    linux = public_bytes['atkbd.c.txt'].decode('utf8')
    set2 = c_numeric_array(linux, 'atkbd_set2_keycode')
    unxlate = c_numeric_array(linux, 'atkbd_unxlate_table')
    assert len(set2) == 261 and len(unxlate) == 128
    definitions = {name: int(value, 0) for name, value in re.findall(r'^#define\s+(KEY_[A-Z0-9_]+)\s+(0x[0-9a-fA-F]+|[0-9]+)\s*', public_bytes['input-event-codes.h.txt'].decode('utf8'), flags=re.M)}
    corroboration = []
    for row in rows:
        if row['scored_character'] is None:
            continue
        constant = 'KEY_SPACE' if row['scored_character'] == ' ' else 'KEY_' + row['legend']
        code = row['scan_code_decimal']
        linux_keycode = set2[unxlate[code]]
        assert linux_keycode == definitions[constant]
        corroboration.append({'scan': code, 'key_constant': constant, 'set2_scan': unxlate[code],
                               'linux_numeric_keycode': linux_keycode})
    assert len(corroboration) == 27
    ibm_path = generated / 'ibm_page75_selected_web_transcription.txt'
    ibm_path.write_text(IBM_TRANSCRIPTION, encoding='utf8', newline='\n')
    source_receipts.append(receipt(ibm_path, ibm_path.read_bytes()) | {
        'url': IBM_URL, 'provenance': 'IBM-authored XT Technical Reference page1-25, reproduced at ManualsLib page75. Primary document, third-party host.',
        'scope': 'Two short selected verbatim facts from web extracted text. Hash pins THIS SELECTED TRANSCRIPTION, not HTML/PDF/full original page.',
        'direct_download': 'HTTP403; no large PDF fetched.', 'accessed_UTC_date': '2026-10-10'})
    snapshot = {
        'screen': 'A48', 'prepared_UTC': datetime.now(timezone.utc).isoformat(),
        'source_before_actual_evaluation': True, 'sources': source_receipts,
        'transcription': rows, 'key_count': 83, 'scored_letter_count': 26, 'scored_space_count': 1,
        'source_codebook_sha256': sha(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()),
        'primary_linux_corroboration': corroboration,
        'linux_source_parsing': {'set2_explicit_initializer_length': len(set2), 'unxlate_length': len(unxlate),
                                 'unexecuted': True, 'scope': 'Text key codes only; Linux AT/PS2 tables are not asserted to establish every special-key behavior of original PC/XT.'},
        'menu': MENU,
        'generated_manifest': [{'path': 'generated/' + Path(s['path']).name, 'bytes': s['bytes'], 'sha256': s['sha256']} for s in source_receipts],
        'source_limits': ['Q37617 is a reproduction of a Microsoft article using Norton as table source; not an original IBM scan table.',
                          'Linux master URLs are mutable; exact cached source hashes and literal83-row transcription are fixed in this receipt. A changed download hash cannot silently update them.',
                          'IBM count/break facts were verified in web extracted text. No PDF image/pixel inspection or full-page-content hash claimed.',
                          'Only exact US unshifted letter legends plus Space interpreted; no historical bios driver/modifier emulation.'],
    }
    write_json(output / 'SOURCE_TABLE.json', snapshot)
    print(json.dumps({'prepared_table': str(output / 'SOURCE_TABLE.json'), 'keys': len(rows),
                      'valid_text_keys': 27, 'primary_linux_agreements': len(corroboration),
                      'source_codebook_sha256': snapshot['source_codebook_sha256']}, ensure_ascii=True))


def guarded_model(source):
    definitions = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == 'model']
    assert len(definitions) == 1
    namespace = dict(Counter=Counter, math=math, unicodedata=unicodedata)
    exec(compile(ast.Module(body=definitions, type_ignores=[]), 'guarded themes.model', 'exec'), namespace)
    return namespace['model']


def evaluate(messages, permutation, table, models, retain=False):
    best, case_scores = None, []
    for offset in (0, 1):
        for framing in ('full', 'body16'):
            frames = [(name, [permutation[v] + offset for v in m['values'][0 if framing == 'full' else 16:]]) for name, m in messages.items()]
            for direction in ('forward', 'reverse'):
                edges, counts, previews, message_counts = Counter(), Counter(), [], {}
                for name, codes in frames:
                    if direction == 'reverse':
                        codes = codes[::-1]
                    chars, local = [], Counter()
                    for code in codes:
                        if code not in table:
                            char, state = None, 'UNKNOWN_SCAN'
                        else:
                            char = table[code]['scored_character']
                            state = 'LETTER' if char not in (None, ' ') else ('SPACE' if char == ' ' else 'INVALID_NONTEXT')
                        chars.append(char); counts[state] += 1; local[state] += 1
                    assert len(chars) >= 2
                    edges.update(zip(chars, chars[1:]))
                    if retain:
                        message_counts[name] = dict(local)
                        previews.append({'message': name, 'first70_slots': ''.join(char if char is not None else '?' for char in chars[:70])})
                pairs = sum(edges.values()); assert pairs > 0
                for corpus, (weights, floor) in models.items():
                    value = math.fsum(count * weights.get(edge, floor) for edge, count in edges.items()) / pairs
                    setting = {'offset': offset, 'framing': framing, 'direction': direction, 'corpus': corpus}
                    case_scores.append({'setting': setting, 'score': value})
                    if best is None or value > best[0]:
                        best = (value, setting, {'counts': dict(counts), 'slots': sum(counts.values()),
                                                'pairs': pairs, 'invalid_unknown_fraction': (counts['INVALID_NONTEXT'] + counts['UNKNOWN_SCAN']) / sum(counts.values()),
                                                'per_message': message_counts, 'previews': previews})
    result = {'language_max': best[0], 'mapping_cases': 8, 'language_cases': 16}
    if retain:
        result.update(winner=best[1], winner_details=best[2], all_actual_case_scores=case_scores)
    return result


def run(root, output):
    start = time.time()
    source_path = output / 'SOURCE_TABLE.json'; source_bytes = source_path.read_bytes(); source = json.loads(source_bytes)
    assert source['menu'] == MENU
    rows = source['transcription']
    assert sha(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()) == source['source_codebook_sha256']
    table = {r['scan_code_decimal']: r for r in rows}
    assert set(table) == set(range(1, 84)) and table[16]['scored_character'] == 'Q' and table[57]['scored_character'] == ' '
    assert table[15]['scored_character'] is None and table[28]['scored_character'] is None
    files = {name: (root / name).read_bytes() for name in ROOT_FILES}
    ledger = files['notes/IDEAS.md'].decode('utf8'); assert '| A48 |' in ledger
    model = guarded_model(files['scripts/tier1_themes.py'].decode('utf8'))
    packet_path = WORK / 'data/derived/messages.json'; packet_bytes = packet_path.read_bytes(); packet = json.loads(packet_bytes)
    assert packet['orientation_labels'] == ['center', 'up', 'right', 'down', 'left']
    messages = packet['messages']; assert len(messages) == 9
    assert sum(len(m['values']) for m in messages.values()) == 1036
    assert {v for m in messages.values() for v in m['values']} == set(range(83))
    models, corpus_receipts = {}, {}
    for language, name in CORPORA.items():
        path = WORK / name; corpus_receipts[language] = receipt(path, path.read_bytes()); models[language] = model(path)
    observed = evaluate(messages, list(range(83)), table, models, True)
    rng, null, permutations = random.Random(SEED), [], []
    for _ in range(NULLS):
        permutation = list(range(83)); rng.shuffle(permutation); permutations.append(permutation)
        null.append(evaluate(messages, permutation, table, models))
    ge = sum(row['language_max'] >= observed['language_max'] - 1e-12 for row in null)
    p = (1 + ge) / (1 + NULLS); status = 'SIGNAL' if p <= .01 else 'NOTHING'
    previous = json.loads(files['results/tier1_keyboard_20261010/RESULT.json'])
    result = {
        'screen': 'A48', 'date': '2026-10-10', 'tier': 1, 'status': status, 'menu': MENU,
        'source_table_sha256': sha(source_bytes), 'source_prepared_UTC': source['prepared_UTC'],
        'observed': observed,
        'primary': {'metric': 'sole primary whole-menu language maximum', 'actual': observed['language_max'],
                    'null_ge': ge, 'null_replicates': NULLS, 'p': p,
                    'null_mean': sum(r['language_max'] for r in null) / NULLS,
                    'null_min': min(r['language_max'] for r in null), 'null_max': max(r['language_max'] for r in null)},
        'coverage': {'source_keys': 83, 'valid_text_keys': 27, 'primary_linux_agreements': 27,
                     'full_message_slots': 1036, 'body16_slots': 892, 'mapping_cases': 8, 'corpus_cases': 2},
        'null': {'seed': SEED, 'replicates': NULLS, 'maxima': null,
                 'permutation_array_sha256': sha(json.dumps(permutations, separators=(',', ':')).encode()),
                 'preserves': 'Shared label equality/frequencies/headers, original lengths/no adjacent repeated labels. Full and body16 identical treatment; no header evidence claimed.',
                 'varies': 'Decoded letters/invalid slots and pair structures. All8 mappings and both corpus choices recomputed in every control.',
                 'ties': 'Conservative1e-12 tolerance.'},
        'duplicate_check': {'ledger_lines': [line for line in ledger.splitlines() if '| A23 |' in line or '| A48 |' in line],
                            'keyboard_map_nodes': [n for n in json.loads(files['data/research-map.json'])['nodes'] if 'keyboard' in n.get('id', '') or 'scan-code' in n.get('id', '')],
                            'A23_status': previous['status'], 'A23_navigation_cases': previous['navigation_settings'],
                            'new_rule': 'Direct numeric label→set1 key legend, rather than physical eye directions navigating a fitted-start letter grid. A23 outputs/settings/scorer were not reused.'},
        'checks': {'83_distinct_scan_codes1_to83': True, '26_letters_plus_space_primary_corroborated': True,
                   'ENTER_TAB_and_other_special_keys_remain_invalid': True, 'scan0_unknown': True,
                   'one_slot_per_label_no_drops': True, 'all16_cases_each_control': True,
                   'guarded_themes_model_only': True, 'source_code_not_executed': True},
        'limitations': source['source_limits'] + [
            'Finite eight-map literal US make-code screen, not keyboard-encryption or scan-code cipher exclusion.',
            'Only27 of83 source key legends are text under the declared scoring rule, so high invalid fraction is expected and retained. Apparent letters or invalid-key density alone cannot promote a lead.',
            'No break/modifier state, sticky SHIFT/ALT/CTRL, shifted legends, initial-letter expansion, NumLock, keypad digit prose or BIOS ASCII conversion invented.',
            'Full messages retain known shared headers; body16 removes only the fixed first16 labels. Both are selected inside the same menu and null; correlated headers supply no fresh evidence.',
            'Same unchanged modern English/Finnish Kalevala joint-bigram proxy. No source, dictionary, scorer or offset tuning after data.',
            'All nine inputs previously exposed; no held-out/blind or new message9 claim. Per-screen null does not correct selection over the whole creative program.',
        ],
        'elapsed_seconds': time.time() - start,
    }
    inputs = {
        'screen': 'A48', 'date': '2026-10-10', 'owned_paths': [SCRIPT, OUTPUT + '/**'],
        'exact_read_allowlist': {'root_files': list(ROOT_FILES),
                                 'worktree_files': ['data/derived/messages.json', *CORPORA.values()],
                                 'public_source_URLs': [url for _, url, _, _ in PUBLIC_FILES] + [IBM_URL],
                                 'prepared_owned_source_receipt': str(source_path)},
        'root_files': [receipt(root / name, b) for name, b in files.items()],
        'messages': receipt(packet_path, packet_bytes), 'corpora': corpus_receipts,
        'source_table': receipt(source_path, source_bytes), 'public_sources': source['sources'],
        'script': receipt(Path(__file__).resolve(), Path(__file__).read_bytes()),
        'guarded_definitions': ['tier1_themes.model'], 'menu': MENU, 'seed': SEED, 'null_replicates': NULLS,
        'dependencies': ['Python standard library only'], 'generated_manifest': source['generated_manifest'],
        'generated_ignored': 'Verified with root git check-ignore; isolated checkout git check-ignore reported not a work tree.',
        'regenerate': [f'python {SCRIPT} --stage prepare', f'python {SCRIPT} --stage run --root "{root}"'],
        'regeneration_limit': 'Run stage needs only compact SOURCE_TABLE.json plus named local inputs. Prepare uses cached generated sources or exact public downloads with pinned hashes; changed Linux master content is rejected.',
        'safeguards': 'No private fixture, broad artifact search, run_all.py, game/source execution, external posts, helper agents, freeze/review/map edits or commits.',
    }
    write_json(output / 'INPUTS.json', inputs); write_json(output / 'RESULT.json', result)
    print(json.dumps({'status': status, 'primary': result['primary'], 'winner': observed['winner'],
                      'counts': observed['winner_details']['counts'],
                      'invalid_unknown_fraction': observed['winner_details']['invalid_unknown_fraction'],
                      'elapsed_seconds': result['elapsed_seconds']}, ensure_ascii=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', required=True, choices=('prepare', 'run'))
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=WORK / OUTPUT)
    args = parser.parse_args()
    if args.stage == 'prepare':
        prepare(args.output)
    else:
        run(args.root, args.output)


if __name__ == '__main__':
    main()
