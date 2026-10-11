"""Current English tablet fields: one unchanged complete82 cyclic-autokey rule.

Regenerate into a NEW directory, then read ALL generated/TRANSCRIPTS.txt:
python scripts/tier1_current_tablet_cyclic_keys.py --repo . --out <directory>
No probe, null, inferred key, or menu expansion is used.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path

MODEL = 'scripts/tier1_printable_keyword_autokey.py'
MODEL_RAW = 'a301a99f96d0ede101dcce4503f358af5cd76aff0aef2e2627cb116508f0d0c9'
MODEL_LF = '21b0d84c4bff112aa5bcd445fd2a2823894f9a4f753e41850cbc3aea17274797'
HELPER = 'scripts/tier1_keyword_autokey.py'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
KEYS = 'results/tier1_tablet_localization_keys_20261011/generated/KEYS.json'
KEYS_SHA = 'ffd5e7b43bba238b6be5bafed8fdb6073f3add7921cdbcefde0dcea8dc61693a'
OLD_KEYS = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
OLD_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
DOCS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json']
PRIOR = ['results/tier1_printable_keyword_autokey_20261010/INPUTS.json',
         'results/tier1_printable_keyword_autokey_20261010/RESULT.json',
         'results/tier1_tablet_localization_keys_20261011/RESULT.json']
BASE = ''.join(sorted(' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
                      '\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6.,:;!?\'-"()/='))
UNKNOWN = '\ufffd'
RULE = 'numeric_mixed__keyword_mixed82__primer0__sign+1__full-c0-decoded'


def sha(b): return hashlib.sha256(b).hexdigest()
def pin(p):
    b = p.read_bytes()
    return {'path': str(p), 'bytes': len(b), 'sha256': sha(b),
            'canonical_LF_sha256': sha(b.replace(b'\r\n', b'\n'))}
def save(p, x):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(x, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
def fingerprint(x):
    return sha(json.dumps(x, ensure_ascii=True, separators=(',', ':')).encode())


def definitions(repo):
    model = (repo/MODEL).read_bytes()
    assert sha(model.replace(b'\r\n', b'\n')) == MODEL_LF
    assert sha(model) == MODEL_RAW or model == model.replace(b'\r\n', b'\n')
    helper = (repo/HELPER).read_bytes()
    assert sha(helper) == HELPER_SHA
    wanted = {'alphabet', 'invert', 'decrypt', 'encrypt'}
    nodes = [n for n in ast.parse(helper.decode('utf-8-sig')).body
             if isinstance(n, ast.FunctionDef) and n.name in wanted]
    order = [n for n in ast.parse(model.decode('utf-8-sig')).body
             if isinstance(n, ast.FunctionDef) and n.name == 'order_for']
    assert {n.name for n in nodes} == wanted and len(order) == 1
    for n in nodes+order:
        assert not n.decorator_list
        assert not any(isinstance(x, ast.Name) and x.id in
                       {'open', 'Path', 'exec', 'eval', '__import__'} for x in ast.walk(n))
    ns = {'CANONICAL': BASE}
    exec(compile(ast.Module(body=nodes+order, type_ignores=[]), 'pinned-pure-cyclic', 'exec'), ns)
    return ns, {'model': pin(repo/MODEL), 'helper': pin(repo/HELPER),
                'pure_definitions': sorted(wanted | {'order_for'}),
                'AST_SHA256': {n.name: sha(ast.dump(n, include_attributes=False).encode())
                               for n in nodes+order}}


def config(k, pure):
    D = pure['alphabet'](k['normalized'], 'numeric_mixed')
    P = pure['order_for'](k['normalized'], 'keyword_mixed')
    assert sorted(D) == list(range(83)) and len(set(P)) == 82
    return {'D': D, 'R': pure['invert'](D), 'P82': P,
            'tuple_sha256': fingerprint([D, P, 0, 1, 'full-c0-decoded'])}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    a = ap.parse_args(); repo = a.repo.resolve(); out = a.out.resolve()
    assert not out.exists(), 'Preserve the old receipt; use a new output directory.'
    assert len(BASE) == len(set(BASE)) == 82 and UNKNOWN not in BASE
    pure, guards = definitions(repo)
    kb = (repo/KEYS).read_bytes(); assert sha(kb) == KEYS_SHA
    ob = (repo/OLD_KEYS).read_bytes(); assert sha(ob) == OLD_SHA
    keys = json.loads(kb)['keys']; old = json.loads(ob)['keys']
    assert len(keys) == 25 and len(old) == 1176
    old_tuples = {}
    for k in old:
        old_tuples.setdefault(config(k, pure)['tuple_sha256'], k['id'])
    configs, rows, seen, controls = [], [], {}, []
    for k in keys:
        assert sha(k['normalized'].encode('utf-8')) == k['normalization_sha256']
        c = config(k, pure)
        alias = old_tuples.get(c['tuple_sha256']) or seen.get(c['tuple_sha256'])
        row = {'key_id': k['id'], 'literal': k['literal'], 'normalized': k['normalized'],
               'tuple_sha256': c['tuple_sha256'], 'alias_of': alias,
               'status': 'ALIAS: no new execution' if alias else 'READING PENDING',
               'new_executions': 0 if alias else 1}
        rows.append(row)
        if alias: continue
        seen[c['tuple_sha256']] = k['id']
        c.update(key=k)
        for text in ['Noita is a game.', 'T\u00e4m\u00e4 on Sampo; miss\u00e4 olet?', BASE]:
            p = [c['P82'].index(ch)+1 for ch in text]
            wire = pure['encrypt'](p, c['D'], 0, 1)
            assert pure['decrypt'](wire, c['R'], 0, 1) == p
            assert all(x != y for x, y in zip(wire, wire[1:]))
            cut = min(16, len(p))
            prev = 0 if not cut else c['R'][wire[cut-1]]
            assert pure['encrypt'](p[cut:], c['D'], prev, 1) == wire[cut:]
            controls.append({'key_id': k['id'], 'known_full': 'PASS', 'known_carried_body': 'PASS'})
        aba = pure['encrypt']([1, 1, 82], c['D'], 0, 1)
        assert aba[0] == aba[2] and aba[0] != aba[1]
        assert set(pure['encrypt']([1]*83, c['D'], 0, 1)) == set(range(83))
        configs.append(c)
    inputs = {'date': '2026-10-11', 'tier': 1, 'hypothesis':
        'A complete current tablet field supplies the keyword for the existing cyclic ciphertext-autokey rule.',
        'expected': 'Sustained coherent Finnish/English under one unchanged key/rule; ordinary exact reencryption.',
        'method': {'rule': RULE, 'independent_keys': 1, 'settings_per_key': 1,
                   'D': 'dedup ord(normalized character)%83, then unused0..82',
                   'P82': 'dedup normalized in-inventory characters, then unused Unicode-sorted82',
                   'recurrence': 'p=(R(c)-previous_rank)mod83, previous_rank=R(c); primer0, sign+1.',
                   'rendering': 'p1..82 are P82[p-1]; p0 is U+FFFD UNKNOWN, never deleted.',
                   'frame': 'Full forward reset per message; c0 decoded; header16 carried into body.'},
        'prior_tuple_check': {'old_keys': 1176, 'new_candidate_fields': 25,
                              'new_constructions': len(configs), 'aliases': 25-len(configs)},
        'limitations': ['Current English wording is not authenticated October wording.',
                        'Literal-backslash-n conversion is a declared key hypothesis, not verified runtime handling.',
                        'Complete82 printable output is expected; isolated words are not SIGNAL.',
                        'No scoring, null, fitted key, new framing or independent review.'],
        'exact_read_allowlist': DOCS+PRIOR+[MODEL, HELPER, KEYS, OLD_KEYS, EYE],
        'before_Eye': {'source_guards': guards, 'key_packet': pin(repo/KEYS),
                       'old_key_packet': pin(repo/OLD_KEYS), 'fixture_checks': controls,
                       'documents_and_prior_receipts': {f: pin(repo/f) for f in DOCS+PRIOR}},
        'regeneration': 'python scripts/tier1_current_tablet_cyclic_keys.py --repo . --out <new-directory>',
        'reading_required': 'Read ALL TRANSCRIPTS.txt. Computation alone leaves language verdict UNCLEAR.'}
    save(out/'INPUTS.json', inputs)
    out.joinpath('generated').mkdir(exist_ok=True)
    executed = Path(__file__).read_bytes()
    (out/'generated/EXECUTED_SOURCE.py').write_bytes(executed)
    print('Before Eye: source/key pins, exact tuple check and supplied-key controls PASS;',
          len(configs), 'new constructions;', 25-len(configs), 'aliases.', flush=True)
    eb = (repo/EYE).read_bytes(); assert sha(eb) == EYE_SHA
    messages = json.loads(eb)['messages']; assert len(messages) == 9
    records, textlines = [], []
    slots = body_slots = unknown = body_unknown = ordinary_full = ordinary_body = wire_pass = 0
    for c in configs:
        perkey = []
        for name, m in messages.items():
            wire = m['values']; p = pure['decrypt'](wire, c['R'], 0, 1)
            rendered = ''.join(c['P82'][x-1] if x else UNKNOWN for x in p)
            assert pure['encrypt'](p, c['D'], 0, 1) == wire
            body = p[16:]; prev = c['R'][wire[15]]
            assert pure['encrypt'](body, c['D'], prev, 1) == wire[16:]
            uf, ub = p.count(0), body.count(0)
            ordinary_full += not uf; ordinary_body += not ub
            wire_pass += 1; slots += len(p); body_slots += len(body)
            unknown += uf; body_unknown += ub
            rec = {'message': name, 'FULL': rendered, 'HEADER16': rendered[:16],
                   'BODY': rendered[16:], 'UNKNOWN_positions': [i for i, x in enumerate(p) if not x],
                   'unknown_full': uf, 'unknown_body': ub, 'wire_full_check': 'PASS',
                   'wire_carried_body_check': 'PASS', 'ordinary_full_check': 'PASS' if not uf else 'UNAVAILABLE: UNKNOWN',
                   'ordinary_carried_body_check': 'PASS' if not ub else 'UNAVAILABLE: UNKNOWN'}
            perkey.append(rec)
            textlines.extend([f"{c['key']['id']} | {name}", 'FULL '+rendered,
                              'HEADER16 '+rendered[:16], 'BODY '+rendered[16:], ''])
        records.append({'key_id': c['key']['id'], 'literal': c['key']['literal'],
                        'normalized': c['key']['normalized'], 'tuple_sha256': c['tuple_sha256'],
                        'messages': perkey})
    save(out/'generated/TRANSCRIPTS.json', records)
    (out/'generated/TRANSCRIPTS.txt').write_text('\n'.join(textlines)+'\n', encoding='utf-8', newline='\n')
    manifest = {f: pin(out/f) for f in ['generated/EXECUTED_SOURCE.py',
                                      'generated/TRANSCRIPTS.json', 'generated/TRANSCRIPTS.txt']}
    result = {'date': '2026-10-11', 'tier': 1, 'status': 'UNCLEAR: all outputs await manual reading',
              'method': inputs['method'], 'candidate_fields': 25, 'executed_new_pairs': len(configs),
              'aliases': 25-len(configs), 'capacity_skips': 0, 'rows': rows,
              'full_message_outputs': len(configs)*9, 'full_slots': slots, 'body_slots': body_slots,
              'unknown_full_slots': unknown, 'unknown_body_slots': body_unknown,
              'wire_full_roundtrips': wire_pass, 'wire_carried_body_roundtrips': wire_pass,
              'ordinary_full_roundtrips': ordinary_full, 'ordinary_carried_body_roundtrips': ordinary_body,
              'Eye_input': pin(repo/EYE), 'generated_manifest': manifest,
              'script_execution': pin(Path(__file__)), 'regeneration': inputs['regeneration'],
              'limitations': inputs['limitations'], 'all_outputs_read': False,
              'coherent_Finnish_English_passages': None}
    save(out/'RESULT.json', result)
    print('Computed', len(configs)*9, 'complete outputs; manual reading PENDING.', flush=True)


if __name__ == '__main__': main()
