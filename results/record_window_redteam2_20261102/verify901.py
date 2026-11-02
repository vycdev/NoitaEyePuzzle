from common901 import *
from finalize901 import summary

def run():
 clock('VALIDATION_BEFORE');tic=time.monotonic();cohorts={};total=0
 for stage in ['agreement','agreement_repair1']:
  for cell in ['HDR_I','HDR_K']:
   name=f'{stage}_study_{cell}';r=json.loads((P/(name.upper()+'.json')).read_text());rows=[json.loads(l)for l in(G/name/'rows.jsonl').open()];assert len(rows)==4096
   groups={v:[q for q in rows if q['is_null']==v]for v in [False,True]}
   assert len({q['packet_id']for q in rows})==4096
   for v,rs in groups.items():
    assert len(rs)==2048 and sorted(q['index']for q in rs)==list(range(2048));assert all(q['joint']==(q['MAPW']and q['LATE5'])for q in rs)
    assert all(q['packet_id']==q['map_packet_id']==q['late_packet_id']for q in rs)
    s=summary(rs,r['machine']);assert s==r['null'if v else'parent']
   for event in ['joint','LATE5','CMm5','JOINT51']:
    assert paired([q[event]for q in groups[False]],[q[event]for q in groups[True]])==r['paired'][event]
   assert r['integrity_errors']=={};total+=len(rows);cohorts[name]=dict(rows=len(rows),parent_n=2048,null_n=2048,all_summary_and_paired_values_exact=True,credited=stage=='agreement_repair1')
 cross=json.loads((P/'CROSS_OBSERVER.json').read_text());assert cross['status']=='PASS'and cross['new_packets']==12288 and not cross['flag_differences']and all(v['exact']for v in cross['cells'].values())
 freeze=json.loads((P/'REBUILD_FROZEN.json').read_text());assert all(sha(P/k)==v['sha256']for k,v in freeze['code'].items())
 main=json.loads((P/'MAIN.json').read_text());assert main['label']=='REBUILD_DISAGREES'and all(v['n']==0 and v['events']['joint']is None for v in main['cells'].values())
 ag=json.loads((P/'AGREEMENT.json').read_text());assert ag['passed']==all(p>=.01 for p in ag['all_six_p'])
 save('VERIFICATION.json',dict(status='PASS',cohorts=cohorts,serialized_rows_rebuilt=total,frozen_source_key_null_observer_files_unchanged=True,all_main_denominators_zero_and_outcomes_NA=True,CMm5_pin8_of8=True,seconds=time.monotonic()-tic,machine_accounting='covered by the30-second closeout reserve',not_full_stage2_control_credit=True))
 # Hash generated bulk only after all writers have finished; streaming avoids bulk RAM copies.
 manifest=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file():continue
  h=hashlib.sha256()
  with p.open('rb')as f:
   for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
  manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=h.hexdigest()))
 save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(q['bytes']for q in manifest),regeneration='REPRODUCE.md; sources/key/null seeds in cohort901.py; original andrepair1 cohorts retained',status='synthetic/public only; ignored bulk'))
 clock('VALIDATION_CHECKPOINT',status='PASS',serialized_rows=total,generated_files=len(manifest),seconds=time.monotonic()-tic)
 print(canonical(dict(status='PASS',rows=total,generated_bytes=sum(q['bytes']for q in manifest))),flush=True)
if __name__=='__main__':run()
