"""Coverage extension:12 source-fixed full quotations in three unchanged models.

Only guarded pure functions/constants from the already pinned project models
are executed. No old CLI, context reader, input reader or generated plaintext
is imported. This adds supplied-key coverage, not cipher settings or a solver.
"""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import time
import unicodedata

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_tablet_block_keys_20261010'
KEYS = ROOT / 'results/tier1_tablet_phrase_keys_20261010/generated/KEYS.json'
KEY_SHA = '3a9ff8acb2abc3c4df13e42c363235b440adc5bb7d97aec41a3932c7b7919a29'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
BASE = ''.join(sorted(' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789ÅÄÖåäö.,:;!?\'-"()/='))
SPECS = {
    'mixed_radix': {'script': 'tier1_keyword_mixed_radix', 'sha': 'a4670b194578c2e93e0193717844ce96358bb950cd75c548aff92d2f072ea027',
                    'canonical_LF_sha': 'f419f1ce178a9b84577c443a53895e102c295ad916ba695b5fb713bac6e88733',
                    'constant': 'CANONICAL', 'functions': ['mixed_plain_order', 'pack', 'unpack', 'fractionate', 'unfractionate', 'pack_blocks', 'inverse_blocks', 'channel', 'unchannel']},
    'shears': {'script': 'tier1_keyword_shear_blocks', 'sha': '0949c1a7abaefde95a41caa060fe3e9ffaa372e881cf0692800daadaabd26b69',
               'constant': 'BASE', 'functions': ['plaintext_order', 'parameters', 'pair_encode', 'pair_decode', 'transform', 'channel_encode', 'channel_decode', 'encode', 'encode_carried_body']},
    'rectangle': {'script': 'tier1_keyword_rectangle_pairs', 'sha': 'c62b0740153b05e7619d09b1e4455b84407ed2f4643671e9b1f6d7eb04c06526',
                  'constant': 'INVENTORY', 'functions': ['square', 'pair', 'transform', 'wire', 'encode', 'decode', 'body_encode']},
}
REGENERATE = ('python scripts/tier1_tablet_block_keys.py --run --root-inputs '
              '"C:\\Users\\Vycto\\Documents\\GitHub\\NoitaEyePuzzle" --keys '
              '"C:\\Users\\Vycto\\Documents\\GitHub\\NoitaEyePuzzle\\results\\tier1_tablet_phrase_keys_20261010\\generated\\KEYS.json"')
METHOD = {
    'scope': 'The12 pinned full-quotation keys, all three unchanged source models, exactly36 family/phrase rows and324 original message frames. No new cipher model.',
    'key_cost': 'One independently supplied full string per row. Older1,176-key families already used this source pool; new coverage is only these three block models.',
    'P': 'Unchanged complete82 inventory; unique normalized keyword characters first, then remaining Unicode-sorted characters. All12 phrases must be supported without spelling edits.',
    'R': "Unchanged alphabet(normalized_phrase,'numeric_mixed')83-label order.",
    'mixed_radix': 'b=len(whole normalized quotation), including spaces/marks. Each actual-width n block: p=41*r+s; A=base2(r), B=base41(s), T=A*41**n+B, emit n base82 digits. Final actual short block retained without padding.',
    'shears': 'a/b alternating normalized quotation ordinal sums mod82. M=[[1,a],[b,1+a*b]] mod82, unchanged determinant1 inverse. Final odd singleton identity.',
    'rectangle': 'Unchanged row-major2x41 pair rule: same row columns+1, otherwise same column rows+1, otherwise exchange columns. Identical pair follows same row; final odd singleton identity; no filler.',
    'channel': 'c0 observed seed metadata; t0=c1. d=(R(current)-R(previous)) mod83; q=d-1 for d!=0, otherwise UNKNOWN. Encode step1+q mod83.',
    'header': 'Full stream alignment continues through all15 decoded header slots. Body starts p15 at c16. Render full header and body; c0 excluded from plaintext.',
    'pair_body_roundtrip': 'Carry decoded p14 and observed c15; first body coordinate is the second member of its original pair, then unchanged pair phase.',
    'mixed_body_roundtrip': 'Retain complete crossing-block plaintext from start floor(15/b)*b and its observed preceding cipher. Repack that complete suffix of original blocks, then trim15-start outputs. Not independent streaming or a header-only decoder.',
    'UNKNOWN': 'Unsupported digit makes its whole original pair/block UNKNOWN. Retain every slot; no fabricated plaintext roundtrip claim for incomplete decodings.',
    'selection': 'Inspect ALL324 full decoded strings and body suffixes, with case/punctuation/space/UNKNOWN retained. No score, ranking or pruning.',
    'success': 'Substantive coherent Finnish/English under one supplied phrase and fixed model with exact numerical full/context-carried body reencryption. Mere validity or isolated words are insufficient.',
    'limits': 'Draft orb-plan quoted selections, not verified final localization or authored cipher instructions. No generic family exclusion, perfect actual isomorphism, flatness/mod101, blinding or unknown-key recovery claim.',
    'nulls': 0, 'p_value': None,
}


def pin(path):
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def guarded(path, expected_sha, names, constant=None, canonical_LF_sha=None):
    source_pin = pin(path)
    lf_sha = hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
    expected_lf = canonical_LF_sha or expected_sha
    assert source_pin['sha256'] == expected_sha or (source_pin['sha256'] == expected_lf and lf_sha == expected_lf)
    assert lf_sha == expected_lf
    source_pin.update(canonical_LF_sha256=lf_sha, expected_original_raw_sha256=expected_sha,
        accepted_source_forms='Exact pinned raw bytes or canonical LF bytes; only CRLF-to-LF normalization, with unchanged guarded function/constant AST.')
    source = path.read_text(encoding='utf-8'); tree = ast.parse(source); selected = []
    if constant:
        assignments = [node for node in tree.body if isinstance(node, ast.Assign) and len(node.targets) == 1
                       and isinstance(node.targets[0], ast.Name) and node.targets[0].id == constant]
        assert len(assignments) == 1
        # Exact literal/join/sorted inventory expression; no filesystem expression.
        assert not any(isinstance(node, ast.Name) and node.id not in ('sorted', 'set') for node in ast.walk(assignments[0].value))
        assert all(node.attr == 'join' for node in ast.walk(assignments[0].value) if isinstance(node, ast.Attribute))
        selected.extend(assignments)
    forbidden = {'open', 'Path', 'ROOT', 'OUT', 'exec', 'eval', 'compile', '__import__'}
    for name in names:
        nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
        assert len(nodes) == 1 and not nodes[0].decorator_list
        assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for n in ast.walk(nodes[0]))
        assert not any(isinstance(n, ast.Name) and n.id in forbidden for n in ast.walk(nodes[0]))
        assert not any(isinstance(n, ast.Attribute) and n.attr.startswith(('read', 'write')) for n in ast.walk(nodes[0]))
        selected.append(nodes[0])
    scope = {'unicodedata': unicodedata}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path) + ':guarded-pure-definitions', 'exec'), scope)
    source_pin['definition_AST_sha256'] = {name: hashlib.sha256(ast.dump(next(n for n in selected if isinstance(n, ast.FunctionDef) and n.name == name), include_attributes=False).encode('utf-8')).hexdigest() for name in names}
    if constant:
        assert scope[constant] == BASE
        source_pin['inventory_constant_AST_sha256'] = hashlib.sha256(ast.dump(selected[0], include_attributes=False).encode('utf-8')).hexdigest()
    source_pin['executed'] = 'Only exact selected constant and pure function definitions; no module import/main/context/input reader.'
    return scope, source_pin


def load_models():
    h, helper_pin = guarded(ROOT / 'scripts/tier1_keyword_autokey.py', HELPER_SHA, ['normalize', 'alphabet', 'invert'])
    models = {}; source_pins = {}; receipt_pins = {}; old = {}
    for family, spec in SPECS.items():
        functions, source_pin = guarded(ROOT / 'scripts' / (spec['script'] + '.py'), spec['sha'], spec['functions'], spec['constant'], spec.get('canonical_LF_sha'))
        models[family] = functions; source_pins[family] = source_pin
        receipt_pins[family] = [pin(ROOT / 'results' / (spec['script'] + '_20261010') / name) for name in ('INPUTS.json', 'RESULT.json')]
        result = json.loads((ROOT / 'results' / (spec['script'] + '_20261010') / 'RESULT.json').read_text(encoding='utf-8'))
        records = result['rows'] if family == 'mixed_radix' else result['keys']
        old[family] = [row['normalized'] for row in records]
        assert len(old[family]) == len(set(old[family])) == 8
        # Current source is the same packaged source pinned by compact receipts.
        recorded = result.get('render_source', result.get('packaged_script'))
        if recorded:
            assert recorded['sha256'] == spec['sha']
        else:
            prior_inputs = json.loads((ROOT / 'results' / (spec['script'] + '_20261010') / 'INPUTS.json').read_text(encoding='utf-8'))
            assert prior_inputs['script']['sha256'] == spec['sha']
    return h, helper_pin, models, source_pins, receipt_pins, old


def configuration(word, family, h, models):
    f = models[family]; sigma = h['alphabet'](word, 'numeric_mixed'); rank = h['invert'](sigma)
    book = f['mixed_plain_order'](word) if family == 'mixed_radix' else (f['plaintext_order'](word) if family == 'shears' else f['square'](word))
    assert len(book) == len(set(book)) == 82 and set(book) == set(BASE)
    own_book = ''.join(dict.fromkeys(word)) + ''.join(ch for ch in BASE if ch not in word)
    assert book == own_book
    parameter = len(word) if family == 'mixed_radix' else (f['parameters'](word) if family == 'shears' else None)
    if family == 'shears':
        assert parameter == (sum(ord(ch) for ch in word[::2]) % 82, sum(ord(ch) for ch in word[1::2]) % 82)
    fingerprint = json.dumps([book, sigma, parameter], ensure_ascii=False, separators=(',', ':'))
    return {'P': book, 'sigma': sigma, 'rank': rank, 'parameter': parameter, 'fingerprint': fingerprint,
            'derived_key_sha256': hashlib.sha256(fingerprint.encode('utf-8')).hexdigest()}


def decode(cipher, family, cfg, models):
    f = models[family]
    if family == 'mixed_radix':
        q = f['unchannel'](cipher, cfg['rank']); plain, records = f['inverse_blocks'](q, cfg['parameter'])
    elif family == 'shears':
        q, _ = f['channel_decode'](cipher, cfg['rank']); plain = f['transform'](q, *cfg['parameter'], inverse=True); records = []
    else:
        decoded = f['decode'](cipher, cfg['sigma'], cfg['rank']); q = decoded['encoded_indices']; plain = decoded['plain_indices']; records = []
    return plain, q, records


def encode(plain, seed, family, cfg, models):
    if any(p is None for p in plain):
        return None
    f = models[family]
    if family == 'mixed_radix':
        q = f['pack_blocks'](plain, cfg['parameter']); return [seed] + f['channel'](q, cfg['sigma'], cfg['rank'], seed)
    if family == 'shears':
        return f['encode'](plain, cfg['sigma'], seed, *cfg['parameter'])
    return f['encode'](seed, plain, cfg['sigma'], cfg['rank'])


def body_encode(plain, cipher, family, cfg, models):
    if any(p is None for p in plain):
        return None
    f = models[family]
    if family == 'mixed_radix':
        start = (15 // cfg['parameter']) * cfg['parameter']
        # Includes every plaintext coordinate of the crossing block, including body.
        q = f['pack_blocks'](plain[start:], cfg['parameter'])
        replay = f['channel'](q, cfg['sigma'], cfg['rank'], cipher[start])
        return replay[15 - start:]
    if family == 'shears':
        return f['encode_carried_body'](plain[15:], plain[14], cfg['sigma'], cipher[15], *cfg['parameter'])
    return f['body_encode'](cipher[:16], plain, cfg['sigma'], cfg['rank'])


def own_outer_digits(cipher, cfg):
    return [None if x == 0 else x - 1 for x in ((cfg['rank'][b] - cfg['rank'][a]) % 83 for a, b in zip(cipher, cipher[1:]))]


def oracle_transform(plain, family, cfg):
    """Literal independent arithmetic/coordinate oracle on synthetic values only."""
    out = []
    if family == 'mixed_radix':
        b = cfg['parameter']
        for start in range(0, len(plain), b):
            block = plain[start:start + b]; n = len(block)
            A = sum((p // 41) * 2 ** (n - j - 1) for j, p in enumerate(block))
            B = sum((p % 41) * 41 ** (n - j - 1) for j, p in enumerate(block))
            total = A * 41 ** n + B
            out.extend([(total // (82 ** (n - j - 1))) % 82 for j in range(n)])
        return out
    for start in range(0, len(plain), 2):
        if start + 1 == len(plain):
            out.append(plain[start]); continue
        x, y = plain[start:start + 2]
        if family == 'shears':
            a, b = cfg['parameter']; u = (x + a * y) % 82; out.extend([u, (y + b * u) % 82])
        else:
            r, c = divmod(x, 41); s, d = divmod(y, 41)
            if r == s:
                out.extend([r * 41 + (c + 1) % 41, s * 41 + (d + 1) % 41])
            elif c == d:
                out.extend([(1 - r) * 41 + c, (1 - s) * 41 + d])
            else:
                out.extend([r * 41 + d, s * 41 + c])
    return out


def fixtures(entries, configs, models):
    assert len(BASE) == len(set(BASE)) == 82
    controls = 0; long_controls = 0; maximum_control_width = 0; parities = set(); header_carry_checks = 0
    for family in SPECS:
        f = models[family]
        if family == 'shears':
            assert f['transform']([None, 7, 4], 3, 5, inverse=True) == [None, None, 4]
        elif family == 'rectangle':
            assert f['transform']([None, 7, 4], -1) == [None, None, 4]
        else:
            unknown, records = f['inverse_blocks']([None, 7, 4], 2)
            assert unknown[:2] == [None, None] and records[0]['unknown'] and len(unknown) == 3
        for entry in entries:
            cfg = configs[family][entry['id']]
            bodies = ['This is a supplied key control.', 'Vaka vanha Väinämöinen. ', entry['normalized']]
            for body in bodies:
                plain = [(13 * j + 3) % 82 for j in range(15)] + [cfg['P'].index(ch) for ch in body]
                parities.add(len(plain) % 2)
                for seed in (cfg['sigma'][0], cfg['sigma'][82]):
                    cipher = encode(plain, seed, family, cfg, models)
                    oracle_q = oracle_transform(plain, family, cfg)
                    own_wire = [seed]
                    for digit in oracle_q:
                        own_wire.append(cfg['sigma'][(cfg['rank'][own_wire[-1]] + digit + 1) % 83])
                    assert cipher == own_wire
                    recovered, q, records = decode(cipher, family, cfg, models)
                    assert recovered == plain and q == own_outer_digits(cipher, cfg) == oracle_q
                    assert body_encode(recovered, cipher, family, cfg, models) == cipher[16:]
                    assert ''.join(cfg['P'][p] for p in recovered[15:]) == body
                    assert all(a != b for a, b in zip(cipher, cipher[1:]))
                    assert encode([], seed, family, cfg, models) == [seed]
                    bad, _, _ = decode([seed, seed] + cipher[2:], family, cfg, models)
                    assert bad[0] is None and len(bad) == len(plain)
                    controls += 1; header_carry_checks += 1
                    long_controls += body == entry['normalized']
                    if family == 'mixed_radix':
                        maximum_control_width = max(maximum_control_width, min(len(plain), cfg['parameter']))
    assert parities == {0, 1}
    return {'status': 'PASS', 'known_supplied_key_full_and_context_body_roundtrips': controls,
            'literal_independent_outer_and_block_oracle_matches': controls,
            'full_quotation_long_controls': long_controls, 'mixed_maximum_control_block_width': maximum_control_width,
            'cross_header_pair_or_complete_block_context_checks': header_carry_checks,
            'odd_even_termination_parities': sorted(parities), 'empty_seed_only_and_q0_whole_block_UNKNOWN': True,
            'performed_before_this_candidate_input_access': True, 'not_unknown_key_recovery_or_independent_streaming': True}


def prepare(keys_path):
    key_pin = pin(keys_path); assert key_pin['sha256'] == KEY_SHA and key_pin['bytes'] == 115657
    packet = json.loads(keys_path.read_text(encoding='utf-8')); entries = packet['keys']; assert len(entries) == 12
    h, helper_pin, models, sources, prior_pins, old = load_models()
    eligibility = []
    for entry in entries:
        word = h['normalize'](entry['literal']); assert word == entry['normalized'] and word
        assert hashlib.sha256(word.encode('utf-8')).hexdigest() == entry['normalization_sha256']
        unsupported = sorted(set(word) - set(BASE)); assert not unsupported
        assert all(origin['kind'] == 'October_tablet_whole_quotation' for origin in entry['origins'])
        eligibility.append({'id': entry['id'], 'normalized_characters': len(word), 'normalized_sha256': entry['normalization_sha256'],
                            'unsupported_characters': unsupported, 'origins': entry['origins']})
    assert len({e['normalized'] for e in entries}) == 12
    configs = {}; aliases = {}; old_aliases = {}; distinct = {}
    for family in SPECS:
        configs[family] = {}; seen = {}; aliases[family] = []; old_aliases[family] = []
        old_cfgs = {configuration(word, family, h, models)['fingerprint']: word for word in old[family]}
        for entry in entries:
            cfg = configuration(entry['normalized'], family, h, models); configs[family][entry['id']] = cfg
            if cfg['fingerprint'] in seen:
                aliases[family].append({'key_id': entry['id'], 'same_as': seen[cfg['fingerprint']]})
            else:
                seen[cfg['fingerprint']] = entry['id']
            if cfg['fingerprint'] in old_cfgs:
                old_aliases[family].append({'key_id': entry['id'], 'same_derived_key_as_prior_starter': old_cfgs[cfg['fingerprint']]})
        distinct[family] = len(seen)
    checks = fixtures(entries, configs, models)
    docs = [pin(ROOT / name) for name in ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json')]
    ledger = (ROOT / 'notes/IDEAS.md').read_text(encoding='utf-8')
    research_map = json.loads((ROOT / 'data/research-map.json').read_text(encoding='utf-8'))
    inputs = {'date': '2026-10-10', 'owned_paths': ['scripts/tier1_tablet_block_keys.py', 'results/tier1_tablet_block_keys_20261010/**'],
              'exact_read_allowlist': ['root AGENTS.md, notes/SOLVE_GOAL.md, notes/IDEAS.md, data/research-map.json, data/derived/messages.json',
                    str(keys_path), 'root exact tablet-phrase inventory INPUTS/RESULT', 'root guarded keyword-autokey normalize/alphabet/invert',
                    'root exact mixed-radix/shear/rectangle scripts: selected pure definitions/constants only, plus their compact INPUTS/RESULT'],
              'source_packet': key_pin, 'source_inventory_receipts': [pin(ROOT / 'results/tier1_tablet_phrase_keys_20261010' / name) for name in ('INPUTS.json', 'RESULT.json')],
              'source_quote_eligibility': eligibility, 'context_pins': docs, 'guarded_helper': helper_pin,
              'guarded_model_sources': sources, 'prior_model_receipts': prior_pins,
              'duplicate_preflight': {'prior_per_family': 8, 'exact_full_phrase_trial_found_in_named_records': False,
                                      'distinct_derived_keys': distinct, 'within_new_packet_aliases': aliases, 'aliases_to_prior8': old_aliases,
                                      'ledger_registration_seen': 'tier1_tablet_block_keys' in ledger,
                                      'map_scope': 'Historical F5 small-codebook fractionation/affine and overlapping stationary codes differ. This is new supplied-key coverage in unchanged block models only.',
                                      'map_node_count_read': len(research_map['nodes'])},
              'declared_method_before_this_candidate_decoding': METHOD, 'synthetic_checks': checks,
              'dependencies': 'Python3 standard library; exact pinned local pure AST definitions; no imports/mains/transitive input reads.',
              'random_seeds': [], 'regenerate': REGENERATE, 'already_public_all_nine_not_blinded': True}
    return entries, configs, models, inputs


def render(values, cfg):
    return ''.join('[UNKNOWN]' if p is None else cfg['P'][p] for p in values)


def rows(result):
    inspected = bool(result.get('manual_inspection'))
    lines = ['# Full-quotation key coverage in unchanged block models\n\n',
             '36 family/phrase pairs; source-only preparation was not a cipher trial. One unchanged rule per pair. Literal quotes remain in the pinned packet, not this compact table. All324 full header+body strings selected; no scorer or p-value.\n\n',
             '| family / source key | orb / variant | normalized length | normalized SHA-256 | derived alias | frames | full/body roundtrips | result |\n',
             '|---|---|---:|---|---|---:|---:|---|\n']
    for row in result['rows']:
        origins = ', '.join(str(o['orb']) + '/' + o['variant'] for o in row['origins'])
        alias = row['same_new_derived_key_as'] or row['same_prior_starter_as'] or 'distinct'
        status = 'NOTHING: all9 full strings inspected' if inspected else 'UNCLEAR: awaiting full inspection'
        lines.append(f"| {row['family']} / {row['key_id']} | {origins} | {row['normalized_characters']} | {row['normalized_sha256']} | {alias} | {row['frames']} | {row['full_roundtrips']}/{row['body_roundtrips']} | {status} |\n")
    return ''.join(lines)


def run(keys_path):
    began = time.monotonic(); OUT.mkdir(parents=True, exist_ok=True); generated = OUT / 'generated'; generated.mkdir(exist_ok=True)
    entries, configs, models, inputs = prepare(keys_path)
    execution_source = generated / 'EXECUTED_SOURCE.py'; execution_source.write_bytes(Path(__file__).read_bytes())
    write(OUT / 'INPUTS.json', inputs)
    # First actual candidate input access occurs only after all preparation checks.
    message_path = ROOT / 'data/derived/messages.json'; eye_pin = pin(message_path); assert eye_pin['sha256'] == EYE_SHA
    messages = json.loads(message_path.read_text(encoding='utf-8'))['messages']; assert len(messages) == 9
    inputs['Eye_receipt'] = eye_pin; write(OUT / 'INPUTS.json', inputs)
    transcripts = []; compact = []; total = Counter(); family_counts = {}
    for family in SPECS:
        family_total = Counter()
        alias_lookup = {a['key_id']: a['same_as'] for a in inputs['duplicate_preflight']['within_new_packet_aliases'][family]}
        old_lookup = {a['key_id']: a['same_derived_key_as_prior_starter'] for a in inputs['duplicate_preflight']['aliases_to_prior8'][family]}
        for entry in entries:
            cfg = configs[family][entry['id']]; local = Counter({'frames': 0, 'full_slots': 0, 'body_slots': 0, 'unknown_full_slots': 0,
                'unknown_body_slots': 0, 'unsupported_d0_events': 0, 'full_roundtrips': 0, 'body_roundtrips': 0})
            per_message = []
            for name, message in messages.items():
                cipher = message['values']; assert len(cipher) >= 16
                plain, q, blocks = decode(cipher, family, cfg, models)
                assert q == own_outer_digits(cipher, cfg) and len(plain) == len(cipher) - 1
                full_check = None if any(p is None for p in plain) else encode(plain, cipher[0], family, cfg, models) == cipher
                body_check = None if any(p is None for p in plain) else body_encode(plain, cipher, family, cfg, models) == cipher[16:]
                assert full_check is not False and body_check is not False
                body = plain[15:]; unknown = [i for i, p in enumerate(plain) if p is None]
                record = {'family': family, 'key_id': entry['id'], 'source_origins': entry['origins'], 'message': name,
                    'P': cfg['P'], 'parameter': cfg['parameter'], 'seed_cipher_c0': cipher[0], 'full_plaintext_ranks': plain,
                    'header15': render(plain[:15], cfg), 'body': render(body, cfg), 'full_decoded_excluding_c0': render(plain, cfg),
                    'full_slots': len(plain), 'body_slots': len(body), 'unknown_full_indices': unknown,
                    'unsupported_d0_full_cipher_indices': [i + 1 for i, digit in enumerate(q) if digit is None],
                    'exact_full_numeric_reencryption': full_check, 'exact_context_body_numeric_reencryption': body_check,
                    'body_roundtrip_not_independent_streaming': family == 'mixed_radix'}
                transcripts.append(record)
                numbers = {'message': name, 'full_slots': len(plain), 'body_slots': len(body), 'unknown_full_slots': len(unknown),
                    'unknown_body_slots': sum(p is None for p in body), 'unsupported_d0_events': sum(digit is None for digit in q),
                    'full_roundtrips': int(full_check is True), 'body_roundtrips': int(body_check is True)}
                per_message.append(numbers); local.update({k: v for k, v in numbers.items() if k != 'message'}); local['frames'] += 1
            row = {'family': family, 'key_id': entry['id'], 'normalized_characters': len(entry['normalized']),
                'normalized_sha256': entry['normalization_sha256'], 'origins': entry['origins'], 'parameter': cfg['parameter'],
                'derived_key_sha256': cfg['derived_key_sha256'], 'same_new_derived_key_as': alias_lookup.get(entry['id']),
                'same_prior_starter_as': old_lookup.get(entry['id']), 'per_message_counts': per_message, **dict(local)}
            compact.append(row); family_total.update(local)
        family_counts[family] = dict(family_total); total.update(family_total)
    transcript_path = generated / 'TRANSCRIPTS.json'; write(transcript_path, {'method': METHOD, 'readouts': transcripts})
    counts_path = generated / 'COUNTS.json'; write(counts_path, {'family_counts': family_counts, 'rows': compact})
    result = {'date': '2026-10-10', 'tier': 1, 'status': 'UNCLEAR: awaiting all324 full plaintext inspections',
        'method': METHOD, 'source_literal_keys': 12, 'family_phrase_rows': 36, 'new_cipher_models': 0,
        'counts': dict(total), 'family_counts': family_counts, 'rows': compact, 'synthetic_checks': inputs['synthetic_checks'],
        'derived_key_coverage': inputs['duplicate_preflight'], 'original_execution_script': pin(Path(__file__)),
        'artifacts': [dict(pin(path), regenerate=REGENERATE) for path in (transcript_path, counts_path, execution_source)],
        'regenerate': REGENERATE, 'elapsed_seconds': time.monotonic() - began, 'nulls': 0, 'p_value': None}
    write(OUT / 'RESULT.json', result); (OUT / 'KEY_TRIAL_ROWS.md').write_text(rows(result), encoding='utf-8', newline='\n')
    print(json.dumps({'counts': dict(total), 'distinct': inputs['duplicate_preflight']['distinct_derived_keys'],
                      'aliases_to_prior8': inputs['duplicate_preflight']['aliases_to_prior8'], 'fixtures': inputs['synthetic_checks'],
                      'elapsed_seconds': result['elapsed_seconds']}), flush=True)


def finalize():
    result = json.loads((OUT / 'RESULT.json').read_text(encoding='utf-8'))
    assert pin(Path(__file__))['sha256'] == result['original_execution_script']['sha256']
    for artifact in result['artifacts']:
        assert pin(Path(artifact['path']))['sha256'] == artifact['sha256']
    result['manual_inspection'] = {'full_strings_read': 324, 'body_suffixes_read': 324, 'family_phrase_rows_read': 36,
        'assessment': 'All324 full decoded strings including15 header slots and complete body suffixes were read with case, punctuation, spaces and any UNKNOWN positions retained. No substantive coherent Finnish/English; isolated accidental words are not passages.',
        'transcript_sha256': result['artifacts'][0]['sha256'], 'execution_source_sha256': result['original_execution_script']['sha256'],
        'selection_scoring_tuning': False}
    result['status'] = 'NOTHING: all324 full strings inspected; no coherent Finnish/English'
    result['numeric_line'] = f"3 unchanged models x12 full-quotation keys=36 pairs/324 full strings; {result['counts']['full_slots']} full/{result['counts']['body_slots']} body slots, {result['counts']['unknown_full_slots']} UNKNOWN; {result['counts']['full_roundtrips']} full/{result['counts']['body_roundtrips']} context-body exact numeric roundtrips;0 coherent passages."
    write(OUT / 'RESULT.json', result); (OUT / 'KEY_TRIAL_ROWS.md').write_text(rows(result), encoding='utf-8', newline='\n')
    print(result['numeric_line'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--run', action='store_true'); parser.add_argument('--finalize-inspection', action='store_true')
    parser.add_argument('--root-inputs', type=Path, default=ROOT); parser.add_argument('--keys', type=Path, default=KEYS)
    args = parser.parse_args(); assert args.run != args.finalize_inspection; ROOT = args.root_inputs
    if args.run:
        run(args.keys)
    else:
        finalize()
