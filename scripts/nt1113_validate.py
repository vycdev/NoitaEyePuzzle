"""Internal receipt identities and frozen-input preservation; no new puzzle search."""
from nt1113_common import *
def main():
 clock('final_validation_before');frozen=read(R/'NAMETREE1113.json')
 for q in frozen['implementation']+[frozen['native'],frozen['selector_table']]:assert pin(q['path'])==q
 seal=read(R/'PILOT_INPUT_SEAL1113.json')
 for row in seal['rows']:
  for key in ['input','answer','null','null_certificate']:assert pin(row[key]['path'])==row[key]
 outputs=[]
 for p in sorted((G/'outputs').glob('*.json')):
  if p.name.startswith('nt1113_comparison'):continue
  out=read(p);assert out['nodes']==sum(d['visited']for d in out['depth_profile']);assert out['complete_leaves']==sum(d['leaves']for d in out['depth_profile']);assert all(0<=d['legal']<=d['visited']for d in out['depth_profile']);assert out['nodes']<=1+sum(d['children']for d in out['depth_profile'])
  if out['status']!='CAPPED':assert out['nodes']==1+sum(d['children']for d in out['depth_profile'])
  assert out['status']!='EMPTY'or out['complete_leaves']==0
  if out['probes']:assert out['estimated_nodes']>=1 and out['estimated_nodes_se']>=0
  outputs.append(dict(output=pin(p),status=out['status'],nodes=out['nodes'],leaves=out['complete_leaves'],probes=out['probes']))
 pilot=read(R/'PILOT1113.json');assert not pilot['POWERED']and not pilot['PRICED'];assert len(pilot['plants'])==4 and len(pilot['nulls'])==4
 member_calls=sum(len(r['calls'])for r in pilot['nulls']);assert member_calls==62
 assert not any(p.name.startswith('FREEZE1113')for p in R.iterdir());assert not any((ROOT/'scripts/__pycache__').glob('nt1113_*.pyc'))
 write(R/'FINAL_VALIDATION1113.json',dict(status='PASS',frozen_implementation_and_binary_hashes=True,sealed_inputs_unchanged=True,outputs_checked=len(outputs),profile_count_identities=True,tree_outputs=outputs,pilot_plant_calls=4,pilot_null_member_calls=member_calls,probes_per_pilot_call=2000,Eye_reads=0,Eye_hashes=0,gate_calls=0,synthetic_only=True,staged_artifact_budget='Required at every checkpoint; final checkpoint records pass.',qualification='Validates receipt consistency and preserved bytes; it cannot turn caps, sparse probes or framing-departed plants into complete censuses or owner-gate credit.'))
 clock('final_validation_complete')
 checkpoint('final validation of frozen bytes count identities and synthetic-only disposition')
if __name__=='__main__':main()
