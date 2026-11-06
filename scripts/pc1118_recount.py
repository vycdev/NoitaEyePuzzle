"""Final seal/hash and arithmetic recount, using exact owned/allowlisted paths."""
from pc1118_common import *
from pc1118_report import render

def main():
 clock('stage6_final_recount_before');fr=read(R/'PILOT_FREEZE1118.json');checks=[]
 def check(p):
  target=ROOT/p['path'];assert sha(target)==p['sha256'],('SEALED_FILE_CHANGED',p['path']);checks.append(p['path'])
 for k in ['core_rule','model','configuration','common','caller','training_configuration','builder','controls','scorers','source_cohorts']:check(fr[k])
 for phase in ['calibration','pilot']:
  cohort=read(R/f'BUILDER1118_{phase}.json')
  for c in cohort['cases']:
   for k in ['input','answer','null','null_certificate']:
    if k in c:check(c[k])
  for source in cohort['sources']:
   for k in ['raw','normalized']:check(source[k])
 for p in read(R/'PINS1118.json')['files']:
  if p['path']!='AGENTS.md':check(p)
 manifest=read(R/'GENERATED_MANIFEST1118.json')
 for p in manifest['files']:
  assert (ROOT/p['path']).resolve().is_relative_to(G);check(p)
 cal=read(R/'CALIBRATION1118.json');pilot=read(R/'PILOT1118.json');seal=read(R/'PILOT_OUTPUT_SEAL1118.json');rows=seal['rows'];assert len(cal['rows'])==252 and len(rows)==168
 assert cal['status_counts']==dict(collections.Counter(r['status']for r in cal['rows']));assert pilot['status_counts']==dict(collections.Counter(r['status']for r in rows));assert all(r['key_count']==0 and not r['count_exact']for r in rows)
 assert [(r['case'],r['kind'])for r in cal['rows']if r['count_exact']]==[(7,'plant')]*21
 assert len({(r['case'],r['kind'],r['member'])for r in rows})==168
 assert [a['true_key_retained']for a in pilot['anatomy']]==[True,False,False,True]
 assert not pilot['POWERED']and not pilot['PRICED']and pilot['Eye_reads']==0
 assert read(R/'STAGE4_GUARD1118.json')['census_calls']==0 and read(R/'STAGE5_GUARD1118.json')['Eye_decodes']==0
 price=render();write(R/'RECOUNT1118.json',dict(status='PASS',sealed_and_manifested_pins_checked=len(checks),unique_pins=len(set(checks)),manifest_files=len(manifest['files']),manifest_bytes=manifest['bytes'],calibration_calls=252,pilot_calls=168,training_timing_calls=16,historical_mutant_calls=168,pilot_status_counts=pilot['status_counts'],pilot_plant_key_counts=[p['key_count']for p in pilot['plants']],pilot_null_key_counts=[p['key_count']for p in pilot['nulls']],pilot_true_key_retention=[dict(case=a['case'],satisfied=a['core_satisfied'],required=a['required'])for a in pilot['anatomy']],Eye_reads=0,primary_price_arithmetic=price,source_preservation='All requested immutable pins checked; shared AGENTS whole-file hash excluded because lane1 owns that document. Owner gate preserved in pinned protocol; no actual recovery authorized.',no_new_solver_calls=True))
 clock('stage6_final_recount_complete',pins=len(checks));checkpoint('final seal audit clear report and source-free next task')
if __name__=='__main__':main()
