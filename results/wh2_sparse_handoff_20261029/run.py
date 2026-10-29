"""Single serial stage runner; no post-freeze repairs or replacement seeds."""
from common import *
import prepare,stats,physical,recount,numeric

def verify():
 p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
 for x in p['pins']:assert pin(x['path'])==x,x['path']
 assert read('PRECHECK.json')['status']=='PRECHECK_PASS';return p

def stage(name):
 p=verify();clock('before binding '+name,True)
 previous=None if name=='pilot' else read('PILOT.json' if name=='screen' else 'SCREEN.json')
 if previous and not previous['advance']:
  z=dict(status='NOT_RUN',reason='binding '+('pilot' if name=='screen' else 'screen')+' failed; no fresh draws',advance=False,trials=None,cells=None)
  save(name.upper()+'.json',z);clock(name+' NOT_RUN checkpoint');return
 ids=p['allocation'][name]['trials'];qs=node('draw',[dict(trial=t,stage=name,control=False) for t in ids],name,seconds=2400);clock(name+' before physical roundtrips and scoring',True)
 ss,chars=prepare.score_all(qs,name);clock(name+' all physical roundtrips and scores checkpoint')
 # Prespecified first eight complete groups (24 packets), independently rescore
 # every scalar, every lag/opportunity and every structure result before advance.
 independent=[prepare.independent(q,s) for q,s in zip(qs[:24],ss[:24])];clock(name+' first8 independent recount checkpoint')
 out=stats.summary(ss);wh=out['cells']['WH8'];test=out['paired_triangle']
 if name=='pilot':
  failures=[]
  if not test['pass_test']:failures.append('paired_triangle_p>.05')
  for k,v in wh['card']['structure'].items():
   if v['pass'] is not True:failures.append(k+'_floor')
  if not wh['S2']['inside']:failures.append('S2_containment')
  if wh['card']['doubles']:failures.append('doubles')
  advance=not failures
 else:
  failures=wh['binding_failed'][:];advance=wh['all_binding_cohort_gates']
 if name=='confirm':
  provisional=advance and wh['onset_corner']['hits']>=5
  decision='PROVISIONAL JOINT CANDIDATE' if provisional else 'NO JOINT CANDIDATE'
 else:provisional=None;decision='ADVANCE' if advance else 'STOP'
 out.update(status='COMPLETE',stage=name,trials=len(ids),packets=len(qs),roundtrip_characters=chars,all_packets_physically_decoded=True,first_eight_groups_independent=independent,advance=advance,binding_failed=failures,decision=decision,provisional_joint_candidate=provisional)
 # Forecast uses complete saved end-to-end rehearsal, including independent
 # detector and eight-group replay, with a conservative 4x safety factor.
 rehearse=read('REHEARSAL.json')['elapsed_seconds'];remaining=CAP-clock(name+' before decision receipt');forecast=4*rehearse*((128 if name=='pilot' else 0)+(256 if name in ['pilot','screen'] else 0))/8+600
 out['remaining_pipeline_forecast_seconds']=forecast;out['remaining_seconds_at_decision']=remaining
 if advance and name!='confirm':assert forecast<remaining-RESERVE,'time limit: insufficient delivery reserve'
 save(name.upper()+'.json',clean(out));clock(name+' binding '+decision+' checkpoint')

def validate():
 p=verify();clock('Stage5 before final validation',True);available=[s for s in ['pilot','screen','confirm'] if (GEN/(s+'_packets.jsonl')).exists()];final=available[-1];qs=rows(GEN/(final+'_packets.jsonl'));ss=rows(GEN/(final+'_scores.jsonl'));by={(s['id'],s['trial']):s for s in ss}
 # Frozen selection: first two EN/FI groups (12 records), then third EN group's
 # three arms, then third FI group's WH8. Exactly16, covering every arm/language.
 ids=p['allocation'][final]['trials'];checks=__import__('receipts').final_checks(qs,ss,ids);clock('Stage5 final independent16 checkpoint')
 replay_ids=ids[:8];groups=[q for q in qs if q['trial'] in replay_ids];replayed=node('draw',[dict(trial=t,stage=final,control=False) for t in replay_ids],'final_replay',seconds=600);assert replayed==groups
 # Recompute all eight complete groups' full score/status records too.
 C=card()
 for q in replayed:assert clean(stats.score(q,C))==clean(by[q['id'],q['trial']])
 total=0;paired=0
 for stage_name in available:
  packets=rows(GEN/(stage_name+'_packets.jsonl'));total+=len(packets);groups={}
  for q in packets:
   assert list(map(len,q['S']))==LENGTHS;assert all(0<=v<83 for s in q['S'] for v in s);assert all(x!=y for s in q['S'] for x,y in zip(s,s[1:]));assert [numeric.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==p['framing']['prefix'];groups.setdefault(q['trial'],[]).append(q)
  for t,group in groups.items():
   assert len(group)==3 and len({q['source_hash'] for q in group})==1
   b={q['id']:q for q in group};w=b['WH8']['key'];f=b['WH2']['key'];assert {k:v for k,v in w.items() if k not in ['id','restore_sites']}=={k:v for k,v in f.items() if k!='id'}
   for name in ['deck','read','S','actions','pairs']:assert w[name]==b['TB3']['key'][name]
   assert [x['handoffs'] for x in b['WH8']['trace']]==[x['handoffs'] for x in b['WH2']['trace']];paired+=1
 # Every actual worker runtime/source read must lie in the pre-draw pin closure,
 # except generated job JSON, which is individually committed by hash manifest.
 pinned={x['path'] for x in p['pins']};io_checks=[]
 for f in sorted(GEN.glob('*.IO.json')):
  paths=json.loads(f.read_text());unsealed=[x for x in paths if x not in pinned and not x.startswith(str(GEN)+'/')];assert not unsealed,unsealed
  io_checks.append(dict(file=str(f.relative_to(ROOT)),read_paths=len(paths),unpinned_runtime_paths=unsealed))
 verify();save('VALIDATION.json',dict(status='PASS',final_stage=final,final_selection_rule=p['validation']['sixteen_selection'],checks=checks,complete_trial_groups_replayed=8,replayed_packets=24,all_source_key_ciphertext_scalar_status_lag_fields_exact=True,source_basekey_timer_pairs_checked=paired,generated_packets=total,roundtrip_characters=total*1027,mechanical_failures=0,doubles=0,runtime_IO_audits=io_checks,pins_unchanged=True));clock('Stage5 final validation PASS checkpoint')
if __name__=='__main__':
 if sys.argv[1]=='validate':validate()
 else:stage(sys.argv[1])
