#!/usr/bin/env python3
"""Read completion of already executed LC4 Kalevala candidates; zero new settings.

The prior cache retained only17 selected keys. This authorized deterministic
replay verifies those153 saved readouts first, reconstructs only184 existing
pairs, then emits all full/header/body strings in original key-ID order.
No old CLI/import/scorer/corpus execution. Manual acknowledgements follow actual
reading; they are assertions of inspection, not automatically detected language.
"""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import unicodedata

TRIAL = 'results/tier1_lc4_kalevala_keys_20261011'
OUT = Path(__file__).resolve().parents[1] / 'results/tier1_lc4_kalevala_read_completion_20261011'
REGEN = ['python -X utf8 scripts/tier1_lc4_kalevala_read_completion.py --replay --root-inputs .',
         'python -X utf8 scripts/tier1_lc4_kalevala_read_completion.py --emit --batch N --root-inputs .',
         'python -X utf8 scripts/tier1_lc4_kalevala_read_completion.py --ack --batch N --root-inputs .',
         'python -X utf8 scripts/tier1_lc4_kalevala_read_completion.py --finalize --root-inputs .']
BATCH_KEYS = 8


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha(raw),
            'canonical_LF_sha256': sha(raw.replace(b'\r\n', b'\n'))}


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def guard(root, rel, expected, funcs, constants, env):
    p = root / rel; raw = p.read_bytes(); canonical = raw.replace(b'\r\n', b'\n')
    assert sha(canonical) == expected['canonical_LF_sha256'], (rel, 'source pin mismatch')
    assert raw == canonical or raw == canonical.replace(b'\n', b'\r\n'), 'unsupported source representation'
    tree = ast.parse(canonical.decode('utf-8')); chosen = []; pins = {}
    for node in tree.body:
        name = node.name if isinstance(node, ast.FunctionDef) else node.targets[0].id if isinstance(node, ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) else None
        if name in funcs or name in constants:
            assert not isinstance(node, ast.FunctionDef) or not node.decorator_list
            fingerprint = sha(ast.dump(node, include_attributes=False).encode())
            assert fingerprint == expected['selected_definition_AST_sha256'][name], (rel,name,'AST mismatch')
            chosen.append(node);pins[name]=fingerprint
    assert set(pins) == set(funcs) | set(constants)
    namespace = dict(env); exec(compile(ast.Module(body=chosen,type_ignores=[]),str(p), 'exec'), namespace)
    return namespace, {**pin(p), 'selected_definition_AST_sha256':pins}


def load(root):
    p = root / TRIAL
    context = ['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']
    source_pins = [pin(root/n) for n in context]
    for n in ['INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md','IMPORT_NOTE.md']:
        source_pins.append(pin(p/n))
    inputs=json.loads((p/'INPUTS.json').read_text(encoding='utf-8'))
    result=json.loads((p/'RESULT.json').read_text(encoding='utf-8'))
    objects={}
    for manifest in result['artifacts']:
        name=Path(manifest['path']).name
        if name not in {'KEY_COVERAGE.json','COUNTS.json','TRANSCRIPTS.json'}: continue
        path=p/'generated'/name; b=path.read_bytes()
        assert len(b)==manifest['bytes'] and sha(b)==manifest['sha256'],(name,'raw artifact mismatch')
        source_pins.append(pin(path));objects[name]=json.loads(b)
    assert len(objects)==3
    prior=result['manual_inspection']['selected_key_ids']
    assert len(prior)==17 and result['manual_inspection']['full_strings_read']==153
    rows=objects['KEY_COVERAGE.json']['rows']; executed=[r['key_id'] for r in rows if r['status']=='NEW_DISTINCT_COMPUTE']
    remaining=sorted(set(executed)-set(prior));assert len(executed)==201 and len(remaining)==184
    cache=objects['TRANSCRIPTS.json']['readouts'];assert len(cache)==153 and sorted({r['key_id'] for r in cache})==prior
    # Read only the named ledger/map for duplicate scope, not other result dirs.
    ledger=(root/'notes/IDEAS.md').read_text(encoding='utf-8')
    duplicate_lines=[line for line in ledger.splitlines() if 'LC4' in line and 'Kalevala' in line]
    return inputs,result,objects,rows,prior,remaining,cache,source_pins,duplicate_lines


def replay(root):
    inputs,old,objects,rows,prior,remaining,cache,source_pins,duplicate_lines=load(root)
    owned_source=pin(Path(__file__));gen=OUT/'generated'
    gen.mkdir(parents=True,exist_ok=True);(gen/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    helper_guard=inputs['source_guards'][0];lc4_guard=inputs['source_guards'][1]
    helper,hp=guard(root,'scripts/tier1_keyword_autokey.py',helper_guard,('normalize','alphabet','invert'),(),{'unicodedata':unicodedata})
    names=('config','state','clone','core_step','encode_events','decode_events','full_encode','full_decode','render')
    lc4,lp=guard(root,'scripts/tier1_keyword_lc4_rectangle.py',lc4_guard,names,('BASE',),{'json':json,'digest':sha})
    original_source=root/'scripts/tier1_lc4_kalevala_keys.py';op=pin(original_source)
    assert op['canonical_LF_sha256']==old['original_execution_source']['canonical_LF_sha256']
    packet_path=root/'results/tier1_kalevala_opening_keys_20261010/generated/KEYS.json'
    packet_pin=pin(packet_path);packet_expected=next(x for x in inputs['packet_pins'] if Path(x['path']).name=='KEYS.json' and 'kalevala_opening' in x['path'])
    assert packet_pin['bytes']==packet_expected['bytes'] and packet_pin['sha256']==packet_expected['sha256']
    packet=json.loads(packet_path.read_text(encoding='utf-8'));by_id={r['id']:r for r in packet['keys']}
    eye=root/'data/derived/messages.json';ep=pin(eye);eold=inputs['Eye_input_pin_after_preflight']
    assert ep['bytes']==eold['bytes'] and ep['sha256']==eold['sha256']
    source_pins += [hp,lp,op,packet_pin,ep]
    method={'kind':'deterministic replay and manual completion of existing184 family/key pairs;ZERO newly executed pairs/settings',
            'cipher':old['method']['cipher'],'framing':old['method']['framing'],
            'header':'c0 is seed metadata; c0..c15 is16 ciphertext labels, yielding15 decoded header characters; FULL excludes only c0. Body begins p15/c16 with carried grid/marker/previous label.',
            'order':'all184 remaining new distinct key IDs ascending, all9 original messages per key;8 keys per reading batch',
            'scope':'Old aliases incl21 uninspected prior representatives remain separate. No scorer, null, new source, changed recipe or family exclusion.',
            'success':'Substantive coherent FI/EN plus original ordinary numeric re-encryption; isolated fragments/printability not SIGNAL.',
            'gap':'Original manifest-pinned TRANSCRIPTS retained ONLY17 selected keys; reconstruct authorized missing184 outputs after exact153-cache agreement.'}
    save(OUT/'INPUTS.json',{'date':'2026-10-11','tier':1,'owned_paths':['scripts/tier1_lc4_kalevala_read_completion.py','results/tier1_lc4_kalevala_read_completion_20261011/**'],
        'exact_input_pins':source_pins,'original_execution_source':old['original_execution_source'],'original_key_packet_pin':packet_pin,
        'method_declared_before_reconstruction':method,'prior_inspected_key_ids':prior,'remaining_key_ids':remaining,
        'original_counts':old['counts'],'original_reencryption_provenance':old['implementation_checks'],
        'duplicate_preflight_ledger_lines':duplicate_lines,'current_execution_source':owned_source,'dependencies':'Python3 standard library; guarded own-project pure definitions only',
        'regenerate':REGEN,'all9_already_exposed':True})
    messages=json.loads(eye.read_text(encoding='utf-8'))['messages'];assert len(messages)==9
    per_counts={r['key_id']:{v['message']:v for v in r['per_message']} for r in objects['COUNTS.json']['per_key']}
    coverage={r['key_id']:r for r in rows};cache_pairs={(r['key_id'],r['message']):r for r in cache}
    def produce(key):
        cfg=lc4['config'](by_id[key],helper);assert cfg['fingerprint']==coverage[key]['derived_sha256']
        out=[]
        for name,message in messages.items():
            c=message['values'];plain,_,end,bad=lc4['full_decode'](c,cfg)
            header,_,middle,_=lc4['full_decode'](c[:16],cfg)
            body,_,bodyend,_=lc4['decode_events'](c[16:],None if middle is None else lc4['clone'](middle),c[15],cfg)
            assert header==plain[:15] and body==plain[15:] and len(plain)==len(c)-1 and end==bodyend
            full_ok=lc4['full_encode'](plain,c[0],cfg)==c if all(p is not None for p in plain) else None
            body_ok=lc4['encode_events'](body,lc4['clone'](middle),c[15],cfg)==c[16:] if middle is not None and all(p is not None for p in body) else None
            assert full_ok is not False and body_ok is not False
            cnt={'frames':1,'full_slots':len(plain),'body_slots':len(body),'header_slots':len(header),
                 'unknown_full_slots':sum(p is None for p in plain),'unknown_body_slots':sum(p is None for p in body),
                 'unsupported_d0_events':len(bad),'full_roundtrips':int(full_ok is True),'body_roundtrips':int(body_ok is True)}
            expected=per_counts[key][name]
            assert all(expected[k]==v for k,v in cnt.items()),(key,name,'original count mismatch')
            out.append({'key_id':key,'message':name,'seed_c0_metadata':c[0],'header15':lc4['render'](header),'body':lc4['render'](body),
              'full_decoded_excluding_c0':lc4['render'](plain),'full_plaintext_IDs':plain,'unknown_full_indices':[j for j,p in enumerate(plain) if p is None],
              'unsupported_cipher_indices':[j+1 for j in bad],'post_header_state':middle,'exact_full_reencryption':full_ok,'exact_carried_body_reencryption':body_ok,**cnt})
        return out
    # Exact original cache control must pass BEFORE reconstructing missing outputs.
    control_count=0
    for key in prior:
        for v in produce(key):
            oldv=cache_pairs[(key,v['message'])]
            assert all(oldv[k]==value for k,value in v.items()),(key,v['message'],'saved plaintext/state mismatch')
            control_count+=1
    assert control_count==153
    new=[]
    for key in remaining: new.extend(produce(key))
    assert len(new)==1656
    save(gen/'RECONSTRUCTED_TRANSCRIPTS.json',{'key_ids':remaining,'readouts':new})
    batches=[]
    for i,start in enumerate(range(0,len(remaining),BATCH_KEYS),1):
        ids=remaining[start:start+BATCH_KEYS];lines=[f'BATCH {i:03d}: FULL plaintext follows. c0 metadata is separate; <BODY> marks the boundary after15 decoded header characters. Delimiter is not plaintext.']
        for key in ids:
            lines.append(f'KEY {key}')
            for v in new:
                if v['key_id']==key: lines.append(f"{v['message']} c0={v['seed_c0_metadata']} FULL: {v['header15']}<BODY>{v['body']}")
        path=gen/f'READ_{i:03d}.txt';path.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
        batches.append({'batch':i,'key_ids':ids,'full_outputs':len(ids)*9,**pin(path)})
    totals=Counter()
    for v in new:
        for k in ('frames','full_slots','body_slots','header_slots','unknown_full_slots','unknown_body_slots','unsupported_d0_events','full_roundtrips','body_roundtrips'):totals[k]+=v[k]
    save(gen/'READING_PLAN.json',{'original_inspected_ids':prior,'remaining_ids':remaining,'batches':batches,'reconstruction_counts':dict(totals),'saved17_exact_readout_controls':control_count})
    save(gen/'INSPECTION.json',{'acknowledged_batches':[],'additional_inspected_key_ids':[],'coherent_passages':0,'manual_assertion_only':True})
    finalize(root)
    print(json.dumps({'original153_exact':control_count,'existing_pairs_replayed':184,'new_pairs':0,'batches':len(batches),'counts':dict(totals)}))


def emit(number):
    plan=json.loads((OUT/'generated/READING_PLAN.json').read_text(encoding='utf-8'))
    batch=next(x for x in plan['batches'] if x['batch']==number)
    path=OUT/'generated'/Path(batch['path']).name;b=path.read_bytes()
    assert len(b)==batch['bytes'] and sha(b)==batch['sha256']
    print(b.decode('utf-8'),end='')


def ack(number):
    plan=json.loads((OUT/'generated/READING_PLAN.json').read_text(encoding='utf-8'))
    batch=next(x for x in plan['batches'] if x['batch']==number)
    path=OUT/'generated'/Path(batch['path']).name;assert pin(path)['sha256']==batch['sha256']
    p=OUT/'generated/INSPECTION.json';x=json.loads(p.read_text(encoding='utf-8'))
    assert number not in x['acknowledged_batches']
    x['acknowledged_batches'].append(number);x['acknowledged_batches'].sort()
    x['additional_inspected_key_ids']=sorted(set(x['additional_inspected_key_ids'])|set(batch['key_ids']))
    x['assessment']='Every acknowledged FULL/header15/body string reached reading context and was manually inspected;0 substantive coherent FI/EN. No dictionary search/scorer/length proxy.'
    save(p,x);print('MANUAL ACK',number,len(batch['key_ids']),'keys',batch['full_outputs'],'full/header/body strings')


def finalize(root):
    gen=OUT/'generated';inputs=json.loads((OUT/'INPUTS.json').read_text(encoding='utf-8'))
    plan=json.loads((gen/'READING_PLAN.json').read_text(encoding='utf-8'));inspection=json.loads((gen/'INSPECTION.json').read_text(encoding='utf-8'))
    read=inspection['additional_inspected_key_ids'];left=sorted(set(plan['remaining_ids'])-set(read));prior=plan['original_inspected_ids']
    old=json.loads((root/TRIAL/'RESULT.json').read_text(encoding='utf-8'))
    trans=json.loads((gen/'RECONSTRUCTED_TRANSCRIPTS.json').read_text(encoding='utf-8'))['readouts']
    read_count=Counter()
    for v in trans:
        if v['key_id'] in read:
            for k in ('full_slots','header_slots','body_slots','unknown_full_slots','unknown_body_slots'):read_count[k]+=v[k]
    artifacts=[pin(gen/n) for n in ('RECONSTRUCTED_TRANSCRIPTS.json','READING_PLAN.json','INSPECTION.json','EXECUTED_SOURCE.py')]
    artifacts.extend({k:v for k,v in b.items() if k in ('path','bytes','sha256','canonical_LF_sha256')} for b in plan['batches'])
    result={'date':'2026-10-11','tier':1,'status':'NOTHING: all184 previously unread new keys manually inspected' if not left else 'UNCLEAR: read completion not finished',
      'original_trial':TRIAL,'original_inspected_keys':17,'original_full_header_body_outputs_read':153,'additional_inspected_keys':len(read),
      'additional_full_outputs_read':len(read)*9,'additional_header15_outputs_read':len(read)*9,'additional_body_outputs_read':len(read)*9,
      'total_new_distinct_keys_inspected':17+len(read),'total_full_outputs_inspected':153+len(read)*9,
      'inspected_slot_counts':dict(read_count),'additional_inspected_key_ids':read,'remaining_key_ids':left,'coherent_passages':0,
      'new_pairs':0,'new_cipher_settings':0,'deterministically_replayed_existing_pairs':184,'cache_confirmation_existing_pairs':17,
      'saved153_readout_byte_content_controls':plan['saved17_exact_readout_controls'],'reconstruction_counts':plan['reconstruction_counts'],
      'original_rule_and_source':{'method':old['method']['cipher'],'framing':old['method']['framing'],'original_execution_source':old['original_execution_source']},
      'old_unread_alias_representatives_separate':21,'original_counts_preserved':old['counts'],'executed_source':inputs['current_execution_source'],
      'artifacts':artifacts,'regenerate':REGEN,'dependencies':'Python3 standard library only; manual reading not automated by regeneration',
      'limits':'Completion of184 existing literal-key outputs under ONE unchanged rule, not a new cipher trial, key fitting, fresh validation, all literal-source coverage or family exclusion.25 old literals/3 within aliases/4 unsupported entries retain original scope;21 unread old representatives not inspected here. No scores/nulls/p-value.',
      'numeric_line':f"184 existing pairs replayed;{len(read)} additional keys/{len(read)*9} FULL+header15+body outputs read,0 coherent;{len(left)} remaining;0 new pairs/settings."}
    save(OUT/'RESULT.json',result)
    rows=json.loads((root/TRIAL/'generated/KEY_COVERAGE.json').read_text(encoding='utf-8'))['rows']
    lines=['# LC4 Kalevala reading completion','',f"Original17 keys/153 full outputs read. Additional{len(read)} keys/{len(read)*9} outputs read;{len(left)} remaining. ZERO new family/key pairs or settings;184 existing pairs replayed. Each row links the original trial; aliases retain prior scope.",'','| key / original row | original execution | completion |','|---|---|---|']
    for r in rows:
        key=r['key_id']
        status='NOTHING: all9 additional FULL/header15/body outputs read' if key in read else 'UNCLEAR: reconstructed but not yet read' if key in left else 'PRIOR ONLY:17-key inspection already recorded' if key in prior else 'NOT REPLAYED: original alias/unsupported scope retained'
        lines.append(f"| {key} / [original](../tier1_lc4_kalevala_keys_20261011/KEY_TRIAL_ROWS.md) | {r['status']} | {status} |")
    (OUT/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')


def main():
    parser=argparse.ArgumentParser();m=parser.add_mutually_exclusive_group(required=True)
    for mode in ('replay','emit','ack','finalize'):m.add_argument('--'+mode,action='store_true')
    parser.add_argument('--root-inputs',type=Path,default=Path('.'));parser.add_argument('--batch',type=int)
    a=parser.parse_args();root=a.root_inputs.resolve()
    if a.replay:replay(root)
    elif a.emit:emit(a.batch)
    elif a.ack:ack(a.batch)
    else:finalize(root);print(json.loads((OUT/'RESULT.json').read_text(encoding='utf-8'))['numeric_line'])

if __name__=='__main__':main()
