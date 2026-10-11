#!/usr/bin/env python3
"""Current-English tablet field keys for the unchanged rectangular-pair rule.

This is supplied-key coverage, not a new cipher model or unknown-key recovery.
Pure project definitions are extracted under raw/canonical-LF and AST pins.
Prepare records the rule, capacity and synthetic checks before Eye access.
Manual reading acknowledgements are separate from deterministic computation.
"""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import unicodedata

ROOT_DEFAULT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_current_tablet_rectangle_pairs_20261011'
GEN = OUT / 'generated'
OLD = 'results/tier1_keyword_rectangle_pairs_20261010'
DRAFT = 'results/tier1_tablet_block_keys_20261010'
CURRENT = 'results/tier1_tablet_localization_keys_20261011'
DOCS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json']
MODEL = 'scripts/tier1_keyword_rectangle_pairs.py'
HELPER = 'scripts/tier1_keyword_autokey.py'
WRAPPER = 'scripts/tier1_tablet_block_keys.py'
KEYS = CURRENT + '/generated/KEYS.json'
KEY_SHA = 'ffd5e7b43bba238b6be5bafed8fdb6073f3add7921cdbcefde0dcea8dc61693a'
MODEL_SHA = 'c62b0740153b05e7619d09b1e4455b84407ed2f4643671e9b1f6d7eb04c06526'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
WRAPPER_SHA = '3268e1c18fc5143f1435421bce103912b7e91b3abf0995e1b81589036bc2f6f5'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
MESSAGE_IDS = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
PURE_MODEL = ['square', 'pair', 'transform', 'wire', 'wire_diagnostics',
              'encode', 'decode', 'body_encode', 'text']
PURE_HELPER = ['normalize', 'alphabet', 'invert']
METHOD = {
 'model': 'EXACT prior filler-free rectangle pair rule; one rule per supplied whole-field key.',
 'P': 'Keyword characters deduplicated in order, then remaining Unicode-sorted complete82 inventory; row-major2x41.',
 'R': 'Pinned alphabet(normalized_keyword,numeric_mixed), unique ord(char)mod83 then remaining labels0..82.',
 'pairs': 'Same row columns+1mod41; else same column rows+1mod2; else exchange columns. Identical pair uses same-row. Inverse uses-1. Final odd singleton identity.',
 'channel': 'c0 observed seed metadata. d=(R(c[i])-R(c[i-1]))mod83; q=d-1 for d1..82. d0 unsupported. Pair inverse starts with eventc1.',
 'framing': 'Full canonical forward/reset per original message.15 decoded header units from c1..c15; body p15/c16 onward. Pair p14/p15 crosses header/body. Carried-body reencryption supplies p14 and c15; no alignment reset.',
 'UNKNOWN': 'Whole complete pair UNKNOWN if either q is unsupported; odd unsupported singleton UNKNOWN. Every slot retained, observed ciphertext state advances literally.',
 'inspection': 'ALL9 full/header15/body strings per new eligible exact(P,R) representative, deterministic original packet order; batches of at most7keys. No scoring/ranking/pruning.',
 'success': 'Substantive sustained coherent Finnish/English with exact ordinary full and carried-pair body reencryption; isolated words, valid inventory and wire identity are not SIGNAL.',
 'source': 'Current local-install English whole fields, October XML references only. One declared literal backslash+n to LF conversion before packet NFC-uppercase-whitespace normalization; October wording and runtime escape handling unverified.',
 'structural_limits': 'Our rectangular82/nonhold83 adaptation, not an official historical82-vector/Noita-authored rule. Aligned identical pair increments give conditional rank translation, not explanation of all Eye isomorphs, flatness or mod101.',
}
REGEN = [
 'python -X utf8 scripts/tier1_current_tablet_rectangle_pairs.py --prepare --root-inputs .',
 'python -X utf8 scripts/tier1_current_tablet_rectangle_pairs.py --run --root-inputs .',
 'python -X utf8 scripts/tier1_current_tablet_rectangle_pairs.py --emit --batch N',
 'python -X utf8 scripts/tier1_current_tablet_rectangle_pairs.py --ack --batch N',
 'python -X utf8 scripts/tier1_current_tablet_rectangle_pairs.py --finalize',
]

def sha(b):
    return hashlib.sha256(b).hexdigest()

def lf(b):
    return b.replace(b'\r\n', b'\n')

def pin(p, relative=None):
    b = p.read_bytes()
    r = {'path': str(p.resolve()), 'bytes': len(b), 'sha256': sha(b),
         'canonical_LF_sha256': sha(lf(b))}
    if relative is not None:
        r['relative'] = relative
    return r

def save(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n',
                 encoding='utf-8', newline='\n')

def load(p):
    return json.loads(p.read_text(encoding='utf-8'))

def guarded(root, rel, expected, names, constants=(), expected_ast=None):
    p = root / rel
    b = p.read_bytes()
    assert sha(b) == expected or sha(lf(b)) == expected, (rel, 'source pin mismatch')
    tree = ast.parse(b.decode('utf-8'))
    selected = []
    found = {}
    for node in tree.body:
        name = node.name if isinstance(node, ast.FunctionDef) else (
            node.targets[0].id if isinstance(node, ast.Assign) and
            len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) else None)
        if name in names or name in constants:
            fp = sha(ast.dump(node, include_attributes=False).encode())
            if expected_ast and name in expected_ast:
                assert fp == expected_ast[name], (rel, name, 'AST mismatch')
            selected.append(node)
            found[name] = fp
    assert set(found) == set(names) | set(constants)
    env = {'unicodedata': unicodedata}
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(p), 'exec'), env)
    receipt = pin(p, rel)
    receipt['selected_definition_AST_sha256'] = found
    receipt['accepted_forms'] = 'Exact raw bytes or exact canonicalLF bytes only; guarded pure AST unchanged.'
    receipt['executed'] = 'Only named pure functions/constants; no source imports/main/readers/transitive access.'
    return env, receipt

def cfg(word, h, m):
    P = m['square'](word)
    R = h['alphabet'](word, 'numeric_mixed')
    assert P == ''.join(dict.fromkeys(word)) + ''.join(c for c in m['INVENTORY'] if c not in word)
    assert len(P) == len(set(P)) == 82 and set(P) == set(m['INVENTORY'])
    assert sorted(R) == list(range(83))
    fingerprint = json.dumps([P, R, None], ensure_ascii=False, separators=(',', ':'))
    return {'P': P, 'R': R, 'rank': h['invert'](R), 'derived_tuple_json': fingerprint,
            'derived_tuple_sha256': sha(fingerprint.encode())}

def source_env(root, di):
    h, hp = guarded(root, HELPER, HELPER_SHA, PURE_HELPER,
                    expected_ast=di['guarded_helper']['definition_AST_sha256'])
    spec = di['guarded_model_sources']['rectangle']
    ap = dict(spec['definition_AST_sha256'])
    ap['INVENTORY'] = spec['inventory_constant_AST_sha256']
    m, mp = guarded(root, MODEL, MODEL_SHA, PURE_MODEL, ['INVENTORY', 'UNKNOWN'], ap)
    return h, m, hp, mp

def fixed_pair_oracle(a, b, step=1):
    grid = [list(range(41)), list(range(41, 82))]
    posa = next((r, row.index(a)) for r, row in enumerate(grid) if a in row)
    posb = next((r, row.index(b)) for r, row in enumerate(grid) if b in row)
    ra, ca = posa; rb, cb = posb
    if ra == rb:
        return grid[ra][(ca + step) % 41], grid[rb][(cb + step) % 41]
    if ca == cb:
        return grid[(ra + step) % 2][ca], grid[(rb + step) % 2][cb]
    return grid[ra][cb], grid[rb][ca]

def oracle_q(plain, step):
    out = []
    for i in range(0, len(plain), 2):
        if i + 1 == len(plain):
            out.append(plain[i])
        elif plain[i] is None or plain[i+1] is None:
            out += [None, None]
        else:
            out += fixed_pair_oracle(plain[i], plain[i+1], step)
    return out

def own_channel(seed, q, R, rank):
    if any(x is None for x in q):
        return None
    pos = rank[seed]
    out = [seed]
    for x in q:
        pos = (pos + x + 1) % 83
        out.append(R[pos])
    return out

def fixtures(configs, m):
    pairs = set(); kinds = Counter()
    for a in range(82):
        for b in range(82):
            y = m['pair'](a, b, 1)
            assert y == fixed_pair_oracle(a, b, 1)
            assert m['pair'](*y, -1) == (a, b)
            assert m['pair'](*y, -1) == fixed_pair_oracle(*y, -1)
            pairs.add(y)
            kinds['same_row' if a//41 == b//41 else 'same_column' if a%41 == b%41 else 'rectangle'] += 1
    assert len(pairs) == 82**2
    assert m['pair'](0, 0) == (1, 1)
    assert m['pair'](40, 0) == (0, 1)
    assert m['pair'](0, 41) == (41, 0)
    assert m['pair'](0, 42) == (1, 41)
    assert m['transform']([0, 42, 81], 1) == [1, 41, 81]
    assert m['transform']([None, 42, 81], -1) == [None, None, 81]
    samples = ['', 'A', 'AA', 'AAA', 'ABCDE', 'HELLO, WORLD! THIS IS A KNOWN TEST.',
               'T\u00e4m\u00e4 on tunnettu testi. Taivas on sininen.',
               '\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6 0123', m['INVENTORY'],
               m['INVENTORY'][:17], m['INVENTORY'][:18], m['INVENTORY'][:19]]
    full = carry = negative = 0
    for c in configs.values():
        P, R, rank = c['P'], c['R'], c['rank']
        for sample in samples:
            plain = [P.index(ch) for ch in sample]
            for seedrank in (0, 1, 41, 82):
                seed = R[seedrank]
                cipher = m['encode'](seed, plain, R, rank)
                assert cipher == own_channel(seed, oracle_q(plain, 1), R, rank)
                d = m['decode'](cipher, R, rank)
                assert d['plain_indices'] == plain
                assert m['decode'](cipher, R, rank) == d
                assert m['encode'](seed, d['plain_indices'], R, rank) == cipher
                assert m['wire_diagnostics'](seed, d['distances'], R, rank) == cipher[1:]
                assert all(a != b for a, b in zip(cipher, cipher[1:]))
                full += 1
                if len(cipher) >= 16:
                    assert m['body_encode'](cipher[:16], plain, R, rank) == cipher[16:]
                    assert len(plain[15:]) == len(cipher[16:])
                    carry += 1
        # Explicit p14/p15 crossing, both odd and even final-event conventions.
        for plain in (list(range(14)) + [0, 42, 3, 4],
                      list(range(14)) + [0, 42, 3, 4, 81]):
            cipher = m['encode'](R[82], plain, R, rank)
            assert m['decode'](cipher, R, rank)['plain_indices'] == plain
            assert m['body_encode'](cipher[:16], plain, R, rank) == cipher[16:]
            assert oracle_q(plain, 1)[15:] != oracle_q(plain[15:], 1)
            assert m['encode'](cipher[15], plain[15:], R, rank)[1:] != cipher[16:]
            assert oracle_q(plain, 1)[15] == 41
            carry += 1
        bad = [R[0], R[0], R[1], R[2]]
        d = m['decode'](bad, R, rank)
        assert d['distances'] == [0, 1, 1]
        assert d['plain_indices'] == [None, None, 0]
        assert m['wire_diagnostics'](bad[0], d['distances'], R, rank) == bad[1:]
        assert m['wire'](bad[0], m['transform'](d['plain_indices'], 1), R, rank) is None
        assert m['decode']([], R, rank)['plain_indices'] == []
        assert m['decode']([R[0]], R, rank)['plain_indices'] == []
        negative += 1
    return {'status': 'PASS before any new Eye read/hash',
            'ordered_pair_bijection_inverse_oracle_checks': len(pairs),
            'pair_case_counts': dict(kinds), 'identical_pairs_same_row': 82,
            'new_literal_configs_checked': len(configs),
            'known_supplied_key_full_roundtrip_reset_noadj_checks': full,
            'carried_header_and_odd_even_crossing_checks': carry,
            'q0_whole_pair_UNKNOWN_wire_separation_checks': negative,
            'prior_fixtures_retained_as_receipt_and_locally_rechecked': True,
            'official_vector_scope': 'No official82-symbol vector exists in named prior receipt; original own exhaustive pair/known-key checks retained. No historical-authored adaptation claim.',
            'not_unknown_key_recovery_or_blind_validation': True}

def prepare(root):
    GEN.mkdir(parents=True, exist_ok=True)
    pins = []
    for rel in DOCS:
        pins.append(pin(root/rel, rel))
    ledger = (root/'notes/IDEAS.md').read_text(encoding='utf-8')
    research = load(root/'data/research-map.json')
    exact_receipts = [OLD+'/'+n for n in ('INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md')]
    exact_receipts += [DRAFT+'/'+n for n in ('INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md')]
    exact_receipts += [CURRENT+'/RESULT.json']
    receipts = {}
    for rel in exact_receipts:
        pins.append(pin(root/rel, rel))
        if rel.endswith('.json'):
            receipts[rel] = load(root/rel)
    oi, ore = receipts[OLD+'/INPUTS.json'], receipts[OLD+'/RESULT.json']
    di, dre = receipts[DRAFT+'/INPUTS.json'], receipts[DRAFT+'/RESULT.json']
    assert ore['manual_inspection']['complete'] and ore['manual_inspection']['full_outputs_read'] == 72
    assert dre['manual_inspection']['full_strings_read'] == 324
    assert oi['pre_eye_fixtures']['ordered_pair_bijection_inverse_oracle_checks'] == 6724
    assert oi['packaged_script']['sha256'] == MODEL_SHA
    assert dre['packaged_script']['sha256'] == WRAPPER_SHA
    wrapper_pin = pin(root/WRAPPER, WRAPPER)
    assert wrapper_pin['sha256'] == WRAPPER_SHA or wrapper_pin['canonical_LF_sha256'] == WRAPPER_SHA
    wrapper_pin['executed'] = 'Read as provenance only; no definitions or CLI executed.'
    pins.append(wrapper_pin)
    h, m, hp, mp = source_env(root, di); pins += [hp, mp]
    assert m['INVENTORY'] == oi['menu']['complete82_inventory_unicode_order']
    assert len(m['INVENTORY']) == len(set(m['INVENTORY'])) == 82
    # Only three exactly manifest-named old artifacts; no old plaintext trial rerun.
    old_artifacts = {}
    for directory, result, field, filenames in [
       (OLD, ore, 'generated_manifest', ['CASE_DETAILS.json']),
       (DRAFT, dre, 'artifacts', ['COUNTS.json','TRANSCRIPTS.json'])]:
        for filename in filenames:
            meta = next(x for x in result[field] if Path(x['path']).name == filename)
            rel = directory+'/generated/'+filename
            p = root/rel; b = p.read_bytes()
            assert len(b) == meta['bytes'] and sha(b) == meta['sha256']
            pins.append(pin(p, rel)); old_artifacts[(directory,filename)] = json.loads(b)
    draft_rel = 'results/tier1_tablet_phrase_keys_20261010/generated/KEYS.json'
    assert Path(di['source_packet']['path']).name == 'KEYS.json'
    bp = root/draft_rel; bb = bp.read_bytes()
    assert len(bb) == di['source_packet']['bytes'] and sha(bb) == di['source_packet']['sha256']
    pins.append(pin(bp,draft_rel)); drafts = json.loads(bb)['keys']; assert len(drafts) == 12
    prior = []
    for k in oi['keys_used']:
        assert h['normalize'](k['literal']) == k['normalized']
        c = cfg(k['normalized'], h, m)
        prior_hash = sha(json.dumps({'sigma': c['R'], 'square': c['P']},
                         ensure_ascii=False, separators=(',', ':')).encode())
        row = next(x for x in ore['keys'] if x['id'] == k['id'])
        assert prior_hash == row['derived_key_sha256']
        assert len([x for x in old_artifacts[(OLD,'CASE_DETAILS.json')] if x['key_id'] == k['id']]) == 9
        prior.append({'key_id': k['id'], 'prior_trial': OLD, **c, 'prior_outputs_read': 9})
    draft_rows = {x['key_id']:x for x in dre['rows'] if x['family']=='rectangle'}
    count_rows = {x['key_id']:x for x in old_artifacts[(DRAFT,'COUNTS.json')]['rows'] if x['family']=='rectangle'}
    for k in drafts:
        assert h['normalize'](k['literal']) == k['normalized']
        c = cfg(k['normalized'], h, m)
        assert c['derived_tuple_sha256'] == draft_rows[k['id']]['derived_key_sha256'] == count_rows[k['id']]['derived_key_sha256']
        trans = [x for x in old_artifacts[(DRAFT,'TRANSCRIPTS.json')]['readouts']
                 if x['family']=='rectangle' and x['key_id']==k['id']]
        assert len(trans)==9 and all(x['P']==c['P'] and x['parameter'] is None for x in trans)
        prior.append({'key_id':k['id'], 'prior_trial':DRAFT, **c, 'prior_outputs_read':9})
    assert len(prior) == len({p['derived_tuple_json'] for p in prior}) == 20
    kp=root/KEYS; kb=kp.read_bytes(); assert len(kb)==57905 and sha(kb)==KEY_SHA
    pins.append(pin(kp,KEYS)); packet=json.loads(kb); entries=packet['keys']
    assert len(entries)==len({k['id'] for k in entries})==len({k['normalized'] for k in entries})==25
    assert packet['current_not_October_wording'] and packet['runtime_escape_handling_unverified']
    seen={}; prior_map={p['derived_tuple_json']:p for p in prior}; coverage=[]; configs={}
    for k in entries:
        word=h['normalize'](k['literal'])
        assert word==k['normalized'] and sha(word.encode())==k['normalization_sha256']
        unsupported=sorted(set(word)-set(m['INVENTORY']))
        row={'key_id':k['id'], 'normalized_length':len(word),
             'normalization_sha256':k['normalization_sha256'], 'source_raw_field_id':k['source_raw_field_id'],
             'localization_keys':[o['localization_key'] for o in k['origins']],
             'origins':k['origins'], 'source_literal_newline_escapes':k['source_literal_newline_escapes'],
             'unsupported_characters':unsupported, 'new_executions':0}
        if unsupported:
            row['capacity_status']='UNSUPPORTED_NO_EXECUTION'
        else:
            c=cfg(word,h,m); configs[k['id']]=c; row.update(c)
            if c['derived_tuple_json'] in prior_map:
                p=prior_map[c['derived_tuple_json']]
                row.update(capacity_status='PRIOR_DERIVED_ALIAS_NO_EXECUTION',
                           representative=p['key_id'], prior_trial=p['prior_trial'], prior_outputs_read=9)
            elif c['derived_tuple_json'] in seen:
                row.update(capacity_status='WITHIN_CURRENT_ALIAS_NO_EXECUTION',
                           representative=seen[c['derived_tuple_json']])
            else:
                row.update(capacity_status='NEW_DISTINCT_EXECUTE', representative=k['id'], new_executions=1)
                seen[c['derived_tuple_json']]=k['id']
        coverage.append(row)
    checks=fixtures(configs,m)
    source=pin(Path(__file__), 'scripts/tier1_current_tablet_rectangle_pairs.py')
    (GEN/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    coverage_obj={'prior_tuple_rows':prior,'rows':coverage}
    save(GEN/'KEY_COVERAGE.json',coverage_obj)
    inputs={'date':'2026-10-11','tier':1,
      'owned_paths':['scripts/tier1_current_tablet_rectangle_pairs.py','results/tier1_current_tablet_rectangle_pairs_20261011/**'],
      'exact_read_allowlist':[x['relative'] for x in pins]+['data/derived/messages.json'],
      'exact_input_pins':pins,'method_declared_before_Eye':METHOD,
      'source_packet':pin(kp,KEYS),'packet_normalization':packet['normalization'],
      'source_fields':28,'prepared25_keys':25,'upstream3_literal_duplicates_not_in_packet':3,
      'old_source_rule_starter_constructions':8,'old_source_rule_draft_quote_constructions':12,
      'coverage_counts':dict(Counter(x['capacity_status'] for x in coverage)),
      'duplicate_preflight':{'ledger_lines':[line for line in ledger.splitlines() if
           any(v in line.lower() for v in ['rectangle','tablet_block_keys','current_tablet_rectangle_pairs'])],
         'map_nodes_read':len(research['nodes']),
         'conclusion':'New source-key coverage in same prior rule only. Exact(P,R) prior/within aliases skipped before Eye; no new family/novelty claim.'},
      'pre_Eye_checks':checks,'messages':{'relative':'data/derived/messages.json','access':'NOT read or hashed yet'},
      'execution_source':source,'dependencies':'Python3 standard library; named project pure guardedAST only; human reading separate.',
      'pre_Eye_wrapper_fixture_correction':'Before any Eye read/hash, negative fixture changed to test prior wire(None) rejection directly; prior encode wrapper concatenates seed with None and raises TypeError. No original cipher/source definition changed.',
      'new_cipher_models':0,'nulls':0,'scores':0,'random_seeds':[],'regenerate':REGEN}
    save(OUT/'INPUTS.json',inputs)
    print(json.dumps({'stage':'PREPARED_BEFORE_EYE','coverage':inputs['coverage_counts'],'checks':checks},ensure_ascii=True))

def manifests():
    names=['EXECUTED_SOURCE.py','KEY_COVERAGE.json','COUNTS.json','TRANSCRIPTS.json',
           'READING_PLAN.json','INSPECTION.json']
    plan=load(GEN/'READING_PLAN.json')
    names += [b['file'] for b in plan['batches']]
    return [pin(GEN/n, 'generated/'+n) for n in names]

def run(root):
    inputs=load(OUT/'INPUTS.json')
    assert inputs['messages']['access']=='NOT read or hashed yet'
    assert inputs['pre_Eye_checks']['status']=='PASS before any new Eye read/hash'
    assert pin(Path(__file__))['sha256']==inputs['execution_source']['sha256']
    assert Path(__file__).read_bytes()==(GEN/'EXECUTED_SOURCE.py').read_bytes()
    di=load(root/(DRAFT+'/INPUTS.json'));h,m,_,_=source_env(root,di)
    coverage=load(GEN/'KEY_COVERAGE.json')
    todo=[r for r in coverage['rows'] if r['capacity_status']=='NEW_DISTINCT_EXECUTE']
    # First Eye access only after prepared capacity/fixtures/source snapshot.
    eye_path=root/'data/derived/messages.json';eb=eye_path.read_bytes()
    assert sha(eb)==EYE_SHA
    messages=json.loads(eb)['messages'];assert list(messages)==MESSAGE_IDS
    inputs['messages']=pin(eye_path,'data/derived/messages.json')
    inputs['messages']['access']='Only after recorded pre-Eye source/capacity and controls. Public allnine already exposed; no blind claim.'
    save(OUT/'INPUTS.json',inputs)
    trans=[];per_key=[];totals=Counter()
    for row in todo:
        P,R,rank=row['P'],row['R'],row['rank']
        local=Counter();per_message=[]
        for name, msg in messages.items():
            cipher=msg['values'];assert len(cipher)>=16
            assert all(isinstance(x,int) and 0<=x<=82 for x in cipher)
            d=m['decode'](cipher,R,rank);plain=d['plain_indices'];body=plain[15:]
            q=[((rank[b]-rank[a])%83)-1 if (rank[b]-rank[a])%83 else None for a,b in zip(cipher,cipher[1:])]
            assert q==d['encoded_indices'] and oracle_q(q,-1)==plain
            assert len(plain)==len(cipher)-1 and len(body)==len(cipher[16:])
            wire_exact=m['wire_diagnostics'](cipher[0],d['distances'],R,rank)==cipher[1:]
            ordinary=None if any(x is None for x in plain) else m['encode'](cipher[0],plain,R,rank)==cipher
            carried=None if any(x is None for x in plain[14:]) else m['body_encode'](cipher[:16],plain,R,rank)==cipher[16:]
            assert wire_exact and ordinary is not False and carried is not False
            numbers={'message':name,'frames':1,'full_slots':len(plain),'header_slots':15,'body_slots':len(body),
                'unknown_full_slots':sum(x is None for x in plain),'unknown_body_slots':sum(x is None for x in body),
                'unsupported_d0_events':d['distances'].count(0),
                'ordinary_full_roundtrips':int(ordinary is True),
                'carried_body_roundtrips':int(carried is True),'wire_diagnostic_roundtrips':int(wire_exact),
                'identity_singletons':int(len(plain)%2==1)}
            rec={'key_id':row['key_id'],'message':name,'seed_c0_metadata':cipher[0],
                'body_seed_c15':cipher[15],'carried_plain_p14_index':plain[14],
                'full_plaintext_ranks':plain,'full_decoded_excluding_c0':m['text'](plain,P),
                'header15':m['text'](plain[:15],P),'body':m['text'](body,P),
                'unknown_full_indices':[i for i,x in enumerate(plain) if x is None],
                'unsupported_d0_cipher_indices':[i+1 for i,x in enumerate(q) if x is None],
                'exact_ordinary_full_reencryption':ordinary,'exact_carried_body_reencryption':carried,
                'exact_wire_diagnostic_only':wire_exact, **numbers}
            trans.append(rec);per_message.append(numbers)
            local.update({k:v for k,v in numbers.items() if k!='message'})
        per_key.append({'key_id':row['key_id'],'derived_tuple_sha256':row['derived_tuple_sha256'],
                        'per_message':per_message,**dict(local)})
        totals.update(local)
    save(GEN/'TRANSCRIPTS.json',{'key_ids':[r['key_id'] for r in todo],'readouts':trans})
    save(GEN/'COUNTS.json',{'totals':dict(totals),'per_key':per_key})
    batches=[]
    for start in range(0,len(todo),7):
        ids=[r['key_id'] for r in todo[start:start+7]]
        n=len(batches)+1;filename=f'READ_{n:03d}.txt'
        lines=['FULL plaintext retained; c0 metadata is separate. <BODY> marks15 decoded header slots, not plaintext.']
        for key in ids:
            lines.append('KEY '+key)
            for r in trans:
                if r['key_id']==key:
                    lines.append(r['message']+' c0='+str(r['seed_c0_metadata'])+
                                 ' FULL: '+r['header15']+'<BODY>'+r['body'])
        (GEN/filename).write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
        batches.append({'batch':n,'file':filename,'key_ids':ids,'full_outputs':len(ids)*9,
                        'pin':pin(GEN/filename,'generated/'+filename)})
    save(GEN/'READING_PLAN.json',{'executed_key_ids':[r['key_id'] for r in todo],'batches':batches,
                                 'all_messages_each':MESSAGE_IDS})
    save(GEN/'INSPECTION.json',{'acknowledged_batches':[],'inspected_key_ids':[],
                              'coherent_passages':0,'manual_assertion_only':True})
    finalize()
    print(json.dumps({'stage':'COMPUTED','new_pairs':len(todo),'counts':dict(totals),
                      'reading_batches':len(batches)},ensure_ascii=True))

def emit(n):
    plan=load(GEN/'READING_PLAN.json');b=next(b for b in plan['batches'] if b['batch']==n)
    raw=(GEN/b['file']).read_bytes()
    assert len(raw)==b['pin']['bytes'] and sha(raw)==b['pin']['sha256']
    print('BATCH '+str(n))
    print(raw.decode(),end='')

def ack(n):
    plan=load(GEN/'READING_PLAN.json');b=next(b for b in plan['batches'] if b['batch']==n)
    i=load(GEN/'INSPECTION.json')
    assert n not in i['acknowledged_batches']
    assert n==len(i['acknowledged_batches'])+1
    i['acknowledged_batches'].append(n);i['inspected_key_ids']+=b['key_ids']
    i['assessment']='All acknowledged full strings including header15 and carried body read; no substantive coherent FI/EN. Isolated fragments/validity insufficient.'
    save(GEN/'INSPECTION.json',i)
    print('MANUAL ACK',n,len(b['key_ids']),'keys',b['full_outputs'],'full/header/body strings')

def finalize():
    inputs=load(OUT/'INPUTS.json');cov=load(GEN/'KEY_COVERAGE.json')['rows']
    counts=load(GEN/'COUNTS.json');plan=load(GEN/'READING_PLAN.json');ins=load(GEN/'INSPECTION.json')
    read=ins['inspected_key_ids'];left=[k for k in plan['executed_key_ids'] if k not in read]
    result={'date':'2026-10-11','tier':1,
      'status':'NOTHING: all new distinct outputs manually read' if not left else 'UNCLEAR: computed outputs await manual reading',
      'source_literal_rows':25,'prior_tuple_constructions':20,
      'coverage_counts':inputs['coverage_counts'],'new_executed_family_literal_pairs':len(plan['executed_key_ids']),
      'new_cipher_models':0,'rules_per_executed_key':1,'counts':counts['totals'],
      'pre_Eye_checks':inputs['pre_Eye_checks'],'method':METHOD,
      'execution_source':inputs['execution_source'],
      'manual_inspection':{'complete':not left,'inspected_key_ids':read,'unread_key_ids':left,
        'keys_read':len(read),'full_outputs_read':len(read)*9,
        'header15_outputs_read':len(read)*9,'body_outputs_read':len(read)*9,
        'coherent_passages':ins['coherent_passages'],'all9_exposed':True,
        'method':'Every full/header/body string reaches assistant context in named bounded reading batches; manual acknowledgements after reading.'},
      'nulls':0,'scores':0,'p_value':None,
      'limits':'Only fixed prepared current-English fields and unchanged rectangle/nonhold rule. Unverified October wording/runtime newline behavior. No universal cipher exclusion, fitted-key recovery, fresh validation or authored82 adaptation claim. Alias rows execute0 and inherit only named prior/representative inspection.',
      'artifacts':manifests(),'regenerate':REGEN,
      'dependencies':'Python3 standard library, exact pinned pure project AST; human reading acknowledgements require actual reading.'}
    result['numeric_line']=f"25 literal rows;{len(plan['executed_key_ids'])} new distinct pairs/{len(plan['executed_key_ids'])*9} full outputs;{len(read)} keys/{len(read)*9} full+header15+body read;{len(left)} unread;{ins['coherent_passages']} coherent;0 new cipher models."
    save(OUT/'RESULT.json',result)
    per={r['key_id']:r for r in counts['per_key']}
    lines=['# Current-English tablet rectangle-pair keys','',
      f"25 source-field rows; {len(plan['executed_key_ids'])} new pairs, {len(read)} inspected keys/{len(read)*9} full/header15/body outputs, {len(left)} unread. One unchanged rule; no scores/nulls/new model.",
      '','| key / source field | normalized length / SHA256 | derived tuple / coverage | executions / reading | result |',
      '|---|---|---|---|---|']
    for r in cov:
        k=r['key_id'];status=r['capacity_status']
        if status=='NEW_DISTINCT_EXECUTE':
            result_text='NOTHING: all9 full/header/body read' if k in read else 'UNCLEAR: computed, not read'
            action='1 / all9 read' if k in read else '1 / unread'
        elif status=='PRIOR_DERIVED_ALIAS_NO_EXECUTION':
            result_text='PRIOR NOTHING only: same exact model already read';action='0 / prior9 read'
        elif status=='WITHIN_CURRENT_ALIAS_NO_EXECUTION':
            result_text='NOTHING via read representative' if r['representative'] in read else 'UNCLEAR: representative unread'
            action='0 / alias '+r['representative']
        else:
            result_text='UNCLEAR: unsupported literal characters; no stripping';action='0 / unread'
        origin=','.join(r['localization_keys'])
        fp=r.get('derived_tuple_sha256','UNKNOWN')
        lines.append(f"| {k} / {origin} | {r['normalized_length']} / {r['normalization_sha256']} | {fp} / {status}"+(
            ' / '+r['representative'] if status!='NEW_DISTINCT_EXECUTE' and 'representative' in r else '')+
            f" | {action} | {result_text} |")
    (OUT/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print(result['numeric_line'])

def main():
    p=argparse.ArgumentParser();p.add_argument('--root-inputs',type=Path,default=ROOT_DEFAULT)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--prepare',action='store_true');g.add_argument('--run',action='store_true')
    g.add_argument('--emit',action='store_true');g.add_argument('--ack',action='store_true')
    g.add_argument('--finalize',action='store_true');p.add_argument('--batch',type=int)
    a=p.parse_args()
    if a.prepare:prepare(a.root_inputs.resolve())
    elif a.run:run(a.root_inputs.resolve())
    elif a.emit:emit(a.batch)
    elif a.ack:ack(a.batch)
    else:finalize()

if __name__=='__main__':
    main()

