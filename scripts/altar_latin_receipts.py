"""Compact completed altar-Latin sweep receipts; no new decryption or fitting."""
import argparse,collections,json
from pathlib import Path
import altar_latin_card_sweep as task
import card_trick_key_sweep as sweep

def summarize():
 task.setup();selection=json.loads(task.SELECT.read_bytes());configs=sweep.load('generated/CONFIGS.json');byid={c['id']:c for c in configs}
 inspection=json.loads((task.OUT/'INSPECTION.json').read_bytes());inspected={r['pair']:r for r in inspection['items']};assert len(inspected)==780
 pairs=[];candidates=[];totals=collections.Counter();families={}
 for candidate in sweep.CANDIDATES:
  result=sweep.load('RESULT_'+candidate+'.json');reading=sweep.load('generated/READING_'+candidate+'.json')
  totals.update({k:result[k] for k in ['settings','family_key_usage_pairs','message_trials','all_valid_messages','complete_nine_settings','complete_numeric_inverse_checks','reading_items']})
  candidates.append({k:v for k,v in result.items() if k not in ['settings_receipts','reading_status']})
  for group in reading:
   picked=group['top'][0];check=inspected[group['pair']];assert check['id']==picked['id'] and check['message']==picked['message'] and check['text_sha256']==sweep.sha(picked['text'].encode())
   settings=[s for s in result['settings_receipts'] if s['pair']==group['pair']];candidate,family,usage=group['pair'].split('/')
   longest=max(r['longest_length'] for r in group['top'])
   pair=dict(pair=group['pair'],settings=len(settings),message_trials=group['message_trials'],complete_valid_messages=group['all_valid_messages'],complete_nine_settings=group['complete_nine_settings'],numeric_inverse_checks=sum(s['complete_raw_inverse_checks'] for s in settings),longest_valid_run=longest,inspected_id=picked['id'],inspected_message=picked['message'],assessment='NOTHING: no complete valid message; selected full output reviewed, no sustained FI/EN.')
   pairs.append(pair)
   f=families.setdefault(family,dict(settings=0,message_trials=0,complete_valid_messages=0,longest_valid_run=0,pair_outputs_reviewed=0))
   f['settings']+=len(settings);f['message_trials']+=group['message_trials'];f['complete_valid_messages']+=group['all_valid_messages'];f['longest_valid_run']=max(f['longest_valid_run'],longest);f['pair_outputs_reviewed']+=1
 assert totals['settings']==49680 and totals['message_trials']==447120 and totals['family_key_usage_pairs']==780
 assert totals['all_valid_messages']==totals['complete_nine_settings']==0
 sweep.save('SUMMARY.json',dict(finished_utc=sweep.utc(),totals=dict(totals),candidates=candidates,families=families,selected_pair_outputs_read=780,distinct_full_strings_read=inspection['distinct_full_texts_read'],longest_valid_fragment=max(f['longest_valid_run'] for f in families.values()),ordinary_from_text_reencryption_candidates=0,unknown_key_fits=0,gate_credit=0,interpretation='NOTHING for this finite literal menu only. Conditional S resemblance is not authenticated artwork transcription. No unknown-key recovery, family exclusion or gate change.'))
 sweep.save('PAIR_ROWS.json',pairs)
 text=['| Candidate / family / key usage | Expected observation and test | Result and numerical line |','| --- | --- | --- |']
 for r in pairs:text.append('| '+r['pair']+' | Literal fixed key; same prior cipher rule and usage; readable FI/EN with exact ordinary text reencryption. | **NOTHING**: '+str(r['settings'])+' settings / '+str(r['message_trials'])+' message trials;0 complete valid messages; longest valid run '+str(r['longest_valid_run'])+'; selected full output read. |')
 p=task.OUT/'PAIR_ROWS.md'
 with p.open('x',encoding='utf8',newline='\n') as f:f.write('\n'.join(text)+'\n')
 print(json.dumps(dict(totals=totals,families=families,distinct=inspection['distinct_full_texts_read']),ensure_ascii=True))

def aliases():
 task.setup();sweep.cores()
 import card_trick_sweep_summary as old
 configs=sweep.load('generated/CONFIGS.json');seen={};aliases=[];unique=collections.Counter();bycandidate=collections.Counter()
 for i,c in enumerate(configs):
  fp=old.fingerprint(c)
  if fp in seen:aliases.append(dict(id=c['id'],representative=seen[fp],model_sha256=fp))
  else:seen[fp]=c['id'];unique[c['family']]+=1;bycandidate[c['candidate']]+=1
  if i%10000==0:print('Fingerprinted',i,flush=True)
 sweep.save('generated/EFFECTIVE_ALIASES.json',dict(rule='Exact effective model, declared plaintext ordering and framing; unchanged historical fingerprint definitions; no gauge normalization or plaintext feedback.',aliases=aliases))
 sweep.save('ALIASES.json',dict(created_utc=sweep.utc(),executed_settings=len(configs),distinct_effective_settings=len(seen),exact_aliases=len(aliases),first_occurrence_unique_by_candidate=dict(bycandidate),unique_by_family=dict(unique),source_sha256=sweep.sha((task.ROOT/'scripts/card_trick_sweep_summary.py').read_bytes()),full_alias_receipt_sha256=sweep.sha((task.GEN/'EFFECTIVE_ALIASES.json').read_bytes()),interpretation='Computed after execution. Executed trials include aliases; twenty phrases are not twenty independent keyed alphabets or49,680 independent hypotheses. No probability claim.'))
 print('Distinct',len(seen),'aliases',len(aliases))

if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('stage',choices=['summarize','aliases']);a=p.parse_args();globals()[a.stage]()
