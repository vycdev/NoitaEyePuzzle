"""Readability completion of existing fixed LC4 models; zero new cipher trials.

Only pinned pure LC4/keyword AST definitions are evaluated. No old CLI, scorer,
source search or fitted solver. Each unread key is inspected in original order.
"""
import argparse
import ast
import hashlib
import json
import shutil
import sys
import time
import unicodedata
from pathlib import Path

SCRIPT='scripts/tier1_lc4_dictionary_read_completion.py'
OUT='results/tier1_lc4_dictionary_read_completion_20261011'
OLD='results/tier1_lc4_key_coverage_20261011'
DOCS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']
KEYS='results/tier1_keyword_autokey_20261010/generated/KEYS.json'
KEY_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
EYE='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
HELPER='scripts/tier1_keyword_autokey.py'
LC4='scripts/tier1_keyword_lc4_rectangle.py'
OLD_SCRIPT='scripts/tier1_lc4_key_coverage.py'
GEN_NAMES=['KEY_COVERAGE.json','COUNTS.json','TRANSCRIPTS.json']
DEFS=['config','state','clone','core_step','encode_events','decode_events','full_encode','full_decode','render']
METHOD={'scope':'Completion of readability for existing460 unread fixed LC4 literal-key models; ZERO new cipher/key pairs, menus or settings.',
 'rule':'Exactly prior pinned2x41 LC4 grid, numeric_mixed83 carrier, same canonical inventory and source keyword.',
 'framing':'Full forward, c0 seed metadata;15 decoded header units correspond to c1..c15. Carried body starts c16/plaintext15; no reset.',
 'selection':'ALL460 previously unread computed models in original source/keyID order; every9 FULL/header/body outputs. No scoring/filtering/word search.',
 'cache_control':'Reproduce all27 selected old keys/243 cached outputs exactly BEFORE reconstructing460 unread models.',
 'reencryption':'Compare per-key tuple, full/body slots, UNKNOWN/d0 events and full/carried-body ordinary plaintext numeric reencryption counts to original caches.',
 'coverage':'If time cap interrupts, exact inspected and remainingIDs retained; unread outputs remain UNCLEAR.',
 'signal':'Sustained coherent FI/EN with ordinary reencryption. Tiny chance fragments/automatic complete82 validity are insufficient.',
 'limit':'Same exposed finite dictionary/model only; no new cipher family or LC4-family exclusion, no blind validation.',
 'nulls':0,'p_value':None,'new_cipher_key_pairs':0}


def sha(b):return hashlib.sha256(b).hexdigest()

def pin(p):
 b=Path(p).read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b),'canonical_LF_sha256':sha(b.replace(b'\r\n',b'\n'))}

def read(p):return json.loads(Path(p).read_text('utf-8-sig'))

def write(p,obj):Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n','utf-8')

def source_guard(path,expected,names,constants=(),env=None):
 b=path.read_bytes();lf=b.replace(b'\r\n',b'\n')
 assert sha(b)==expected['sha256'] or sha(lf)==expected['canonical_LF_sha256'],str(path)
 tree=ast.parse(b.decode('utf-8-sig'));selected=[];hashes={}
 for name in list(constants)+list(names):
  if name in constants:found=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
  else:found=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name]
  assert len(found)==1,name
  n=found[0];h=sha(ast.dump(n,include_attributes=False).encode());assert h==expected['selected_definition_AST_sha256'][name],name
  selected.append(n);hashes[name]=h
 namespace={} if env is None else dict(env)
 exec(compile(ast.Module(body=selected,type_ignores=[]),str(path),'exec'),namespace)
 return namespace,{'source':pin(path),'selected_AST_sha256':hashes,'whole_module_or_CLI_executed':False,'imports_input_readers_scorer':False}


def load_definitions(repo,old_inputs):
 guards={Path(g['path']).name:g for g in old_inputs['source_guards']}
 helper,hpin=source_guard(repo/HELPER,guards[Path(HELPER).name],['normalize','alphabet','invert'],env={'unicodedata':unicodedata})
 lc4,lpin=source_guard(repo/LC4,guards[Path(LC4).name],DEFS,['BASE'],{'json':json,'digest':sha})
 return helper,lc4,[hpin,lpin]


def reconstruct(key,cfg,messages,lc4):
 outputs=[];counts={'full_slots':0,'body_slots':0,'header_slots':0,'unknown_full_slots':0,'unknown_body_slots':0,'unsupported_d0_events':0,'full_roundtrips':0,'body_roundtrips':0,'frames':0}
 per_message=[]
 for mid,rec in messages.items():
  cipher=rec['values'];plain,digits,end,unsupported=lc4['full_decode'](cipher,cfg)
  header,_,hs,_=lc4['full_decode'](cipher[:16],cfg)
  body,_,bodyend,_=lc4['decode_events'](cipher[16:],lc4['clone'](hs) if hs is not None else None,cipher[15],cfg)
  assert header==plain[:15] and body==plain[15:] and bodyend==end
  full_ok=lc4['full_encode'](plain,cipher[0],cfg)==cipher if all(p is not None for p in plain) else None
  body_ok=lc4['encode_events'](body,lc4['clone'](hs),cipher[15],cfg)==cipher[16:] if hs is not None and all(p is not None for p in body) else None
  assert full_ok is not False and body_ok is not False
  local={'full_slots':len(plain),'body_slots':len(body),'header_slots':len(header),'unknown_full_slots':sum(p is None for p in plain),'unknown_body_slots':sum(p is None for p in body),'unsupported_d0_events':len(unsupported),'full_roundtrips':int(full_ok is True),'body_roundtrips':int(body_ok is True),'frames':1}
  for k,v in local.items():counts[k]+=v
  per_message.append({'message':mid,**local})
  out={'key_id':key,'message':mid,'seed_c0_metadata':cipher[0],'header15':lc4['render'](header),'body':lc4['render'](body),'full_decoded_excluding_c0':lc4['render'](plain),'full_plaintext_IDs':plain,'unknown_full_indices':[i for i,p in enumerate(plain) if p is None],'unsupported_cipher_indices':[i+1 for i in unsupported],'exact_full_reencryption':full_ok,'exact_carried_body_reencryption':body_ok,'post_header_state':hs,**local}
  assert out['header15']+out['body']==out['full_decoded_excluding_c0']
  outputs.append(out)
 return outputs,{'key_id':key,'counts':counts,'per_message':per_message}


def compare_counts(actual,old):
 assert actual['key_id']==old['key_id']
 for k,v in actual['counts'].items():assert v==old['counts'][k],(actual['key_id'],k)
 assert len(actual['per_message'])==len(old['per_message'])==9
 for a,b in zip(actual['per_message'],old['per_message']):
  for k,v in a.items():assert v==b[k],(actual['key_id'],k)


def prepare(repo,out):
 began=time.monotonic();out.mkdir(parents=True,exist_ok=True);gen=out/'generated';gen.mkdir(exist_ok=True)
 oldi=read(repo/OLD/'INPUTS.json');oldr=read(repo/OLD/'RESULT.json')
 assert oldr['new_distinct_executed_keys']==487 and len(oldr['selected_key_ids'])==27
 named={Path(a['path']).name:a for a in oldr['artifacts']}
 genpins=[]
 for name in GEN_NAMES:
  actual=pin(repo/OLD/'generated'/name);expected=named[name]
  assert actual['sha256']==expected['sha256'] and actual['bytes']==expected['bytes'];genpins.append(actual)
 old_source=pin(repo/OLD_SCRIPT);assert old_source['canonical_LF_sha256']==oldr['original_execution_source']['canonical_LF_sha256']
 helper,lc4,spins=load_definitions(repo,oldi)
 kp=pin(repo/KEYS);assert kp['sha256']==KEY_SHA and kp['bytes']==765762
 packet=read(repo/KEYS)['keys'];byid={k['id']:k for k in packet};assert len(packet)==1176
 coverage=read(repo/OLD/'generated/KEY_COVERAGE.json')['rows']
 computed=[r for r in coverage if r['status']=='COMPUTE_UNINSPECTED'];assert len(computed)==487
 prior=set(oldr['selected_key_ids']);unread=[r['key_id'] for r in computed if r['key_id'] not in prior];assert len(unread)==460
 configs={}
 for row in computed:
  entry=byid[row['key_id']];cfg=lc4['config'](entry,helper)
  assert cfg['fingerprint']==row['derived_sha256'] and entry['normalized']==row['normalized']
  configs[row['key_id']]=cfg
 # Supplied-key controls, not unknown-key recovery; all before candidate messages.
 test='HEADER STATE15! This is known supplied text. Tämä on tunnettu teksti, ÅÄÖ ja123.'
 cfg=configs[computed[0]['key_id']];plain=[lc4['BASE'].index(c) for c in test]
 wire=lc4['full_encode'](plain,37,cfg);decoded,_,_,_=lc4['full_decode'](wire,cfg);assert decoded==plain
 header,_,hs,_=lc4['full_decode'](wire[:16],cfg);body,_,_,_=lc4['decode_events'](wire[16:],lc4['clone'](hs),wire[15],cfg)
 assert header==plain[:15] and body==plain[15:] and lc4['encode_events'](body,lc4['clone'](hs),wire[15],cfg)==wire[16:]
 shutil.copyfile(Path(__file__).resolve(),gen/'EXECUTED_SOURCE.py')
 write(gen/'TARGETS.json',{'prior27':oldr['selected_key_ids'],'unread460':unread,'old_source_capacity':oldr['source_capacity'],'new_cipher_key_pairs':0})
 sourcepins={n:pin(repo/n) for n in DOCS+[OLD+'/INPUTS.json',OLD+'/RESULT.json',OLD+'/KEY_TRIAL_ROWS.md',OLD+'/IMPORT_NOTE.md']}
 inputs={'date':'2026-10-11','tier':1,'method':METHOD,'owned_paths':[SCRIPT,OUT+'/**'],'exact_read_allowlist':DOCS+[OLD+'/'+n for n in ['INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md','IMPORT_NOTE.md']]+[OLD+'/generated/'+n for n in GEN_NAMES]+[OLD_SCRIPT,LC4,HELPER,KEYS,EYE,'own new files'],'source_pins':sourcepins,'old_coverage_source_pin':old_source,'guarded_sources':spins,'old_generated_pins':genpins,'key_packet':kp,'pre_Eye_checks':{'all487_derived_tuples_match':True,'known_supplied_key_full_and_carried_body':True,'targets460_old27_disjoint':True},'target_counts':{'old_computed_models':487,'prior_inspected_models':27,'unread_models':460,'new_pairs':0,'capacity_rows_not_reexecuted':679,'aliases_not_reexecuted':2},'original_execution_source':pin(gen/'EXECUTED_SOURCE.py'),'Eye_accessed':False,'dependencies':'Python3.12 stdlib only; pure guarded definitions','random_seeds':[],'regenerate':[f'python -X utf8 {SCRIPT} --repo . --stage prepare',f'python -X utf8 {SCRIPT} --repo . --stage reconstruct',f'python -X utf8 {SCRIPT} --stage read --start 0 --count 20','Read emitted FULL as exact HEADER15 + BODY; then --stage mark --through N to record the actually read prefix.',f'python -X utf8 {SCRIPT} --stage finalize'],'all9_already_exposed':True}
 write(out/'INPUTS.json',inputs)
 print(json.dumps({'prepared':True,'counts':inputs['target_counts'],'elapsed':time.monotonic()-began},ensure_ascii=False))


def reconstruct_all(repo,out):
 gen=out/'generated';inputs=read(out/'INPUTS.json');assert pin(Path(__file__))['sha256']==inputs['original_execution_source']['sha256']
 oldi=read(repo/OLD/'INPUTS.json');helper,lc4,spins=load_definitions(repo,oldi);assert spins==inputs['guarded_sources']
 kp=pin(repo/KEYS);assert kp==inputs['key_packet'];byid={k['id']:k for k in read(repo/KEYS)['keys']}
 targets=read(gen/'TARGETS.json');oldcounts={r['key_id']:r for r in read(repo/OLD/'generated/COUNTS.json')['per_key']}
 epin=pin(repo/EYE);assert epin['sha256']==EYE_SHA
 messages=read(repo/EYE)['messages'];assert len(messages)==9
 assert set(c for m in messages.values() for c in m['values'])==set(range(83))
 oldtrans=read(repo/OLD/'generated/TRANSCRIPTS.json')['readouts'];cache={(r['key_id'],r['message']):r for r in oldtrans}
 # First reproduce all27 previously selected keys and243 numeric/full transcripts.
 cache_matches=[]
 for key in targets['prior27']:
  cfg=lc4['config'](byid[key],helper);outs,counts=reconstruct(key,cfg,messages,lc4);compare_counts(counts,oldcounts[key])
  for actual in outs:
   cached=cache[key,actual['message']]
   for field,value in actual.items():assert value==cached[field],(key,actual['message'],field)
  cache_matches.append({'key_id':key,'nine_cached_transcripts_exact':True,'per_key_counts_exact':True})
 assert len(cache_matches)==27 and len(oldtrans)==243
 write(gen/'CACHE_EQUIVALENCE.json',{'prior27':cache_matches,'exact_full_transcripts':243,'numeric_plaintext_ids_and_post_header_states_match':True,'original_counts_compared_except_body_language_floor_metric':'No scorer executed; full/body slots/UNKNOWN/d0/ordinary roundtrips compared exactly.'})
 allout=[];allcounts=[];began=time.monotonic()
 for key in targets['unread460']:
  cfg=lc4['config'](byid[key],helper);outs,counts=reconstruct(key,cfg,messages,lc4);compare_counts(counts,oldcounts[key])
  allout.extend(outs);allcounts.append(counts)
 assert len(allout)==4140 and len(allcounts)==460
 write(gen/'TRANSCRIPTS.json',{'key_ids':targets['unread460'],'readouts':allout})
 write(gen/'COUNTS.json',{'per_key':allcounts,'all_original_counts_exact':True,'reconstruction_only_zero_new_pairs':True})
 inputs['Eye_accessed']=True;inputs['Eye_pin']=epin;inputs['cache_equivalence']={'27keys_243_full_transcripts_exact':True,'before_remaining460_reconstructed':True,'old_per_key_counts_exact':True};inputs['elapsed_reconstruction_seconds']=time.monotonic()-began
 write(out/'INPUTS.json',inputs)
 write(gen/'INSPECTION.json',{'inspected_key_ids':[],'remaining_key_ids':targets['unread460'],'inspected_full_header_body_outputs':0,'coherent_passages':0,'order':'Original source/keyID order','UNKNOWNs_retained':True,'reading_records':[]})
 print(json.dumps({'cache27_exact':True,'remaining460_reconstructed':True,'frames':4140,'new_cipher_key_pairs':0,'old_counts_exact':True,'elapsed':time.monotonic()-began},ensure_ascii=False))


def show_chunk(out,start,count):
 d=read(out/'generated/TRANSCRIPTS.json');keys=d['key_ids'][start:start+count];wanted=set(keys)
 rows=[r for r in d['readouts'] if r['key_id'] in wanted]
 print(f'READ_CHUNK indices[{start}:{start+len(keys)}] keys={len(keys)} outputs={len(rows)}; FULL is exact HEADER15 + BODY (c0 metadata excluded).')
 oldkey=None
 for row in rows:
  if row['key_id']!=oldkey:print('\nKEY',row['key_id']);oldkey=row['key_id']
  print(row['message']+' H='+json.dumps(row['header15'],ensure_ascii=False)+' B='+json.dumps(row['body'],ensure_ascii=False))
 print('END_READ_CHUNK',start,start+len(keys),'UNTRUNCATED_EXPECTED_OUTPUTS',len(rows))


def mark(out,through):
 gen=out/'generated';targets=read(gen/'TARGETS.json')['unread460'];inspection=read(gen/'INSPECTION.json')
 assert 0<=through<=460 and through>=len(inspection['inspected_key_ids'])
 first=len(inspection['inspected_key_ids']);inspection['inspected_key_ids']=targets[:through];inspection['remaining_key_ids']=targets[through:];inspection['inspected_full_header_body_outputs']=9*through
 inspection['reading_records'].append({'source_indices':[first,through],'key_ids':targets[first:through],'full_header_body_outputs':9*(through-first),'coherent_passages':0,'disposition':'Every uncensored FULL (HEADER15+BODY) manually read with case/punctuation/UNKNOWN retained; no sustained coherent FI/EN.'})
 write(gen/'INSPECTION.json',inspection)
 print('MANUAL_READ_PREFIX_RECORDED',through,'keys',9*through,'outputs','REMAINING',460-through)


def finalize(out):
 gen=out/'generated';inputs=read(out/'INPUTS.json');inspection=read(gen/'INSPECTION.json');targets=read(gen/'TARGETS.json');counts=read(gen/'COUNTS.json')['per_key'];done=set(inspection['inspected_key_ids'])
 assert inspection['coherent_passages']==0 and len(done)+len(inspection['remaining_key_ids'])==460
 assert pin(Path(__file__))['sha256']==inputs['original_execution_source']['sha256']
 totals={k:sum(r['counts'][k] for r in counts) for k in counts[0]['counts']};readtotals={k:sum(r['counts'][k] for r in counts if r['key_id'] in done) for k in counts[0]['counts']}
 rows=[{'key_id':r['key_id'],'old_trial':OLD+'/KEY_TRIAL_ROWS.md','reconstruction_counts_exact':True,'additional_read_outputs':9 if r['key_id'] in done else 0,'status':'NOTHING_IN_ALL9_FULL_HEADER_BODY_READ' if r['key_id'] in done else 'UNCLEAR_UNREAD','new_cipher_key_pairs':0} for r in counts]
 write(gen/'COMPLETION_ROWS.json',rows)
 manifest=[pin(p)|{'path':p.relative_to(out).as_posix()} for p in sorted(gen.iterdir()) if p.is_file()]
 status='NOTHING_FOR_COMPLETED_READABILITY_SCOPE' if not inspection['remaining_key_ids'] else 'NOTHING_IN_INSPECTED_SCOPE; UNCLEAR_REMAINING_CAPPED'
 result={'date':'2026-10-11','tier':1,'status':status,'method':METHOD,'new_cipher_key_pairs':0,'old_computed_models':487,'prior_read_models':27,'completion_target_models':460,'additional_models_read':len(done),'additional_full_header_body_outputs_read':9*len(done),'total_old_dictionary_models_read_now':27+len(done),'remaining_models_unread':len(inspection['remaining_key_ids']),'coherent_passages':0,'reconstruction_counts':totals,'actually_read_counts':readtotals,'cache_equivalence':inputs['cache_equivalence'],'old679capacity_and2aliases_never_reexecuted':True,'inspected_key_ids':inspection['inspected_key_ids'],'remaining_key_ids':inspection['remaining_key_ids'],'original_execution_source':inputs['original_execution_source'],'final_script':pin(Path(__file__)),'generated_manifest':manifest,'regeneration':inputs['regenerate'],'nulls':0,'p_value':None,'limits':METHOD['limit']}
 result['numeric_line']=f"Readability completion: {len(done)}/460 additional existing models, {9*len(done)} FULL/header/body outputs read,0 coherent; {460-len(done)} unread;243 cached outputs exact;0 new cipher/key trials."
 inputs['generated_manifest']=manifest;inputs['inspection_summary']={'read_models':len(done),'unread_models':460-len(done),'full_outputs_read':9*len(done),'no_scoring_or_filtering':True}
 write(out/'INPUTS.json',inputs);write(out/'RESULT.json',result)
 lines=['# Existing LC4 dictionary - readability completion','',result['numeric_line'],'','The original27 selected models remain prior inspected scope; this table links only460 previously unread existing models. Each FULL equals displayed HEADER15+BODY; c0 seed metadata excluded. No new setting, scoring, null or family/key pair.','', '| Existing key | Additional full/header/body reads | Result | Original row |','| --- | ---: | --- | --- |']
 for row in rows:lines.append(f"| {row['key_id']} | {row['additional_read_outputs']} | {row['status']} | [old trial](../tier1_lc4_key_coverage_20261011/KEY_TRIAL_ROWS.md) |")
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n','utf-8')
 print(result['numeric_line']);print(json.dumps({'compact_pins':[pin(out/n) for n in ['INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md']],'script':pin(Path(__file__)),'generated_artifacts':len(manifest),'generated_bytes':sum(p['bytes'] for p in manifest)},ensure_ascii=False))


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',type=Path,default=Path('.'));p.add_argument('--out',type=Path,default=Path(OUT));p.add_argument('--stage',choices=['prepare','reconstruct','read','mark','finalize'],required=True);p.add_argument('--start',type=int,default=0);p.add_argument('--count',type=int,default=20);p.add_argument('--through',type=int,default=0)
 a=p.parse_args();repo=a.repo.resolve();out=a.out.resolve()
 if a.stage=='prepare':prepare(repo,out)
 elif a.stage=='reconstruct':reconstruct_all(repo,out)
 elif a.stage=='read':show_chunk(out,a.start,a.count)
 elif a.stage=='mark':mark(out,a.through)
 else:finalize(out)

if __name__=='__main__':
 sys.stdout.reconfigure(encoding='utf-8');main()
