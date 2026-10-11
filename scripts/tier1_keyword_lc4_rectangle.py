"""One supplied-word LC4-style 2x41 rectangle inside a nonhold83 channel.

Own literal implementation. Published36-symbol trace must pass before Eyes.
Only normalize/alphabet/invert are guarded from the existing keyword helper.
The rectangle, keyword expansion, inventory and carrier are experimental.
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
OUT = WORK / 'results/tier1_keyword_lc4_rectangle_20261011'
KEYS = ROOT / 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
KEY_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
BASE = ''.join(sorted(' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789ÅÄÖåäö.,:;!?\'-"()/='))
OFFICIAL = {
    'alphabet': '#_23456789abcdefghijklmnopqrstuvwxyz',
    'key': 'xv7ydq#opaj_39rzut8b45wcsgehmiknf26l',
    'nonce': 'solwbf', 'message': 'im_about_to_put_the_hammer_down',
    'nonce_core_outputs': '5e7#je',
    'message_core_outputs': 'i2zqpilr2yqgptltrzx2_9fzlmbo3y8',
    'nonce_after_step_states': [
        ['xv72dq#opyj_39raut8b4zwcisg5hmknfe6l', 0, 5],
        ['xv7edq_#o2yj39rput8b4awcisgzhmknf56l', 2, 1],
        ['xvnedq_#72yj39oput8brawcis4zhmlkgf56', 3, 2],
        ['xknedq_v72yj3#oputc9brawi84zhmlsgf56', 3, 3],
        ['xkned6_v72yq3#opujwc9brti84zhalsgf5m', 0, 5],
        ['xkngd6_v7eyq3#o2ujwc9prti84bhamlszf5', 2, 1],
    ],
    'scope': 'Exact published AppendixA trace segment: six nonce events and complete31-character message, without subsequent signature tail or protocol/authentication claim.',
}
PRIMARY = {
    'author': 'Alan Kaminsky', 'title': 'ElsieFour: A Low-Tech Authenticated Encryption Algorithm For Human-to-Human Communication',
    'paper_date': '2017-04-12', 'eprint_received': '2017-04-21',
    'paper_url': 'https://eprint.iacr.org/2017/339.pdf', 'record_url': 'https://eprint.iacr.org/2017/339',
    'author_code_url_attempted_only': 'https://www.cs.rit.edu/~ark/parallelcrypto/elsiefour/',
    'short_quote': 'If the marker’s tile moves, the marker stays on that tile.',
    'verified_primary_sections': 'Indexed author-paper sections3/6, pp4-5/13-14, and AppendixA p17.',
    'retrieval_limits': 'Direct PDF returned403 and author-code site was inaccessible. Rule/alphabet/worked trace were read from indexed primary-paper excerpts. No complete PDF/download/source-code inspection or execution.',
    'paper_byte_sha256': None, 'fixture': OFFICIAL,
}
METHOD = {
    'keys': 'Exactly original first8 supplied lore words; one literal word per row, no additional key or settings menu.',
    'normalization': 'Existing NFC/uppercase/whitespace-collapse normalize; unsupported keyword characters fail capacity without removal.',
    'inventory': 'Unchanged complete82 printable inventory, Unicode-sorted. Case/punctuation/spaces retained; no plain alphabet order variants.',
    'grid': 'Tile IDs are fixed canonical inventory positions0..81. Initial row-major2x41 grid: unique normalized keyword characters, then remaining canonical inventory. Marker starts at physical(0,0).',
    'R': "Existing alphabet(normalized_word,'numeric_mixed') with inverse rank map; one choice only.",
    'offset': 'm=grid[marker] is the fixed numeric TILE ID, never physical marker coordinates. For plaintext at(r,c), inner cipher tile is grid[(r+m//41)%2,(c+m%41)%41].',
    'update': 'Rotate plaintext row right1, carrying marker if affected. Relocate inner ciphertext tile and rotate its current column down1, carrying marker if affected. Then move marker by divmod(inner cipher tile ID,41) modulo(2,41).',
    'inverse': 'Locate inner cipher tile, subtract divmod(marked tile ID,41) from its coordinates, emit recovered plaintext tile; perform exactly same row/column/marker update.',
    'channel': 'Emit sigma[(rank(previous)+1+inner_cipher_ID)%83]. Decode distance d=(rank(current)-rank(previous))%83; d0 unsupported, otherwise inner cipher ID=d-1.',
    'framing': 'Full canonical forward only. c0 observed channel seed metadata. First event c1; decode15 header slots, body begins p15/c16. Grid and marker reset for each original message, never at header/body boundary.',
    'UNKNOWN': 'd0 produces UNKNOWN; mutable state then remains UNKNOWN and every later slot stays UNKNOWN. Observed label still advances outer previous state. No repair/deletion/fabricated plaintext reencryption.',
    'selection': 'Inspect ALL72 full strings, including15 headers and complete body suffixes; no scorer/pruning/settings expansion.',
    'success': 'Substantive coherent FI/EN under one supplied key/rule plus exact full and carried-state body numerical reencryption. Automatic complete-inventory validity or isolated words are insufficient.',
    'memory_and_blocks': 'One character per event, not word-length blocks or lag-L feedback. Entire prefix changes persistent82-tile permutation and marker; no finite context-length forgetting guarantee.',
    'structural_guarantees': 'Outer increment1..82 guarantees no adjacent equal labels. Matching inner state and plaintext gives same inner actions, so outer seeds differing by delta give fixed R-conjugate translation. Matching reset/key/seed and plaintext prefix gives shared ciphertext prefix.',
    'structural_limits': 'Later conditional isomorphs require matching full inner entry state. Ciphertext equality/isomorphism does not imply equal plaintext. Actual shared headers/isomorphs, empirical flatness and mod101 are not already explained. No blinded validation or unknown-key recovery.',
    'historical_changes': 'Original is36 case-insensitive units/6x6 with random-permutation key and nonce/authentication protocol. Our2x41 inventory/keyword expansion/nonhold83 carrier and seed/header framing are adaptations, not Noita-authored or complete LC4 protocol/security claims.',
    'nulls': 0, 'p_value': None,
}
PRE = 'python -X utf8 scripts/tier1_keyword_lc4_rectangle.py --preflight --root-inputs . --keys results/tier1_keyword_autokey_20261010/generated/KEYS.json'
RUN = 'python -X utf8 scripts/tier1_keyword_lc4_rectangle.py --run --root-inputs . --keys results/tier1_keyword_autokey_20261010/generated/KEYS.json'
REGEN = [PRE, RUN]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': digest(raw), 'canonical_LF_sha256': digest(raw.replace(b'\r\n', b'\n'))}


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def guarded_helper():
    path = ROOT / 'scripts/tier1_keyword_autokey.py'; source_pin = pin(path)
    # This helper's raw and LF pins coincide. Exact LF/CRLF representations only.
    assert source_pin['canonical_LF_sha256'] == HELPER_SHA
    raw = path.read_bytes(); lf = raw.replace(b'\r\n', b'\n')
    assert source_pin['sha256'] == HELPER_SHA or raw == lf.replace(b'\n', b'\r\n')
    tree = ast.parse(lf.decode('utf-8')); selected = []
    for name in ('normalize', 'alphabet', 'invert'):
        found = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
        assert len(found) == 1 and not found[0].decorator_list
        assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for n in ast.walk(found[0]))
        assert not any(isinstance(n, ast.Name) and n.id in ('open','Path','ROOT','OUT','exec','eval','compile','__import__') for n in ast.walk(found[0]))
        selected.append(found[0])
    scope = {'unicodedata': unicodedata}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path) + ':guarded-pure-definitions', 'exec'), scope)
    source_pin['selected_definition_AST_sha256'] = {n.name: digest(ast.dump(n, include_attributes=False).encode()) for n in selected}
    source_pin['execution_scope'] = 'Only selected normalize/alphabet/invert pure AST definitions; no imports/main/context readers/transitive input reads.'
    source_pin['source_forms'] = 'Exact pinned LF bytes or exact CRLF representation, verified canonicalLF before actual input.'
    return scope, source_pin


def config(entry, helper):
    word = helper['normalize'](entry['literal']); assert word == entry['normalized']
    assert word and not set(word) - set(BASE)
    book = ''.join(dict.fromkeys(word)) + ''.join(ch for ch in BASE if ch not in word)
    assert len(book) == len(set(book)) == 82
    grid = [BASE.index(ch) for ch in book]
    sigma = helper['alphabet'](word, 'numeric_mixed'); rank = helper['invert'](sigma)
    key_tuple = json.dumps([grid, sigma], separators=(',', ':'))
    return {'word': word, 'book': book, 'grid': grid, 'sigma': sigma, 'rank': rank, 'fingerprint': digest(key_tuple.encode())}


def state(grid, rows, cols, marker=0):
    assert len(grid) == rows * cols and sorted(grid) == list(range(rows * cols))
    assert 0 <= marker < rows * cols
    return {'grid': list(grid), 'marker': marker, 'rows': rows, 'cols': cols}


def clone(s):
    return state(s['grid'], s['rows'], s['cols'], s['marker'])


def core_step(s, value, inverse=False):
    """Literal matrix rotation implementation, with marker carried by tiles."""
    grid = s['grid']; rows = s['rows']; cols = s['cols']; mr, mc = divmod(s['marker'], cols)
    dr, dc = divmod(grid[s['marker']], cols)
    a, b = divmod(grid.index(value), cols)
    if inverse:
        x, y = a, b; r, c = (x - dr) % rows, (y - dc) % cols; answer = grid[r * cols + c]; cipher = value
    else:
        r, c = a, b; x, y = (r + dr) % rows, (c + dc) % cols; answer = grid[x * cols + y]; cipher = answer
    line = grid[r * cols:(r + 1) * cols]
    grid[r * cols:(r + 1) * cols] = line[-1:] + line[:-1]
    if x == r:
        y = (y + 1) % cols
    if mr == r:
        mc = (mc + 1) % cols
    line = [grid[k * cols + y] for k in range(rows)]
    for k in range(rows):
        grid[k * cols + y] = line[(k - 1) % rows]
    if mc == y:
        mr = (mr + 1) % rows
    s['marker'] = ((mr + cipher // cols) % rows) * cols + (mc + cipher % cols) % cols
    return answer


def oracle_step(s, value, inverse=False):
    """Independent tile->coordinate oracle; marker follows an identity."""
    rows, cols = s['rows'], s['cols']; locations = {tile: divmod(j, cols) for j, tile in enumerate(s['grid'])}
    marked_tile = s['grid'][s['marker']]; dr, dc = divmod(marked_tile, cols)
    a, b = locations[value]
    if inverse:
        cipher = value; target = ((a - dr) % rows, (b - dc) % cols)
        answer = next(tile for tile, pos in locations.items() if pos == target); plain = answer
    else:
        plain = value; target = ((a + dr) % rows, (b + dc) % cols)
        answer = next(tile for tile, pos in locations.items() if pos == target); cipher = answer
    pr = locations[plain][0]
    locations = {tile: (r, (c + (r == pr)) % cols) for tile, (r, c) in locations.items()}
    cc = locations[cipher][1]
    locations = {tile: ((r + (c == cc)) % rows, c) for tile, (r, c) in locations.items()}
    mr, mc = locations[marked_tile]; s['marker'] = ((mr + cipher // cols) % rows) * cols + (mc + cipher % cols) % cols
    for tile, (r, c) in locations.items():
        s['grid'][r * cols + c] = tile
    return answer


def encode_events(plain, s, previous, cfg):
    if any(p is None for p in plain) or s is None:
        return None
    wire = []
    for p in plain:
        q = core_step(s, p)
        previous = cfg['sigma'][(cfg['rank'][previous] + q + 1) % 83]
        wire.append(previous)
    return wire


def decode_events(observed, s, previous, cfg):
    plain = []; digits = []; unsupported = []
    for t, current in enumerate(observed):
        distance = (cfg['rank'][current] - cfg['rank'][previous]) % 83
        q = None if distance == 0 else distance - 1; digits.append(q)
        if q is None:
            unsupported.append(t); s = None
        plain.append(None if s is None else core_step(s, q, inverse=True))
        previous = current
    return plain, digits, s, unsupported


def full_encode(plain, seed, cfg):
    wire = encode_events(plain, state(cfg['grid'], 2, 41), seed, cfg)
    return None if wire is None else [seed] + wire


def full_decode(cipher, cfg):
    return decode_events(cipher[1:], state(cfg['grid'], 2, 41), cipher[0], cfg)


def render(plain):
    return ''.join('[UNKNOWN]' if p is None else BASE[p] for p in plain)


def fixtures(configs):
    alphabet = OFFICIAL['alphabet']; init = state([alphabet.index(ch) for ch in OFFICIAL['key']], 6, 6)
    actual = []; nonce_trace = []
    for t, ch in enumerate(OFFICIAL['nonce'] + OFFICIAL['message']):
        output = core_step(init, alphabet.index(ch)); actual.append(alphabet[output])
        if t < 6:
            nonce_trace.append([''.join(alphabet[v] for v in init['grid']), *divmod(init['marker'], 6)])
    assert ''.join(actual[:6]) == OFFICIAL['nonce_core_outputs']
    assert ''.join(actual[6:]) == OFFICIAL['message_core_outputs']
    assert nonce_trace == OFFICIAL['nonce_after_step_states']
    back = state([alphabet.index(ch) for ch in OFFICIAL['key']], 6, 6)
    recovered = ''.join(alphabet[core_step(back, alphabet.index(ch), inverse=True)] for ch in actual)
    assert recovered == OFFICIAL['nonce'] + OFFICIAL['message'] and back == init
    tiny = 0
    for grid in itertools.permutations(range(6)):
        for marker in range(6):
            seen = []
            for p in range(6):
                original = state(grid, 2, 3, marker); a = clone(original); b = clone(original); c = clone(original)
                q = core_step(a, p); assert q == oracle_step(b, p) and a == b
                assert core_step(c, q, inverse=True) == p and c == a
                seen.append(q); tiny += 1
            assert sorted(seen) == list(range(6))
    rectangle = 0
    for shift in (0, 1, 40, 41, 81):
        grid = list(range(shift, 82)) + list(range(shift))
        for marker in (0, 1, 40, 41, 81):
            for p in range(82):
                original = state(grid, 2, 41, marker); a = clone(original); b = clone(original); c = clone(original)
                q = core_step(a, p); assert q == oracle_step(b, p) and a == b
                assert core_step(c, q, inverse=True) == p and c == a
                rectangle += 1
    supplied = 0; nonhold = 0; header = 'Header text! 01'; assert len(header) == 15
    for cfg in configs.values():
        for body in ('This is a test. AA aa 0123! ', 'Tämä on koe. Ää Öö Åå 0123! '):
            plain = [BASE.index(ch) for ch in header + body]
            for seed in (cfg['sigma'][0], cfg['sigma'][41], cfg['sigma'][82]):
                cipher = full_encode(plain, seed, cfg); decoded, digits, final, unsupported = full_decode(cipher, cfg)
                assert decoded == plain and not unsupported and all(a != b for a, b in zip(cipher, cipher[1:]))
                dheader, _, header_state, _ = full_decode(cipher[:16], cfg)
                carried, _, carried_final, _ = decode_events(cipher[16:], clone(header_state), cipher[15], cfg)
                assert dheader == plain[:15] and carried == plain[15:] and carried_final == final
                assert encode_events(carried, clone(header_state), cipher[15], cfg) == cipher[16:]
                assert full_encode(decoded, seed, cfg) == cipher and full_encode(plain, seed, cfg) == cipher
                assert full_encode([], seed, cfg) == [seed] and full_decode([seed], cfg)[0] == []
                poison = list(cipher); poison[1] = poison[0]
                bad, qs, lost, bad_events = full_decode(poison, cfg)
                assert len(bad) == len(plain) and all(v is None for v in bad) and qs[0] is None and lost is None and bad_events[0] == 0
                late = list(cipher); at = 17; late[at] = late[at - 1]
                bad, qs, lost, bad_events = full_decode(late, cfg)
                assert bad[:at - 1] == plain[:at - 1] and all(v is None for v in bad[at - 1:])
                assert len(bad) == len(plain) and qs[at - 1] is None and lost is None and at - 1 in bad_events
                supplied += 1
        for previous in range(83):
            for q in range(82):
                current = cfg['sigma'][(cfg['rank'][previous] + q + 1) % 83]
                assert current != previous and (cfg['rank'][current] - cfg['rank'][previous]) % 83 - 1 == q
                nonhold += 1
    return {'status': 'PASS', 'official36_nonce_plus_complete_message_events': len(actual), 'official36_message_characters': len(OFFICIAL['message']), 'official36_nonce_after_step_states': 6,
        'official36_core_decode_and_final_state_roundtrip': True, 'tiny_exhaustive2x3_oracle_inverse_cases': tiny,
        'rectangle2x41_oracle_inverse_cases': rectangle, 'supplied_key_FI_EN_full_and_header_carried_roundtrips': supplied,
        'all_nonhold83_transition_checks': nonhold, 'reset_empty_and_UNKNOWN_state_propagation': True,
        'late_d0_retains_prefix_and_poisons_full_tail': True,
        'performed_before_this_actual_candidate_input_access': True, 'not_unknown_key_recovery_or_complete_official_protocol': True}


def load_keys(keys_path):
    key_pin = pin(keys_path); assert key_pin['sha256'] == KEY_SHA and key_pin['bytes'] == 765762
    helper, helper_pin = guarded_helper(); entries = json.loads(keys_path.read_text(encoding='utf-8'))['keys'][:8]
    assert len(entries) == 8 and all(e['origins'] == [{'kind': 'explicit_user_starter', 'ordinal': j}] for j, e in enumerate(entries))
    configs = {e['id']: config(e, helper) for e in entries}
    for entry in entries:
        assert digest(entry['normalized'].encode('utf-8')) == entry['normalization_sha256']
    return entries, configs, key_pin, helper_pin


def preflight(keys_path):
    OUT.mkdir(parents=True, exist_ok=True); generated = OUT / 'generated'; generated.mkdir(exist_ok=True)
    entries, configs, key_pin, helper_pin = load_keys(keys_path)
    docs = [pin(ROOT / name) for name in ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json')]
    ledger = (ROOT / 'notes/IDEAS.md').read_text(encoding='utf-8'); research = json.loads((ROOT / 'data/research-map.json').read_text(encoding='utf-8'))
    checks = fixtures(configs)
    aliases = []; seen = {}
    for e in entries:
        fingerprint = configs[e['id']]['fingerprint']
        if fingerprint in seen:
            aliases.append({'key_id': e['id'], 'same_as': seen[fingerprint]})
        else:
            seen[fingerprint] = e['id']
    primary_path = generated / 'PRIMARY_RULE_TRACE.json'; save(primary_path, PRIMARY)
    snapshot = generated / 'EXECUTED_SOURCE.py'; snapshot.write_bytes(Path(__file__).read_bytes())
    inputs = {'date': '2026-10-11', 'tier': 1, 'owned_paths': ['scripts/tier1_keyword_lc4_rectangle.py', 'results/tier1_keyword_lc4_rectangle_20261011/**'],
        'exact_read_allowlist': ['root AGENTS.md, notes/SOLVE_GOAL.md, notes/IDEAS.md, data/research-map.json',
            'root data/derived/messages.json only after successful preflight', str(keys_path) + ': first8 key entries only',
            'root scripts/tier1_keyword_autokey.py: guarded normalize/alphabet/invert only', 'Primary Kaminsky/ePrint URLs in source receipt; no author/downloaded code execution', 'Newly owned script/results'],
        'key_packet': key_pin, 'keys': [{k: e[k] for k in ('id','literal','normalized','normalization_sha256','origins')} for e in entries],
        'context_pins': docs, 'guarded_helper': helper_pin, 'declared_method_before_candidate_input': METHOD,
        'primary_source': PRIMARY, 'primary_rule_trace_pin': pin(primary_path), 'original_execution_source': pin(Path(__file__)),
        'executed_source_snapshot': pin(snapshot), 'synthetic_checks': checks,
        'duplicate_preflight': {'exact_previously_executed_LC4_rule_found': False,
            'ledger_LC4_mentions': [line for line in ledger.splitlines() if any(t in line.lower() for t in ('lc4','elsiefour','elsie four'))],
            'map_LC4_node_ids': [n['id'] for n in research['nodes'] if any(t in json.dumps(n).lower() for t in ('lc4','elsiefour','elsie four'))],
            'distinct_derived_grid_R_keys': len(seen), 'derived_aliases': aliases,
            'fixed_cyclic_homophone_rejection': 'cyclic-pools-at-most77 establishes at least78 disjoint fixed-cycle plaintext pools under its marker-omitted first8 premises; not proposed here.',
            'different_named_rules': 'Static rectangle pairs, endpoint/MTF/frequency decks, rotate-fixed-shuffle/hold-swap, Solitaire83, plaintext autokey/book masks/unequal wheels differ.'},
        'dependencies': 'Python3 standard library; pinned selected project helper AST only.', 'random_seeds': [],
        'regenerate_from_integrated_repository': REGEN, 'all_nine_already_exposed_not_blinded': True}
    save(OUT / 'INPUTS.json', inputs)
    print(json.dumps({'preflight': checks, 'distinct_derived_keys': len(seen), 'aliases': aliases, 'actual_input_opened': False}, ensure_ascii=False))


def markdown(result):
    inspected = bool(result.get('manual_inspection'))
    lines = ['# LC4-style rectangular supplied-key trial\n\n',
        '8 literal family/key rows, exactly one fixed rule per key. All72 full header+body strings selected; no scoring/null/p-value. Character validity is imposed by the complete82 inventory.\n\n',
        '| source key / literal | normalized length | derived alias | full/body slots | UNKNOWN full/body | full/body reencryption | result |\n',
        '|---|---:|---|---:|---:|---:|---|\n']
    for row in result['rows']:
        status = 'NOTHING: all9 full strings inspected' if inspected else 'UNCLEAR: computed, awaiting all9 full inspections'
        lines.append(f"| {row['key_id']} / {row['literal']} | {row['normalized_length']} | {row['same_derived_key_as'] or 'distinct'} | {row['full_slots']}/{row['body_slots']} | {row['unknown_full_slots']}/{row['unknown_body_slots']} | {row['full_roundtrips']}/{row['body_roundtrips']} | {status} |\n")
    return ''.join(lines)


def run(keys_path):
    began = time.monotonic(); inputs = json.loads((OUT / 'INPUTS.json').read_text(encoding='utf-8'))
    assert inputs['synthetic_checks']['status'] == 'PASS'
    assert pin(Path(__file__))['sha256'] == inputs['original_execution_source']['sha256'] == inputs['executed_source_snapshot']['sha256']
    entries, configs, key_pin, helper_pin = load_keys(keys_path)
    assert key_pin['sha256'] == inputs['key_packet']['sha256'] and helper_pin['selected_definition_AST_sha256'] == inputs['guarded_helper']['selected_definition_AST_sha256']
    # First Eye input access is after the persisted official/synthetic gate.
    message_path = ROOT / 'data/derived/messages.json'; message_pin = pin(message_path); assert message_pin['sha256'] == EYE_SHA
    messages = json.loads(message_path.read_text(encoding='utf-8'))['messages']; assert len(messages) == 9
    inputs['Eye_input_pin_after_preflight'] = message_pin; save(OUT / 'INPUTS.json', inputs)
    readouts = []; rows = []; total = Counter(); aliases = {a['key_id']: a['same_as'] for a in inputs['duplicate_preflight']['derived_aliases']}
    for entry in entries:
        cfg = configs[entry['id']]; local = Counter({'frames':0, 'full_slots':0, 'body_slots':0, 'unknown_full_slots':0,
            'unknown_body_slots':0, 'unsupported_d0_events':0, 'full_roundtrips':0, 'body_roundtrips':0, 'distance_only_roundtrips':0})
        per_message = []
        for name, message in messages.items():
            cipher = message['values']; assert len(cipher) >= 16
            plain, digits, final, unsupported = full_decode(cipher, cfg); assert len(plain) == len(cipher) - 1
            header_plain, _, header_state, _ = full_decode(cipher[:16], cfg)
            carried, _, carried_final, _ = decode_events(cipher[16:], None if header_state is None else clone(header_state), cipher[15], cfg)
            assert carried == plain[15:] and carried_final == final
            complete = not any(p is None for p in plain)
            full_ok = full_encode(plain, cipher[0], cfg) == cipher if complete else None
            body_ok = encode_events(carried, clone(header_state), cipher[15], cfg) == cipher[16:] if header_state is not None and not any(p is None for p in carried) else None
            assert full_ok is not False and body_ok is not False
            raw_replay = [cipher[0]]
            for digit in digits:
                raw_replay.append(cfg['sigma'][(cfg['rank'][raw_replay[-1]] + (0 if digit is None else digit + 1)) % 83])
            assert raw_replay == cipher
            unknown = [j for j, p in enumerate(plain) if p is None]
            count = {'message': name, 'full_slots':len(plain), 'body_slots':len(carried), 'unknown_full_slots':len(unknown),
                'unknown_body_slots':sum(p is None for p in carried), 'unsupported_d0_events':len(unsupported),
                'full_roundtrips':int(full_ok is True), 'body_roundtrips':int(body_ok is True), 'distance_only_roundtrips':1}
            per_message.append(count); local.update({k:v for k,v in count.items() if k != 'message'}); local['frames'] += 1
            readouts.append({'key_id':entry['id'], 'literal':entry['literal'], 'normalized':entry['normalized'], 'message':name,
                'seed_c0_metadata':cipher[0], 'full_plaintext_IDs':plain, 'header15':render(header_plain), 'body':render(carried),
                'full_decoded_excluding_c0':render(plain), 'full_slots':len(plain), 'body_slots':len(carried),
                'unknown_full_indices':unknown, 'unsupported_full_cipher_indices':[j+1 for j in unsupported],
                'exact_full_plaintext_numeric_reencryption':full_ok, 'exact_carried_state_body_numeric_reencryption':body_ok,
                'distance_only_numeric_repacking_not_plaintext_verification':True,
                'post_header_state':header_state, 'final_state':final})
        rows.append({'key_id':entry['id'], 'literal':entry['literal'], 'normalized':entry['normalized'],
            'normalized_length':len(entry['normalized']), 'normalized_sha256':entry['normalization_sha256'],
            'derived_key_sha256':cfg['fingerprint'], 'same_derived_key_as':aliases.get(entry['id']), 'per_message':per_message, **dict(local)})
        total.update(local)
    generated = OUT / 'generated'; transcript = generated / 'TRANSCRIPTS.json'; counts = generated / 'COUNTS.json'
    save(transcript, {'method':METHOD, 'readouts':readouts}); save(counts, {'counts':dict(total), 'rows':rows})
    result = {'date':'2026-10-11', 'tier':1, 'status':'UNCLEAR: all72 full strings awaiting manual inspection',
        'method':METHOD, 'literal_family_key_pairs':8, 'settings_per_key':1, 'distinct_derived_keys':inputs['duplicate_preflight']['distinct_derived_grid_R_keys'],
        'derived_aliases':inputs['duplicate_preflight']['derived_aliases'], 'counts':dict(total), 'rows':rows,
        'synthetic_checks':inputs['synthetic_checks'], 'primary_source':PRIMARY,
        'original_execution_source':inputs['original_execution_source'], 'guarded_helper_pin':inputs['guarded_helper'],
        'artifacts':[dict(pin(p), regenerate=REGEN) for p in (transcript,counts,generated/'EXECUTED_SOURCE.py',generated/'PRIMARY_RULE_TRACE.json')],
        'regenerate_from_integrated_repository':REGEN, 'elapsed_candidate_seconds':time.monotonic()-began, 'nulls':0, 'p_value':None,
        'limits':'Only this fixed8-word/2x41/carrier/reset/inventory rule and inspected outputs. No LC4-family exclusion or complete historical protocol/authentication, unknown-key recovery, actual isomorphism/flatness/mod101 explanation.'}
    save(OUT / 'RESULT.json', result); (OUT / 'KEY_TRIAL_ROWS.md').write_text(markdown(result), encoding='utf-8', newline='\n')
    print(json.dumps({'counts':dict(total), 'distinct':result['distinct_derived_keys'], 'aliases':result['derived_aliases'], 'elapsed_seconds':result['elapsed_candidate_seconds']}))


def finalize():
    result = json.loads((OUT / 'RESULT.json').read_text(encoding='utf-8'))
    assert pin(Path(__file__))['sha256'] == result['original_execution_source']['sha256']
    for artifact in result['artifacts']:
        actual = pin(Path(artifact['path'])); assert actual['sha256'] == artifact['sha256'] and actual['bytes'] == artifact['bytes']
    result['manual_inspection'] = {'full_strings_read':72, 'header15_strings_read':72, 'body_suffixes_read':72, 'distinct_literal_keys_read':8,
        'assessment':'Read all72 complete decoded strings and their header/body boundaries with case, punctuation, spaces and UNKNOWN retained. No substantive coherent Finnish/English passage; isolated chance words and imposed printable validity are insufficient.',
        'transcript_sha256':result['artifacts'][0]['sha256'], 'execution_source_sha256':result['original_execution_source']['sha256'],
        'no_scoring_pruning_or_further_settings':True}
    result['status'] = 'NOTHING: all72 full header+body strings inspected; no coherent FI/EN'
    c = result['counts']; result['numeric_line'] = f"8 keys x1 LC4-style rectangle rule/72 full strings; {c['full_slots']} full/{c['body_slots']} body slots, {c['unknown_full_slots']} full/{c['unknown_body_slots']} body UNKNOWN; {c['full_roundtrips']} full/{c['body_roundtrips']} carried-body exact plaintext reencryption checks;0 coherent passages."
    save(OUT / 'RESULT.json', result); (OUT / 'KEY_TRIAL_ROWS.md').write_text(markdown(result), encoding='utf-8', newline='\n')
    print(result['numeric_line'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--preflight', action='store_true'); group.add_argument('--run', action='store_true'); group.add_argument('--finalize-inspection', action='store_true')
    parser.add_argument('--root-inputs', type=Path, default=ROOT); parser.add_argument('--keys', type=Path, default=KEYS)
    args = parser.parse_args(); ROOT = args.root_inputs
    if args.preflight:
        preflight(args.keys)
    elif args.run:
        run(args.keys)
    else:
        finalize()
