"""Supplemental continuation after frozen exact closure timeout; no seal mutation."""
from census import *
from validate249 import norm
from run249 import verify
clock('supplemental validation before');p=verify();seal=read('MAIN_SEAL249.json')
for x in seal['files']:assert pin(x['path'])==x
trials=p['trial_lists']['main'];selected=p['independent_full_structure_and_replay'];q=writer.read(GEN/'main_packets.jsonl',identities(trials));old=writer.read(GEN/'main_scores.jsonl',identities(trials));sc=[];chars=0
for x,y in zip(q,old):
 s=score(x);assert clean(s)==y;chars+=valid(x,s);sc.append(s)
clock('supplemental all-packet recount checkpoint')
results=[];mismatches=[]
for x,s in zip(q,sc):
 if x['trial'] not in selected:continue
 h=red.detect(x['S']);assert norm(h)==norm(x['H']);z,_=redcard.score({'S':x['S'],'H':h},exact=True)
 for k in ['passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures']:
  if z[k]!=s[k]:mismatches.append({'trial':x['trial'],'arm':x['id'],'control':x['control'],'field':k,'independent':z[k],'original':s[k]})
 for k in z['hits']:
  if z['hits'][k] is not None and z['hits'][k]!=s['hits'][k]:mismatches.append({'trial':x['trial'],'arm':x['id'],'control':x['control'],'field':'hit '+k,'independent':z['hits'][k],'original':s['hits'][k]})
 results.append({'trial':x['trial'],'arm':x['id'],'control':x['control'],'closure_status':z['closure_status'],'closures_count':z['closures'],'closure_hit':z['hits']['closures'],'main_closure_hit':s['hits']['closures']})
 if len(results)%6==0:clock(f'supplemental structure checkpoint {len(results)}/48')
assert len(results)==48
jobs=GEN/'supplement_replay_trials.json';jobs.write_text(json.dumps(selected)+'\n');dst=GEN/'supplement_replay_bases.jsonl';node('source_worker.cjs',jobs,dst);new=records(dst);bases={x['trial']:x for x in records(GEN/'main_bases.jsonl')}
for b in new:assert b==bases[b['trial']]
for x in make_packets(new,'main'):
 z=next(a for a in q if (a['trial'],a['id'],a['control'])==(x['trial'],x['id'],x['control']))
 assert all(x[k]==z[k] for k in x)
repro=GEN/'supplement_reproduction';z=finalize(repro,trials,q,sc);assert clean(z)==json.loads((OUT/'MAIN_SUMMARY.json').read_text())
unknown=[x for x in results if x['closure_status']=='UNKNOWN'];incomparable=[x for x in unknown if x['closure_hit'] is None]
save('SUPPLEMENT_VALIDATION249.json',dict(status='PASS_WITH_LIMIT' if not mismatches else 'MISMATCH',original_stopped_on_timeout=True,original_discrepancy='POST_FREEZE_DISCREPANCY.json',packets=len(q),characters_per_direction=chars,structure_packets=len(results),structures=results,closure_unknown=len(unknown),closure_hit_incomparable=len(incomparable),mismatches=mismatches,replayed_groups=len(new),summary_reproduced=True,scope='Frozen independent detector, structure implementation and original 10-second closure cap; no replacement, regrading or seal change.'))
clock('supplemental validation checkpoint')
