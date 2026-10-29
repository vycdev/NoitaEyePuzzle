from study import *
from final_report import final_text,adjudicate
import csv
clock('before closeout audit')
checkpins();assert read('REPLAY.json')['status']=='PASS'
assert final_text()==(ROOT/'notes/MARATHON22_S2_LATE_RETURNS_20261030.md').read_text()
assert adjudicate()==read('FINAL_VERDICT.json')
# Independently reassemble summary metrics directly from closed score files.
summary={};originals=nulls=characters=0
for stage_name in ['rehearsal','pilot','main']:
 ss=rows(GEN/(stage_name+'_scores.jsonl'));z=json.loads((GEN/(stage_name+'_tables.json')).read_text())
 if z:
  for a,c in z['cells'].items():
   s=[r for r in ss if r['id']==a]
   assert c['S2']['median']==statistics.median(r['S2'] for r in s)
   assert c['E8']['median']==statistics.median(r['E8'] for r in s)
   assert c['joint']==sum(all(r['hits'][k] for k in FLOORS) for r in s)
 summary[stage_name]=dict(originals=sum(not r['control'] for r in ss),nulls=sum(r['control'] for r in ss))
 originals+=summary[stage_name]['originals'];nulls+=summary[stage_name]['nulls'];characters+=read(stage_name.upper()+'_VALIDATION.json')['physical_characters']
with (OUT/'CASES.csv').open() as f:case_rows=list(csv.DictReader(f))
science=[s for name in ['pilot','main'] for s in rows(GEN/(name+'_scores.jsonl'))];assert len(case_rows)==len(science)
for a,b in zip(case_rows,science):
 assert a['id']==b['id'] and int(a['trial'])==b['trial'] and int(a['S2'])==b['S2'] and abs(float(a['E8'])-b['E8'])<1e-15
# Runtime I/O is compared with explicit closure; no prohibited science paths.
access=sorted({p for name in ['rehearsal','pilot','main'] for p in json.loads((GEN/(name+'_packets.jsonl.IO.json')).read_text())})
for p in access:
 assert '/scratch/' not in p and 'messages.json' not in p
 assert not any('/step'+str(k) in p or '_'+str(k)+'_' in p for k in [332,346,349,363,364,365,366,371])
save('ACCESS_AUDIT.json',dict(status='PASS',paths=access,rule='Exact external closure enforced by worker; own task reads allowed. Main-checkout reads are the nine pinned books only.',no_eye_input=True,no_private_fixture=True))
save('SUMMARY.json',dict(status='PASS',verdict=read('FINAL_VERDICT.json')['verdict'],stages=summary,original_packets=originals,null_packets=nulls,original_physical_characters=characters,counts_independently_reassembled=True,csv_rows=len(case_rows),any_recovered_readable=False,frozen_science_unchanged=True))
files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(GEN.rglob('*')) if p.is_file()]
save('GENERATED_MANIFEST.json',dict(files=files,count=len(files),bytes=sum(p['bytes'] for p in files),regeneration='REPRODUCE.md; replay_final.py rebuilds all scientific streams and final report.'))
clock('closeout audit checkpoint')
