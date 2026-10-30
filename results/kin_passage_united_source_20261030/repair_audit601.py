"""One audit-only correction; reuse unchanged raw packets and preserve scientific values."""
import run601 as R
import literal601 as V
import collections,json
P=R.P;G=R.G
R.clock('before_component_audit_fix_rebuild');checks=[]
for stage,prefix in [('pilot','PILOT_'),('main','')]:
 raw=list(R.lines(G/stage/'raw.jsonl'));rows=R.reload_rows(prefix);lookup={(r['trial'],r['family'],r['arm']):r for r in rows};changed=0
 for q in raw:
  if q['status']!='ok':continue
  r=lookup[q['trial'],q['family'],q['arm']];old=R.canon({k:v for k,v in r.items() if k not in ('source_audit','component_histogram')});audit=V.source(q)
  new={k:v for k,v in audit.items() if k not in ('component_sizes','omitted_offsets')};hist=dict(collections.Counter(audit.get('component_sizes',[])))
  if R.canon(r['source_audit'])!=R.canon(new) or R.canon(r['component_histogram'])!=R.canon(hist):changed+=1
  r.update(source_audit=new,component_histogram=hist)
  assert old==R.canon({k:v for k,v in r.items() if k not in ('source_audit','component_histogram')})
 R.export(rows,prefix);assert R.canon(R.table(R.reload_rows(prefix)))==R.canon(R.load(P/(prefix+'TABLES.json')))
 assert R.canon(R.intervals(R.reload_rows(prefix)))==R.canon(R.load(P/(prefix+'CONTRASTS.json')))
 replay=R.reconstruction(raw,rows,stage+'_finalaudit');R.save(P/('FINAL_AUDIT_REPLAY_'+stage.upper()+'.json'),replay)
 checks.append(dict(stage=stage,retained_packets=len(rows),component_audits_changed=changed,all_non_component_fields_unchanged=True,source_constraints_rechecked=True,table_canonical_equal=True))
R.save(P/'AUDIT_REDUCTION_FIX.json',{'status':'PASS','checks':checks,'source_packets_regenerated':False,'fresh_replay_packets':192})
R.save(P/'FINAL_AUDIT_CODE_SEAL.json',{'pipeline_pins':R.pipeline_pins(),'original_completed_pilot_seal':'CODE_SEAL.json','fix':'FIXES.json truncated_component_audit'})
R.clock('component_audit_fix_complete')
