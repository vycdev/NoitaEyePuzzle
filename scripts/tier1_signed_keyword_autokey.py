"""Fixed one-key signed-letter ciphertext-autokey trials, with no key fitting.

The unchanged shared KEYS packet supplies literal keys and provenance.
Only four guarded algebraic definitions are loaded from the prior script.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import time

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_signed_keyword_autokey_20261010'
OLD = WORK / 'results/tier1_keyword_autokey_20261010'
PACKET = OLD / 'generated/KEYS.json'
ROOT_PACKET = ROOT / 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
HELPER = WORK / 'scripts/tier1_keyword_autokey.py'
INVENTORY = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ \u00c5\u00c4\u00d6'
PALETTE = list(range(1, 16)) + list(range(68, 83))
ALLOWED = set(PALETTE)
KINDS = ['numeric_mixed', 'stable_columnar']
ORDERS = ['alphabetic', 'keyword_mixed']
PRIMERS = ['zero', 'first_ordinal_mod83', 'last_ordinal_mod83']
FRAMES = ['full', 'body16']
FAMILY = 'one-key SIGNED-letter conjugated ciphertext-autokey F83'
PRIOR_NAMES = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json']
CASE_COLUMNS = ['construction_index', 'letter_order_index', 'primer_index', 'sign', 'frame_index',
                'primer_rank', 'valid_slots', 'slots', 'all_valid_message_mask',
                'longest_valid_run', 'zero_slots', 'per_message_valid', 'per_message_max_run']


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
    names = {'alphabet', 'invert', 'decrypt', 'encrypt'}
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in nodes} == names
    namespace = {}
    exec(compile(ast.Module(body=nodes, type_ignores=[]),
                 str(HELPER) + ' [only guarded algebraic definitions]', 'exec'), namespace)
    return namespace


def letter_order(key, kind):
    if kind == 'alphabetic':
        return INVENTORY
    assert kind == 'keyword_mixed'
    head = ''.join(dict.fromkeys(c for c in key if c in INVENTORY))
    order = head + ''.join(c for c in INVENTORY if c not in head)
    assert len(order) == 30 and set(order) == set(INVENTORY)
    return order


def show(values, order):
    table = dict(zip(PALETTE, order))
    return ''.join(table.get(v, '?') for v in values)


def longest(values):
    best = run = start = at = 0
    for index, value in enumerate(values):
        if value in ALLOWED:
            if not run:
                at = index
            run += 1
            if run > best:
                best, start = run, at
        else:
            run = 0
    return best, start


def setting(vector):
    return dict(construction=KINDS[vector[0]], letter_order=ORDERS[vector[1]],
                primer=PRIMERS[vector[2]], sign=vector[3], frame=FRAMES[vector[4]],
                primer_rank=vector[5])


def other_fixed_order_view(item):
    current = item['setting']['letter_order']
    other = 'keyword_mixed' if current == 'alphabetic' else 'alphabetic'
    translation = str.maketrans(letter_order(item['normalized'], current),
                               letter_order(item['normalized'], other))
    alternative = dict(item['setting'], letter_order=other)
    return dict(setting=alternative,
                first_message_prefix32=item['first_message_prefix32'].translate(translation),
                bounded_longest_runs=[dict(run, literal=run['literal'].translate(translation))
                                      for run in item['bounded_longest_runs']],
                note='Another already-enumerated fixed menu case; same signed residues and validity counts, different literal letter assignment.')


def diagnostic(entry, vector, values, names, order, max_runs=3):
    runs = []
    for name, plain in zip(names, values):
        length, start = longest(plain)
        runs.append(dict(message=name, start=start, length=length,
                         literal=show(plain[start:start + min(length, 32)], order),
                         truncated=length > 32))
    runs.sort(key=lambda item: item['length'], reverse=True)
    item = dict(key_id=entry['id'], normalized=entry['normalized'], setting=setting(vector),
                valid_slots=vector[6], slots=vector[7], valid_fraction=vector[6] / vector[7],
                all_valid_message_mask=vector[8], longest_valid_run=vector[9],
                per_message_valid=vector[11],
                first_message=names[0], first_message_prefix32=show(values[0][:32], order),
                bounded_longest_runs=runs[:max_runs],
                warning='Bounded diagnostics only; short words and valid runs are not readability evidence.')
    item['other_fixed_letter_order_view'] = other_fixed_order_view(item)
    return item


def fixtures(packet, helper):
    alphabet, invert = helper['alphabet'], helper['invert']
    encrypt, decrypt = helper['encrypt'], helper['decrypt']
    assert len(INVENTORY) == len(PALETTE) == 30
    assert len(set(PALETTE)) == 30 and all(v != 0 for v in PALETTE)
    assert all((-v) % 83 in ALLOWED for v in PALETTE)
    tests = settings = 0
    for entry in packet['keys'][:8]:
        key = entry['normalized']
        for kind in KINDS:
            sigma = alphabet(key, kind)
            rank = invert(sigma)
            for order_kind in ORDERS:
                order = letter_order(key, order_kind)
                encode = dict(zip(order, PALETTE))
                for primer in [0, ord(key[0]) % 83, ord(key[-1]) % 83]:
                    for sign in [1, -1]:
                        for text in ['NOITA SAMPO', 'V\u00c4IN\u00c4M\u00d6INEN', 'ILMARINEN LOUHI']:
                            plain = [encode[c] for c in text]
                            cipher = encrypt(plain, sigma, primer, sign)
                            assert decrypt(cipher, rank, primer, sign) == plain
                            assert show(plain, order) == text
                            assert encrypt(decrypt(cipher, rank, primer, sign), sigma, primer, sign) == cipher
                            assert all(a != b for a, b in zip(cipher, cipher[1:]))
                            assert cipher[0] != sigma[primer]
                            tests += 1
                        # +1,+1,-1 produces three printed labels A-B-A.
                        aba = encrypt([1, 1, 82], sigma, primer, sign)
                        assert aba[0] == aba[2] and aba[0] != aba[1]
                        assert decrypt(aba, rank, primer, sign) == [1, 1, 82]
                        # Every residue is nonzero; translation by1 is an83-cycle.
                        reached = encrypt([1] * 83, sigma, primer, sign)
                        assert set(reached) == set(range(83))
                        assert all(a != b for a, b in zip(reached, reached[1:]))
                        assert reached[-1] == sigma[primer]
                        word = [1, 2, 82, 81, 1, 82]
                        first = encrypt(word, sigma, primer, sign)
                        shifted = encrypt(word, sigma, (primer + 11) % 83, sign)
                        assert {(rank[b] - rank[a]) % 83 for a, b in zip(first, shifted)} == {11}
                        assert all((first[i] == first[j]) == (shifted[i] == shifted[j])
                                   for i in range(len(word)) for j in range(len(word)))
                        assert len(set(first)) < len(first)
                        # Prefix equality under one reset is deterministic.
                        prefix = [1, 68, 2, 82]
                        assert encrypt(prefix + [3], sigma, primer, sign)[:4] == \
                               encrypt(prefix + [70, 81], sigma, primer, sign)[:4]
                        assert show([0, 16, 67], order) == '???'
                        assert len(show([0, 16, 1, 82, 67], order)) == 5
                        assert show(PALETTE, order) == order
                        settings += 1
    assert settings == 192 and tests == 576
    return dict(status='PASS', settings=settings, known_plaintext_roundtrips=tests,
                opposite_step_ABA=True, full83_label_reach=True, nonzero_prevents_adjacent_repeats=True,
                shared_reset_prefixes=True, shifted_word_conjugate_translation_and_equality=True,
                reserved_zero_and_out_of_palette_UNKNOWN_slots=True,
                scope='Known-key implementation fixtures; no unknown-key recovery gate, hidden answers or seed fitting.')


def run():
    started = time.monotonic()
    prior_receipts = {name: receipt(ROOT / name) for name in PRIOR_NAMES}
    # The exact current files are checked before any Eye access.
    priors = {name: (ROOT / name).read_text('utf-8') for name in PRIOR_NAMES}
    assert 'Signed-letter ciphertext-autokey' in priors['notes/IDEAS.md']
    assert 'keyword' in priors['notes/SOLVE_GOAL.md'].lower()
    map_object = json.loads(priors['data/research-map.json'])
    assert isinstance(map_object, (dict, list))
    original_pins = {str(p): receipt(p) for p in
                     [HELPER, OLD / 'INPUTS.json', OLD / 'RESULT.json', OLD / 'KEY_TRIAL_ROWS.md', PACKET]}
    assert original_pins[str(PACKET)]['sha256'] == PACKET_SHA
    packet = json.loads(PACKET.read_text('utf-8'))
    assert packet['unique_normalized_keys'] == len(packet['keys']) == 1176
    for entry in packet['keys']:
        assert sha(entry['normalized'].encode('utf-8')) == entry['normalization_sha256']
        assert [ord(c) % 83 for c in entry['normalized']] == entry['ordinal_mod83']
    helper = guarded_helpers()
    checks = fixtures(packet, helper)
    protocol = dict(
        family=FAMILY, tier=1, date='2026-10-10',
        phase='Complete fixed protocol and fixtures before Eye access.',
        unchanged_keyword_packet=receipt(PACKET),
        unchanged_original_file_pins=original_pins,
        prior_receipts=prior_receipts,
        duplicate_check='Current ledger records this signed-letter trial RUNNING, distinct from the preserved1..30 positive-step trial. Existing literal rank, unknown-key solver and direct game-codebook tests do not duplicate this literal keyword conjugacy menu.',
        exact_read_allowlist=[str(ROOT / name) for name in PRIOR_NAMES] +
                            [str(p) for p in [HELPER, OLD / 'INPUTS.json', OLD / 'RESULT.json',
                                            OLD / 'KEY_TRIAL_ROWS.md', PACKET, ROOT_PACKET, ROOT / 'data/derived/messages.json']],
        plaintext_inventory=INVENTORY, signed_residue_palette=PALETTE,
        palette_semantics='+1..+15, then-15..-1 in modulo83 coordinates;30 nonzero residues.',
        menu=dict(constructions=KINDS, letter_orders=ORDERS, primers=PRIMERS, signs=[1, -1],
                  frames=FRAMES, direction='canonical_forward', cases_per_literal_key=48,
                  independently_supplied_keys_per_case=1, no_new_keys=True),
        keyword_normalization='Use unchanged packet normalized strings: NFC uppercase, whitespace collapsed; preserve literal Unicode, punctuation, underscores and digits.',
        constructions=dict(
            numeric_mixed='Dedup ord(character)%83 in keyword order, then remaining0..82 in increasing order.',
            stable_columnar='Sort original indices0..82 by(ord(keyword[i%len(keyword)]),i).',
            keyword_mixed_letter_order='Dedup keyword characters belonging to the exact30-character inventory, then all remaining inventory characters in literal alphabetic order. No extra key.'),
        recurrence='rank(c[t])=rprev+sign*p[t] mod83, c[t]=sigma(rank); decode p=sign*(rank(c[t])-rprev)mod83; rprev always previous ciphertext rank.',
        reset='Same keyword, construction, letter order, sign and derived primer reset for every message.',
        invalid_rule='Zero and all out-of-palette residues emit one UNKNOWN(?) slot each; neither dropped nor resynchronized. State still updates to ciphertext rank.',
        structural_lemmas=[
            'All residues are nonzero, so each ciphertext label differs from its preceding state label.',
            'The palette contains both d and-d; successive opposite increments permit A-B-A.',
            'Residue1 alone traverses the entire83-cycle, so all83 output labels are reachable.',
            'Changing starting rank adds a constant to all following ranks; sigma conjugates the translation and preserves equality patterns.',
            'Identical plaintext prefixes with the same reset yield identical ciphertext prefixes. These properties do not establish an actual encoder.'],
        fixture_checks=checks,
        success='Substantive readable English/Finnish jointly across messages under one fixed rule, with exact valid-letter plaintext re-encryption. All-valid membership is necessary; isolated words, numeric residual re-encryption and valid counts alone are not SIGNAL.',
        diagnostics='Per-case counts and book hashes; per-key best case selected by all-valid-frame count/valid fraction/run length solely for bounded inspection. Do not store all invalid plaintext strings. Only all-valid fullframes are saved; no corpus score, null, p-value or key fitting.',
        historical_limitation='The preserved prior1..30 slice cannot produce the known A-B-A starts because two nonzero adjacent increments sum2..60, never0mod83. This new signed slice corrects that structural premise; no old receipts are edited.',
        dependencies=['Python3.12 standard library'],
        regeneration='python scripts/tier1_signed_keyword_autokey.py --run --keys "' + str(ROOT_PACKET) + '"',
        regeneration_working_directory=str(ROOT), regeneration_key_packet=receipt(ROOT_PACKET),
        script=receipt(Path(__file__)))
    write(OUT / 'INPUTS.json', protocol)
    print('Pre-Eye signed-palette fixtures PASS:192settings/576roundtrips, ABA/shared-start/conjugate/full83 reach.', flush=True)

    msg_path = ROOT / 'data/derived/messages.json'
    obj = json.loads(msg_path.read_text('utf-8'))
    names = list(obj['messages'])
    bodies = [obj['messages'][name]['values'] for name in names]
    assert len(names) == 9
    assert all(all(isinstance(c, int) and 0 <= c < 83 for c in body) for body in bodies)
    encrypt, decrypt = helper['encrypt'], helper['decrypt']
    summary, diagnostics, all_valid = [], [], []
    longest_diagnostics = []
    total_cases = valid_message_cases = numeric_roundtrips = valid_slots = slots = zero_slots = 0
    for entry in packet['keys']:
        key = entry['normalized']
        cases, books = [], {}
        best_order = best_vector = best_values = best_inventory = None
        for kind_index, kind in enumerate(KINDS):
            sigma = helper['alphabet'](key, kind)
            rank = helper['invert'](sigma)
            books[kind] = dict(label_sequence_sha256=sha(json.dumps(sigma, separators=(',', ':')).encode('ascii')))
            for letter_index, order_kind in enumerate(ORDERS):
                order = letter_order(key, order_kind)
                books[order_kind] = dict(literal_inventory=order,
                                        inventory_utf8_sha256=sha(order.encode('utf-8')))
                enc_letters = dict(zip(order, PALETTE))
                for primer_index, primer in enumerate([0, ord(key[0]) % 83, ord(key[-1]) % 83]):
                    for sign in [1, -1]:
                        for frame_index, frame in enumerate(FRAMES):
                            cipher = [body if frame == 'full' else body[16:] for body in bodies]
                            plains = [decrypt(body, rank, primer, sign) for body in cipher]
                            assert all(encrypt(plain, sigma, primer, sign) == body
                                       for plain, body in zip(plains, cipher))
                            numeric_roundtrips += 9
                            lengths = list(map(len, plains))
                            valid = [sum(v in ALLOWED for v in plain) for plain in plains]
                            runs = [longest(plain)[0] for plain in plains]
                            mask = sum(1 << i for i, (v, n) in enumerate(zip(valid, lengths)) if v == n and n > 0)
                            zeros = sum(plain.count(0) for plain in plains)
                            vector = [kind_index, letter_index, primer_index, sign, frame_index, primer,
                                      sum(valid), sum(lengths), mask, max(runs), zeros, valid, runs]
                            cases.append(vector)
                            total_cases += 1
                            valid_message_cases += mask.bit_count()
                            valid_slots += vector[6]
                            slots += vector[7]
                            zero_slots += zeros
                            for i in range(9):
                                if mask & (1 << i):
                                    text = show(plains[i], order)
                                    assert '?' not in text
                                    assert encrypt([enc_letters[c] for c in text], sigma, primer, sign) == cipher[i]
                                    all_valid.append(dict(key_id=entry['id'], normalized=key,
                                                          setting=setting(vector), message=names[i],
                                                          plaintext=text, valid_plaintext_reencrypt_exact=True))
                            quality = (mask.bit_count(), vector[6] / vector[7], vector[9])
                            if best_order is None or quality > best_order:
                                best_order, best_vector, best_values, best_inventory = quality, vector, plains, order
                            if not longest_diagnostics or vector[9] > longest_diagnostics[-1]['longest_valid_run'] or len(longest_diagnostics) < 16:
                                item = diagnostic(entry, vector, plains, names, order, max_runs=1)
                                longest_diagnostics.append(item)
                                longest_diagnostics.sort(key=lambda x: x['longest_valid_run'], reverse=True)
                                longest_diagnostics = longest_diagnostics[:16]
        assert len(cases) == 48
        summary.append(dict(key_id=entry['id'], normalized=key, book_pins=books, cases=cases,
                            best_case=best_vector,
                            all_valid_message_cases=sum(v[8].bit_count() for v in cases),
                            longest_valid_run=max(v[9] for v in cases)))
        diagnostics.append(diagnostic(entry, best_vector, best_values, names, best_inventory))

    assert total_cases == 1176 * 48 and numeric_roundtrips == total_cases * 9
    nine_valid = sum(vector[8] == 511 for item in summary for vector in item['cases'])
    generated = OUT / 'generated'
    write(generated / 'KEY_CASE_COUNTS.json',
          dict(case_columns=CASE_COLUMNS, message_order=names, keys=summary), True)
    write(generated / 'BOUNDED_DIAGNOSTICS.json', diagnostics, True)
    write(generated / 'ALL_VALID_FULLFRAME_CANDIDATES.json', all_valid, True)
    write(generated / 'LONGEST_RUN_DIAGNOSTICS.json', longest_diagnostics, True)
    top = sorted(diagnostics, key=lambda x: (x['all_valid_message_mask'].bit_count(),
                                             x['valid_fraction'], x['longest_valid_run']), reverse=True)[:8]
    rows = ['# Signed-letter keyword ciphertext-autokey literal trials', '',
            'One independent literal keyword per row;48 fixed cases each. The shared source packet and its normalization are unchanged. Residues1..15,68..82 map to the literal or keyword-mixed30-character inventory. Every invalid residue remains one UNKNOWN slot. Fractions and runs select bounded diagnostics only; no score, null, p-value or fitted key.', '',
            '| ID | Literal keyword | Normalized keyword | Family | Cases | All-valid frame cases | Best valid slots | Maximum valid run | Result |',
            '| --- | --- | --- | --- | ---: | ---: | ---: | ---: | --- |']
    for entry, item in zip(packet['keys'], summary):
        literal = entry['literal'].replace('|', '\\|').replace('\n', ' ')
        norm = entry['normalized'].replace('|', '\\|')
        best = item['best_case']
        result = 'UNCLEAR: inspect all-valid frames' if item['all_valid_message_cases'] else 'NOTHING under fixed keys'
        rows.append(f'| {entry["id"]} | {literal} | {norm} | signed-letter ciphertext-autokey | 48 | {item["all_valid_message_cases"]} | {best[6]}/{best[7]} | {item["longest_valid_run"]} | {result} |')
    rows += ['', 'The1176 literal family/key rows are individual Tier1 trials, not unknown-key family exclusions. Packet aliases that share a normalized key remain recorded in the unchanged packet. Per-case counts/book hashes and bounded diagnostics are ignored generated receipts pinned in INPUTS. All-valid fullframe candidates alone are saved as complete plaintext; invalid output bulk is omitted.', '',
             'Canonical forward full/body16; same rule and derived primer for every message. Known-key signed ABA/full83 fixtures passed before actual input. Numeric residual re-encryption is an algebraic identity and provides no readable-plaintext evidence. No independent review/freeze/map/commit.']
    row_path = OUT / 'KEY_TRIAL_ROWS.md'
    row_path.write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    manifest = {str(path.relative_to(OUT)).replace('\\', '/'): receipt(path)
                for path in [generated / 'KEY_CASE_COUNTS.json', generated / 'BOUNDED_DIAGNOSTICS.json',
                             generated / 'ALL_VALID_FULLFRAME_CANDIDATES.json', generated / 'LONGEST_RUN_DIAGNOSTICS.json']}
    for name, pin in original_pins.items():
        assert receipt(Path(name)) == pin
    result = dict(
        family=FAMILY, tier=1, date='2026-10-10', status='UNCLEAR' if all_valid else 'NOTHING',
        normalized_keywords=1176, starter_keywords=8, independent_keys_per_case=1, cases_per_key=48,
        total_fixed_cases=total_cases, message_decryptions=numeric_roundtrips,
        all_valid_message_frame_cases=valid_message_cases, nine_message_all_valid_cases=nine_valid,
        readable_solution_claims=0, total_valid_slots=valid_slots, total_slots=slots,
        explicit_UNKNOWN_slots=slots - valid_slots, zero_residue_UNKNOWN_slots=zero_slots,
        invalid_slots_never_deleted=True, numeric_residual_roundtrips=numeric_roundtrips,
        valid_plaintext_reencrypted_frames=len(all_valid),
        best_diagnostic_valid_fraction=top[0]['valid_fraction'],
        longest_valid_run_over_whole_menu=max(item['longest_valid_run'] for item in summary),
        starter_bounded_diagnostics=diagnostics[:8], top_bounded_diagnostics=top,
        longest_bounded_diagnostics=longest_diagnostics, fixture_checks=checks,
        unchanged_prior_receipts_verified=True, packet=receipt(PACKET), per_key_ledger=receipt(row_path),
        generated_manifest=manifest, elapsed_seconds=time.monotonic() - started,
        scope='Signed-letter fixed keyword menu only; no unknown-key solver, language model, null or p-value.',
        limitations=[
            'Structural compatibility is demonstrated, not an identification of the actual encoder.',
            'Finite1176 literal keys with the declared48 rules only; no generic ciphertext-autokey/GAK/conjugacy exclusion.',
            'The signed alphabet permits A-B-A and all83labels, so the prior positive-step all-nine structural obstruction does not apply.',
            'Reserved/zero residues are explicit UNKNOWN; all-valid frame membership is necessary but not sufficient for substantive readable plaintext.',
            'Tiny words and longest valid runs are diagnostic only; numeric re-encryption is not plaintext evidence.',
            'All nine inputs are already known; this is not blind validation.',
            'Authored tablet words are from a draft source, and biome keywords retain whole literal filenames; no new source word selection after output.'],
        regeneration=protocol['regeneration'])
    write(OUT / 'RESULT.json', result)
    protocol.update(phase='Fixed signed-letter screen complete; original positive-step receipts and packet unchanged.',
                    Eye_input=receipt(msg_path), message_order=names, full_frame_lengths=list(map(len, bodies)),
                    body16_lengths=[len(body) - 16 for body in bodies], generated_manifest=manifest,
                    owned_compact_files=['scripts/tier1_signed_keyword_autokey.py',
                                         'results/tier1_signed_keyword_autokey_20261010/INPUTS.json',
                                         'results/tier1_signed_keyword_autokey_20261010/RESULT.json',
                                         'results/tier1_signed_keyword_autokey_20261010/KEY_TRIAL_ROWS.md'],
                    script=receipt(Path(__file__)), prior_receipts_unchanged_after_run=True)
    write(OUT / 'INPUTS.json', protocol)
    print(json.dumps(dict(status=result['status'], keys=1176, cases=total_cases,
                          all_valid_message_frames=valid_message_cases,
                          nine_message_candidates=nine_valid,
                          invalid_slots=slots - valid_slots,
                          longest_valid_run=result['longest_valid_run_over_whole_menu'],
                          elapsed_seconds=result['elapsed_seconds']), ensure_ascii=True), flush=True)
    if all_valid:
        print('ALL_VALID_FULLFRAME_CANDIDATES need substantive readability inspection; not automatic SIGNAL.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', action='store_true')
    parser.add_argument('--keys', type=Path, default=PACKET, help='Unchanged shared packet, required SHA40e8bdd6...; root-integrated path supported.')
    args = parser.parse_args()
    if args.run:
        allowed_packets = {PACKET.resolve(), ROOT_PACKET.resolve()}
        if args.keys.resolve() not in allowed_packets:
            parser.error('--keys must name the exact local or root-integrated unchanged packet')
        PACKET = args.keys
        run()
    else:
        print('Declared menu: unchanged1176keys x2sigma x2letterorders x3primers x2signs x2frames=56448cases; no fitting/null.')
