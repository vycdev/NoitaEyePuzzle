print('796_DELIVERY_ENTRY',flush=True)
from base796 import *

def run():
 clock('delivery_validation_before',delivery=True)
 decision=read(D/'DECISION.json');c=read(D/'CONTROL_VALIDATION.json')
 assert decision['label']=='FAILED_CONTROL' and decision['proposals_measured']==0 and decision['census_sources_attributed']==0
 assert c['faulty_consumers_rejected']==79 and c['rendered_tables_rebuilt']==24
 assert len(list((G/'failed_control_empty_validation').glob('*.md')))==24
 for n in ['main_sources.jsonl','census_sources.jsonl','proposals.json','main_measured.jsonl','donor_attribution.jsonl']:assert not (G/n).exists(),n
 assert not (D/'FREEZE.json').exists() and not (D/'PILOT.json').exists()
 for p in D.glob('*.py'):compile(p.read_bytes(),str(p),'exec')
 for p in [ROOT/'notes/JOINT_SOURCE_FILTER_20261101.md',ROOT/'notes/pending/step796_IDEAS_ROWS.md']:
  text=p.read_text();assert 'FAILED_CONTROL' in text and 'NEXT:' in text if p.name.startswith('step796') else 'FAILED_CONTROL' in text
 receipts=[]
 for p in sorted(G.glob('*.watch.json')):
  r=read(p);assert r['collected'] and not r['startup_stall'] and not r['capped'] and not r['cpu_error'];receipts.append(dict(path=str(p.relative_to(D)),**r))
 save('WATCH_SUMMARY.json',dict(selftest=read(D/'WATCH_CONTROL.json'),previous_children=receipts,all_previous_collected=True,startup_stalls=0,own_child_only=True,final_collection='This delivery worker is collected by its watcher after exit; its .watch.json is then the final receipt. No process inspection or persistent helpers.'))
 save('STAGE_STATUS.json',dict(stage0=dict(status='FAILED_CONTROL',start='2026-11-01T04:20:05Z',terminal='2026-11-01T04:28:10.836887Z',reason='budget-fit assertion failed before any census'),stage2=dict(status='NOT_RUN',external_rule='Task explicit Failure stops after required pilot fails',production_proposals=0,target=9652),stage3=dict(status='NOT_RUN',external_rule='Same failed-pilot stop rule',production_sources=0,target=4096),stage4=dict(status='COMPLETE_WITHIN_FIXTURE_SCOPE_ONLY',rendered_tables=24,faults=79,source_fixtures=15),counts=dict(circulation=dict(all=9652,local=7985,companion_discard=4913,joint=3072),record=dict(all=9652,local=7026,companion_discard=3954,joint=3072)),bounds='For A0 and A3 in each population: numerator in [0,N]; no main A estimate or rate ratio. Historical population sizes only.',control_order='No census started; no ordering credit claimed for a failed pilot'))
 save('EXECUTABLE_MANIFEST.json',dict(files={p.name:sha(p) for p in D.iterdir() if p.suffix in ['.py','.cjs','.cpp','.sh']},bootstrap_sha256=sha(ROOT/'results/key_selected_return_20261031/boot754.py')))
 # Input preservation recheck, limited to the explicit allowed file pins.
 for pin in read(D/'INPUT_ALLOWLIST.json')['files']:assert sha(pin['path'])==pin['sha256']
 files=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file() or any(x in p.relative_to(G).parts for x in ['tmp','cache']) or p.name=='watch796':continue
  if p.name.startswith('delivery_meta_'):continue
  files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
 save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(v['bytes'] for v in files),scope='Task-owned immutable generated fixtures, failed attempts and collected runtime logs; current delivery_meta logs/receipt, native watcher and tmp/cache excluded.'))
 save('DELIVERY_VALIDATION.json',dict(pass_check=True,label='FAILED_CONTROL',numerical_claims_fixture_only=True,all_historical_pins_unchanged=True,syntax_checks=True,rendered_empty_files=24,census_artifacts_absent=True,clock=clock('delivery_validation_after',delivery=True)))
if __name__=='__main__':run()
