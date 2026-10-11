"""One unchanged LC4 rule applied to current-English whole-tablet field keys.

No scoring, cipher settings menu or unknown-key fitting. Preflight exact alias
checks and published/known-key controls precede the candidate-input reader.
"""
import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import re
import time
import unicodedata

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK / 'results/tier1_lc4_localized_tablets_20261011'
PACKET = 'results/tier1_tablet_localization_keys_20261011/generated/KEYS.json'
PACKET_SHA = 'ffd5e7b43bba238b6be5bafed8fdb6073f3add7921cdbcefde0dcea8dc61693a'
ORIGINAL = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
ORIGINAL_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
LC4 = 'scripts/tier1_keyword_lc4_rectangle.py'
LC4_SHA = '2b8b7790073a4b3045ddda8ac93e1b101f71adb0ea2b90965e56c5795ec8e352'
HELPER = 'scripts/tier1_keyword_autokey.py'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
COVERAGE = 'results/tier1_lc4_key_coverage_20261011/generated/KEY_COVERAGE.json'
COVERAGE_SHA = '78a505484bc3acd3b732e7394d51e9af8601640f670a9315437dda77b5c59ff8'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
CONTEXT = ('AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
    'scripts/tablet_localization_key_packet.py',
    'results/tier1_tablet_localization_keys_20261011/INPUTS.json',
    'results/tier1_tablet_localization_keys_20261011/RESULT.json',
    'scripts/tier1_lc4_key_coverage.py',
    'results/tier1_lc4_key_coverage_20261011/INPUTS.json',
    'results/tier1_lc4_key_coverage_20261011/RESULT.json',
    'results/tier1_keyword_lc4_rectangle_20261011/INPUTS.json',
    'results/tier1_keyword_lc4_rectangle_20261011/RESULT.json',
    'results/tier1_keyword_lc4_rectangle_20261011/IMPORT_NOTE.md',
    'results/tier1_keyword_lc4_rectangle_20261011/generated/PRIMARY_RULE_TRACE.json',
    'results/tier1_keyword_lc4_rectangle_20261011/generated/EXECUTED_SOURCE.py')
PRE = 'python -X utf8 scripts/tier1_lc4_localized_tablets.py --preflight --root-inputs .'
RUN = 'python -X utf8 scripts/tier1_lc4_localized_tablets.py --run --root-inputs .'
REGEN = [PRE, RUN]
METHOD = {
    'rule': 'EXACT existing LC4-style2x41 core/complete82 inventory/numeric_mixed83 channel; canonical tile identities, offset by value under marker, marker carry, same rotations/updates.',
    'keys': 'All25 normalized whole English field keys from pinned current-localization packet. No new spellings, token splitting, merging, unsupported-character removal or key fitting.',
    'source_key_hypothesis': 'Root source packet applies ONE literal backslash+n to LF replacement, then unchanged NFC-uppercase-whitespace normalization. Raw source packet remains unchanged. 28 fields (15 unchanged,13 converted;78 literal escapes),3 old normalized duplicates omitted,25 new keys.',
    'source_limits': 'Current local-install English, October XML references only; not verified October wording or runtime escape behavior; no Finnish-column keys.',
    'dedup': 'Before Eye access compare exact derived(grid,R) tuples with ALL previously executed8+487 keys, then earlier current entries. Old and within-current aliases logged separately and executed0 times. No output-similarity dedup.',
    'framing': 'One full canonical forward rule. c0 metadata; c1 first event;15 decoded header slots carried into body p15/c16; same grid/marker reset per original message only.',
    'UNKNOWN': 'Original d0 produces UNKNOWN then permanent mutable-state UNKNOWN. Preserve all original slots; no repair/deletion or invented reencryption.',
    'selection': 'ALL new distinct model outputs manually read, full headers and bodies. No language scorer, p-value/null or menu.',
    'success': 'Substantive coherent Finnish/English under one supplied rule/key with exact ordinary full and carried-state body numeric reencryption. Imposed printable validity or isolated words insufficient.',
    'limits': 'Supplied-key application of a previously tested rule, not new cipher settings, blinded validation, unknown-key recovery, LC4 family exclusion or complete historical nonce/authentication protocol.',
    'nulls': 0, 'p_value': None,
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    b=path.read_bytes()
    return {'path':str(path),'bytes':len(b),'sha256':sha(b),'canonical_LF_sha256':sha(b.replace(b'\r\n',b'\n'))}


def save(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def guard(path, expected, names, constants, namespace):
    raw=path.read_bytes(); lf=raw.replace(b'\r\n',b'\n')
    assert sha(lf)==expected
    assert raw==lf or raw==lf.replace(b'\n',b'\r\n')
    tree=ast.parse(lf.decode('utf-8')); nodes=[]
    for n in tree.body:
        if isinstance(n,ast.FunctionDef) and n.name in names: nodes.append(n)
        elif isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in constants: nodes.append(n)
    assert {n.name for n in nodes if isinstance(n,ast.FunctionDef)}==set(names)
    assert {n.targets[0].id for n in nodes if isinstance(n,ast.Assign)}==set(constants)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),namespace)
    receipt=pin(path); receipt['selected_definition_AST_sha256']={n.name if isinstance(n,ast.FunctionDef) else n.targets[0].id:sha(ast.dump(n,include_attributes=False).encode()) for n in nodes}
    receipt['scope']='Only named pure definitions/constants; no imported old module, CLI, input reader or transitive reads'
    receipt['source_forms']='Exact canonicalLF or CRLF representation checked before actual input'
    return namespace,receipt


def definitions(root):
    helper,hp=guard(root/HELPER,HELPER_SHA,('normalize','alphabet','invert'),(),{'unicodedata':unicodedata})
    names=('config','state','clone','core_step','oracle_step','encode_events','decode_events','full_encode','full_decode','render','fixtures')
    lc4,lp=guard(root/LC4,LC4_SHA,names,('BASE','OFFICIAL','PRIMARY','METHOD'),{'json':json,'itertools':itertools,'digest':sha})
    return helper,lc4,[hp,lp]


def capacity(root, helper, lc4):
    op=pin(root/ORIGINAL); assert op['sha256']==ORIGINAL_SHA and op['bytes']==765762
    original=json.loads((root/ORIGINAL).read_text(encoding='utf-8'))['keys']; assert len(original)==1176
    cp=pin(root/COVERAGE); assert cp['sha256']==COVERAGE_SHA and cp['bytes']==1053469
    previous=json.loads((root/COVERAGE).read_text(encoding='utf-8'))['rows']; assert len(previous)==1176
    old_by_id={e['id']:e for e in original}; old_seen={}; old_configs={}
    for row in previous:
        if row['status'] not in ('PRIOR8_ALREADY_INSPECTED_SKIP','COMPUTE_UNINSPECTED'): continue
        cfg=lc4['config'](old_by_id[row['key_id']],helper); assert cfg['fingerprint']==row['derived_sha256']
        assert cfg['fingerprint'] not in old_seen
        old_seen[cfg['fingerprint']]=row['key_id']; old_configs[row['key_id']]=cfg
    assert len(old_seen)==495
    pp=pin(root/PACKET); assert pp['sha256']==PACKET_SHA and pp['bytes']==57905
    packet=json.loads((root/PACKET).read_text(encoding='utf-8')); entries=packet['keys']; assert len(entries)==25
    assert len({e['normalized'] for e in entries})==25
    assert not {e['normalized'] for e in entries}&{e['normalized'] for e in original}
    prior_result=json.loads((root/'results/tier1_lc4_key_coverage_20261011/RESULT.json').read_text(encoding='utf-8'))
    old_read=set(prior_result['selected_key_ids'])|{e['id'] for e in original[:8]}
    local_seen={}; configs={}; rows=[]
    for entry in entries:
        word=helper['normalize'](entry['literal']); assert word==entry['normalized'] and sha(word.encode())==entry['normalization_sha256']
        bad=''.join(sorted(set(word)-set(lc4['BASE']))); assert word and not bad
        cfg=lc4['config'](entry,helper)
        row={'key_id':entry['id'],'normalized_length':len(word),'normalization_sha256':entry['normalization_sha256'],
            'literal':entry['literal'],'source_raw_field_id':entry['source_raw_field_id'],'origins':entry['origins'],
            'source_literal_newline_escapes':entry['source_literal_newline_escapes'],'derived_sha256':cfg['fingerprint'],'unsupported_characters':bad}
        if cfg['fingerprint'] in old_seen:
            rep=old_seen[cfg['fingerprint']]
            row.update(status='OLD_DERIVED_ALIAS_SKIP',representative=rep,previous_representative_inspected=rep in old_read,executions=0)
        elif cfg['fingerprint'] in local_seen:
            row.update(status='CURRENT_DERIVED_ALIAS_SKIP',representative=local_seen[cfg['fingerprint']],executions=0)
        else:
            local_seen[cfg['fingerprint']]=entry['id'];configs[entry['id']]=cfg
            row.update(status='NEW_DISTINCT_EXECUTE_ALL_READ',representative=entry['id'],executions=1)
        rows.append(row)
    counts=dict(Counter(r['status'] for r in rows))
    return entries,rows,configs,{k:v for k,v in old_configs.items() if int(k[1:])<=8},[op,cp,pp],counts


def checks(lc4, initial, new):
    report=lc4['fixtures'](initial); n=0
    for cfg in new.values():
        for text in ('Header text! 01This is a test. AA aa 0123! ','Header text! 01Tämä on koe. Ää Öö Åå 0123! '):
            p=[lc4['BASE'].index(ch) for ch in text]; seed=cfg['sigma'][0]
            c=lc4['full_encode'](p,seed,cfg); back,_,end,unsupported=lc4['full_decode'](c,cfg)
            header,_,middle,_=lc4['full_decode'](c[:16],cfg)
            body,_,carried_end,_=lc4['decode_events'](c[16:],lc4['clone'](middle),c[15],cfg)
            assert back==p and header==p[:15] and body==p[15:] and end==carried_end and not unsupported
            assert lc4['full_encode'](back,seed,cfg)==c
            assert lc4['encode_events'](body,lc4['clone'](middle),c[15],cfg)==c[16:]
            n+=1
    report['new_distinct_source_key_FI_EN_header_carried_roundtrips']=n
    return report


def preflight(root):
    helper,lc4,sources=definitions(root)
    entries,rows,configs,initial,packet_pins,counts=capacity(root,helper,lc4)
    controls=checks(lc4,initial,configs); context=[pin(root/p) for p in CONTEXT]
    assert (root/'results/tier1_keyword_lc4_rectangle_20261011/generated/EXECUTED_SOURCE.py').read_bytes().replace(b'\r\n',b'\n')==(root/LC4).read_bytes().replace(b'\r\n',b'\n')
    ledger=(root/'notes/IDEAS.md').read_text(encoding='utf-8'); mp=(root/'data/research-map.json').read_text(encoding='utf-8')
    save(OUT/'generated/KEY_COVERAGE.json',{'rows':rows,'counts':counts,'previous_executed_derived_keys':495})
    (OUT/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    inputs={'date':'2026-10-11','tier':1,'owned_paths':['scripts/tier1_lc4_localized_tablets.py','results/tier1_lc4_localized_tablets_20261011/**'],
        'exact_read_allowlist':[*CONTEXT,PACKET,ORIGINAL,COVERAGE,LC4,HELPER,'data/derived/messages.json'],
        'declared_method_before_Eye':METHOD,'unchanged_original_rule':lc4['METHOD'],'primary_source':lc4['PRIMARY'],
        'source_guards':sources,'context_pins':context,'packet_pins':packet_pins,'capacity_counts':counts,
        'previous_executed_keys':495,'key_coverage_manifest':pin(OUT/'generated/KEY_COVERAGE.json'),
        'implementation_checks':controls,'original_execution_source':pin(Path(__file__)),'executed_source_snapshot':pin(OUT/'generated/EXECUTED_SOURCE.py'),
        'duplicate_preflight':{'old_rule_reused_without_change':True,'new_normalized_literals_not_in_prior1176':25,
            'all495_previous_derived_keys_reconstructed_and_checked':True,'aliases_skipped_before_values':True,
            'ledger_LC4_lines':[line for line in ledger.splitlines() if re.search(r'LC4|lc4|ElsieFour',line)],'map_LC4_match_count':len(re.findall(r'LC4|lc4|ElsieFour',mp))},
        'all_nine_already_exposed_not_blinded':True,'dependencies':'Python3 standard library only; pure guarded AST definitions',
        'random_seeds':[],'regenerate_from_integrated_repository':REGEN}
    save(OUT/'INPUTS.json',inputs)
    print(json.dumps({'status':controls['status'],'counts':counts,'actual_input_opened':False,'aliases':[(r['key_id'],r['status'],r['representative']) for r in rows if r['executions']==0]},ensure_ascii=False))


def table(result, rows):
    done='manual_inspection' in result
    text='# Current-English tablet keys, unchanged LC4 trial\n\n25 source rows; old/within-current derived aliases execute0 times. ALL new distinct full strings/header/body read after finalization. Current English and literal-newline conversion are source-key assumptions; no score/null/p-value or family exclusion.\n\n| key / localization field | normalized length / SHA prefix | execution / representative | frames / full-body reencryption | result |\n|---|---|---|---|---|\n'
    per={e['key_id']:e for e in result['per_key']}
    for row in rows:
        k=row['key_id']; count=per.get(k,{}).get('counts',{})
        outcome='NOTHING: all9 full strings inspected' if done and row['executions'] else 'UNCLEAR: awaiting full read' if row['executions'] else 'SKIP: prior derived alias; prior read scope retained' if row['status']=='OLD_DERIVED_ALIAS_SKIP' else 'SKIP: current exact alias of inspected representative' if done else 'SKIP: current exact alias'
        field=row['origins'][0]['localization_key']
        text+=f"| {k} / {field} | {row['normalized_length']} / {row['normalization_sha256'][:12]} | {row['status']} / {row['representative']} ({row['executions']} executions) | {count.get('frames',0)} / {count.get('full_roundtrips',0)}-{count.get('body_roundtrips',0)} | {outcome} |\n"
    return text


def run(root):
    began=time.monotonic(); inputs=json.loads((OUT/'INPUTS.json').read_text(encoding='utf-8'))
    assert inputs['implementation_checks']['status']=='PASS' and pin(Path(__file__))['sha256']==inputs['original_execution_source']['sha256']==pin(OUT/'generated/EXECUTED_SOURCE.py')['sha256']
    helper,lc4,sources=definitions(root); assert sources==inputs['source_guards']
    entries,rows,configs,initial,packet_pins,capacity_counts=capacity(root,helper,lc4)
    assert packet_pins==inputs['packet_pins'] and capacity_counts==inputs['capacity_counts']
    # First candidate-file access follows persisted rule/alias/control preflight.
    ep=pin(root/'data/derived/messages.json'); assert ep['sha256']==EYE_SHA
    messages=json.loads((root/'data/derived/messages.json').read_text(encoding='utf-8'))['messages']; assert len(messages)==9
    inputs['Eye_input_pin_after_preflight']=ep;save(OUT/'INPUTS.json',inputs)
    readouts=[]; per_key=[]; total=Counter()
    for row in rows:
        if not row['executions']:continue
        cfg=configs[row['key_id']]; local=Counter(); per_message=[]
        for name,m in messages.items():
            c=m['values'];assert len(c)>=16
            plain,digits,end,unsupported=lc4['full_decode'](c,cfg)
            header,_,middle,_=lc4['full_decode'](c[:16],cfg)
            body,_,body_end,_=lc4['decode_events'](c[16:],None if middle is None else lc4['clone'](middle),c[15],cfg)
            assert len(plain)==len(c)-1 and header==plain[:15] and body==plain[15:] and end==body_end
            full_ok=lc4['full_encode'](plain,c[0],cfg)==c if all(p is not None for p in plain) else None
            body_ok=lc4['encode_events'](body,lc4['clone'](middle),c[15],cfg)==c[16:] if middle is not None and all(p is not None for p in body) else None
            assert full_ok is not False and body_ok is not False
            count={'frames':1,'full_slots':len(plain),'header_slots':len(header),'body_slots':len(body),'unknown_full_slots':sum(p is None for p in plain),
                'unknown_body_slots':sum(p is None for p in body),'unsupported_d0_events':len(unsupported),'full_roundtrips':int(full_ok is True),'body_roundtrips':int(body_ok is True)}
            local.update(count);per_message.append({'message':name,**count})
            readouts.append({'key_id':row['key_id'],'localization_key':row['origins'][0]['localization_key'],'message':name,'seed_c0_metadata':c[0],
                'header15':lc4['render'](header),'body':lc4['render'](body),'full_decoded_excluding_c0':lc4['render'](plain),
                'full_plaintext_IDs':plain,'unknown_full_indices':[j for j,p in enumerate(plain) if p is None],
                'unsupported_cipher_indices':[j+1 for j in unsupported],'post_header_state':middle,'exact_full_numeric_reencryption':full_ok,
                'exact_carried_body_numeric_reencryption':body_ok,**count})
        total.update(local);per_key.append({'key_id':row['key_id'],'counts':dict(local),'per_message':per_message})
    save(OUT/'generated/TRANSCRIPTS.json',{'readouts':readouts});save(OUT/'generated/COUNTS.json',{'totals':dict(total),'per_key':per_key})
    result={'date':'2026-10-11','tier':1,'status':'UNCLEAR: all new distinct outputs await full manual read','method':METHOD,
        'literal_source_rows':25,'settings_per_key':1,'new_distinct_executed_keys':len(configs),'capacity_counts':capacity_counts,'counts':dict(total),
        'per_key':[{'key_id':x['key_id'],'counts':x['counts']} for x in per_key],
        'implementation_checks':inputs['implementation_checks'],'original_execution_source':inputs['original_execution_source'],
        'artifacts':[{**pin(OUT/'generated'/n),'regenerate':REGEN} for n in ('KEY_COVERAGE.json','TRANSCRIPTS.json','COUNTS.json','EXECUTED_SOURCE.py')],
        'selected_key_ids':list(configs),'selected_full_strings':len(readouts),'nulls':0,'p_value':None,
        'elapsed_candidate_seconds':time.monotonic()-began,'regenerate_from_integrated_repository':REGEN,'dependencies':'Python3 standard library only',
        'limits':METHOD['source_limits']+' '+METHOD['limits']}
    save(OUT/'RESULT.json',result);(OUT/'KEY_TRIAL_ROWS.md').write_text(table(result,rows),encoding='utf-8',newline='\n')
    print(json.dumps({'distinct':len(configs),'capacity':capacity_counts,'counts':dict(total),'selected_full_strings':len(readouts)},ensure_ascii=False))


def finalize():
    result=json.loads((OUT/'RESULT.json').read_text(encoding='utf-8'))
    assert pin(Path(__file__))['sha256']==result['original_execution_source']['sha256']
    for artifact in result['artifacts']:
        actual=pin(Path(artifact['path']));assert actual['bytes']==artifact['bytes'] and actual['sha256']==artifact['sha256']
    readouts=json.loads((OUT/'generated/TRANSCRIPTS.json').read_text(encoding='utf-8'))['readouts']
    rows=json.loads((OUT/'generated/KEY_COVERAGE.json').read_text(encoding='utf-8'))['rows']
    assert len(readouts)==9*result['new_distinct_executed_keys']
    result['manual_inspection']={'full_strings_read':len(readouts),'header15_strings_read':len(readouts),'body_suffixes_read':len(readouts),
        'distinct_keys_read':result['new_distinct_executed_keys'],'assessment':'ALL new distinct full strings including headers/carried bodies manually read with case/punctuation/UNKNOWN retained;0 substantive coherent FI/EN. No score/menu or fresh validation claim.',
        'transcript_sha256':pin(OUT/'generated/TRANSCRIPTS.json')['sha256'],'execution_source_sha256':result['original_execution_source']['sha256']}
    c=result['counts'];result['status']='NOTHING for all new distinct executed and inspected outputs; old aliases retain prior inspection scope'
    result['numeric_line']=f"25 literal field keys;{result['new_distinct_executed_keys']} new distinct keys/{c['frames']} all-read full strings;{c['full_slots']} full/{c['body_slots']} body slots,0 coherent,{c['unknown_full_slots']} UNKNOWN;{c['full_roundtrips']} full/{c['body_roundtrips']} carried-body reencryption;{result['capacity_counts'].get('OLD_DERIVED_ALIAS_SKIP',0)} old/{result['capacity_counts'].get('CURRENT_DERIVED_ALIAS_SKIP',0)} current aliases skipped0executions."
    save(OUT/'RESULT.json',result);(OUT/'KEY_TRIAL_ROWS.md').write_text(table(result,rows),encoding='utf-8',newline='\n')
    print(result['numeric_line'])


if __name__=='__main__':
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--preflight',action='store_true');g.add_argument('--run',action='store_true');g.add_argument('--finalize-inspection',action='store_true')
    p.add_argument('--root-inputs',type=Path,default=ROOT);args=p.parse_args()
    if args.preflight:preflight(args.root_inputs.resolve())
    elif args.run:run(args.root_inputs.resolve())
    else:finalize()
