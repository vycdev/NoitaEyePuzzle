"""Eight supplied-word plaintext-autokey trials in a repeat-free 83-label carrier.

This is our 82/83 adaptation, not a claimed authored Eye rule or a standard
source vector. The first full label is channel seed metadata. All later labels
decode one retained slot; the first fifteen slots initialize feedback before
the body at full ciphertext index16. No language score or key fitting is used.
"""
import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import time
import unicodedata

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_plaintext_feedback_autokey_20261010'
KEYS = ROOT / 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
HELPER = ROOT / 'scripts/tier1_keyword_autokey.py'
PACKET_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
STARTERS = ['lumikki', 'Kolmisilmä', 'Noita', 'Sampo', 'Kalevala', 'Väinämöinen', 'Ilmarinen', 'Louhi']
INVENTORY = ''.join(sorted(' ' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + 'abcdefghijklmnopqrstuvwxyz'
                           + '0123456789' + 'ÅÄÖåäö' + '.,:;!?\'-"()/='))
REGENERATE = ('python scripts/tier1_plaintext_feedback_autokey.py --run --root-inputs '
              '"C:\\Users\\Vycto\\Documents\\GitHub\\NoitaEyePuzzle" --keys '
              '"C:\\Users\\Vycto\\Documents\\GitHub\\NoitaEyePuzzle\\results\\tier1_keyword_autokey_20261010\\generated\\KEYS.json"')
METHOD = {
    'independent_keys': 1,
    'keys': 'Exactly the original eight literal starters, in original order.',
    'label_order': "alphabet(normalize(literal), 'numeric_mixed'), unchanged pinned helper.",
    'plaintext_inventory': INVENTORY,
    'inventory_order': 'Unicode codepoint ascending; exactly82 distinct characters.',
    'primer': 'P.index(ch) for every normalized keyword character; no primer variants.',
    'framing': 'Full canonical forward message only. c0 is channel seed metadata; t0 at c1. Reset primer per original message.',
    'decode': 'd=(R(c[t+1])-R(c[t])) mod83; a=d-1; k=primer[t] if t<L else p[t-L]; p=(a-k) mod82.',
    'unknown_policy': 'd0 is unsupported UNKNOWN. UNKNOWN feedback yields UNKNOWN, including future t+L descendants. No invented character, skipping or reset.',
    'header': 'Decode/consume c1..c15 as15 retained nontext slots. Body begins c16 at event t15; header feedback and observed c15 state remain carried.',
    'render': 'Retain every body character/case/mark. A None slot renders as [UNKNOWN]; it is metadata, not a plaintext character.',
    'no_adjacent_repeats': 'Exact for supported inputs: action is1+((p+k) mod82), always1..82 in Z83.',
    'isomorphism_limit': 'Translation of the same plaintext needs the same primer/feedback context. For a lag-L repeated substring with different contexts, identical actions need not hold until its prior L units align. No universal explanation of all observed isomorphs.',
    'other_limits': 'No flatness or mod101 prediction; no Noita authorship claim. Complete printable inventory makes ordinary validity expected, not evidence.',
    'success': 'Substantive coherent English/Finnish under one shared supplied word/rule, with exact numeric full and carried-body reencryption. Isolated words are insufficient.',
    'inspection': 'Read every one of72 full retained bodies; no scoring, pruning or selection.',
    'nulls': 0, 'p_value': None, 'not_blinded': True,
}


def receipt(path):
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def helpers():
    pin = receipt(HELPER); assert pin['sha256'] == HELPER_SHA
    source = HELPER.read_text(encoding='utf-8'); tree = ast.parse(source)
    names = ('normalize', 'alphabet', 'invert'); selected = []
    for name in names:
        nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
        assert len(nodes) == 1 and not nodes[0].decorator_list
        node = nodes[0]
        assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for n in ast.walk(node))
        selected.append(node)
    scope = {'unicodedata': unicodedata}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(HELPER) + ':guarded-definitions', 'exec'), scope)
    pin['guarded_definitions'] = {node.name: hashlib.sha256(ast.get_source_segment(source, node).encode('utf-8')).hexdigest() for node in selected}
    pin['module_main_executed'] = False
    return scope, pin


def decode(cipher, rank, primer):
    """Literal original recurrence. None propagates through lag-L feedback."""
    assert primer and len(rank) >= 3
    m = len(rank) - 1; values = []; events = []; previous = rank[cipher[0]]
    for t, c in enumerate(cipher[1:]):
        current = rank[c]; d = (current - previous) % (m + 1)
        key = primer[t] if t < len(primer) else values[t - len(primer)]
        p = None if d == 0 or key is None else (d - 1 - key) % m
        values.append(p)
        events.append({'t': t, 'cipher_index': t + 1, 'd': d, 'mask': key, 'p': p,
                       'unsupported_q0': d == 0, 'unknown_feedback': key is None})
        previous = current
    return values, events


def encode(values, sigma, primer, seed_cipher):
    """Independent plaintext input; unsupported None raises, never patched."""
    assert primer and all(p is not None for p in values)
    m = len(sigma) - 1; previous = sigma.index(seed_cipher); result = [seed_cipher]
    for t, p in enumerate(values):
        key = primer[t] if t < len(primer) else values[t - len(primer)]
        previous = (previous + 1 + (p + key) % m) % (m + 1)
        result.append(sigma[previous])
    return result


def encode_carried_body(body, sigma, primer, preceding_plaintext, previous_cipher):
    assert len(preceding_plaintext) == 15 and all(p is not None for p in preceding_plaintext + body)
    m = len(sigma) - 1; history = list(preceding_plaintext); previous = sigma.index(previous_cipher); result = []
    for p in body:
        t = len(history); key = primer[t] if t < len(primer) else history[t - len(primer)]
        previous = (previous + 1 + (p + key) % m) % (m + 1)
        result.append(sigma[previous]); history.append(p)
    return result


def oracle_encode(values, sigma, primer, seed):
    """Queue oracle: key removed from front, plaintext appended at back."""
    queue = list(primer); output = [seed]
    for p in values:
        key = queue.pop(0); digit = (key + p) % (len(sigma) - 1)
        index = (sigma.index(output[-1]) + digit + 1) % len(sigma)
        output.append(sigma[index]); queue.append(p)
    return output


def oracle_decode(cipher, sigma, primer):
    queue = list(primer); output = []
    for prev, now in zip(cipher, cipher[1:]):
        difference = (sigma.index(now) - sigma.index(prev)) % len(sigma)
        key = queue.pop(0)
        p = None if difference == 0 or key is None else ((difference - 1) - key) % (len(sigma) - 1)
        output.append(p); queue.append(p)
    return output


def fixtures(h, entries):
    assert len(INVENTORY) == len(set(INVENTORY)) == 82 and INVENTORY == ''.join(sorted(INVENTORY))
    no_repeat = 0
    for previous in range(83):
        for p in range(82):
            for key in (0, 41, 81):
                assert (previous + 1 + (p + key) % 82) % 83 != previous
                no_repeat += 1
    assert all(len({1 + (p + key) % 82 for p in range(82)}) == 82 for key in range(82))
    tiny_paths = 0
    for m in (2, 3, 5):
        for sigma in (list(range(m + 1)), list(reversed(range(m + 1)))):
            rank = [sigma.index(c) for c in range(m + 1)]
            for primer in ([0], [m - 1, 0]):
                for n in range(5):
                    for units in itertools.product(range(m), repeat=n):
                        values = list(units)
                        for seed in range(m + 1):
                            wire = encode(values, sigma, primer, seed)
                            assert wire == oracle_encode(values, sigma, primer, seed)
                            found, _ = decode(wire, rank, primer)
                            assert found == oracle_decode(wire, sigma, primer) == values
                            assert all(a != b for a, b in zip(wire, wire[1:]))
                            tiny_paths += 1
    known = [
        'THIS IS A SUPPLIED KEY ROUNDTRIP. Keep CASE, spaces and marks!',
        'Vaka vanha Väinämöinen, tietäjä iän ikuinen: Sampo ja Noita.',
    ]
    known_roundtrips = 0; carry_differs = 0
    for entry in entries:
        normalized = h['normalize'](entry['literal']); assert normalized == entry['normalized']
        sigma = h['alphabet'](normalized, 'numeric_mixed'); rank = h['invert'](sigma)
        primer = [INVENTORY.index(ch) for ch in normalized]
        for body_text in known:
            # Header values are synthetic nontext units, not an Eye crib.
            header = [(7 * i + 3) % 82 for i in range(15)]
            values = header + [INVENTORY.index(ch) for ch in body_text]
            for seed in (sigma[0], sigma[82]):
                wire = encode(values, sigma, primer, seed); found, _ = decode(wire, rank, primer)
                assert found == values and wire == oracle_encode(values, sigma, primer, seed)
                assert encode_carried_body(found[15:], sigma, primer, found[:15], wire[15]) == wire[16:]
                assert ''.join(INVENTORY[p] for p in found[15:]) == body_text
                reset, _ = decode(wire[15:], rank, primer)
                assert reset != values[15:]; carry_differs += 1; known_roundtrips += 1
        assert encode([], sigma, primer, sigma[0]) == [sigma[0]]
        assert decode([sigma[0]], rank, primer) == ([], [])
    sigma = list(range(83)); rank = sigma
    # A zero action at t0 poisons exactly its lag2 descendants; do not invent p.
    found, events = decode([10, 10, 11, 12, 13, 14, 15], rank, [0, 0])
    assert found == oracle_decode([10, 10, 11, 12, 13, 14, 15], sigma, [0, 0])
    assert found == [None, 0, None, 0, None, 0]
    assert events[0]['unsupported_q0'] and events[2]['unknown_feedback'] and events[4]['unknown_feedback']
    return {'status': 'PASS', 'nonrepeat_transition_checks': no_repeat,
            'all82_masks_bijective_action_checks': 82, 'small_modulus_queue_oracle_roundtrips': tiny_paths,
            'small_moduli': [2, 3, 5], 'exhaustive_control_lengths': [0, 1, 2, 3, 4],
            'eight_supplied_key_known_text_full_and_carried_roundtrips': known_roundtrips,
            'carried_state_differs_from_reset_checks': carry_differs,
            'empty_input_seed_boundary': True, 'q0_and_lagged_UNKNOWN_propagation': True,
            'performed_before_this_candidate_decoding': True, 'not_unknown_key_recovery': True}


def context():
    files = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
             'notes/PLAINTEXT_DIFFERENCE_WHOLEWORD.md', 'notes/TRIANGULAR_DECODER.md')
    pins = [receipt(ROOT / relative) for relative in files]
    ledger = (ROOT / 'notes/IDEAS.md').read_text(encoding='utf-8')
    research_map = json.loads((ROOT / 'data/research-map.json').read_text(encoding='utf-8'))
    relevant = [node for node in research_map['nodes'] if node.get('id') in
                ('lag-two-plaintext', 'third-order-feedback', 'difference-wholeword')]
    return pins, {'checked_exact_files': list(files),
                  'exact_prior_trial_found': False,
                  'relevant_map_rules': [{'id': node['id'], 'rule': node['rule'], 'limits': node['limits']} for node in relevant],
                  'ledger_prior_routes': 'Ciphertext-autokey fixed steps; complete82; signed30; game alphabets; Solitaire mask; H6 syllable collision; not this plaintext-fed mod82 recurrence.',
                  'wholeword_distinction': 'Historical unknown shared function acts on adjacent plaintext differences in fixedQ. Here observed ciphertext differences invert a supplied label order, then lag-L plaintext masks overmod82.',
                  'triangular_distinction': 'Historical fixed-order rank deletion plus radix82 bytes; here cyclic nonzero increments and plaintext-feedback character slots.',
                  'ledger_mentions_this_script': 'tier1_plaintext_feedback_autokey' in ledger}


def render(values):
    return ''.join('[UNKNOWN]' if p is None else INVENTORY[p] for p in values)


def rows(result):
    lines = ['# Supplied-word plaintext-feedback autokey rows\n\n',
             'Eight literal words; one fixed numeric_mixed label order, one sorted82-character inventory, one carried-header forward rule per word. All72 bodies are selected for inspection; no scorer or p-value.\n\n',
             '| literal key (ID) | primer length | bodies | UNKNOWN body slots | full/body roundtrips | inspection/result |\n',
             '|---|---:|---:|---:|---:|---|\n']
    inspected = bool(result.get('manual_inspection'))
    for key in result['key_counts']:
        status = 'NOTHING: all9 bodies read, no coherent text' if inspected else 'UNCLEAR: awaiting all9 body inspection'
        lines.append(f"| {key['literal']} ({key['key_id']}) | {key['primer_length']} | {key['bodies']} | {key['unknown_body_slots']} | {key['full_roundtrips']}/{key['carried_body_roundtrips']} | {status} |\n")
    return ''.join(lines)


def run(keys_path):
    started = time.monotonic(); OUT.mkdir(parents=True, exist_ok=True); generated = OUT / 'generated'; generated.mkdir(exist_ok=True)
    key_pin = receipt(keys_path); assert key_pin['sha256'] == PACKET_SHA and key_pin['bytes'] == 765762
    entries = json.loads(keys_path.read_text(encoding='utf-8'))['keys'][:8]
    assert [entry['literal'] for entry in entries] == STARTERS
    h, helper_pin = helpers(); pins, duplicate = context(); checks = fixtures(h, entries)
    inputs = {'date': '2026-10-10', 'owned_paths': ['scripts/tier1_plaintext_feedback_autokey.py', 'results/tier1_plaintext_feedback_autokey_20261010/**'],
              'exact_read_allowlist': [str(ROOT / r) for r in ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
                                                            'notes/PLAINTEXT_DIFFERENCE_WHOLEWORD.md', 'notes/TRIANGULAR_DECODER.md', 'data/derived/messages.json')]
                                      + [str(keys_path), str(HELPER) + ': normalize/alphabet/invert guarded AST definitions only'],
              'context_pins': pins, 'keyword_packet': key_pin, 'keyword_subset': entries, 'guarded_helper': helper_pin,
              'duplicate_check': duplicate, 'method_declared_before_this_decoding': METHOD, 'synthetic_checks': checks,
              'conceptual_source': {'attribution': 'Callimahos/Friedman1958 NSA PDF identifier41751589079090',
                                    'scope': 'Parent supplied indexed conceptual statement: plaintext follows initial primer. No source algorithm vector used.',
                                    'full_pdf_inspected': False, 'pdf_downloaded': False, 'new_source_access': False,
                                    'adaptation': 'Mod82 plaintext arithmetic lifted to nonzero Z83 increments is ours, not attributed to the source or Noita.'},
              'dependencies': 'Python3 standard library; three pinned guarded definitions only', 'seeds': [], 'regenerate': REGENERATE,
              'all_nine_already_public_not_blinded': True}
    write(OUT / 'INPUTS.json', inputs)
    # This is the first actual candidate input read in this script, after fixtures.
    message_path = ROOT / 'data/derived/messages.json'; eye_pin = receipt(message_path); assert eye_pin['sha256'] == EYE_SHA
    messages = json.loads(message_path.read_text(encoding='utf-8'))['messages']; assert len(messages) == 9
    inputs['Eye_receipt'] = eye_pin; write(OUT / 'INPUTS.json', inputs)
    records = []; key_counts = []; total = Counter()
    for entry in entries:
        sigma = h['alphabet'](entry['normalized'], 'numeric_mixed'); rank = h['invert'](sigma)
        primer = [INVENTORY.index(ch) for ch in entry['normalized']]
        counts = Counter({'bodies': 0, 'body_slots': 0, 'unknown_body_slots': 0, 'unsupported_q0_events': 0,
                          'unknown_feedback_events': 0, 'full_roundtrips': 0, 'carried_body_roundtrips': 0})
        for name, message in messages.items():
            cipher = message['values']; assert len(cipher) >= 16 and all(0 <= c < 83 for c in cipher)
            values, events = decode(cipher, rank, primer)
            assert values == oracle_decode(cipher, sigma, primer)
            body = values[15:]; header = values[:15]; assert len(body) == len(cipher) - 16
            full = None if any(p is None for p in values) else encode(values, sigma, primer, cipher[0]) == cipher
            carried = None if any(p is None for p in values) else encode_carried_body(body, sigma, primer, header, cipher[15]) == cipher[16:]
            assert full is not False and carried is not False
            rec = {'key_id': entry['id'], 'literal': entry['literal'], 'normalized': entry['normalized'], 'message': name,
                   'primer_length': len(primer), 'primer_ranks': primer, 'seed_cipher_c0': cipher[0], 'seed_rank': rank[cipher[0]],
                   'header_full_cipher_indices': [1, 15], 'header_plaintext_slots': header, 'header_not_claimed_text': True,
                   'body_first_full_cipher_index': 16, 'body_first_event_t': 15, 'body_previous_observed_cipher': cipher[15],
                   'body_slots': len(body), 'body_plaintext_ranks': body, 'body_text': render(body),
                   'unknown_body_indices': [i for i, p in enumerate(body) if p is None],
                   'unsupported_q0_full_cipher_indices': [e['cipher_index'] for e in events if e['unsupported_q0']],
                   'unknown_feedback_full_cipher_indices': [e['cipher_index'] for e in events if e['unknown_feedback']],
                   'exact_full_numeric_reencryption': full, 'exact_carried_body_numeric_reencryption': carried}
            records.append(rec); counts['bodies'] += 1; counts['body_slots'] += len(body)
            counts['unknown_body_slots'] += len(rec['unknown_body_indices'])
            counts['unsupported_q0_events'] += len(rec['unsupported_q0_full_cipher_indices'])
            counts['unknown_feedback_events'] += len(rec['unknown_feedback_full_cipher_indices'])
            counts['full_roundtrips'] += full is True; counts['carried_body_roundtrips'] += carried is True
        key_counts.append({'key_id': entry['id'], 'literal': entry['literal'], 'primer_length': len(primer), **dict(counts)})
        total.update(counts)
    transcript_path = generated / 'TRANSCRIPTS.json'; write(transcript_path, {'method': METHOD, 'body_readouts': records})
    result = {'date': '2026-10-10', 'tier': 1, 'status': 'UNCLEAR: awaiting all72 body inspections', 'method': METHOD,
              'counts': dict(total), 'key_counts': key_counts, 'synthetic_checks': checks,
              'per_message_counts': [{k: v for k, v in rec.items() if k not in ('body_text', 'body_plaintext_ranks', 'header_plaintext_slots')} for rec in records],
              'original_execution_script': receipt(Path(__file__)), 'artifacts': [dict(receipt(transcript_path), regenerate=REGENERATE)],
              'regenerate': REGENERATE, 'elapsed_seconds': time.monotonic() - started, 'nulls': 0, 'p_value': None,
              'conceptual_source': inputs['conceptual_source']}
    write(OUT / 'RESULT.json', result); (OUT / 'KEY_TRIAL_ROWS.md').write_text(rows(result), encoding='utf-8', newline='\n')
    print(json.dumps({'counts': dict(total), 'synthetic_checks': checks, 'elapsed_seconds': result['elapsed_seconds']}), flush=True)


def finalize():
    result = json.loads((OUT / 'RESULT.json').read_text(encoding='utf-8')); path = OUT / 'generated/TRANSCRIPTS.json'
    artifact = result['artifacts'][0]; assert receipt(path)['sha256'] == artifact['sha256']
    assert receipt(Path(__file__))['sha256'] == result['original_execution_script']['sha256']
    result['manual_inspection'] = {'bodies_read': 72, 'distinct_keys_read': 8,
                                   'assessment': 'All72 retained full body transcripts were read with original case, spaces, marks and any UNKNOWN metadata. No substantive coherent English/Finnish passage; isolated common words are insufficient.',
                                   'transcript_sha256': artifact['sha256'], 'execution_source_sha256': result['original_execution_script']['sha256'],
                                   'no_scoring_pruning_tuning_or_extra_trial': True}
    result['status'] = 'NOTHING: all72 bodies read; no coherent English/Finnish'
    result['numeric_line'] = f"8 supplied words x1 fixed rule=72 bodies; {result['counts']['body_slots']} retained slots, {result['counts']['unknown_body_slots']} UNKNOWN; {result['counts']['full_roundtrips']} full/{result['counts']['carried_body_roundtrips']} carried-body exact numeric roundtrips;0 coherent passages."
    write(OUT / 'RESULT.json', result); (OUT / 'KEY_TRIAL_ROWS.md').write_text(rows(result), encoding='utf-8', newline='\n')
    print(result['numeric_line'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--run', action='store_true'); parser.add_argument('--finalize-inspection', action='store_true')
    parser.add_argument('--root-inputs', type=Path, default=ROOT); parser.add_argument('--keys', type=Path, default=KEYS)
    args = parser.parse_args(); assert args.run != args.finalize_inspection
    ROOT = args.root_inputs; HELPER = ROOT / 'scripts/tier1_keyword_autokey.py'
    if args.run:
        run(args.keys)
    else:
        finalize()
