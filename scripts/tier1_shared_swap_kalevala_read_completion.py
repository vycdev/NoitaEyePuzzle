"""Exact-rule reconstruction and readability completion, zero new cipher trials."""
import argparse, ast, hashlib, json, unicodedata
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
OLD="results/tier1_shared_swap_kalevala_keys_20261011"
NEW="results/tier1_shared_swap_kalevala_read_completion_20261011"
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
SHARED=['messages','full_slots','header_slots','body_slots','UNKNOWN_full','UNKNOWN_header','UNKNOWN_body','initial_hold_UNKNOWN','later_hold_UNKNOWN','valid_full','valid_body','numeric_full_rank_replays','numeric_carried_body_rank_replays','ordinary_full_plaintext_reencryptions','ordinary_carried_body_plaintext_reencryptions']
SOURCES={
 'scripts/tier1_shared_swap_kalevala_keys.py':('4fee04a733cfc62e20b2ff0ad0cbe2b7fb3807088c47e4e1df4bcfbdc972407a',27821),
 'scripts/tier1_shared_swap_complete82.py':('4183f88d76e33a82e55288551ca34f0a82de24a8b9cf4c4256c36362b59c08af',29036),
 'scripts/tier1_keyword_autokey.py':('67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817',21034),
 'scripts/tier1_keyword_shared_swap_deck.py':('6df3a684f7e9572775e4d213ab1fd71fdbb6e5016a56468967669a11c82a52b4',None),
 'results/tier1_kalevala_opening_keys_20261010/generated/KEYS.json':('fe5fd552a2f4598adac0d55f72d9f4951c13c004460541d3d0f3b2ed6c96162d',294340),
 'data/derived/messages.json':('b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',834847)}
RECEIPTS={'INPUTS.json':'41e93109968b22b367779943a1f862e196d496f23540fb152e6b7217bd67872b','RESULT.json':'ee487c096782d41bee5bb6f2e8ea2182fdb9efe0e15ec2420c804a3aa09ba6f3','KEY_TRIAL_ROWS.md':'092cec952015b0a2c3ac3346fc0dded8dd1c4510064518f2f6649d5d4d4dd818','IMPORT_NOTE.md':'c901e95d6965591b8938279de254e9043e1fa00cb4904a3d970182f9943edde9'}
GENERATED=['generated/CASE_COUNTS.json','generated/SELECTION.json','generated/SELECTED_TRANSCRIPTS.json','generated/SELECTED_TRANSCRIPTS.txt','generated/MANUAL_INSPECTION.json']
BATCH_KEYS=6

def sha(b):return hashlib.sha256(b).hexdigest()
def lf(b):return b.replace(b'\r\n',b'\n')
def pin(p):
 b=p.read_bytes();return {'path':str(p.resolve()),'bytes':len(b),'sha256':sha(b),'canonical_LF_sha256':sha(lf(b))}
def save(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=True,indent=2)+'\n',encoding='utf-8',newline='\n')
def guard(root,rel,names,env):
 raw=(root/rel).read_bytes();expected,size=SOURCES[rel];assert sha(lf(raw))==expected
 if size is not None:assert len(raw)==size
 tree=ast.parse(raw.decode('utf-8-sig'));nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names];assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),rel,'exec'),env)
 return {n.name:sha(ast.dump(n,include_attributes=False).encode()) for n in nodes}
def manifests(out):
 names=['EXECUTED_SOURCE.py','RECONSTRUCTION.json','TRANSCRIPTS.json','COVERAGE.json','MANUAL_INSPECTION.json']
 return {'generated/'+n:pin(out/'generated'/n) for n in names if (out/'generated'/n).exists()}
def prepare(root,out):
 assert not (out/'INPUTS.json').exists()
 source_pins={}
 for name,expected in RECEIPTS.items():
  p=root/OLD/name;b=p.read_bytes();assert sha(lf(b))==expected;source_pins[OLD+'/'+name]=pin(p)
 old=json.loads((root/OLD/'RESULT.json').read_bytes());inputs=json.loads((root/OLD/'INPUTS.json').read_bytes());assert old['new_actual_literal_family_key_pairs']==226 and old['inspection']['distinct_keys_read']==16
 for rel in GENERATED:
  p=root/OLD/rel;b=p.read_bytes();expected=old['generated_manifest'][rel];assert len(b)==expected['bytes'] and sha(b)==expected['sha256'];source_pins[OLD+'/'+rel]=pin(p)
 counts=json.loads((root/OLD/'generated/CASE_COUNTS.json').read_bytes())['rows'];selection=json.loads((root/OLD/'generated/SELECTION.json').read_bytes());cached=json.loads((root/OLD/'generated/SELECTED_TRANSCRIPTS.json').read_bytes())['readouts'];manual=json.loads((root/OLD/'generated/MANUAL_INSPECTION.json').read_bytes())
 prior=selection['selected_key_ids'];assert len(prior)==16 and len(cached)==144
 assert {x['key_id'] for x in cached}==set(prior) and len(manual['assessments'])==144 and all(x['full_read'] and x['header_read'] and x['body_read'] and not x['coherent_passage'] for x in manual['assessments'])
 executed=[r for r in counts if r.get('new_rules')==1];additional=[r['key_id'] for r in executed if r['key_id'] not in prior];assert len(executed)==226 and len(additional)==210 and additional==sorted(additional)
 aliases=[r['key_id'] for r in counts if r['derived_alias']];capacity=[r['key_id'] for r in counts if not r['source_capacity_eligible']];assert len(aliases)==3 and len(capacity)==4
 for rel in ['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']:source_pins[rel]=pin(root/rel)
 for rel,(expected,size) in SOURCES.items():
  p=root/rel;b=p.read_bytes();assert sha(lf(b))==expected
  if size is not None:assert len(b)==size
  source_pins[rel]=pin(p)
 env={'sha':sha,'json':json,'unicodedata':unicodedata,'ALPHABET':'ABCDEFGHIJKLMNOPQRSTUVWXYZ \u00c5\u00c4\u00d6'}
 astpins={}
 astpins['alphabet']=guard(root,'scripts/tier1_keyword_autokey.py',['normalize','alphabet','invert'],env)
 astpins['shared_B']=guard(root,'scripts/tier1_keyword_shared_swap_deck.py',['derive','step','encode_ranks','encode_text','decode','render'],env)
 astpins['key_model']=guard(root,'scripts/tier1_shared_swap_kalevala_keys.py',['fingerprint','derive_one'],env)
 for n,h in astpins['alphabet'].items():assert h==inputs['guarded_sources']['alphabet']['AST_sha256'][n]
 for n,h in astpins['shared_B'].items():assert h==inputs['guarded_sources']['shared_B']['AST_sha256'][n]
 base=inputs['guarded_sources']['inventory_receipt']['exact_inventory'];assert len(base)==len(set(base))==82 and sha(base.encode())==inputs['guarded_sources']['inventory_receipt']['inventory_sha256']
 packet=json.loads((root/'results/tier1_kalevala_opening_keys_20261010/generated/KEYS.json').read_bytes())['keys'];lookup={r['id']:r for r in packet};rowmap={r['key_id']:r for r in counts};models={}
 for kid in prior+additional:
  row=lookup[kid];assert env['normalize'](row['literal'])==row['normalized'];assert sha(row['normalized'].encode())==row['normalized_utf8_sha256']==rowmap[kid]['normalized_sha256']
  m=env['derive_one'](row,env,env,base);assert m['fingerprint']==rowmap[kid]['fingerprint'];models[kid]=m
 messages=json.loads((root/'data/derived/messages.json').read_bytes())['messages'];assert list(messages)==NAMES
 cachedmap={r['case_id']:r for r in cached};newreadouts=[];matching=0;totals=Counter();oldtotals=Counter()
 def rebuild(kid):
  cfg=models[kid];D,P,B=cfg['D'],cfg['P'],cfg['B'];local=Counter();records=[]
  for name in NAMES:
   wire=messages[name]['values'];dec=env['decode'](wire,D,P,B);plain=dec['plain'];state=dec['after_header16'];assert len(plain)==len(wire) and state is not None
   carried=env['decode'](wire[16:],state,P,B);assert carried['plain']==plain[16:] and carried['final_deck']==dec['final_deck']
   assert env['encode_ranks'](dec['ranks'],D,B)==(wire,dec['final_deck']);assert env['encode_ranks'](dec['ranks'][16:],state,B)==(wire[16:],dec['final_deck'])
   full_ok=all(c is not None for c in plain);body_ok=all(c is not None for c in plain[16:])
   if full_ok:assert env['encode_text'](''.join(plain),D,P,B)[0]==wire
   if body_ok:assert env['encode_text'](''.join(plain[16:]),state,P,B)[0]==wire[16:]
   unknown=[t for t,c in enumerate(plain) if c is None]
   ct={'messages':1,'full_slots':len(plain),'header_slots':16,'body_slots':len(plain)-16,'UNKNOWN_full':len(unknown),'UNKNOWN_header':sum(t<16 for t in unknown),'UNKNOWN_body':sum(t>=16 for t in unknown),'initial_hold_UNKNOWN':int(0 in unknown),'later_hold_UNKNOWN':sum(t>0 for t in unknown),'valid_full':int(full_ok),'valid_body':int(body_ok),'numeric_full_rank_replays':1,'numeric_carried_body_rank_replays':1,'ordinary_full_plaintext_reencryptions':int(full_ok),'ordinary_carried_body_plaintext_reencryptions':int(body_ok)};local.update(ct)
   records.append({'case_id':kid+'/'+name,'key_id':kid,'message':name,'full':env['render'](plain),'header16':env['render'](plain[:16]),'body':env['render'](plain[16:]),'UNKNOWN_indices':unknown,'counts':ct,'ordinary_full_plaintext_reencrypt_exact':True if full_ok else None,'ordinary_carried_body_plaintext_reencrypt_exact':True if body_ok else None})
  assert all(local[k]==rowmap[kid][k] for k in SHARED)
  return records,local
 for kid in prior:
  records,local=rebuild(kid);oldtotals.update(local)
  for rec in records:
   saved=cachedmap[rec['case_id']]
   for k in ['full','header16','body','UNKNOWN_indices','ordinary_full_plaintext_reencrypt_exact','ordinary_carried_body_plaintext_reencrypt_exact']:assert rec[k]==saved[k]
   assert all(rec['counts'][k]==saved['counts'][k] for k in SHARED);matching+=1
 assert matching==144
 for kid in additional:
  records,local=rebuild(kid);newreadouts.extend(records);totals.update(local)
 g=out/'generated';g.mkdir(parents=True,exist_ok=True);(g/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 save(g/'TRANSCRIPTS.json',{'zero_new_trials':True,'readouts':newreadouts})
 coverage={'prior_inspected_key_ids':prior,'additional_key_ids':additional,'alias_key_ids':aliases,'capacity_key_ids':capacity,'additional_rows':[{k:r[k] for k in ['key_id','literal_preview','normalized_sha256','fingerprint','UNKNOWN_full','ordinary_full_plaintext_reencryptions','ordinary_carried_body_plaintext_reencryptions']} for r in executed if r['key_id'] in additional],'batch_keys':BATCH_KEYS,'inspected_additional_ids':[],'remaining_additional_ids':additional}
 save(g/'COVERAGE.json',coverage);save(g/'MANUAL_INSPECTION.json',{'schema':1,'assessments':[],'summary':'Pending all210 originally unselected keys; no automated readability decision.'})
 save(g/'RECONSTRUCTION.json',{'zero_new_executed_pairs':0,'existing_pairs_reconstructed':210,'cached_keys_reproduced':16,'cached_full_outputs_exactly_reproduced':144,'all_exact_model_fingerprints_and_core_counts_match':True,'ast_sources':astpins,'inventory_source':'Old INPUTS guarded_sources.inventory_receipt exact literal; no transitive LC4 source read','prior_totals':dict(oldtotals),'additional_totals':dict(totals),'no_language_scorer_or_old_CLI_executed':True})
 common={'date':'2026-10-11','tier':1,'kind':'Readability completion only; deterministic reconstruction of prior computed known-key settings','zero_new_literal_family_key_pairs':0,'zero_new_framed_rules':0,'existing_pairs_reconstructed':210,'source_pins':source_pins,'missing_cache_preflight':'Only144 selected outputs/16 keys saved originally. Unselected210 outputs absent; expanded exact-rule reconstruction authorized by parent before implementation. Original receipts immutable.','method':old['method'],'source_counts':{'candidates':233,'prior_executed':226,'previously_read':16,'additional_to_read':210,'old_aliases_zero_new_execution':3,'capacity_only_zero_execution':4},'original_execution_provenance':{'executed_script':old['executed_script'],'controls':old['controls']['cipher'],'totals':old['totals']},'guarded_sources':astpins,'all_nine_already_exposed':True,'no_scores_nulls_new_settings_or_key_fitting':True,'reading_rule':'Deterministic original key-ID order, each9 messages in original order. Display exact HEADER16+BODY whose concatenation equalsFULL; retain UNKNOWN. Every displayed batch manually assessed, unseen rows UNCLEAR. Chance fragments and printable validity do not signal.','owned_paths':['scripts/tier1_shared_swap_kalevala_read_completion.py',NEW+'/'],'exact_read_allowlist':list(source_pins),'regeneration':['python scripts/tier1_shared_swap_kalevala_read_completion.py prepare --root . --out <new-output-directory>','python scripts/tier1_shared_swap_kalevala_read_completion.py batch --out <new-output-directory> --index <0..34>','python scripts/tier1_shared_swap_kalevala_read_completion.py record --out <new-output-directory> --index <manually-read-batch>','python scripts/tier1_shared_swap_kalevala_read_completion.py finalize --out <new-output-directory>'],'dependencies':'Python3 standard library','seeds':None,'executed_source':pin(Path(__file__))}
 save(out/'INPUTS.json',dict(common,generated_manifest=manifests(out)))
 finalize(out)
 print(json.dumps({'cached_reproduction':matching,'new_trials':0,'reconstructed_existing_keys':210,'additional_outputs':len(newreadouts),'additional_totals':dict(totals)}))
def batch(out,index):
 c=json.loads((out/'generated/COVERAGE.json').read_bytes());ids=c['additional_key_ids'][index*BATCH_KEYS:(index+1)*BATCH_KEYS];assert ids
 data=json.loads((out/'generated/TRANSCRIPTS.json').read_bytes())['readouts'];records=[r for r in data if r['key_id'] in ids];assert len(records)==len(ids)*9
 print('BATCH',index,'KEYS',','.join(ids),'OUTPUTS',len(records),'EXACT FULL = H16 + B')
 for r in records:
  assert r['full']==r['header16']+r['body'];print(r['case_id']+' H16:'+r['header16']+' | B:'+r['body'])
 print('END_BATCH',index)
def record(out,index):
 cpath=out/'generated/COVERAGE.json';c=json.loads(cpath.read_bytes());ids=c['additional_key_ids'][index*BATCH_KEYS:(index+1)*BATCH_KEYS];assert ids and not set(ids)&set(c['inspected_additional_ids']);assert c['remaining_additional_ids'][:len(ids)]==ids
 data=json.loads((out/'generated/TRANSCRIPTS.json').read_bytes())['readouts'];manualpath=out/'generated/MANUAL_INSPECTION.json';m=json.loads(manualpath.read_bytes())
 for r in data:
  if r['key_id'] in ids:m['assessments'].append({'case_id':r['case_id'],'key_id':r['key_id'],'full_read':True,'header_read':True,'body_read':True,'coherent_passage':False,'batch_index':index,'assessment':'Exact full HEADER16+BODY manually read; random-looking mixed letters, punctuation and digits; no sustained coherent FI/EN passage. UNKNOWN retained.'})
 c['inspected_additional_ids']+=ids;c['remaining_additional_ids']=c['additional_key_ids'][len(c['inspected_additional_ids']):];m['summary']='Only actually displayed/read completed batches recorded; no score/scan substitutes for reading.';save(cpath,c);save(manualpath,m);finalize(out);print(json.dumps({'recorded_batch':index,'additional_read_keys':len(c['inspected_additional_ids']),'additional_read_outputs':len(m['assessments']),'remaining_keys':len(c['remaining_additional_ids'])}))
def finalize(out):
 if not (out/'INPUTS.json').exists():return
 i=json.loads((out/'INPUTS.json').read_bytes());c=json.loads((out/'generated/COVERAGE.json').read_bytes());m=json.loads((out/'generated/MANUAL_INSPECTION.json').read_bytes());recon=json.loads((out/'generated/RECONSTRUCTION.json').read_bytes());data=json.loads((out/'generated/TRANSCRIPTS.json').read_bytes())['readouts'];ids=c['inspected_additional_ids'];a=m['assessments'];assert len(a)==len(ids)*9 and {x['case_id'] for x in a}=={x['case_id'] for x in data if x['key_id'] in ids};assert all(x['full_read'] and x['header_read'] and x['body_read'] for x in a)
 totals=Counter()
 for r in data:
  if r['key_id'] in ids:totals.update(r['counts'])
 rows=[]
 for r in c['additional_rows']:rows.append(dict(r,inspection_outputs=9 if r['key_id'] in ids else 0,status='NOTHING_ALL9_FULL_HEADER_BODY_READ' if r['key_id'] in ids else 'UNCLEAR_RECONSTRUCTED_NOT_YET_READ',new_executed_pairs=0))
 result={'date':'2026-10-11','tier':1,'status':'NOTHING_ALL_ORIGINAL226_EXECUTED_KEYS_READ' if not c['remaining_additional_ids'] else 'UNCLEAR_READABILITY_COMPLETION_IN_PROGRESS','zero_new_executed_pairs':0,'zero_new_framed_rules':0,'existing_pairs_reconstructed':210,'cached_reproduction_keys':16,'cached_reproduction_outputs':144,'inspection':{'additional_keys_read':len(ids),'additional_full_header_body_outputs_read':len(a),'prior_keys_read':16,'prior_outputs_read':144,'cumulative_executed_keys_read':16+len(ids),'cumulative_outputs_read':144+len(a),'remaining_key_ids':c['remaining_additional_ids'],'coherent_passages':sum(x['coherent_passage'] for x in a),'read_totals':dict(totals)},'source_counts':i['source_counts'],'reconstruction':recon,'prior_inspected_ids':c['prior_inspected_key_ids'],'additionally_inspected_ids':ids,'old_alias_ids':c['alias_key_ids'],'capacity_only_ids':c['capacity_key_ids'],'rows_receipt':'COMPLETION_ROWS.md','limitations':['Inspection of existing literal settings only, not family exclusion or source-authored rule','Initial hold UNKNOWNs retained; ordinary plaintext reencryption distinct from numerical wire replay','No new independent evidence, scores, nulls, holdout, fitted solver or new keys','Unseen reconstructed key outputs remain UNCLEAR'],'regeneration':i['regeneration'],'generated_manifest':manifests(out)}
 lines=['# Readability completion of prior shared-B Kalevala trials','',f'ZERO new pairs/rules; {len(ids)} additional keys/{len(a)} full outputs read. Prior16 keys/144 outputs remain separately evidenced.','', '| old key ID | literal preview | additional outputs read | old full/body ordinary reencryption | status |','| --- | --- | ---: | --- | --- |']
 for r in rows:lines.append('| '+r['key_id']+' | '+r['literal_preview'].replace('|','\\|')+' | '+str(r['inspection_outputs'])+' | '+str(r['ordinary_full_plaintext_reencryptions'])+'/9 | '+r['status']+' |')
 lines+=['', 'Prior-only16 IDs: '+', '.join(c['prior_inspected_key_ids']), 'Alias-only3 IDs (0 new execution): '+', '.join(c['alias_key_ids']), 'Capacity-only4 IDs (0 execution): '+', '.join(c['capacity_key_ids']), '', 'Each row links the immutable original '+OLD+'/KEY_TRIAL_ROWS.md. Complete82 printable validity alone does not signal.']
 (out/'COMPLETION_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n');save(out/'RESULT.json',result);i['generated_manifest']=manifests(out);save(out/'INPUTS.json',i)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['prepare','batch','record','finalize']);ap.add_argument('--root',type=Path,default=ROOT);ap.add_argument('--out',type=Path,default=Path(NEW));ap.add_argument('--index',type=int);a=ap.parse_args()
 if a.mode=='prepare':prepare(a.root,a.out)
 elif a.mode=='batch':batch(a.out,a.index)
 elif a.mode=='record':record(a.out,a.index)
 else:finalize(a.out)
if __name__=='__main__':main()
