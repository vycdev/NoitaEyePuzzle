"""Literal82-character keyword ciphertext-autokey trials; no fitted keys.

--run applies the unchanged shared packet. A hand-chosen literal word/bigram
probe only selects at most32 transcripts for subsequent human inspection.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import time

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_printable_keyword_autokey_20261010'
HELPER = WORK / 'scripts/tier1_keyword_autokey.py'
SIGNED_HELPER = WORK / 'scripts/tier1_signed_keyword_autokey.py'
PACKET = ROOT / 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
UPPER = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
LOWER = 'abcdefghijklmnopqrstuvwxyz'
PUNCTUATION = ['.', ',', ':', ';', '!', '?', "'", '-', '"', '(', ')', '/', '=']
RAW_INVENTORY = ' ' + UPPER + LOWER + '0123456789' + '\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6' + ''.join(PUNCTUATION)
CANONICAL = ''.join(sorted(RAW_INVENTORY))
UNKNOWN = '\ufffd'
KINDS = ['numeric_mixed', 'stable_columnar']
ORDERS = ['unicode_canonical', 'keyword_mixed']
PRIMERS = ['zero', 'first_ordinal_mod83', 'last_ordinal_mod83']
FRAMES = ['full', 'body16']
FAMILY = 'one-key82-character conjugated ciphertext-autokey F83'
PRIORS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'notes/DEV_STATEMENTS.md', 'data/research-map.json']

# Fixed diagnostic probes, written before actual-input access. No training,
# corpus lookup, adaptive expansion or significance interpretation.
EN_WORDS = ['the', 'and', 'of', 'to', 'in', 'is', 'you', 'that', 'this', 'with',
            'for', 'not', 'are', 'as', 'it', 'be', 'on', 'from', 'have', 'was']
FI_WORDS = ['ja', 'on', 'ei', 'se', 'kun', 'niin', 'ole', 'sin\u00e4', 'min\u00e4',
            't\u00e4m\u00e4', 'miss\u00e4', 'kaikki', 'ett\u00e4', 'mit\u00e4', 'nyt', 'mutta']
EN_BIGRAMS = ['th', 'he', 'in', 'er', 'an', 're', 'on', 'at', 'en', 'nd',
              'ti', 'es', 'or', 'te', 'of', 'ed', 'is', 'it', 'al', 'ar',
              'st', 'to', 'nt', 'ng', 'se', 'ha', 'as', 'ou', 'ea', 'll']
FI_BIGRAMS = ['an', 'en', 'in', 'on', 'ta', 'te', 'ti', 'sa', 'se', 'si',
              'ai', 'ei', 'oi', 'uo', 'ni', 'ja', 'la', 'li', 'll',
              '\u00e4n', 'l\u00e4', 't\u00e4', '\u00e4\u00e4', '\u00e4i']
WORDS = set(EN_WORDS + FI_WORDS)
BIGRAMS = set(EN_BIGRAMS + FI_BIGRAMS)
TOKEN_RE = re.compile(r'[a-z\u00e5\u00e4\u00f6]+')
CASE_COLUMNS = ['construction_index', 'letter_order_index', 'primer_index', 'sign', 'frame_index',
                'primer_rank', 'valid_slots', 'slots', 'all_valid_frame_mask',
                'unknown_slots', 'probe_points', 'probe_points_per_slot',
                'matched_word_tokens', 'matched_word_letters', 'matched_bigrams',
                'per_message_unknown', 'per_message_probe_points']
MAX_KEY_TRANSCRIPTS = 16
MAX_STARTER_TRANSCRIPTS = 16


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(path):
    data = path.read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=sha(data))


def write(path, value, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=None if compact else 2,
                               separators=(',', ':') if compact else None) + '\n',
                    encoding='utf-8', newline='\n')


def guarded_helpers():
    tree = ast.parse(HELPER.read_text('utf-8'))
    needed = {'alphabet', 'invert', 'decrypt', 'encrypt'}
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in needed]
    assert {node.name for node in nodes} == needed
    ns = {}
    exec(compile(ast.Module(body=nodes, type_ignores=[]),
                 str(HELPER) + ' [guarded algebraic definitions only]', 'exec'), ns)
    return ns


def order_for(key, kind):
    if kind == 'unicode_canonical':
        return CANONICAL
    assert kind == 'keyword_mixed'
    head = ''.join(dict.fromkeys(char for char in key if char in CANONICAL))
    order = head + ''.join(char for char in CANONICAL if char not in head)
    assert len(order) == 82 and set(order) == set(CANONICAL)
    return order


def display(values, order):
    return ''.join(order[value - 1] if value else UNKNOWN for value in values)


def probe(text):
    lowered = text.casefold()
    tokens = TOKEN_RE.findall(lowered)
    matched = Counter(token for token in tokens if token in WORDS)
    word_letters = sum(len(word) * count for word, count in matched.items())
    word_tokens = sum(matched.values())
    bigrams = sum(a + b in BIGRAMS for a, b in zip(lowered, lowered[1:]))
    unknown = text.count(UNKNOWN)
    # Words receive12 points per letter, listed contiguous bigrams1, UNKNOWN-2.
    # Divide the joint points by every original slot, preserving invalid slots.
    points = 12 * word_letters + bigrams - 2 * unknown
    return dict(points=points, word_tokens=word_tokens, word_letters=word_letters,
                bigrams=bigrams, unknown=unknown, matched_words=dict(matched))


def setting(vector):
    return dict(construction=KINDS[vector[0]], letter_order=ORDERS[vector[1]],
                primer=PRIMERS[vector[2]], sign=vector[3], frame=FRAMES[vector[4]],
                primer_rank=vector[5])


def checks(packet, helper):
    assert len(PUNCTUATION) == len(set(PUNCTUATION)) == 13
    assert len(RAW_INVENTORY) == len(set(RAW_INVENTORY)) == len(CANONICAL) == 82
    assert UNKNOWN not in CANONICAL and '?' in CANONICAL
    encrypt, decrypt = helper['encrypt'], helper['decrypt']
    settings = roundtrips = 0
    for entry in packet['keys'][:8]:
        key = entry['normalized']
        for kind in KINDS:
            sigma = helper['alphabet'](key, kind)
            rank = helper['invert'](sigma)
            for order_kind in ORDERS:
                order = order_for(key, order_kind)
                encoding = {char: index + 1 for index, char in enumerate(order)}
                for primer in [0, ord(key[0]) % 83, ord(key[-1]) % 83]:
                    for sign in [1, -1]:
                        for text in ['Noita is a game.', 'T\u00e4m\u00e4 on Sampo; miss\u00e4 olet?', CANONICAL]:
                            values = [encoding[char] for char in text]
                            cipher = encrypt(values, sigma, primer, sign)
                            plain = decrypt(cipher, rank, primer, sign)
                            assert values == plain and display(plain, order) == text
                            assert encrypt(plain, sigma, primer, sign) == cipher
                            assert cipher[0] != sigma[primer]
                            assert all(a != b for a, b in zip(cipher, cipher[1:]))
                            roundtrips += 1
                        aba = encrypt([1, 1, 82], sigma, primer, sign)
                        assert aba[0] == aba[2] and aba[0] != aba[1]
                        assert set(encrypt([1] * 83, sigma, primer, sign)) == set(range(83))
                        prefix = [1, 82, 25, 58]
                        assert encrypt(prefix + [3], sigma, primer, sign)[:4] == \
                               encrypt(prefix + [67, 79], sigma, primer, sign)[:4]
                        assert display([0, encoding['?']], order) == UNKNOWN + '?'
                        assert len(display([0, 82, 1, 0], order)) == 4
                        settings += 1
    assert settings == 192 and roundtrips == 576
    assert probe('the and ja on')['word_tokens'] == 4
    assert probe('XYZ=123?')['points'] == 0
    assert probe('t' + UNKNOWN + 'he')['matched_words'] == {}
    assert probe('the').get('points') == probe('THE').get('points')
    return dict(status='PASS', framing_independent_settings=settings, known_text_inverse_roundtrips=roundtrips,
                inventory_distinct82=True, complete_nonzero_palette=True,
                opposite_increment_ABA=True, full83_label_reach=True, nonzero_no_adjacent_repeats=True,
                shared_reset_prefixes=True, valid_questionmark_distinct_from_UNKNOWN=True,
                probe_casefold_and_UNKNOWN_boundaries=True,
                scope='Known-key implementation tests, not unknown-key recovery or blind validation.')


def transcript(entry, vector, texts, names, order, probes, reason):
    return dict(key_id=entry['id'], literal=entry['literal'], normalized=entry['normalized'],
                setting=setting(vector), selection_reason=reason,
                exact_inventory=order, inventory_utf8_sha256=sha(order.encode('utf-8')),
                joint_probe_points=vector[10], joint_probe_points_per_slot=vector[11],
                all_valid_frame_mask=vector[8], unknown_slots=vector[9],
                messages=[dict(message=name, text=text,
                               unknown_positions=[index for index, char in enumerate(text) if char == UNKNOWN],
                               diagnostic_probe=p, rendered_slot_reencrypt_exact=True)
                          for name, text, p in zip(names, texts, probes)],
                warning='All printable/valid output is expected and not evidence. Probe selects inspection only; tiny words are not SIGNAL.')


def run(packet_path):
    started = time.monotonic()
    assert packet_path.resolve() == PACKET.resolve(), 'Only the unchanged exact root-integrated packet is allowed.'
    source_packet = receipt(packet_path)
    assert source_packet['bytes'] == 765762 and source_packet['sha256'] == PACKET_SHA
    prior_receipts = {name: receipt(ROOT / name) for name in PRIORS}
    prior_text = {name: (ROOT / name).read_text('utf-8') for name in PRIORS}
    json.loads(prior_text['data/research-map.json'])
    assert 'keyword' in prior_text['notes/SOLVE_GOAL.md'].lower()
    old_pins = {str(path): receipt(path) for path in [HELPER, SIGNED_HELPER, packet_path]}
    packet = json.loads(packet_path.read_text('utf-8'))
    assert len(packet['keys']) == packet['unique_normalized_keys'] == 1176
    for entry in packet['keys']:
        assert sha(entry['normalized'].encode('utf-8')) == entry['normalization_sha256']
    helper = guarded_helpers()
    fixtures = checks(packet, helper)
    regeneration = 'python scripts/tier1_printable_keyword_autokey.py --run --keys "' + str(PACKET) + '"'
    inputs = dict(
        family=FAMILY, tier=1, date='2026-10-10',
        phase='Inventory, fixed probe and bounded transcript selection declared; synthetic fixtures passed before Eye access.',
        prior_receipts=prior_receipts, unchanged_packet=source_packet, guarded_helper_receipts=old_pins,
        exact_read_allowlist=[str(ROOT / name) for name in PRIORS] +
                            [str(HELPER), str(SIGNED_HELPER), str(packet_path), str(ROOT / 'data/derived/messages.json')],
        duplicate_check='No exact82-character inventory literal keyword trial found in current ledger/map. This is distinct from the preserved1..30 and signed30-letter alphabets; no unknown-key recovery or model tuning.',
        raw_inventory=RAW_INVENTORY, canonical_inventory=CANONICAL,
        canonical_inventory_unicode_points=[ord(char) for char in CANONICAL], punctuation13=PUNCTUATION,
        inventory_assignment='Increasing Unicode code points, or deduplicated normalized keyword in-inventory characters followed by remaining canonical inventory. Residues1..82 in that order;0 UNKNOWN.',
        UNKNOWN_glyph=UNKNOWN, UNKNOWN_rule='Residue0 only. One explicit U+FFFD slot; valid questionmark is an inventory character. No deletion, no resynchronization.',
        menu=dict(constructions=KINDS, letter_orders=ORDERS, primers=PRIMERS, signs=[1, -1],
                  frames=FRAMES, reading='canonical_forward', cases_per_key=48, independent_keys=1,
                  shared_reset_across_nine_messages=True),
        constructions=dict(numeric_mixed='Dedup ord(keyword character)%83, then remaining0..82.',
                           stable_columnar='Sort original indices0..82 by(ord(keyword[i%len(keyword)]),i).'),
        recurrence='p=sign*(rank(c[t])-rprev)mod83; rprev=rank(c[t]); encrypt rank(c[t])=rprev+sign*p mod83. Same key/rule/reset for all messages.',
        probe=dict(English_words=EN_WORDS, Finnish_words=FI_WORDS, English_bigrams=EN_BIGRAMS,
                   Finnish_bigrams=FI_BIGRAMS, case_treatment='casefold for probe only; preserve exact output case.',
                   formula='(12*letters_in_listed_complete_word_tokens + listed_contiguous_bigram_count - 2*UNKNOWN_count)/all_original_slots, summed jointly over nine messages before division.',
                   token_rule='Contiguous[a-z\u00e5\u00e4\u00f6]+ after casefold; punctuation/UNKNOWN split words. Bigrams do not cross separators.',
                   purpose='Fixed small literal heuristic for bounded inspection, not a trained language model, statistical test or decoder-success score. No source dictionary/training files.'),
        bounded_selection=dict(top_distinct_keys=MAX_KEY_TRANSCRIPTS,
                               starter_best_each_letter_order=MAX_STARTER_TRANSCRIPTS,
                               maximum_full_nine_message_transcripts=32,
                               tie_rule='Higher joint probe points per original slot, then fewer UNKNOWN slots; remaining ties retain original declared menu order.',
                               no_new_selection_settings_after_output=True),
        success='Substantive coherent Finnish/English under one reproducible common key/rule plus exact re-encryption. Printable validity, a high probe score and small chance words are not SIGNAL.',
        fixture_checks=fixtures, regeneration=regeneration, regeneration_working_directory=str(ROOT),
        dependencies=['Python3.12 standard library'], script=receipt(Path(__file__)),
        artifacts='Per-case counts/book pins and at most32 bounded full transcripts in ignored generated, no all-case plaintext dump.')
    write(OUT / 'INPUTS.json', inputs)
    print('Pre-Eye PASS:82 distinct characters;192 settings/576 roundtrips; nonzero/ABA/shared-reset fixtures; fixed probe and32-transcript bound.', flush=True)

    msg_path = ROOT / 'data/derived/messages.json'
    obj = json.loads(msg_path.read_text('utf-8'))
    names = list(obj['messages'])
    bodies = [obj['messages'][name]['values'] for name in names]
    assert len(names) == 9 and all(all(0 <= char < 83 for char in body) for body in bodies)
    encrypt, decrypt = helper['encrypt'], helper['decrypt']
    records, best_transcripts, starter_transcripts = [], [], []
    total_cases = total_slots = unknown_slots = valid_frames = nine_valid = inverse_roundtrips = 0
    for entry_index, entry in enumerate(packet['keys']):
        key = entry['normalized']
        cases, book_pins = [], {}
        best_by_order = {}
        best_overall = None
        for kind_index, kind in enumerate(KINDS):
            sigma = helper['alphabet'](key, kind)
            rank = helper['invert'](sigma)
            book_pins[kind] = sha(json.dumps(sigma, separators=(',', ':')).encode('ascii'))
            for order_index, order_kind in enumerate(ORDERS):
                order = order_for(key, order_kind)
                char_to_value = {char: index + 1 for index, char in enumerate(order)}
                char_to_value[UNKNOWN] = 0
                book_pins[order_kind] = sha(order.encode('utf-8'))
                for primer_index, primer in enumerate([0, ord(key[0]) % 83, ord(key[-1]) % 83]):
                    for sign in [1, -1]:
                        for frame_index, frame in enumerate(FRAMES):
                            cipher = [body if frame == 'full' else body[16:] for body in bodies]
                            plains = [decrypt(body, rank, primer, sign) for body in cipher]
                            texts = [display(plain, order) for plain in plains]
                            assert all(encrypt([char_to_value[char] for char in text], sigma, primer, sign) == body
                                       for text, body in zip(texts, cipher))
                            inverse_roundtrips += 9
                            probes = [probe(text) for text in texts]
                            lengths = list(map(len, texts))
                            unknown = [p['unknown'] for p in probes]
                            mask = sum(1 << index for index, count in enumerate(unknown) if count == 0)
                            points = sum(p['points'] for p in probes)
                            nslots, nunknown = sum(lengths), sum(unknown)
                            vector = [kind_index, order_index, primer_index, sign, frame_index, primer,
                                      nslots - nunknown, nslots, mask, nunknown, points, points / nslots,
                                      sum(p['word_tokens'] for p in probes), sum(p['word_letters'] for p in probes),
                                      sum(p['bigrams'] for p in probes), unknown, [p['points'] for p in probes]]
                            cases.append(vector)
                            total_cases += 1
                            total_slots += nslots
                            unknown_slots += nunknown
                            valid_frames += mask.bit_count()
                            nine_valid += mask == 511
                            quality = (vector[11], -nunknown)
                            previous = best_by_order.get(order_index)
                            if previous is None or quality > previous[0]:
                                item = transcript(entry, vector, texts, names, order, probes, 'best case for this fixed letter order')
                                best_by_order[order_index] = (quality, vector, item)
                            if best_overall is None or quality > best_overall[0]:
                                item = transcript(entry, vector, texts, names, order, probes, 'best joint diagnostic case for this literal key')
                                best_overall = (quality, vector, item)
        assert len(cases) == 48
        records.append(dict(key_id=entry['id'], normalized=key, case_counts=cases, book_sha256=book_pins,
                            best_case=best_overall[1],
                            all_valid_frame_cases=sum(v[8].bit_count() for v in cases),
                            nine_message_all_valid_cases=sum(v[8] == 511 for v in cases)))
        best_transcripts.append(best_overall[2])
        if entry_index < 8:
            starter_transcripts.extend(best_by_order[index][2] for index in range(2))

    assert total_cases == 1176 * 48 and inverse_roundtrips == total_cases * 9
    top = sorted(best_transcripts, key=lambda x: (x['joint_probe_points_per_slot'], -x['unknown_slots']),
                 reverse=True)[:MAX_KEY_TRANSCRIPTS]
    selected, seen = [], set()
    for item in top + starter_transcripts:
        identity = (item['key_id'], tuple(item['setting'].items()))
        if identity in seen:
            continue
        seen.add(identity)
        selected.append(item)
    assert len(selected) <= 32 and len(starter_transcripts) == 16
    generated = OUT / 'generated'
    write(generated / 'KEY_CASE_COUNTS.json',
          dict(case_columns=CASE_COLUMNS, message_order=names, keys=records), True)
    write(generated / 'BOUNDED_TRANSCRIPTS.json', selected, True)
    rows = ['#82-character keyword ciphertext-autokey literal trials', '',
            'One independent literal keyword per row;48 fixed rules each. All82 nonzero residues are assigned, so all-valid frames are expected and do not constitute evidence. The fixed hand-chosen word/bigram probe selects at most32 full transcripts for human inspection; no training, statistical null, p-value, fitting or key optimization. Exact case/punctuation and U+FFFD UNKNOWN slots remain visible.', '',
            '| ID | Literal keyword | Normalized keyword | Family | Cases | All-valid frame cases | Nine-message valid cases | Best fixed probe | Readability result |',
            '| --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |']
    for entry, item in zip(packet['keys'], records):
        literal = entry['literal'].replace('|', '\\|').replace('\n', ' ')
        norm = entry['normalized'].replace('|', '\\|')
        rows.append(f'| {entry["id"]} | {literal} | {norm} |82-character ciphertext-autokey |48 | {item["all_valid_frame_cases"]} | {item["nine_message_all_valid_cases"]} | {item["best_case"][11]:.6f} | bounded inspection pending |')
    rows += ['', 'Exact keyword provenance/normalization lives in the unchanged root-integrated KEYS packet pinned in INPUTS. Per-case counts and inventory/permutation SHA hashes are generated receipts. Full text is stored only for the fixed bounded selection. The probe ranks inspection candidates; it supplies no validity/solution claim and can miss readable text.', '',
             'Canonical forward full/body16, two keyword-derived label orders, two literal letter orders, three derived primers, both signs. One shared reset rule across all nine. Readability requires substantive coherent language and exact re-encryption, not short chance words.']
    row_path = OUT / 'KEY_TRIAL_ROWS.md'
    row_path.write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    manifest = {str(path.relative_to(OUT)).replace('\\', '/'): receipt(path)
                for path in [generated / 'KEY_CASE_COUNTS.json', generated / 'BOUNDED_TRANSCRIPTS.json']}
    for filename, pin in old_pins.items():
        assert receipt(Path(filename)) == pin
    result = dict(
        family=FAMILY, tier=1, date='2026-10-10', status='UNCLEAR', human_inspection_pending=True,
        normalized_keywords=1176, starter_keywords=8, cases_per_key=48, independent_keys_per_case=1,
        total_fixed_cases=total_cases, message_decryptions=inverse_roundtrips,
        total_slots=total_slots, explicit_UNKNOWN_slots=unknown_slots,
        all_valid_message_frame_cases=valid_frames, nine_message_all_valid_cases=nine_valid,
        all_valid_is_expected_not_SIGNAL=True, readable_solution_claims=0,
        exact_rendered_slot_roundtrips=inverse_roundtrips,
        selected_full_transcripts=len(selected), selected_distinct_keys=len({x['key_id'] for x in selected}),
        top_diagnostic_summary=[dict(key_id=x['key_id'], normalized=x['normalized'], setting=x['setting'],
                                     probe_points_per_slot=x['joint_probe_points_per_slot'],
                                     unknown_slots=x['unknown_slots']) for x in top],
        starter_diagnostic_summary=[dict(key_id=x['key_id'], normalized=x['normalized'], setting=x['setting'],
                                         probe_points_per_slot=x['joint_probe_points_per_slot'],
                                         unknown_slots=x['unknown_slots']) for x in starter_transcripts],
        fixture_checks=fixtures, packet=source_packet, per_key_ledger=receipt(row_path),
        generated_manifest=manifest, source_and_prior_helpers_unchanged=True,
        elapsed_seconds=time.monotonic() - started,
        limits=['This finite1176-key/48-rule inventory menu only; no unknown-key GAK/ciphertext-autokey exclusion.',
                'All-valid output is expected because every nonzero residue is printable, and is not language evidence.',
                'The literal word/bigram probe is untrained and may miss readable candidates; only the bounded selected transcripts get full human inspection.',
                'Casefold/tokenization applies only to diagnostics; exported plaintext retains exact case, punctuation and UNKNOWN slots.',
                'No null, p-value, learned language model, key fit or source word selection after output.',
                'All nine messages are previously known; not blind validation.'],
        regeneration=regeneration, regeneration_working_directory=str(ROOT),
        inspection_instruction='Inspect the generated top16 key-best and16 starter/order-best transcripts. Notify root immediately on a credible coherent passage; otherwise record bounded-inspection NOTHING without claiming exhaustive language exclusion.')
    write(OUT / 'RESULT.json', result)
    inputs.update(phase='Fixed numerical trial complete; selected bounded transcripts await human readability inspection.',
                  Eye_input=receipt(msg_path), message_order=names, full_frame_lengths=list(map(len, bodies)),
                  body16_lengths=[len(body) - 16 for body in bodies], generated_manifest=manifest,
                  script=receipt(Path(__file__)), prior_helpers_packet_unchanged_after_run=True)
    write(OUT / 'INPUTS.json', inputs)
    print(json.dumps(dict(status=result['status'], inspection_pending=True, keys=1176, cases=total_cases,
                          all_valid_frames=valid_frames, nine_message_valid_cases=nine_valid,
                          UNKNOWN_slots=unknown_slots, slots=total_slots,
                          selected_transcripts=len(selected), best_probe=top[0]['joint_probe_points_per_slot'],
                          elapsed_seconds=result['elapsed_seconds']), ensure_ascii=True), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='store_true')
    parser.add_argument('--keys', type=Path, default=PACKET, help='Exact unchanged root-integrated1176-key packet')
    args = parser.parse_args()
    if args.run:
        run(args.keys)
    else:
        print('Declared82-character inventory;1176keys x48settings; at most32 full transcripts for manual readability inspection.')
