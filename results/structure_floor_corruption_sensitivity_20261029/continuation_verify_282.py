import json,hashlib,datetime,sys
from pathlib import Path
import continuation_282 as C
S=C.S;F=C.F;O=C.O;G=C.G
C.clock('clean replay start');original=S.G;S.G=G/'clean';S.G.mkdir(exist_ok=True);q=S.prepare_packets();v=S.produce(q,'regenerated');F.validate(v,q);table=C.render_report(v,q,S.G/'regenerated_report.md');S.dump(S.G/'regenerated_tables.json',table);S.G=original
main=S.rows(G/'main_observations.jsonl');assert v==main and table==json.loads((G/'main_tables.json').read_text())
previous=S.rows(C.BASE/'main_observations.jsonl');assert v==previous and table==json.loads((C.BASE/'main_tables.json').read_text())
S.dump(O/'CONTINUATION_REGENERATION.json',{'status':'PASS','observations':320,'scientific_fields':'all exact, including edits, witnesses, scores and tables','comparison':'continuation clean, continuation main, and original main','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});C.clock('clean replay checkpoint')
files=[G/x for x in ('main_observations.jsonl','main_tables.json','main_certificates.jsonl','main_audit_receipt.json','main_report.md')]+[O/'CONTINUATION_REGENERATION.json'];pins=[{'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files];S.dump(O/'CONTINUATION_OUTPUT_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':pins,'ordering':'before this continuation p0 comparison; scores and packets exposed before continuation'})
old={r['trial']:r for r in S.rows(S.SRC/'main_v2_scores.jsonl') if r['id']=='TB3'};fields=['passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint'];diff=[]
for row in v:
 if row['quota']!=[0,1]:continue
 for k in fields:
  if row['score'][k]!=old[row['trial']][k]:diff.append({'trial':row['trial'],'field':k,'new':row['score'][k],'old':old[row['trial']][k]})
S.dump(O/'CONTINUATION_COMPARISON.json',{'packets':64,'fields':fields,'differences':diff,'status':'PASS' if not diff else 'DIFFERENCES','exposure':'previous score comparison already known'});assert not diff
C.clock('seal and comparison checkpoint');print('clean regeneration and p0 comparison PASS',flush=True)
