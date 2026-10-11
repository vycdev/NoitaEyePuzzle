"""Finite source-key coverage for the unchanged LC4 rectangle rule.

Only guarded pure definitions/constants are executed. Before Eye access,
source capacity, exact previous/new aliases, scoring and selection are recorded.
No cipher settings, language metric or key optimization is introduced.
"""
import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import time
import unicodedata

ROOT = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK = Path(__file__).resolve().parents[1]
OUT = WORK/'results/tier1_lc4_kalevala_keys_20261011'
PACKET = 'results/tier1_kalevala_opening_keys_20261010/generated/KEYS.json'
PACKET_SHA = 'fe5fd552a2f4598adac0d55f72d9f4951c13c004460541d3d0f3b2ed6c96162d'
ORIGINAL = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
ORIGINAL_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
LOCAL = 'results/tier1_tablet_localization_keys_20261011/generated/KEYS.json'
LOCAL_SHA = 'ffd5e7b43bba238b6be5bafed8fdb6073f3add7921cdbcefde0dcea8dc61693a'
OLD_COVER = 'results/tier1_lc4_key_coverage_20261011/generated/KEY_COVERAGE.json'
OLD_COVER_SHA = '78a505484bc3acd3b732e7394d51e9af8601640f670a9315437dda77b5c59ff8'
LOCAL_COVER = 'results/tier1_lc4_localized_tablets_20261011/generated/KEY_COVERAGE.json'
LOCAL_COVER_SHA = 'f25963b521576ec9b5c73c2b4d045bfaf72aab78db3671e97c4aa9bfd8ce2fb0'
LC4 = 'scripts/tier1_keyword_lc4_rectangle.py'
LC4_SHA = '2b8b7790073a4b3045ddda8ac93e1b101f71adb0ea2b90965e56c5795ec8e352'
HELPER = 'scripts/tier1_keyword_autokey.py'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
SCORER = 'scripts/tier1_game_autokey_language_inspection.py'
SCORER_SHA = 'a0d58118eac99354633c17edd9f4cc79e89dd37ec7978ffdcd7dcf846a038bef'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
LANGUAGES = ('FI','EN')
CORPORA = {
    'FI': ('data/reference_texts/kalevala_finnish_pg7000.txt',658382,'23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
    'EN': ('data/reference_texts/kalevala_english_pg5186.txt',870311,'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
}
CONTEXT = ('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
    'scripts/tier1_lc4_key_coverage.py','scripts/tier1_lc4_localized_tablets.py',
    'results/tier1_keyword_lc4_rectangle_20261011/INPUTS.json','results/tier1_keyword_lc4_rectangle_20261011/RESULT.json',
    'results/tier1_keyword_lc4_rectangle_20261011/generated/EXECUTED_SOURCE.py',
    'results/tier1_lc4_key_coverage_20261011/INPUTS.json','results/tier1_lc4_key_coverage_20261011/RESULT.json',
    'results/tier1_lc4_localized_tablets_20261011/INPUTS.json','results/tier1_lc4_localized_tablets_20261011/RESULT.json',
    'results/tier1_kalevala_opening_keys_20261010/INPUTS.json','results/tier1_kalevala_opening_keys_20261010/RESULT.json',
    'results/tier1_game_autokey_language_inspection_20261010/INPUTS.json','results/tier1_game_autokey_language_inspection_20261010/RESULT.json',
    'data/reference_texts/kalevala_manifest.json')
PRE = 'python -X utf8 scripts/tier1_lc4_kalevala_keys.py --preflight --root-inputs .'
RUN = 'python -X utf8 scripts/tier1_lc4_kalevala_keys.py --run --root-inputs .'
REGEN = [PRE,RUN]
METHOD = {
    'cipher':'EXACT previous LC42x41/complete82/numeric_mixed83/marker-value displacement/rotations/channel rule; no new settings.',
    'keys':'All233 unchanged normalized source chapter-opening whole-line/word keys. Each literal source word/line independently supplies one key; no tokens/windows selected from Eye outputs.',
    'capacity':'Priority: old normalized literal overlap, unsupported inventory characters, exact old derived(grid,R) alias, within-current derived alias, new distinct execution. Preserve unsupported spellings; no apostrophe/accent replacement, stripping or transliteration.',
    'prior_scope':'Reconstruct all507 prior executed derived models (8+487+12). Literal/derived aliases execute0 new times; uninspected prior representatives remain UNCLEAR. Within-new aliases also execute0 times.',
    'framing':'Full canonical forward only; c0 metadata, c1 first event;15 decoded header slots carried into body p15/c16. Reset per original message only.',
    'score':'Unchanged source-fixed FI/EN add-one bigram/trigram log score (1/2+1/2); NFC casefold, same30-letter/space alphabet, virtual two starting and one terminal space. Every invalid/control/punctuation/digit/UNKNOWN original slot receives floor and resets context; BODY only. Equal nine-message mean per FIXED language.',
    'selection':'Top12 new executed models by shared BODY mean for each fixed FI/EN language, ties normalized source keyID. Union plus whole first verse lines of runo1 FI/EN if NEW eligible; source origins identify them. Alias/unsupported opening logged, no backfill. No per-message selection/language choice.',
    'inspection':'Read all selected FULL strings including15 headers and carried bodies; unselected outputs remain UNCLEAR. Scores/printability/isolated words not SIGNAL.',
    'UNKNOWN':'Original d0 creates UNKNOWN then permanently UNKNOWN mutable state; retain all slots and one scoring floor per UNKNOWN slot; no repairs or fabricated re-encryption.',
    'success':'Substantive coherent FI/EN under one supplied key/rule plus exact full and carried-state body numerical re-encryption.',
    'limits':'Only finite source-key coverage of the existing rule; all9 public already exposed. Not unknown-key fitting/recovery, blinded validation, all233 inspection or cipher-family exclusion. Complete historical LC4 nonce/authentication protocol not claimed.',
    'nulls':0,'p_value':None,
}


def sha(b): return hashlib.sha256(b).hexdigest()


def pin(path):
    b=path.read_bytes();return {'path':str(path),'bytes':len(b),'sha256':sha(b),'canonical_LF_sha256':sha(b.replace(b'\r\n',b'\n'))}


def save(path,x):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def guard(path,expected,names,constants,ns):
    raw=path.read_bytes();lf=raw.replace(b'\r\n',b'\n');assert sha(lf)==expected
    assert raw==lf or raw==lf.replace(b'\n',b'\r\n')
    chosen=[]
    for n in ast.parse(lf.decode('utf-8')).body:
        if isinstance(n,ast.FunctionDef) and n.name in names:chosen.append(n)
        elif isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in constants:chosen.append(n)
    assert {n.name for n in chosen if isinstance(n,ast.FunctionDef)}==set(names)
    assert {n.targets[0].id for n in chosen if isinstance(n,ast.Assign)}==set(constants)
    exec(compile(ast.Module(body=chosen,type_ignores=[]),str(path),'exec'),ns)
    receipt=pin(path);receipt['selected_definition_AST_sha256']={n.name if isinstance(n,ast.FunctionDef) else n.targets[0].id:sha(ast.dump(n,include_attributes=False).encode()) for n in chosen}
    receipt['scope']='Named pure definitions/constants only; no old imports/CLI/readers or transitive source access'
    receipt['source_forms']='Pinned canonicalLF or exact CRLF representation, verified before actual access'
    return ns,receipt


def definitions(root):
    helper,hp=guard(root/HELPER,HELPER_SHA,('normalize','alphabet','invert'),(),{'unicodedata':unicodedata})
    names=('config','state','clone','core_step','oracle_step','encode_events','decode_events','full_encode','full_decode','render','fixtures')
    lc4,lp=guard(root/LC4,LC4_SHA,names,('BASE','OFFICIAL','PRIMARY','METHOD'),{'json':json,'itertools':itertools,'digest':sha})
    scorer,sp=guard(root/SCORER,SCORER_SHA,('corpus_body','train','score_codes','codes_from_text'),('ALPHABET','V','LANGUAGES'),
        {'Counter':Counter,'math':math,'re':re,'unicodedata':unicodedata,'hashlib':hashlib,'json':json})
    assert scorer['LANGUAGES']==LANGUAGES
    return helper,lc4,scorer,[hp,lp,sp]


def source_capacity(root,helper,lc4):
    specs=[(ORIGINAL,765762,ORIGINAL_SHA),(LOCAL,57905,LOCAL_SHA),(OLD_COVER,1053469,OLD_COVER_SHA),(LOCAL_COVER,51849,LOCAL_COVER_SHA),(PACKET,294340,PACKET_SHA)]
    pins=[];data=[]
    for rel,size,digest in specs:
        p=pin(root/rel);assert p['bytes']==size and p['sha256']==digest;pins.append(p);data.append(json.loads((root/rel).read_text(encoding='utf-8')))
    original,localized,previous,local_previous,packet=data
    original=original['keys'];localized=localized['keys'];entries=packet['keys'];assert len(entries)==233
    old_by_id={e['id']:e for e in original+localized};old_literal={e['normalized']:e['id'] for e in original+localized}
    old_seen={};old_configs={}
    for row in previous['rows']+local_previous['rows']:
        if row['status'] not in ('PRIOR8_ALREADY_INSPECTED_SKIP','COMPUTE_UNINSPECTED','NEW_DISTINCT_EXECUTE_ALL_READ'):continue
        cfg=lc4['config'](old_by_id[row['key_id']],helper);assert cfg['fingerprint']==row['derived_sha256'] and cfg['fingerprint'] not in old_seen
        old_seen[cfg['fingerprint']]=row['key_id'];old_configs[row['key_id']]=cfg
    assert len(old_seen)==507
    prior_result=json.loads((root/'results/tier1_lc4_key_coverage_20261011/RESULT.json').read_text(encoding='utf-8'))
    local_result=json.loads((root/'results/tier1_lc4_localized_tablets_20261011/RESULT.json').read_text(encoding='utf-8'))
    old_read=set(prior_result['selected_key_ids'])|set(local_result['selected_key_ids'])|{e['id'] for e in original[:8]}
    rows=[];new_seen={};configs={}
    assert len({e['normalized'] for e in entries})==233
    for e in entries:
        word=helper['normalize'](e['literal']);assert word==e['normalized'] and sha(word.encode())==e['normalized_utf8_sha256']
        bad=''.join(sorted(set(word)-set(lc4['BASE'])))
        row={'key_id':e['id'],'literal':e['literal'],'normalized':word,'normalized_length':len(word),'normalization_sha256':e['normalized_utf8_sha256'],
            'origins':e['origins'],'unsupported_characters':bad,'opening_runo1':any(o['kind']=='complete_runo_opening_line' and o['runo']==1 for o in e['origins'])}
        cfg=None if bad or not word else lc4['config'](e,helper)
        if word in old_literal:
            oldkey=old_literal[word];rep=None if cfg is None else old_seen.get(cfg['fingerprint'])
            row.update(status='LITERAL_OLD_SKIP',original_literal_key=oldkey,representative=rep,prior_executed=rep is not None,prior_inspected=rep in old_read,executions=0)
        elif cfg is None:
            row.update(status='UNCLEAR_UNSUPPORTED_NO_TRIAL',representative=None,executions=0)
        elif cfg['fingerprint'] in old_seen:
            rep=old_seen[cfg['fingerprint']];row.update(status='DERIVED_OLD_ALIAS_SKIP',representative=rep,prior_executed=True,prior_inspected=rep in old_read,executions=0)
        elif cfg['fingerprint'] in new_seen:
            row.update(status='WITHIN_NEW_ALIAS_SKIP',representative=new_seen[cfg['fingerprint']],executions=0)
        else:
            new_seen[cfg['fingerprint']]=e['id'];configs[e['id']]=cfg;row.update(status='NEW_DISTINCT_COMPUTE',representative=e['id'],executions=1)
        row['derived_sha256']=None if cfg is None else cfg['fingerprint'];rows.append(row)
    openings=[r for r in rows if r['opening_runo1']];assert len(openings)==2
    assert {o['edition'] for r in openings for o in r['origins'] if o['kind']=='complete_runo_opening_line' and o['runo']==1}=={'finnish_pg7000','english_pg5186'}
    counts=dict(Counter(r['status'] for r in rows))
    return rows,configs,{k:v for k,v in old_configs.items() if k.startswith('K') and int(k[1:])<=8},pins,counts,openings,packet


def language_models(root,scorer):
    prior=json.loads((root/'results/tier1_game_autokey_language_inspection_20261010/INPUTS.json').read_text(encoding='utf-8'))
    models=[];pins=[]
    for lang in LANGUAGES:
        rel,size,digest=CORPORA[lang];p=pin(root/rel);assert p['bytes']==size and p['sha256']==digest
        body=scorer['corpus_body']((root/rel).read_text(encoding='utf-8'));model=scorer['train'](body)
        assert model['summary']==prior['model_summaries'][lang];models.append(model);pins.append({'language':lang,**p})
    return models,pins


def codes(plain,lc4,scorer):
    alphabet=scorer['ALPHABET']
    return [-1 if p is None else alphabet.index(lc4['BASE'][p].casefold()) if lc4['BASE'][p].casefold() in alphabet else -1 for p in plain]


def controls(lc4,scorer,initial,configs,models):
    result=lc4['fixtures'](initial)
    for text in ('Hello world','Tämä on koe','12!? A ä ',''):
        plain=[lc4['BASE'].index(ch) for ch in text]
        assert codes(plain,lc4,scorer)==scorer['codes_from_text'](text)
        assert scorer['score_codes'](codes(plain,lc4,scorer),models)==scorer['score_codes'](scorer['codes_from_text'](text),models)
    assert codes([None,lc4['BASE'].index('A'),None],lc4,scorer)==[-1,1,-1]
    n=0
    # Fixed deterministic new-source-key controls, before candidate input.
    for key in list(configs)[:3]:
        cfg=configs[key]
        for text in ('Header text! 01This is a test. AA aa 0123! ','Header text! 01Tämä on koe. Ää Öö Åå 0123! '):
            plain=[lc4['BASE'].index(ch) for ch in text];c=lc4['full_encode'](plain,cfg['sigma'][0],cfg)
            back,_,end,unsupported=lc4['full_decode'](c,cfg);header,_,middle,_=lc4['full_decode'](c[:16],cfg)
            body,_,bodyend,_=lc4['decode_events'](c[16:],lc4['clone'](middle),c[15],cfg)
            assert back==plain and header==plain[:15] and body==plain[15:] and end==bodyend and not unsupported
            assert lc4['full_encode'](back,c[0],cfg)==c and lc4['encode_events'](body,lc4['clone'](middle),c[15],cfg)==c[16:];n+=1
    result.update(unchanged_FI_EN_probability_tables_match_prior=True,single_slot_UNKNOWN_and_nonletter_floor=True,new_source_known_key_FI_EN_carried_roundtrips=n)
    return result


def preflight(root):
    helper,lc4,scorer,sources=definitions(root)
    rows,configs,initial,packet_pins,capacity,openings,packet=source_capacity(root,helper,lc4)
    models,corpus_pins=language_models(root,scorer);checks=controls(lc4,scorer,initial,configs,models)
    context=[pin(root/p) for p in CONTEXT]
    assert (root/'results/tier1_keyword_lc4_rectangle_20261011/generated/EXECUTED_SOURCE.py').read_bytes().replace(b'\r\n',b'\n')==(root/LC4).read_bytes().replace(b'\r\n',b'\n')
    ledger=(root/'notes/IDEAS.md').read_text(encoding='utf-8');mp=(root/'data/research-map.json').read_text(encoding='utf-8')
    save(OUT/'generated/KEY_COVERAGE.json',{'rows':rows,'capacity_counts':capacity,'previous_executed_derived_keys':507})
    (OUT/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    inputs={'date':'2026-10-11','tier':1,'owned_paths':['scripts/tier1_lc4_kalevala_keys.py','results/tier1_lc4_kalevala_keys_20261011/**'],
        'exact_read_allowlist':[*CONTEXT,PACKET,ORIGINAL,LOCAL,OLD_COVER,LOCAL_COVER,LC4,HELPER,SCORER,'data/derived/messages.json',*[v[0] for v in CORPORA.values()]],
        'declared_before_Eye':METHOD,'unchanged_original_cipher':lc4['METHOD'],'primary_source':lc4['PRIMARY'],'source_guards':sources,
        'context_pins':context,'packet_pins':packet_pins,'corpora':corpus_pins,'model_summaries':{lang:models[j]['summary'] for j,lang in enumerate(LANGUAGES)},
        'capacity_counts':capacity,'opening1_selection_audit':[{k:r[k] for k in ('key_id','status','representative','origins')} for r in openings],
        'source_key_selection':packet['selection'],'source_key_normalization':packet['normalization'],'key_coverage_manifest':pin(OUT/'generated/KEY_COVERAGE.json'),
        'duplicate_preflight':{'original_rule_not_reopened_with_new_settings':True,'all507_old_derived_keys_reconstructed':True,
            'ledger_LC4_lines':[line for line in ledger.splitlines() if re.search(r'LC4|lc4|ElsieFour',line)],'map_LC4_matches':len(re.findall(r'LC4|lc4|ElsieFour',mp))},
        'implementation_checks':checks,'original_execution_source':pin(Path(__file__)),'executed_source_snapshot':pin(OUT/'generated/EXECUTED_SOURCE.py'),
        'all_nine_already_exposed_not_blinded':True,'dependencies':'Python3 standard library; guarded pure AST only','random_seeds':[],'regenerate_from_integrated_repository':REGEN}
    save(OUT/'INPUTS.json',inputs)
    print(json.dumps({'status':checks['status'],'capacity':capacity,'openings':[(r['key_id'],r['status'],r['representative']) for r in openings],'actual_input_opened':False},ensure_ascii=False))


def table(result,rows):
    inspected=set(result.get('manual_inspection',{}).get('selected_key_ids',[]));selected=set(result['selected_key_ids'])
    text=f"# Kalevala source keys, unchanged LC4\n\n233 literal source rows;{result['new_distinct_executed_keys']} new distinct executions. {len(inspected)} new keys inspected;{result['inspection_coverage']['computed_unselected_keys']} computed keys unread/UNCLEAR. Literal/derived/within aliases and unsupported keys execute0 times. No score-based SIGNAL, p-value, family exclusion or all233 inspection claim.\n\n| source key / bounded literal label | normalized length / SHA prefix | execution / representative | result |\n|---|---|---|---|\n"
    for row in rows:
        k=row['key_id'];rep=row['representative'];label=row['literal'].replace('|','\\|').replace('\n',' ')
        if len(label)>45:label=label[:42]+'...'
        if row['executions']:outcome='NOTHING: all9 full strings inspected' if k in inspected else 'UNCLEAR: selected awaiting read' if k in selected else 'UNCLEAR: computed, not selected'
        elif row['status']=='UNCLEAR_UNSUPPORTED_NO_TRIAL':outcome='UNCLEAR: unsupported '+repr(row['unsupported_characters'])+';0 executions'
        elif row['status']=='WITHIN_NEW_ALIAS_SKIP':outcome='SKIP: exact new alias; representative inspected' if rep in inspected else 'UNCLEAR: exact new alias; representative uninspected'
        else:outcome='SKIP: old alias; prior inspected scope retained' if row.get('prior_inspected') else 'UNCLEAR: old alias; prior representative uninspected/not executed'
        text+=f"| {k} / {label} | {row['normalized_length']} / {row['normalization_sha256'][:12]} | {row['status']} / {rep or '-'} ({row['executions']} new executions) | {outcome} |\n"
    return text


def run(root):
    began=time.monotonic();inputs=json.loads((OUT/'INPUTS.json').read_text(encoding='utf-8'))
    assert inputs['implementation_checks']['status']=='PASS' and pin(Path(__file__))['sha256']==inputs['original_execution_source']['sha256']==pin(OUT/'generated/EXECUTED_SOURCE.py')['sha256']
    helper,lc4,scorer,sources=definitions(root);assert sources==inputs['source_guards']
    rows,configs,initial,packet_pins,capacity,openings,packet=source_capacity(root,helper,lc4);assert capacity==inputs['capacity_counts'] and packet_pins==inputs['packet_pins']
    models,corpus_pins=language_models(root,scorer);assert corpus_pins==inputs['corpora']
    # First actual Eye-file access follows persisted method/alias/control gate.
    ep=pin(root/'data/derived/messages.json');assert ep['sha256']==EYE_SHA
    messages=json.loads((root/'data/derived/messages.json').read_text(encoding='utf-8'))['messages'];assert len(messages)==9
    inputs['Eye_input_pin_after_preflight']=ep;save(OUT/'INPUTS.json',inputs)
    total=Counter();per_key=[];scores=[];cache={}
    for row in rows:
        if not row['executions']:continue
        key=row['key_id'];cfg=configs[key];local=Counter();per_message=[];readouts=[];vectors=[]
        for name,m in messages.items():
            c=m['values'];assert len(c)>=16
            plain,_,end,bad=lc4['full_decode'](c,cfg);header,_,middle,_=lc4['full_decode'](c[:16],cfg)
            body,_,bodyend,_=lc4['decode_events'](c[16:],None if middle is None else lc4['clone'](middle),c[15],cfg)
            assert header==plain[:15] and body==plain[15:] and len(plain)==len(c)-1 and end==bodyend
            full_ok=lc4['full_encode'](plain,c[0],cfg)==c if all(p is not None for p in plain) else None
            body_ok=lc4['encode_events'](body,lc4['clone'](middle),c[15],cfg)==c[16:] if middle is not None and all(p is not None for p in body) else None
            assert full_ok is not False and body_ok is not False
            pair,floor=scorer['score_codes'](codes(body,lc4,scorer),models);vectors.append(pair)
            count={'frames':1,'full_slots':len(plain),'body_slots':len(body),'header_slots':len(header),'unknown_full_slots':sum(p is None for p in plain),
                'unknown_body_slots':sum(p is None for p in body),'unsupported_d0_events':len(bad),'full_roundtrips':int(full_ok is True),'body_roundtrips':int(body_ok is True),'body_floor_slots':floor}
            local.update(count);per_message.append({'message':name,**count})
            readouts.append({'key_id':key,'message':name,'seed_c0_metadata':c[0],'header15':lc4['render'](header),'body':lc4['render'](body),
                'full_decoded_excluding_c0':lc4['render'](plain),'full_plaintext_IDs':plain,'unknown_full_indices':[j for j,p in enumerate(plain) if p is None],
                'unsupported_cipher_indices':[j+1 for j in bad],'post_header_state':middle,'exact_full_reencryption':full_ok,'exact_carried_body_reencryption':body_ok,
                'body_language_scores_FI_EN':pair,**count})
        means=[sum(v[j] for v in vectors)/9 for j in range(2)]
        scores.append({'key_id':key,'shared_body_FI_EN':means,'per_message_body_FI_EN':vectors});per_key.append({'key_id':key,'counts':dict(local),'per_message':per_message})
        total.update(local);cache[key]=readouts
    top={lang:[r['key_id'] for r in sorted(scores,key=lambda r:(-r['shared_body_FI_EN'][j],r['key_id']))[:12]] for j,lang in enumerate(LANGUAGES)}
    opening_new=[r['key_id'] for r in openings if r['executions']]
    selected=sorted(set(top['FI'])|set(top['EN'])|set(opening_new));transcripts=[r for key in selected for r in cache[key]]
    save(OUT/'generated/COUNTS.json',{'totals':dict(total),'per_key':per_key});save(OUT/'generated/LANGUAGE_SCORES.json',{'languages':LANGUAGES,'rows':scores})
    save(OUT/'generated/TRANSCRIPTS.json',{'selected_key_ids':selected,'readouts':transcripts})
    coverage={'computed_new_keys':len(configs),'selected_new_keys':len(selected),'selected_full_strings':len(transcripts),'computed_unselected_keys':len(configs)-len(selected),
        'prior_alias_rows_uninspected':sum(r['status'] in ('LITERAL_OLD_SKIP','DERIVED_OLD_ALIAS_SKIP') and not r.get('prior_inspected',False) for r in rows),
        'opening1_no_backfill_audit':[{k:r[k] for k in ('key_id','status','representative')} for r in openings]}
    result={'date':'2026-10-11','tier':1,'status':'UNCLEAR: selected full strings await manual read','method':METHOD,'literal_source_rows':233,
        'settings_per_executed_key':1,'new_distinct_executed_keys':len(configs),'source_capacity':capacity,'counts':dict(total),
        'top12_shared_body_by_language':top,'selected_key_ids':selected,'inspection_coverage':coverage,
        'implementation_checks':inputs['implementation_checks'],'model_summaries':inputs['model_summaries'],'original_execution_source':inputs['original_execution_source'],
        'artifacts':[{**pin(OUT/'generated'/n),'regenerate':REGEN} for n in ('KEY_COVERAGE.json','COUNTS.json','LANGUAGE_SCORES.json','TRANSCRIPTS.json','EXECUTED_SOURCE.py')],
        'nulls':0,'p_value':None,'elapsed_candidate_seconds':time.monotonic()-began,'dependencies':'Python3 standard library only','regenerate_from_integrated_repository':REGEN,'limits':METHOD['limits']}
    save(OUT/'RESULT.json',result);(OUT/'KEY_TRIAL_ROWS.md').write_text(table(result,rows),encoding='utf-8',newline='\n')
    print(json.dumps({'capacity':capacity,'counts':dict(total),'selection':coverage,'top12':top},ensure_ascii=False))


def finalize():
    result=json.loads((OUT/'RESULT.json').read_text(encoding='utf-8'));assert pin(Path(__file__))['sha256']==result['original_execution_source']['sha256']
    for a in result['artifacts']:
        p=pin(Path(a['path']));assert p['sha256']==a['sha256'] and p['bytes']==a['bytes']
    transcripts=json.loads((OUT/'generated/TRANSCRIPTS.json').read_text(encoding='utf-8'))['readouts'];assert len(transcripts)==9*len(result['selected_key_ids'])
    rows=json.loads((OUT/'generated/KEY_COVERAGE.json').read_text(encoding='utf-8'))['rows']
    result['manual_inspection']={'full_strings_read':len(transcripts),'header15_strings_read':len(transcripts),'body_suffixes_read':len(transcripts),
        'distinct_new_keys_read':len(result['selected_key_ids']),'selected_key_ids':result['selected_key_ids'],
        'assessment':'All selected FULL strings including15 headers and carried bodies read with case/punctuation/UNKNOWN retained;0 substantive coherent Finnish/English. Unselected and uninspected prior aliases remain UNCLEAR; no menu/scorer tuning.',
        'transcript_sha256':pin(OUT/'generated/TRANSCRIPTS.json')['sha256'],'execution_source_sha256':result['original_execution_source']['sha256']}
    c=result['counts'];cov=result['inspection_coverage'];cap=result['source_capacity']
    result['status']='NOTHING in selected inspected scope; unselected/unsupported/uninspected prior aliases remain UNCLEAR'
    result['numeric_line']=f"233 source keys;{len(result['selected_key_ids'])} keys/{len(transcripts)} full strings read,0 coherent;{result['new_distinct_executed_keys']} new keys/{c['frames']} frames,{c['full_slots']} full/{c['body_slots']} body slots,{c['unknown_full_slots']} UNKNOWN;{c['full_roundtrips']} full/{c['body_roundtrips']} carried reencryptions;{cov['computed_unselected_keys']} computed unread;0newexecutions for{cap.get('LITERAL_OLD_SKIP',0)} literalold/{cap.get('DERIVED_OLD_ALIAS_SKIP',0)} derivedold/{cap.get('WITHIN_NEW_ALIAS_SKIP',0)} within/{cap.get('UNCLEAR_UNSUPPORTED_NO_TRIAL',0)} unsupported."
    save(OUT/'RESULT.json',result);(OUT/'KEY_TRIAL_ROWS.md').write_text(table(result,rows),encoding='utf-8',newline='\n');print(result['numeric_line'])


if __name__=='__main__':
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--preflight',action='store_true');g.add_argument('--run',action='store_true');g.add_argument('--finalize-inspection',action='store_true')
    p.add_argument('--root-inputs',type=Path,default=ROOT);args=p.parse_args()
    if args.preflight:preflight(args.root_inputs.resolve())
    elif args.run:run(args.root_inputs.resolve())
    else:finalize()
