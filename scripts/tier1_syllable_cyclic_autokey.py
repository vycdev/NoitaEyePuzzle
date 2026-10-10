"""Fixed starter-key cyclic autokey with an explicitly ambiguous syllable pair.

Ranks0/1 both increment1. This is not uniquely decodable, source-authored Noita
code, a fitted solver or a language-pruned inverse. Header state stays observed.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter, defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import time
import unicodedata

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_syllable_cyclic_autokey_20261010'
PACKET = ROOT / 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
SOURCE_TABLE = Path(r'C:\Users\Vycto\.codex\worktrees\tier1-codebooks-oct10\NoitaEyePuzzle\results\tier1_h6_syllable_preflight_20261010\generated\finnish_syllables.json')
SOURCE_NOTE = Path(r'C:\Users\Vycto\.codex\worktrees\tier1-codebooks-oct10\NoitaEyePuzzle\notes\H6_SYLLABLE_PREFLIGHT.md')
TABLE_SHA = 'c94c935e43cb89e168616211db9216c3986158ed1bf3e979527f21e74820c571'
ROOT_TABLE = ROOT / 'results/tier1_syllable_cyclic_autokey_20261010/generated/SYLLABLE_TABLE.json'
REGENERATE = f'python scripts/tier1_syllable_cyclic_autokey.py --run --keys "{PACKET}" --table "{ROOT_TABLE}"'
KINDS = ('numeric_mixed', 'stable_columnar')
CAP = 128
METHOD = {
    'menu': 'Only first8 original starter literals x2 original label permutations numeric_mixed/stable_columnar =16 shared rules. Sign+, virtual initial previous rank0, full canonical forward, reset per message, consume16 header outputs before body rendering. No primer/seed/order/unit changes.',
    'encoder': 'For source unit p in0..82, R(c)=R(previous)+max(1,p) mod83. Rank0 ta and rank1 ja merge into increment1; ranks2..82 are unique actions. All82 actions are fixed-point-free cyclic label permutations, but83 units cannot be uniquely decoded.',
    'inverse': 'q=(R(c)-R(previous))%83. q1 branches to p0/1; q2..82 has sole unit q; q0 unsupported. Observed state R(c) advances without depending on the chosen unit branch.',
    'header': 'Header-only ambiguity is counted as exact multiplicity, not repeated body inspections. Header q0 remains explicit invalid metadata and forbids a full plaintext-reencryption claim. A valid body can still be inspected from observed R(c15) under a nontext-header hypothesis.',
    'paths': 'For each message count all distinct body unit paths exactly before enumeration; >128 paths is UNCLEAR and nothing is pruned. Any body q0 invalidates its entire inverse; no silent deletion. Enumerate every uncapped body path, retaining full/header/body path counts separately.',
    'render': 'Concatenate the exact cached syllable units, without fitted word boundaries, capitalization, corrections or punctuation. Unit-separated notation is a diagnostic of source-unit boundaries, not word boundaries. Every path gets own exact body numerical reencryption.',
    'success': 'Manual substantive coherent Finnish under one supplied keyword/rule; isolated words and syllable-like strings cannot be SIGNAL. No language score/pruning, null, p-value, blind or unknown-key recovery claim.',
    'source_limits': 'Community frequency-selected top83 book covers52.3373% of cached corpus tokens. Documentation says Kalevala PG7000 while cache names fi_11940.txt; corpus identity/hash unresolved.83 size was selected to match Eyes and is not a Noita asset/author constraint. Unit0/1 ambiguity and absence of word boundaries remain real information loss.',
}


def receipt(path):
    data = path.read_bytes()
    return {'path': str(path), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def helpers():
    path = ROOT / 'scripts/tier1_keyword_autokey.py'; text = path.read_text(encoding='utf-8')
    names = ('normalize', 'alphabet', 'invert', 'encrypt', 'decrypt')
    nodes = [node for node in ast.parse(text).body if isinstance(node, ast.FunctionDef) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    for node in nodes:
        assert not node.decorator_list
        assert not any(isinstance(child, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for child in ast.walk(node))
    ns = {'unicodedata': unicodedata}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), ns)
    pin = {'source': receipt(path), 'named_definition_sha256': {node.name: hashlib.sha256(ast.get_source_segment(text, node).replace('\r\n', '\n').encode('utf-8')).hexdigest() for node in nodes}}
    return ns, pin


def encode(units, sigma, previous_rank=0):
    modulus = len(sigma); rank = previous_rank; cipher = []
    for unit in units:
        assert 0 <= unit < modulus
        rank = (rank + max(1, unit)) % modulus
        cipher.append(sigma[rank])
    return cipher


def actions(cipher, rank, previous_rank=0):
    modulus = len(rank); previous = previous_rank; result = []
    for card in cipher:
        now = rank[card]; result.append((now - previous) % modulus); previous = now
    return result


def choices(action):
    return (0, 1) if action == 1 else ((action,) if action >= 2 else ())


def inverse(action_list):
    if 0 in action_list:
        return []
    return [list(path) for path in itertools.product(*(choices(action) for action in action_list))]


def path_count(action_list):
    return 0 if 0 in action_list else 2 ** action_list.count(1)


def fixtures(h, first):
    sigma = h['alphabet'](first['normalized'], 'numeric_mixed'); rank = h['invert'](sigma)
    action_permutation_checks = 0
    for action in range(1, 83):
        mapping = [(old + action) % 83 for old in range(83)]
        assert sorted(mapping) == list(range(83)) and all(old != new for old, new in enumerate(mapping))
        action_permutation_checks += 1
    assert encode([0], sigma) == encode([1], sigma) and encode([], sigma) == [] and inverse([]) == [[]]
    assert all(encode([unit], sigma, previous)[0] != sigma[previous] for previous in range(83) for unit in range(83))
    literal_checks = 0
    for kind in KINDS:
        sig = h['alphabet'](first['normalized'], kind); rnk = h['invert'](sig)
        header = [0, 1] + [2] * 14; body = [0, 1, 18, 10, 20, 31, 53, 82]
        cipher = encode(header + body, sig)
        qs = actions(cipher, rnk)
        assert path_count(qs[:16]) == 4 and path_count(qs[16:]) == 4 and path_count(qs) == 16
        paths = inverse(qs[16:]); assert body in paths and len(paths) == 4
        previous = rnk[cipher[15]]
        for path in paths:
            assert encode(path, sig, previous) == cipher[16:]; literal_checks += 1
        assert cipher == h['encrypt']([max(1, p) for p in header + body], sig, 0, 1)
        assert actions(cipher, rnk) == h['decrypt'](cipher, rnk, 0, 1)
        # Nontext header begins at unsupported virtual q0; valid suffix remains.
        nontext_header = [sig[0]] + encode([2] * 15, sig, 0)
        carried = rnk[nontext_header[-1]]; suffix = encode(body, sig, carried)
        nq = actions(nontext_header + suffix, rnk)
        assert nq[0] == 0 and path_count(nq) == 0 and path_count(nq[16:]) == 4
        assert encode(inverse(nq[16:])[0], sig, carried) == suffix
        bad = cipher[:16] + [cipher[15]]
        assert actions(bad, rnk)[16:] == [0] and inverse([0]) == []
    exhaustive_groups = exhaustive_paths = 0
    for modulus in (3, 5):
        for sig in (list(range(modulus)), list(range(1, modulus)) + [0]):
            rnk = [0] * modulus
            for index, card in enumerate(sig):
                rnk[card] = index
            for previous in range(modulus):
                for length in range(5):
                    encoded = defaultdict(set)
                    for units in itertools.product(range(modulus), repeat=length):
                        encoded[tuple(encode(units, sig, previous))].add(units)
                    for cipher, expected in encoded.items():
                        obtained = {tuple(path) for path in inverse(actions(cipher, rnk, previous))}
                        assert obtained == expected
                        exhaustive_groups += 1; exhaustive_paths += len(obtained)
    assert path_count([1] * 7) == 128 and path_count([1] * 8) == 256
    return {'status': 'PASS', 'nonzero_fixed_point_free_bijective_actions': action_permutation_checks,
            'all83_previous_states_x83_units_no_repeat_checks': 6889, 'explicit_merged_units_and_empty_checks': True,
            'known_key_body_paths_exact_reencryption': literal_checks, 'header_multiplicity_vs_body_paths_nontext_q0_checks': True,
            'small_moduli_exhaustive_inverse_groups': exhaustive_groups, 'small_moduli_exhaustive_inverse_paths': exhaustive_paths,
            'small_moduli': [3, 5], 'max_control_length': 4, 'body_cap_boundary_checked': True,
            'performed_before_this_run_Eye_decoding': True, 'not_unique_or_unknown_key_recovery': True}


def duplicate_check():
    matches = {}
    for relative in ('notes/IDEAS.md', 'data/research-map.json'):
        matches[relative] = [{'line': i, 'text': line[:1500]} for i, line in enumerate((ROOT / relative).read_text(encoding='utf-8').splitlines(), 1)
                             if any(term in line.lower() for term in ('syllab', 'merged pair', 'syllable_cyclic', 'ciphertext-autokey'))]
    return {'matches': matches, 'conclusion': 'Prior literal autokey used a different rank display and previous H6 preflight concerns a different collision-repair encoder. This specific83-syllable merged0/1 cyclic action menu is not an exact repeated test. No Noita authorship or novelty claim.'}


def rows(packet, result):
    lines = ['# Fixed starter cyclic syllable trial rows\n\n',
             'Only eight literal starter words, two unchanged label permutations each. The ta/ja pair loses one bit per increment1. Exact header multiplicities are retained; only distinct body alternatives are read. Capped messages remain UNCLEAR and no path is language-pruned.\n\n',
             '| literal KEY (ID) | rules | body-message cases | invalid bodies | capped bodies | enumerated/read paths | header-q0 cases | result |\n',
             '|---|---:|---:|---:|---:|---:|---:|---|\n']
    inspected = bool(result.get('manual_inspection'))
    for entry in packet['keys'][:8]:
        key = result['key_counts'][entry['id']]
        status = 'UNCLEAR: body inverse cap' if key['capped_bodies'] else ('NOTHING: all uncapped body alternatives inspected' if inspected else 'UNCLEAR: awaiting full alternative inspection')
        lines.append(f"| {entry['literal']} ({entry['id']}) | 2 | {key['body_message_cases']} | {key['invalid_bodies']} | {key['capped_bodies']} | {key['enumerated_body_paths']} | {key['header_q0_cases']} | {status} |\n")
    return ''.join(lines)


def run(keys_path, table_path):
    began = time.monotonic(); OUT.mkdir(parents=True, exist_ok=True); generated = OUT / 'generated'; generated.mkdir(exist_ok=True)
    table_pin = receipt(table_path); assert table_pin['bytes'] == 2555 and table_pin['sha256'] == TABLE_SHA
    table = json.loads(table_path.read_text(encoding='utf-8')); units = table['top83']
    assert len(units) == len(set(units)) == 83 and units[:2] == ['ta', 'ja']
    packet_pin = receipt(keys_path); assert packet_pin['bytes'] == 765762 and packet_pin['sha256'] == PACKET_SHA
    packet = json.loads(keys_path.read_text(encoding='utf-8')); first = packet['keys'][0]
    assert [entry['literal'] for entry in packet['keys'][:8]] == ['lumikki', 'Kolmisilmä', 'Noita', 'Sampo', 'Kalevala', 'Väinämöinen', 'Ilmarinen', 'Louhi']
    h, helper_pin = helpers()
    for entry in packet['keys'][:8]:
        assert h['normalize'](entry['literal']) == entry['normalized']
    duplicate = duplicate_check(); checks = fixtures(h, first)
    table_copy = generated / 'SYLLABLE_TABLE.json'; table_copy.write_bytes(table_path.read_bytes())
    inputs = {'date': '2026-10-10', 'owned_paths': ['scripts/tier1_syllable_cyclic_autokey.py', 'results/tier1_syllable_cyclic_autokey_20261010/**'],
              'exact_read_allowlist': ['root AGENTS.md, notes/SOLVE_GOAL.md, notes/IDEAS.md, data/research-map.json, data/derived/messages.json',
                                      str(PACKET), 'root scripts/tier1_keyword_autokey.py: normalize/alphabet/invert/encrypt/decrypt AST only',
                                      'root exact keyword-autokey INPUTS.json and RESULT.json', str(SOURCE_TABLE), str(SOURCE_NOTE)],
              'context_pins': [receipt(ROOT / relative) for relative in ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json')],
              'keyword_packet': packet_pin, 'source_table': table_pin, 'source_note': receipt(SOURCE_NOTE), 'guarded_keyword_helpers': helper_pin,
              'prior_keyword_receipts': [receipt(ROOT / 'results/tier1_keyword_autokey_20261010' / name) for name in ('INPUTS.json', 'RESULT.json')],
              'source_coverage': {'tokens': table['n_syllables'], 'distinct_units': table['distinct_syllables'], 'top83_tokens': sum(table['top83_counts'].values()),
                                  'fraction': table['coverage_top83'], 'cache_source': table['source'], 'documentation_source': 'Kalevala PG7000', 'unresolved_corpus_conflict': True},
              'method_declared_before_candidate_decoding': METHOD, 'duplicate_check': duplicate, 'synthetic_checks': checks,
              'regenerate': REGENERATE, 'dependencies': 'Python3 standard library; exact pinned static table and original keyword packet only', 'random_seeds': [], 'not_blinded': True}
    write(OUT / 'INPUTS.json', inputs)
    message_path = ROOT / 'data/derived/messages.json'; messages = json.loads(message_path.read_text(encoding='utf-8'))['messages']
    inputs['Eye_receipt'] = receipt(message_path); write(OUT / 'INPUTS.json', inputs)
    assert len(messages) == 9
    records = []; all_counts = Counter(); key_counts = {}; rules = []
    for entry in packet['keys'][:8]:
        counts = Counter({'body_message_cases': 0, 'invalid_bodies': 0, 'capped_bodies': 0, 'enumerated_body_paths': 0, 'header_q0_cases': 0})
        for kind in KINDS:
            sigma = h['alphabet'](entry['normalized'], kind); rank = h['invert'](sigma)
            rule = {'key_id': entry['id'], 'literal': entry['literal'], 'label_order': kind, 'messages': []}
            for name, message in messages.items():
                cipher = message['values']; qs = actions(cipher, rank); assert qs == h['decrypt'](cipher, rank, 0, 1)
                header, body = qs[:16], qs[16:]
                header_invalid = [i for i, q in enumerate(header) if q == 0]
                body_invalid = [i for i, q in enumerate(body) if q == 0]
                full_paths = path_count(qs); header_paths = path_count(header); body_paths = path_count(body)
                rec = {'key_id': entry['id'], 'literal': entry['literal'], 'label_order': kind, 'message': name,
                       'header_q': header, 'body_q': body, 'header_invalid_q0_indices': header_invalid,
                       'body_invalid_q0_indices': body_invalid, 'header_increment1_choices': header.count(1),
                       'header_path_multiplicity': header_paths, 'body_distinct_unit_paths': body_paths, 'full_unit_paths_if_header_supported': full_paths,
                       'header_not_parsed_as_plaintext': True, 'observed_body_previous_rank': rank[cipher[15]], 'full_plaintext_reencryption_claim': False,
                       'status': 'INVALID: body q0' if body_invalid else ('UNCLEAR: >128 distinct body paths' if body_paths > CAP else 'ENUMERATED: all distinct body paths'),
                       'body_paths': []}
                counts['body_message_cases'] += 1; counts['invalid_bodies'] += bool(body_invalid); counts['header_q0_cases'] += bool(header_invalid)
                counts['capped_bodies'] += body_paths > CAP
                if 0 < body_paths <= CAP:
                    paths = inverse(body); assert len(paths) == body_paths
                    for index, path in enumerate(paths):
                        exact = encode(path, sigma, rank[cipher[15]]) == cipher[16:]; assert exact
                        rec['body_paths'].append({'path_id': index, 'units': path, 'text_no_word_boundaries': ''.join(units[p] for p in path),
                                                  'units_separated_not_word_boundaries': '|'.join(units[p] for p in path), 'exact_body_numeric_reencryption': exact})
                    counts['enumerated_body_paths'] += len(paths)
                records.append(rec)
                rule['messages'].append({key: value for key, value in rec.items() if key != 'body_paths'})
            rules.append(rule)
        key_counts[entry['id']] = dict(counts); all_counts.update(counts)
    transcript_path = generated / 'TRANSCRIPTS.json'; write(transcript_path, {'method': METHOD, 'message_readouts': records})
    result = {'date': '2026-10-10', 'tier': 1, 'status': 'UNCLEAR: awaiting all uncapped path inspection', 'method': METHOD,
              'counts': dict(all_counts), 'key_counts': key_counts, 'rules': rules, 'source_coverage_unchanged': inputs['source_coverage'],
              'synthetic_checks': checks, 'original_execution_script': receipt(Path(__file__)),
              'artifacts': [dict(receipt(path), regenerate=REGENERATE) for path in (table_copy, transcript_path)],
              'nulls': 0, 'p_value': None, 'regenerate': REGENERATE, 'elapsed_seconds': time.monotonic() - began,
              'explicit_information_loss': 'p0 ta and p1 ja encode identically; no unique83-unit decryption claim.'}
    write(OUT / 'RESULT.json', result); (OUT / 'KEY_TRIAL_ROWS.md').write_text(rows(packet, result), encoding='utf-8', newline='\n')
    print(json.dumps({'counts': dict(all_counts), 'elapsed_seconds': result['elapsed_seconds']}), flush=True)


def finalize(keys_path):
    result = json.loads((OUT / 'RESULT.json').read_text(encoding='utf-8')); packet = json.loads(keys_path.read_text(encoding='utf-8'))
    assert receipt(keys_path)['sha256'] == PACKET_SHA
    path = OUT / 'generated/TRANSCRIPTS.json'; manifest = next(item for item in result['artifacts'] if Path(item['path']).name == 'TRANSCRIPTS.json')
    assert receipt(path)['sha256'] == manifest['sha256']
    result['manual_inspection'] = {'assessment': 'Every enumerated distinct body path in every uncapped message was read as exact concatenated source units; no substantive coherent Finnish. Isolated common syllables/words were not treated as plaintext. No branch was selected or word boundary fitted.',
                                   'distinct_body_paths_read': result['counts']['enumerated_body_paths'], 'capped_messages_unread': result['counts']['capped_bodies'],
                                   'header_multiplicities_not_duplicate_inspections': True, 'body_only_numeric_reencryption_not_full_header_plaintext': True,
                                   'transcript_sha256': manifest['sha256'], 'execution_source_sha256': result['original_execution_script']['sha256']}
    result['status'] = 'UNCLEAR: capped inverse paths; no coherent uncapped plaintext' if result['counts']['capped_bodies'] else 'NOTHING: all distinct body alternatives inspected'
    result['numeric_line'] = f"8 literal keys x2 label orders=16 rules/144 body-message cases; {result['counts']['enumerated_body_paths']} distinct body paths inspected/re-encrypted; {result['counts']['capped_bodies']} capped, {result['counts']['invalid_bodies']} body-q0 invalid, {result['counts']['header_q0_cases']} header-q0 cases; no coherent Finnish."
    write(OUT / 'RESULT.json', result); (OUT / 'KEY_TRIAL_ROWS.md').write_text(rows(packet, result), encoding='utf-8', newline='\n')
    print(result['numeric_line'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--run', action='store_true'); parser.add_argument('--finalize-inspection', action='store_true')
    parser.add_argument('--keys', type=Path, default=PACKET); parser.add_argument('--table', type=Path, default=SOURCE_TABLE)
    args = parser.parse_args(); assert args.run != args.finalize_inspection
    if args.run:
        run(args.keys, args.table)
    else:
        finalize(args.keys)
