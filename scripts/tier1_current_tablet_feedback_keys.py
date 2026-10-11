"""Current English whole-field primers under the unchanged plaintext-feedback rule.
Only pinned own-project pure AST definitions run; all other source is metadata.
Complete printable validity is automatic, not signal. Read every new output.
"""
from pathlib import Path
import argparse, ast, hashlib, itertools, json, unicodedata

DAY = '2026-10-11'
OUT = 'results/tier1_current_tablet_feedback_keys_20261011'
SCRIPT = 'scripts/tier1_current_tablet_feedback_keys.py'
BASE = ''.join(sorted(' ' + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + 'abcdefghijklmnopqrstuvwxyz'
                      + '0123456789' + 'ÅÄÖåäö' + '.,:;!?\'-"()/='))
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
KEYS_PATH = 'results/tier1_tablet_localization_keys_20261011/generated/KEYS.json'
KEYS_SHA = 'ffd5e7b43bba238b6be5bafed8fdb6073f3add7921cdbcefde0dcea8dc61693a'
OLD_START = 'results/tier1_plaintext_feedback_autokey_20261010'
OLD_DRAFT = 'results/tier1_tablet_feedback_keys_20261010'
SOURCE_PINS = {
 'scripts/tier1_keyword_autokey.py':'67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817',
 'scripts/tier1_plaintext_feedback_autokey.py':'db31bab4a539599c7b09e41881b977ff2425b76aa37bfd1592eac3d5780b6606',
 'scripts/tier1_tablet_feedback_keys.py':'94cbd0fcb6ec1e081be9ed94b598f2bb7d56803a4bc395af7d7e994c7a12e9ba'}
METHOD = {
 'family':'unchanged plaintext-feedback autokey; current English whole-field key coverage',
 'independent_keys':1, 'settings_per_key':1,
 'P':BASE, 'P_order':'fixed increasing Unicode code point, exactly82 distinct characters',
 'R':'inverse of unchanged alphabet(normalized whole field, numeric_mixed)83',
 'primer':'P.index(ch) for each normalized whole-field character; L=entire normalized length',
 'recurrence':'c0 seed metadata; t0 at c1; d=(R(c[t+1])-R(c[t]))%83; q=d-1; k=primer[t] if t<L else p[t-L]; p=(q-k)%82',
 'ordinary_forward':'c[t+1]=sigma[(R(c[t])+1+(p[t]+k[t])%82)%83]',
 'UNKNOWN':'d0 or unknown lagged feedback => None/[UNKNOWN]; keep slots and observed ciphertext state; lag UNKNOWN propagates',
 'frame':'one full canonical forward stream; same initial primer at each original-message reset; 15 decoded header units c1..c15; body p[15:] begins c16 with all header feedback carried',
 'source':'25 normalized current English fields resolved from October XML references; declared backslash+n conversion before existing normalization; neither current wording nor conversion is authenticated October/runtime behavior',
 'duplicate':'exact(R,P,primer,framing) versus8 starters+12 authored-draft quotations and within25; aliases/capacity execute0',
 'inspection':'read ALL9 FULL as exact HEADER15+BODY per genuinely new key, original source order; no scoring, word search, menu or selection',
 'signal':'substantial coherent Finnish/English with ordinary numeric reencryption; tiny words/validity/wire replay insufficient',
 'isomorphism_limit':'matching primer/feedback context and lag phase required; no universal Eye isomorphism, flatness or mod101 claim',
 'nulls':0, 'p_value':None, 'all_nine_exposed_not_blind':True}


def sha(data): return hashlib.sha256(data).hexdigest()
def pin(path, relative=None):
    b=path.read_bytes()
    return {'path':relative or str(path),'bytes':len(b),'sha256':sha(b),
            'canonical_LF_sha256':sha(b.replace(b'\r\n',b'\n'))}
def save(path, obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def load(path): return json.loads(path.read_bytes())
def verified(path, expected):
    b=path.read_bytes();assert sha(b)==expected,(str(path),sha(b),expected);return b


def guarded(root, rel, names, env):
    raw=verified(root/rel,SOURCE_PINS[rel]);tree=ast.parse(raw.decode('utf-8-sig'))
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert set(n.name for n in nodes)==set(names)
    for n in nodes:
        assert not n.decorator_list
        assert not any(isinstance(v,(ast.Import,ast.ImportFrom)) for v in ast.walk(n))
        for v in ast.walk(n):
            if isinstance(v,ast.Call):
                f=v.func;bad={'open','exec','eval','compile','__import__','read_text','read_bytes','write_text','write_bytes','run'}
                assert not (isinstance(f,ast.Name) and f.id in bad)
                assert not (isinstance(f,ast.Attribute) and f.attr in bad)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),rel+':pure-guarded-AST','exec'),env)
    return {'source':pin(root/rel,rel),'functions':names,
            'AST_sha256':{n.name:sha(ast.dump(n,include_attributes=False).encode()) for n in nodes},
            'old_CLI_main_context_input_readers_executed':False}


def helpers(root):
    assert len(BASE)==len(set(BASE))==82 and BASE==''.join(sorted(BASE))
    env={'INVENTORY':BASE,'itertools':itertools,'unicodedata':unicodedata}
    guards=[]
    guards.append(guarded(root,'scripts/tier1_keyword_autokey.py',['normalize','alphabet','invert'],env))
    guards.append(guarded(root,'scripts/tier1_plaintext_feedback_autokey.py',
                   ['decode','encode','encode_carried_body','oracle_encode','oracle_decode','render','fixtures'],env))
    env['original_fixtures']=env['fixtures']
    guards.append(guarded(root,'scripts/tier1_tablet_feedback_keys.py',
                         ['independent_wire','independent_plain','fixture_case','fixtures'],env))
    return env,guards


def fingerprint(item):
    return sha(json.dumps([item['sigma'],BASE,item['primer'],METHOD['frame']],separators=(',',':'),ensure_ascii=False).encode())
def construction(entry,env):
    key=entry['normalized'];assert env['normalize'](entry['literal'])==key and key
    assert sha(key.encode())==entry['normalization_sha256']
    unsupported=sorted(set(key)-set(BASE))
    sigma=env['alphabet'](key,'numeric_mixed')
    item={'id':entry['id'],'sigma':sigma,'rank':env['invert'](sigma),'primer':[] if unsupported else [BASE.index(c) for c in key]}
    return item,unsupported


def prepare(root,out):
    env,guards=helpers(root)
    docs=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']
    context=[pin(root/p,p) for p in docs]
    ideas=(root/'notes/IDEAS.md').read_text(encoding='utf-8-sig').splitlines()
    ledger=[{'line':i+1,'text':s} for i,s in enumerate(ideas) if any(x in s.lower() for x in
            ['plaintext-feedback','plaintext feedback','tablet_feedback_keys','current_tablet_feedback_keys'])]
    mapobj=load(root/'data/research-map.json')
    hits=[{'id':n.get('id'),'title':n.get('title')} for n in mapobj.get('nodes',[])
          if any(s in json.dumps(n).lower() for s in ['plaintext-feedback','plaintext feedback','tablet_feedback_keys','current_tablet_feedback_keys'])]
    oldpaths=[stem+'/'+name for stem in [OLD_START,OLD_DRAFT] for name in ['INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md']]
    oldpins=[pin(root/p,p) for p in oldpaths]
    startinp=load(root/(OLD_START+'/INPUTS.json'));draftinp=load(root/(OLD_DRAFT+'/INPUTS.json'))
    draftres=load(root/(OLD_DRAFT+'/RESULT.json'))
    assert startinp['method_declared_before_this_decoding']['plaintext_inventory']==BASE
    assert draftinp['method']['inventory']==BASE
    # Function AST identity is checked independently of CRLF/BOM representation.
    for group in guards[:2]:
        prior=draftinp['guarded_definitions']['keyword' if group['source']['path'].endswith('keyword_autokey.py') else 'feedback']
        for name,h in group['AST_sha256'].items():
            if name in prior['function_ast_sha256']:assert h==prior['function_ast_sha256'][name]
    prior=[]
    for entry in startinp['keyword_subset']:
        item,unsupported=construction(entry,env);assert not unsupported
        item['prior']='starter8';prior.append(item)
    assert len(prior)==8
    oldconstruct_rel=OLD_DRAFT+'/generated/KEY_CONSTRUCTIONS.json'
    manifest=next(r for r in draftres['generated_manifest'] if r['path']=='generated/KEY_CONSTRUCTIONS.json')
    oldraw=verified(root/oldconstruct_rel,manifest['sha256']);oldconstruct=json.loads(oldraw)
    assert oldconstruct['inventory']==BASE and len(oldconstruct['keys'])==12
    for item in oldconstruct['keys']:
        assert item['rank']==env['invert'](item['sigma'])
        item['prior']='draft12';prior.append(item)
    prior_map={fingerprint(x):x for x in prior};assert len(prior_map)==20
    raw=verified(root/KEYS_PATH,KEYS_SHA);assert len(raw)==57905
    packet=json.loads(raw);entries=packet['keys'];assert len(entries)==25
    assert packet['current_not_October_wording']
    models=[];rows=[];seen={}
    for entry in entries:
        item,unsupported=construction(entry,env)
        f=fingerprint(item) if not unsupported else None
        alias=prior_map.get(f) or seen.get(f)
        status='CAPACITY_UNEXECUTED' if unsupported else ('PRIOR_ALIAS' if f in prior_map else ('CURRENT_ALIAS' if f in seen else 'NEW_PENDING'))
        row={'id':entry['id'],'field_keys':list(dict.fromkeys(o['localization_key'] for o in entry['origins'])),
             'source_raw_field_id':entry['source_raw_field_id'],'source_build':entry['source_build'],
             'source_literal_newline_escapes':entry['source_literal_newline_escapes'],
             'literal_characters':len(entry['literal']),'normalized_characters':len(entry['normalized']),
             'normalized_sha256':entry['normalization_sha256'],'unsupported_characters':unsupported,
             'construction_sha256':f,'status':status,'alias_to':alias['id'] if alias else None,
             'prior_family':alias.get('prior') if alias else None}
        item['metadata']=row;models.append(item);rows.append(row)
        if status=='NEW_PENDING':seen[f]=item
    eligible=[x for x in models if x['metadata']['status']=='NEW_PENDING']
    fixture1=env['original_fixtures'](env,startinp['keyword_subset'])
    fixture2=env['fixtures'](env,eligible)
    assert fixture1['status']=='PASS' and fixture2['passed_before_first_Eye_read']
    g=out/'generated';save(g/'FIXTURES.json',{'original8_controls':fixture1,'new_whole_field_controls':fixture2})
    save(g/'KEY_CONSTRUCTIONS.json',{'P':BASE,'models':models,'prior20_tuple_hashes':{x['id']:fingerprint(x) for x in prior}})
    own=Path(__file__).resolve();(g/'EXECUTED_SOURCE.py').write_bytes(own.read_bytes())
    inputs={'date':DAY,'status':'PREPARED; controls passed before Eye numerical access',
            'owned_paths':[SCRIPT,OUT+'/**'],'method_declared_before_Eye':METHOD,
            'context_pins':context,'old_receipt_pins':oldpins,'old_constructions':pin(root/oldconstruct_rel,oldconstruct_rel),
            'keyword_packet':pin(root/KEYS_PATH,KEYS_PATH),'source_packet_result':pin(root/'results/tier1_tablet_localization_keys_20261011/RESULT.json','results/tier1_tablet_localization_keys_20261011/RESULT.json'),
            'guarded_helpers':guards,'source_rows':rows,
            'duplicate_preflight':{'ledger_rows':ledger,'map_matches':hits,'previous_settings':'same family8 starters+12 authored draft quotation primers; current-field source expansion only',
                                   'new_models':len(eligible),'prior_aliases':sum(r['status']=='PRIOR_ALIAS' for r in rows),
                                   'current_aliases':sum(r['status']=='CURRENT_ALIAS' for r in rows),
                                   'capacity_unexecuted':sum(r['status']=='CAPACITY_UNEXECUTED' for r in rows),
                                   'compared_exact_R_P_primer_framing':True},
            'fixture_gate':{'passed_before_Eye':True,'original8_and_new_field_controls':True,'detail':'generated/FIXTURES.json'},
            'exact_read_allowlist':docs+oldpaths+list(SOURCE_PINS)+[oldconstruct_rel,KEYS_PATH,'results/tier1_tablet_localization_keys_20261011/RESULT.json','data/derived/messages.json only after controls'],
            'original_execution_source':pin(own,SCRIPT),'dependencies':'Python3 standard library','seeds':None,
            'regeneration':[f'python -X utf8 {SCRIPT} --root . --stage prepare',f'python -X utf8 {SCRIPT} --root . --stage run',
                            f'python -X utf8 {SCRIPT} --stage read --start 0 --count 5',
                            'After actually reading each range, record --stage mark --through N; repeat in source order.',
                            f'python -X utf8 {SCRIPT} --stage finalize']}
    save(out/'INPUTS.json',inputs)
    print('PREPARED',json.dumps(inputs['duplicate_preflight'],ensure_ascii=False))
    print('CONTROLS_PASS original8='+str(fixture1['eight_supplied_key_known_text_full_and_carried_roundtrips'])+' new='+str(fixture2['fresh_real83_known_supplied_key_cases'])+' Eye_accesses=0')


def verify_execution(out):
    assert (out/'generated/EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes(),'Executed source changed; retain old pin and explicitly record amendment'


def wire_replay(events,sigma,seed):
    previous=sigma.index(seed);result=[seed]
    for ev in events:
        previous=(previous+ev['d'])%83;result.append(sigma[previous])
    return result


def run(root,out):
    verify_execution(out);inputs=load(out/'INPUTS.json');assert inputs['fixture_gate']['passed_before_Eye']
    env,guards=helpers(root);assert guards==inputs['guarded_helpers']
    models=load(out/'generated/KEY_CONSTRUCTIONS.json')['models']
    raw=verified(root/'data/derived/messages.json',EYE_SHA);obj=json.loads(raw);msgs=obj['messages']
    values=[v for name in NAMES for v in msgs[name]['values']]
    assert set(msgs)==set(NAMES) and all(type(v)is int for v in values) and set(values)==set(range(83))
    lengths=[len(msgs[n]['values']) for n in NAMES];assert lengths==[99,103,118,102,137,124,119,120,114]
    assert all(a!=b for n in NAMES for a,b in zip(msgs[n]['values'],msgs[n]['values'][1:]))
    records=[];perkey=[]
    for item in models:
        meta=item['metadata']
        if meta['status']!='NEW_PENDING':continue
        keyrecs=[];L=len(item['primer'])
        for name in NAMES:
            c=msgs[name]['values'];p,events=env['decode'](c,item['rank'],item['primer'])
            assert p==env['oracle_decode'](c,item['sigma'],item['primer'])==env['independent_plain'](c,item['sigma'],item['primer'])
            wire_ok=wire_replay(events,item['sigma'],c[0])==c;assert wire_ok
            full_ok=body_ok=False
            if all(x is not None for x in p):
                assert env['encode'](p,item['sigma'],item['primer'],c[0])==c;full_ok=True
                assert env['encode_carried_body'](p[15:],item['sigma'],item['primer'],p[:15],c[15])==c[16:];body_ok=True
            rec={'id':item['id'],'message':name,'seed_c0':c[0],'full_values':p,'full_text':env['render'](p),
                 'header15':env['render'](p[:15]),'body':env['render'](p[15:]),'primer_length':L,
                 'full_slots':len(p),'header_slots':15,'body_slots':len(p[15:]),'unknown_full':sum(x is None for x in p),
                 'unknown_body':sum(x is None for x in p[15:]),'unsupported_d0':sum(e['unsupported_q0'] for e in events),
                 'unknown_feedback':sum(e['unknown_feedback'] for e in events),'feedback_slots':max(0,len(p)-L),
                 'ordinary_full_reencryption':full_ok,'ordinary_carried_body_reencryption':body_ok,
                 'wire_full_replay':wire_ok,'wire_carried_body_replay':wire_replay(events[15:],item['sigma'],c[15])[1:]==c[16:]}
            assert rec['full_text']==rec['header15']+rec['body']
            records.append(rec);keyrecs.append(rec)
        perkey.append({**meta,'status':'EXECUTED_UNREAD','frames':9,'feedback_active_frames':sum(r['feedback_slots']>0 for r in keyrecs),
                       'feedback_slots':sum(r['feedback_slots'] for r in keyrecs),
                       **{k:sum(r[k] for r in keyrecs) for k in ['full_slots','body_slots','header_slots','unknown_full','unknown_body','unsupported_d0','unknown_feedback','ordinary_full_reencryption','ordinary_carried_body_reencryption','wire_full_replay','wire_carried_body_replay']}})
    save(out/'generated/TRANSCRIPTS.json',{'records':records,'selection':'all new models; no scores'})
    save(out/'generated/COUNTS.json',{'per_key':perkey,'per_frame':[{k:v for k,v in r.items() if k not in ['full_values','full_text','header15','body']} for r in records]})
    ids=[r['id'] for r in perkey];save(out/'generated/INSPECTION.json',{'inspected_ids':[],'remaining_ids':ids,'outputs_read':0,'coherent_passages':0,'reading_records':[]})
    inputs['Eye_receipt']=pin(root/'data/derived/messages.json','data/derived/messages.json');inputs['status']='EXECUTED; readability pending'
    inputs['Eye_values']={'identity0_to82':True,'lengths':lengths,'no_adjacent_repeats':True,'not_blind':True};save(out/'INPUTS.json',inputs)
    print('EXECUTED',len(perkey),'new models',len(records),'frames','UNKNOWN',sum(r['unknown_full'] for r in records),
          'feedback_active',sum(r['feedback_slots']>0 for r in records),'feedback_slots',sum(r['feedback_slots'] for r in records),'inspection_pending')


def read(out,start,count):
    records=load(out/'generated/TRANSCRIPTS.json')['records'];ids=list(dict.fromkeys(r['id'] for r in records));end=min(start+count,len(ids));chosen=ids[start:end]
    print(f'READ_CHUNK [{start}:{end}] keys={len(chosen)} outputs={len(chosen)*9}; FULL is exact HEADER15+BODY, c0 metadata excluded.')
    for keyid in chosen:
        print('\nKEY',keyid)
        for r in records:
            if r['id']==keyid:print(r['message'],'H='+json.dumps(r['header15'],ensure_ascii=False),'B='+json.dumps(r['body'],ensure_ascii=False))
    print('END_READ_CHUNK',start,end,'UNTRUNCATED_EXPECTED_OUTPUTS',len(chosen)*9)


def mark(out,through):
    ins=load(out/'generated/INSPECTION.json');ids=ins['inspected_ids']+ins['remaining_ids'];old=len(ins['inspected_ids'])
    assert old<=through<=len(ids)
    ins['inspected_ids']=ids[:through];ins['remaining_ids']=ids[through:];ins['outputs_read']=9*through
    ins['reading_records'].append({'start':old,'end':through,'outputs':9*(through-old),'verdict':'No coherent Finnish/English; tiny fragments insufficient','full_header_body_read':True,'UNKNOWN_retained':True})
    save(out/'generated/INSPECTION.json',ins);print('READ_RECORDED',through,'keys',9*through,'outputs remaining',len(ids)-through)


def final(out):
    verify_execution(out);inputs=load(out/'INPUTS.json');counts=load(out/'generated/COUNTS.json');ins=load(out/'generated/INSPECTION.json')
    assert ins['coherent_passages']==0
    perkey=counts['per_key'];readset=set(ins['inspected_ids']);lookup={r['id']:r for r in perkey}
    totals={k:sum(x[k] for x in perkey) for k in ['frames','full_slots','header_slots','body_slots','unknown_full','unknown_body','unsupported_d0','unknown_feedback','feedback_active_frames','feedback_slots','ordinary_full_reencryption','ordinary_carried_body_reencryption','wire_full_replay','wire_carried_body_replay']}
    rows=[]
    for meta in inputs['source_rows']:
        r=dict(lookup.get(meta['id'],meta));executed=meta['id'] in lookup
        r['verdict']='NOTHING' if meta['id'] in readset else ('UNCLEAR_UNREAD' if executed else 'ALIAS_REUSED_SCOPE' if 'ALIAS' in meta['status'] else 'UNCLEAR_CAPACITY')
        r['outputs_read']=9 if meta['id'] in readset else 0;rows.append(r)
    save(out/'generated/COMPLETION_ROWS.json',rows)
    manifest=[pin(out/rel,rel) for rel in ['generated/EXECUTED_SOURCE.py','generated/FIXTURES.json','generated/KEY_CONSTRUCTIONS.json','generated/TRANSCRIPTS.json','generated/COUNTS.json','generated/INSPECTION.json','generated/COMPLETION_ROWS.json']]
    result={'date':DAY,'tier':1,'status':'NOTHING' if not ins['remaining_ids'] else 'UNCLEAR_UNREAD_REMAINDER',
            'method':METHOD,'candidate_fields':25,'new_distinct_models':len(perkey),'prior_aliases':inputs['duplicate_preflight']['prior_aliases'],
            'within_packet_aliases':inputs['duplicate_preflight']['current_aliases'],'capacity_unexecuted':inputs['duplicate_preflight']['capacity_unexecuted'],
            'counts':totals,'feedback_inactive_frames':totals['frames']-totals['feedback_active_frames'],
            'keys_ever_activating_feedback':sum(r['feedback_active_frames']>0 for r in perkey),
            'keys_never_activating_feedback':[r['id'] for r in perkey if not r['feedback_active_frames']],
            'models_manually_read':len(readset),'outputs_manually_read':ins['outputs_read'],'remaining_ids':ins['remaining_ids'],
            'coherent_passages':0,'rows':rows,'fixture_gate':inputs['fixture_gate'],
            'source_provenance_limit':'current English from October XML references; NOT authenticated October wording or runtime newline behavior',
            'limit':'Finite supplied-key coverage only. Long fields may never reach recurrence; complete82 validity and wire replay are not signal. No source expansion, fit, scoring, null/p, heldout or family exclusion.',
            'original_execution_source':inputs['original_execution_source'],'final_script':pin(Path(__file__).resolve(),SCRIPT),
            'generated_manifest':manifest,'regeneration':inputs['regeneration'],'dependencies':'Python3 standard library','seeds':None,'nulls':0,'p_value':None,
            'numeric_line':f"25 fields/{len(perkey)} new models/{totals['frames']} frames; {ins['outputs_read']} full/header/body outputs read,0 coherent; {totals['feedback_active_frames']} feedback-active/{totals['frames']-totals['feedback_active_frames']} primer-only frames; {totals['feedback_slots']} feedback slots; {len(ins['remaining_ids'])} unread models"}
    save(out/'RESULT.json',result)
    lines=['# Current English tablet fields - unchanged plaintext-feedback trials','',result['numeric_line'],'',
           'One whole field supplies one independent key; no additional settings. c0 is seed metadata, header15 carried. Current wording is not authenticated October text.','',
           '| Field ID | Localization field | L | Tuple SHA256 | Disposition | Feedback frames / slots | Read outputs | Tier1 result |','| --- | --- | ---: | --- | --- | --- | ---: | --- |']
    for r in rows:
        lines.append('| '+r['id']+' | '+','.join(r['field_keys'])+' | '+str(r['normalized_characters'])+' | '+str(r['construction_sha256'])+' | '+r['status']+((' -> '+r['alias_to']) if r.get('alias_to') else '')+' | '+str(r.get('feedback_active_frames',0))+' / '+str(r.get('feedback_slots',0))+' | '+str(r['outputs_read'])+' | '+r['verdict']+' |')
    (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(result['numeric_line']);print(json.dumps({'script':result['final_script'],'compact_pins':[pin(out/n,n) for n in ['INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md']],'manifest_field':'generated_manifest'},ensure_ascii=False))


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path('.'));p.add_argument('--out',type=Path,default=Path(OUT))
    p.add_argument('--stage',choices=['prepare','run','read','mark','finalize'],required=True);p.add_argument('--start',type=int,default=0);p.add_argument('--count',type=int,default=5);p.add_argument('--through',type=int)
    a=p.parse_args()
    if a.stage=='prepare':prepare(a.root.resolve(),a.out)
    elif a.stage=='run':run(a.root.resolve(),a.out)
    elif a.stage=='read':read(a.out,a.start,a.count)
    elif a.stage=='mark':mark(a.out,a.through)
    else:final(a.out)
if __name__=='__main__':main()
