"""Saved release/gate/source audit; no new solver or Eye search."""
from dnam961_common import *
def main():
 clock('stage6_authority_before');start=time.monotonic();rows=[]
 for p in sorted(R.glob('EYE_RESULTS_BATCH*.json')):
  n=p.stem.removeprefix('EYE_RESULTS_BATCH');cfgp=R/f'EYE_FREEZE961_BATCH{n}.json';cfg=read(cfgp);result=read(p);assert sha(cfgp)==result['freeze_sha256'];commit=result['release_commit'];subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True)
  for rel,h in cfg['scientific_files'].items():assert sha(ROOT/rel)==h,('FROZEN_PIN',n,rel)
  assert subprocess.check_output(['git','show',commit+':'+str(cfgp.relative_to(ROOT))])==cfgp.read_bytes()
  assert len({c['cell']for c in result['results']})==len(result['results']);rows.append(dict(batch=n,release_commit=commit,cells=[c['cell']for c in result['results']],source_pins_unchanged=True))
 all_eye=read(R/'EYE_RESULTS.json')['results'];assert len({c['cell']for c in all_eye})==len(all_eye),'NO_EYE_REPEAT'
 impact=read(R/'SOURCE_REUSE_IMPACT.json');assert len(impact['affected_already_executed_eye_cells'])==8
 for ident in impact['affected_completed_gates']:
  old=read(R/f'GATE_CONFIG961_{ident}.json');assert old['cases'][3]['book']==1540
 for ident in [c['cell']for c in read(R/'GATE_RESULTS.json')['cells']if c['A']==27 and c['label']=='GATE_PASSES']:
  cfg=read(R/f'GATE_CONFIG961_R2_{ident}.json');assert cfg['cases'][3]['book']==1550
  assert all(c['book']in [1510,1520,1530,1550]for c in cfg['cases']if c['kind']=='PLANT')
 tertiary=[]
 for suffix in ['', '_MORE','_H3O1','_OWNER']:
  fz=R/f'EYE_FREEZE961_T2{suffix}.json';out=R/('T2_EYE_RESULTS.json'if not suffix else f'T2{suffix}_EYE_RESULTS.json')
  if not fz.exists():continue
  cfg=read(fz);res=read(out);commit=res['release_commit'];subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True)
  assert subprocess.check_output(['git','show',commit+':'+str(fz.relative_to(ROOT))])==fz.read_bytes()
  for rel,h in cfg['scientific_files'].items():assert sha(ROOT/rel)==h,('T2_FROZEN_PIN',rel)
  tertiary.extend(c['cell']for c in res['results'])
 assert len(set(tertiary))==len(tertiary),'NO_T2_EYE_REPEAT'
 write(R/'AUTHORITY_AUDIT.json',dict(label='PASS_WITH_DECLARED_SOURCE_FAILURE',main_batches=rows,main_eye_observations=len(all_eye),uncredited_main_eye_cells=impact['affected_already_executed_eye_cells'],qualified_main_eye_cells=len(all_eye)-8,second_tier_eye_cells=tertiary,all_release_commits_pushed=True,all_scientific_pins_preserved=True,no_repeated_eye_cells=True,source_failure_not_retroactively_credited=True))
 charge('stage6_authority_audit',time.monotonic()-start);clock('stage6_authority_checkpoint')
if __name__=='__main__':main()
