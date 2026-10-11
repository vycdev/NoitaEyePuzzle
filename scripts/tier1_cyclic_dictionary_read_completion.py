"""Read completion of ONE already-computed cyclic ciphertext-autokey setting.

Portable cohorts index the globally deduplicated unread source-order list.
No new family/key/settings pairs, scorer, null, fit, or automatic readability.
Stages: prepare; run --start N --stop M (exclusive); read --start N --stop M;
mark --start N --stop M after actually reading; finalize.
"""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
from pathlib import Path
import unicodedata

DATE = '2026-10-11'
UNKNOWN = '\ufffd'
CANONICAL = ''.join(sorted(' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789\u00c5\u00c4\u00d6\u00e5\u00e4\u00f6.,:;!?\'-"()/='))
assert len(CANONICAL) == len(set(CANONICAL)) == 82
RULE = dict(construction='numeric_mixed', letter_order='keyword_mixed', primer='zero',
            sign=1, frame='full', primer_rank=0)
PREFIX = 'results/tier1_printable_keyword_autokey_20261010/'
CURRENT = 'results/tier1_current_tablet_cyclic_keys_20261011/'
PACKET = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
MODEL = 'scripts/tier1_printable_keyword_autokey.py'
MODEL_LF_SHA = '21b0d84c4bff112aa5bcd445fd2a2823894f9a4f753e41850cbc3aea17274797'
HELPER = 'scripts/tier1_keyword_autokey.py'
READS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
         PREFIX+'INPUTS.json', PREFIX+'RESULT.json', PREFIX+'KEY_TRIAL_ROWS.md',
         MODEL, HELPER, PREFIX+'generated/KEY_CASE_COUNTS.json',
         PREFIX+'generated/BOUNDED_TRANSCRIPTS.json', PACKET,
         CURRENT+'INPUTS.json', CURRENT+'RESULT.json', CURRENT+'READING.json',
         CURRENT+'generated/TRANSCRIPTS.json']
PINS = {PACKET:'40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835',
        HELPER:'67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817',
        MODEL:'a301a99f96d0ede101dcce4503f358af5cd76aff0aef2e2627cb116508f0d0c9',
        PREFIX+'generated/KEY_CASE_COUNTS.json':'95d865b7256dcc8762d6fec95f9fa3023c48088cfc9f224688f2be9e78f54892',
        PREFIX+'generated/BOUNDED_TRANSCRIPTS.json':'899a1b08b99eeb374ec68f1414fb4053190fed1f7d8abc6dbbf30d068e51bd85',
        CURRENT+'generated/TRANSCRIPTS.json':'bbdadcc0ed61deb59bc801af9ac65da74e99dad500957de26d180baa5d124430',
        'data/derived/messages.json':'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
AST_PINS = dict(alphabet='1ebb9bd3adce3d4e81dffb7399b2b1d8edcf6e5d97eb09303d8920519d3f8d9c',
                invert='28df100e53deb468d8fdf1bd25f806915ac1fa254aff9aac260b4425689ad9e6',
                decrypt='16518e76a8e74901c3d7ae6ff06f8f8f6dfb4abd8c18692730ff6780767c0c20',
                encrypt='1a884cd0dff999e98ee63db392ab60d5eb507a875f5549cdd6ba87beab431b20',
                order_for='404617fb2932a5b0073ee3567f8b32f9d413bed572c2af8efd4138fc3c5f9e18')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def pin(p, relative=None):
    b = p.read_bytes()
    return dict(path=relative or str(p), bytes=len(b), sha256=sha(b),
                canonical_LF_sha256=sha(b.replace(b'\r\n', b'\n').replace(b'\r', b'\n')))


def save(p, o):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')


def load(p):
    return json.loads(p.read_bytes())


def verified(root, rel):
    p = root/rel
    b = p.read_bytes()
    if rel in PINS:
        # Git canonicalizes this historical source's mixed CRLF/LF endings.
        # Accept only its separately pinned LF bytes; keep the UTF-8 BOM.
        exact = sha(b) == PINS[rel]
        canonical_model = rel == MODEL and sha(b.replace(b'\r\n', b'\n')) == MODEL_LF_SHA
        assert exact or canonical_model, ('raw/canonical pin mismatch', rel)
    return b


def guarded(root):
    ns = dict(CANONICAL=CANONICAL)
    guards = {}
    for rel, wanted in [(HELPER, {'alphabet', 'invert', 'decrypt', 'encrypt'}),
                        (MODEL, {'order_for'})]:
        b = verified(root, rel)
        tree = ast.parse(b.decode('utf-8-sig'))
        funcs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted]
        assert {n.name for n in funcs} == wanted
        for n in funcs:
            assert not n.decorator_list
            assert not any(isinstance(x, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for x in ast.walk(n))
            for x in ast.walk(n):
                if isinstance(x, ast.Call):
                    name = x.func.id if isinstance(x.func, ast.Name) else x.func.attr if isinstance(x.func, ast.Attribute) else ''
                    assert name not in {'open','read_text','read_bytes','write_text','write_bytes','exec','eval','compile','__import__'}
            h = sha(ast.dump(n, include_attributes=False).encode())
            assert h == AST_PINS[n.name], ('AST mismatch', n.name)
            guards[n.name] = h
        exec(compile(ast.Module(body=funcs, type_ignores=[]), rel+' [guarded pure functions]', 'exec'), ns)
    return ns, guards


def construction(key, h):
    D = h['alphabet'](key, 'numeric_mixed')
    P = h['order_for'](key, 'keyword_mixed')
    tup = [D, P, 0, 1, 'full']
    return D, P, sha(json.dumps(tup, ensure_ascii=False, separators=(',', ':')).encode())


def independent_encode(values, D, previous=0):
    out = []
    state = previous
    for p in values:
        state = (state+p)%83
        out.append(D[state])
    return out


def independent_decode(cipher, D, previous=0):
    R = {c:i for i,c in enumerate(D)}
    out = []
    for c in cipher:
        out.append((R[c]-previous)%83)
        previous = R[c]
    return out


def text(values, P):
    return ''.join(P[p-1] if p else UNKNOWN for p in values)


def parse_wire(s, P):
    return [0 if c == UNKNOWN else P.index(c)+1 for c in s]


def ordinary(s, P, D, previous=0):
    if UNKNOWN in s:
        return None
    return independent_encode([P.index(c)+1 for c in s], D, previous)


def fixtures(entries, h):
    known = ['THE NOITA EYES ARE STILL UNSOLVED. SAME KEY AND RESET FOR ALL NINE!',
             'V\u00c4IN\u00c4M\u00d6INEN JA ILMARINEN. SAMPO EI OLE RATKAISU!']
    n = 0
    for e in entries[:8]:
        D,P,_ = construction(e['normalized'], h)
        R = h['invert'](D)
        for s in known:
            v = [P.index(c)+1 for c in s]
            c = independent_encode(v,D)
            assert h['encrypt'](v,D,0,1) == c
            assert h['decrypt'](c,R,0,1) == independent_decode(c,D) == v
            assert text(v,P) == s
            assert ordinary(s,P,D) == c
            assert ordinary(s[16:],P,D,R[c[15]]) == c[16:]
            assert h['decrypt'](c[16:],R,R[c[15]],1) == v[16:]
            assert all(a != b for a,b in zip(c,c[1:]))
            c2 = independent_encode(v,D,11)
            assert {(R[b]-R[a])%83 for a,b in zip(c,c2)} == {11}
            n += 1
        v = [0,1,82,0,26]
        c = independent_encode(v,D)
        s = text(v,P)
        assert s[0] == s[3] == UNKNOWN and len(s) == len(v)
        assert h['decrypt'](c,R,0,1) == v
        assert ordinary(s,P,D) is None
        assert independent_encode(parse_wire(s,P),D) == c
        assert text([P.index('?')+1],P) == '?' != UNKNOWN
        assert len(set(independent_encode([1]*83,D))) == 83
    return dict(status='PASS', known_FI_EN_full_and_carried_checks=n,
                reserved_UNKNOWN_distinct_from_literal_questionmark=True,
                reserved_wire_replay_not_ordinary=True, no_adjacent_nonzero=True,
                shared_reset=True, conditional_rank_translation_isomorphism=True,
                all83_reach=True, independent_literal_oracle=True,
                scope='Known supplied-key implementation controls, no recovery gate/blinding claim.')


def prepared(root, out):
    inputs = load(out/'INPUTS.json')
    assert pin(Path(__file__))['sha256'] == inputs['execution_source']['sha256'], 'Stopped helper changed; preserve execution snapshot and disclose correction.'
    for rel, rec in inputs['input_manifest'].items():
        assert pin(root/rel)['sha256'] == rec['sha256'], ('prepared input changed',rel)
    global_keys = load(out/'generated/GLOBAL_UNREAD_KEYS.json')
    return inputs, global_keys


def prepare(root, out):
    assert not (out/'INPUTS.json').exists(), 'Use a fresh output folder; never overwrite completed preparation.'
    records = {rel:pin(root/rel,rel) for rel in READS}
    for rel in PINS:
        if rel != 'data/derived/messages.json':
            verified(root,rel)
    original = load(root/(PREFIX+'INPUTS.json'))
    assert original['canonical_inventory'] == CANONICAL
    assert original['human_inspection']['selected_full_transcripts'] == 31
    result = load(root/(PREFIX+'RESULT.json'))
    for name in ['generated/KEY_CASE_COUNTS.json','generated/BOUNDED_TRANSCRIPTS.json']:
        assert records[PREFIX+name]['sha256'] == result['generated_manifest'][name]['sha256']
    packet = load(root/PACKET)
    entries = packet['keys']
    assert len(entries) == 1176
    for e in entries:
        assert sha(e['normalized'].encode()) == e['normalization_sha256']
        assert e['normalized'] == ' '.join(unicodedata.normalize('NFC',unicodedata.normalize('NFC',e['literal']).upper()).split())
    h, guards = guarded(root)
    checks = fixtures(entries,h)
    counts = load(root/(PREFIX+'generated/KEY_CASE_COUNTS.json'))
    assert len(counts['keys']) == 1176
    columns = counts['case_columns']
    count_by = {e['key_id']:e for e in counts['keys']}
    seen = {}; representatives = []; aliases = []
    for e in entries:
        D,P,t = construction(e['normalized'],h)
        rec = count_by[e['id']]
        assert rec['normalized'] == e['normalized']
        assert rec['book_sha256']['numeric_mixed'] == sha(json.dumps(D,separators=(',',':')).encode())
        assert rec['book_sha256']['keyword_mixed'] == sha(P.encode())
        vectors = [v for v in rec['case_counts'] if v[:6] == [0,1,0,1,0,0]]
        assert len(vectors) == 1
        item = dict(key_id=e['id'], literal=e['literal'], normalized=e['normalized'],
                    source_index=len(representatives)+len(aliases), tuple_sha256=t,
                    D=D,P82=P, fixed_count_vector=dict(zip(columns,vectors[0])))
        if t in seen:
            item['alias_of'] = seen[t]; aliases.append(item)
        else:
            seen[t] = e['id']; representatives.append(item)
    bounded = load(root/(PREFIX+'generated/BOUNDED_TRANSCRIPTS.json'))
    old_exact = []
    for rec in bounded:
        if rec['setting'] == RULE:
            D,P,t = construction(rec['normalized'],h)
            assert P == rec['exact_inventory']
            old_exact.append(dict(tuple_sha256=t,key_id=rec['key_id'],source='old exact-setting bounded transcript'))
    cur = load(root/(CURRENT+'RESULT.json'))
    reading = load(root/(CURRENT+'READING.json'))
    curtexts = load(root/(CURRENT+'generated/TRANSCRIPTS.json'))
    assert cur['all_outputs_read'] and reading['FULL_outputs_read'] == 108
    assert reading['coherent_Finnish_English_passages'] == 0
    assert cur['generated_manifest']['generated/TRANSCRIPTS.json']['sha256'] == records[CURRENT+'generated/TRANSCRIPTS.json']['sha256']
    current_exact = []
    for rec in curtexts:
        row = next(x for x in cur['rows'] if x['key_id'] == rec['key_id'])
        assert row['alias_of'] is None and row['new_executions'] == 1
        D,P,t = construction(rec['normalized'],h)
        current_exact.append(dict(tuple_sha256=t,key_id=rec['key_id'],source='current-tablet new tuple fully read'))
    prior = {x['tuple_sha256']:x for x in old_exact+current_exact}
    already = [dict(key_id=x['key_id'],tuple_sha256=x['tuple_sha256'],prior=prior[x['tuple_sha256']])
               for x in representatives if x['tuple_sha256'] in prior]
    unread = [x for x in representatives if x['tuple_sha256'] not in prior]
    for i,x in enumerate(unread):
        x['unread_ordinal'] = i
    source = pin(Path(__file__),'scripts/tier1_cyclic_dictionary_read_completion.py')
    duplicate = dict(literal_keys=1176,distinct_fixed_tuples=len(representatives),derived_aliases=len(aliases),
                     old_bounded_exact_setting_sets=len(old_exact),current_new_read_sets=len(current_exact),
                     exact_read_dictionary_tuples=len(already),global_unread_distinct_tuples=len(unread),
                     current_alias_read_credit=0,new_cipher_pairs=0)
    inputs = dict(date=DATE,tier=1,purpose='Read completion of previously computed finite dictionary/settings; zero new pairs.',
                  method=RULE,recurrence='p=(R(c)-previous_rank)%83; previous_rank=R(c), starts0. p1..82=P82[p-1], p0=UNKNOWN.',
                  framing='c0 decoded at full reset; all16 header actions carry; body starts decoded slot16, no reset.',
                  ordinary_rule='Parse exact rendered characters into nonzero residues. UNKNOWN cannot be ordinary text. Numerical wire replay includes reserved0 separately.',
                  exact_read_allowlist=READS+['data/derived/messages.json'],input_manifest=records,
                  guarded_AST_sha256=guards,fixtures=checks,duplicate_reconciliation=duplicate,
                  execution_source=source,global_unread_selection='First occurrence of each exact(D,P82,0,+1,full) tuple in1176 packet source order, minus explicitly exact-setting read tuples only.',
                  count_reproduction='Original fixed-case fields valid_slots/slots/all_valid_frame_mask/unknown_slots/per_message_unknown checked before new reading; no diagnostic probe executed.',
                  first_cohort=dict(start_inclusive=0,stop_exclusive=48),
                  status='Prepared before opening original messages; controls PASS.',
                  regeneration=['python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root . --out <cohort-directory> --stage prepare',
                                'python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root . --out <cohort-directory> --stage run --start 0 --stop 48',
                                'python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --out <cohort-directory> --stage read --start <ordinal> --stop <exclusive-ordinal>',
                                'After actually reading: repeat --stage mark with identical range; then --stage finalize.'],
                  limitations=['All nine messages previously exposed; not blind.','Exactly one existing setting, no family exclusion.','Complete82 validity expected, not SIGNAL.','Uninspected tuples stay UNCLEAR.','No old CLI/scorer/null/fit or source/game execution.'])
    save(out/'generated/GLOBAL_UNREAD_KEYS.json',unread)
    save(out/'generated/ALIASES.json',aliases)
    save(out/'generated/ALREADY_EXACT_READ.json',already)
    save(out/'generated/FIXTURES.json',checks)
    (out/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    save(out/'INPUTS.json',inputs)
    print(json.dumps(dict(prepared=duplicate,execution_source=source),ensure_ascii=False))


def run(root,out,start,stop):
    inputs,glob = prepared(root,out)
    assert 0 <= start < stop <= len(glob)
    assert not (out/'generated/TRANSCRIPTS.json').exists(), 'One disjoint range per output directory.'
    h,_ = guarded(root)
    fixtures([dict(normalized=x['normalized']) for x in glob[:8]],h)
    # Original message access follows saved pre-Eye preparation and all fixtures.
    eye = verified(root,'data/derived/messages.json')
    obj = json.loads(eye)
    names = list(obj['messages']); bodies = [obj['messages'][n]['values'] for n in names]
    assert len(names) == 9 and list(map(len,bodies)) == [99,103,118,102,137,124,119,120,114]
    assert set(c for b in bodies for c in b) == set(range(83))
    assert all(all(a!=b for a,b in zip(v,v[1:])) for v in bodies)
    transcripts=[]; rows=[]
    for e in glob[start:stop]:
        D,P=e['D'],e['P82'];R=h['invert'](D)
        messages=[]; unknown=[];ordinary_full=ordinary_body=0
        for name,cipher in zip(names,bodies):
            v=h['decrypt'](cipher,R,0,1)
            assert v == independent_decode(cipher,D)
            s=text(v,P); H=s[:16]; B=s[16:]
            assert H+B == s and len(s)==len(cipher)
            wire=independent_encode(parse_wire(s,P),D)
            bwire=independent_encode(parse_wire(B,P),D,R[cipher[15]])
            assert wire == cipher and bwire == cipher[16:]
            fullordinary=ordinary(s,P,D)
            bodyordinary=ordinary(B,P,D,R[cipher[15]])
            if fullordinary is not None:
                assert fullordinary == cipher;ordinary_full += 1
            if bodyordinary is not None:
                assert bodyordinary == cipher[16:];ordinary_body += 1
            u=[i for i,c in enumerate(s) if c==UNKNOWN];unknown.append(len(u))
            messages.append(dict(message=name,FULL=s,HEADER16=H,BODY=B,UNKNOWN_positions=u,
                                 full_wire_replay=True,carried_body_wire_replay=True,
                                 ordinary_full_reencrypt=fullordinary is not None,
                                 ordinary_carried_body_reencrypt=bodyordinary is not None))
        expected=e['fixed_count_vector'];mask=sum((1<<i) for i,n in enumerate(unknown) if n==0)
        observed=dict(valid_slots=sum(map(len,bodies))-sum(unknown),slots=sum(map(len,bodies)),
                      all_valid_frame_mask=mask,unknown_slots=sum(unknown),per_message_unknown=unknown)
        assert all(observed[k] == expected[k] for k in observed), ('fixed-setting old count mismatch',e['key_id'])
        transcripts.append(dict(unread_ordinal=e['unread_ordinal'],key_id=e['key_id'],normalized=e['normalized'],
                                tuple_sha256=e['tuple_sha256'],messages=messages))
        rows.append(dict(unread_ordinal=e['unread_ordinal'],key_id=e['key_id'],tuple_sha256=e['tuple_sha256'],
                         status='UNCLEAR - not manually read',new_cipher_trials=0,reconstructed_existing_setting=1,
                         old_count_fields_reproduced=observed,full_wire_checks=9,carried_body_wire_checks=9,
                         ordinary_full_checks=ordinary_full,ordinary_carried_body_checks=ordinary_body))
    save(out/'generated/TRANSCRIPTS.json',transcripts)
    save(out/'generated/COMPLETION_ROWS.json',rows)
    save(out/'generated/INSPECTION.json',dict(start=start,stop=stop,read_ordinals=[],batches=[],coherent_passages=0))
    save(out/'RESULT.json',dict(date=DATE,tier=1,status='UNCLEAR - cohort reading pending',
                              global_preparation=inputs['duplicate_reconciliation'],cohort_start=start,cohort_stop=stop,
                              cohort_distinct_existing_models=stop-start,new_cipher_pairs=0,
                              reproduced_fixed_count_vectors=stop-start,
                              full_wire_checks=9*(stop-start),carried_body_wire_checks=9*(stop-start),
                              ordinary_full_checks=sum(x['ordinary_full_checks'] for x in rows),
                              ordinary_carried_body_checks=sum(x['ordinary_carried_body_checks'] for x in rows),
                              UNKNOWN_slots=sum(x['old_count_fields_reproduced']['unknown_slots'] for x in rows),
                              full_slots=sum(x['old_count_fields_reproduced']['slots'] for x in rows),
                              body_slots=sum(len(b)-16 for b in bodies)*(stop-start),
                              Eye_input=pin(root/'data/derived/messages.json','data/derived/messages.json'),
                              execution_source=inputs['execution_source'],regeneration=inputs['regeneration'],
                              remaining_global_unread_after_cohort=len(glob),limitations=inputs['limitations']))
    print(json.dumps(dict(reconstructed_existing_models=stop-start,outputs=9*(stop-start),
                          count_vector_checks=stop-start,ordinary_full=sum(x['ordinary_full_checks'] for x in rows),
                          ordinary_body=sum(x['ordinary_carried_body_checks'] for x in rows),
                          UNKNOWN_slots=sum(x['old_count_fields_reproduced']['unknown_slots'] for x in rows))))


def read(out,start,stop):
    recs=load(out/'generated/TRANSCRIPTS.json')
    chosen=[x for x in recs if start <= x['unread_ordinal'] < stop]
    assert len(chosen) == stop-start
    for e in chosen:
        print('\nORDINAL',e['unread_ordinal'],'KEY',e['key_id'],repr(e['normalized']))
        for m in e['messages']:
            assert m['HEADER16']+m['BODY'] == m['FULL']
            print(m['message']+' H16|BODY (together exact FULL):')
            print(m['HEADER16']+'|'+m['BODY'])
            if m['UNKNOWN_positions']:print('UNKNOWN',m['UNKNOWN_positions'])
    print('END COMPLETE RANGE',start,stop)


def mark(out,start,stop):
    ins=load(out/'generated/INSPECTION.json')
    assert ins['start'] <= start < stop <= ins['stop']
    assert not set(range(start,stop)) & set(ins['read_ordinals']), 'Do not duplicate reading credits.'
    ins['read_ordinals']=sorted(set(ins['read_ordinals'])|set(range(start,stop)))
    ins['batches'].append(dict(start_inclusive=start,stop_exclusive=stop,full_outputs=9*(stop-start),
                               header16_and_carried_body_outputs=9*(stop-start),
                               assessment='All displayed strings read in full with case/punctuation/UNKNOWN. No coherent sustained Finnish/English; isolated fragments not SIGNAL.'))
    save(out/'generated/INSPECTION.json',ins)
    print('READ',len(ins['read_ordinals']),'REMAINING',ins['stop']-ins['start']-len(ins['read_ordinals']))


def finalize(out):
    result=load(out/'RESULT.json');ins=load(out/'generated/INSPECTION.json')
    rows=load(out/'generated/COMPLETION_ROWS.json');glob=load(out/'generated/GLOBAL_UNREAD_KEYS.json')
    readset=set(ins['read_ordinals']); remaining=[r['unread_ordinal'] for r in rows if r['unread_ordinal'] not in readset]
    for r in rows:
        if r['unread_ordinal'] in readset:r['status']='NOTHING - all9 FULL/header16/body outputs read;0 coherent passages'
    save(out/'generated/COMPLETION_ROWS.json',rows)
    result.update(status='NOTHING - declared cohort read; global remaining UNCLEAR' if not remaining else 'UNCLEAR - incomplete cohort reading',
                  manually_read_existing_models=len(readset),manually_read_full_outputs=9*len(readset),
                  manually_read_header16_outputs=9*len(readset),manually_read_carried_body_outputs=9*len(readset),
                  coherent_passages=0,remaining_cohort_ordinals=remaining,
                  remaining_global_unread_after_cohort=len(glob)-len(readset),
                  exact_read_unread_ids=[x['key_id'] for x in glob if x['unread_ordinal'] not in readset],
                  inspection_manifest_field='generated_manifest')
    lines=['# Cyclic dictionary fixed-setting read completion','',
           'No new family/key/settings trials. One existing literal construction per row; independent supplied words1.',
           'FULL includes decoded c0; header16 carried to body. Reserved slots remain explicit.','',
           '|Unread ordinal|Original key ID|Tuple SHA prefix|Read result|Ordinary full/body|',
           '|---:|---|---|---|---:|']
    for r in rows:
        lines.append(f"|{r['unread_ordinal']}|{r['key_id']}|{r['tuple_sha256'][:16]}|{r['status']}|{r['ordinary_full_checks']}/9;{r['ordinary_carried_body_checks']}/9|")
    (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    names=['EXECUTED_SOURCE.py','GLOBAL_UNREAD_KEYS.json','ALIASES.json','ALREADY_EXACT_READ.json',
           'FIXTURES.json','TRANSCRIPTS.json','COMPLETION_ROWS.json','INSPECTION.json']
    result['generated_manifest']={'generated/'+n:pin(out/'generated'/n,'generated/'+n) for n in names}
    save(out/'RESULT.json',result)
    print(json.dumps({k:result[k] for k in ['status','manually_read_existing_models','manually_read_full_outputs','coherent_passages','remaining_global_unread_after_cohort']}))


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=Path('.'))
    ap.add_argument('--out',type=Path,default=Path(__file__).resolve().parents[1]/'results/tier1_cyclic_dictionary_read_completion_a_20261011')
    ap.add_argument('--stage',choices=['prepare','run','read','mark','finalize'],required=True)
    ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int,default=48)
    args=ap.parse_args();root=args.root.resolve();out=args.out.resolve()
    if args.stage=='prepare':prepare(root,out)
    elif args.stage=='run':run(root,out,args.start,args.stop)
    elif args.stage=='read':read(out,args.start,args.stop)
    elif args.stage=='mark':mark(out,args.start,args.stop)
    else:finalize(out)


if __name__=='__main__':main()
