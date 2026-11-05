from st1081_unknown import *
def main():
 clock('stage2_restricted_controls_before');rows=[]
 for m in ['CYL7','MATRIX9']:
  for co in ['pilot','gate']:
   seal=read(ROOT/f'results/marathon85_1079_20261105/{m}_free_{co}_INPUT_SEAL1079.json')
   for c in seal['cases']:
    ct=read(ROOT/c['plant']['path'])['ciphertext'];old=read(ROOT/f'generated/m85_1079/outputs/{m}_free_{co}_plant{c["i"]}.json');obj,call=run_restricted(m,ct,f'unknown_restricted_{m}_{co}_{c["i"]}');oldset={tuple(map(tuple,w['text']))for w in old['witnesses']};newset={tuple(map(tuple,w['text']))for w in obj['witnesses']};assert obj['status']=='COMPLETE'and oldset==newset;rows.append(dict(machine=m,cohort=co,i=c['i'],classes=len(newset),exact_complete_set_match=True,call=call))
 write(R/'RESTRICTED_EYE_CONTROL_FREEZE1081.json',dict(before_control_packet_access=True,models=['CYL7','MATRIX9'],per_model_runs=1,role='Explicitly requested historical restricted fixed-table EMPTY replay. No arbitrary-table arm Eye access.',specialization='When all h entries are fixed the generalized solver dispatches to the unchanged1079graph constraints via its qualified explicit-table adapter. This validates the specialized legal-set restriction; it is not an independent CP algorithm comparison.',prior_gates=[pin(ROOT/f'results/marathon85_1079_20261105/{m}_free_gate_GRADE1079.json')for m in ['CYL7','MATRIX9']]));checkpoint('seal restricted plant controls and freeze two authorized historical Eye replays')
 from st1081_eye import load_eye
 ct,access=load_eye();eyes=[]
 for m in ['CYL7','MATRIX9']:
  assert read(ROOT/f'results/marathon85_1079_20261105/{m}_free_gate_GRADE1079.json')['passed'];obj,call=run_restricted(m,ct,f'unknown_restricted_{m}_eye');assert obj['status']=='COMPLETE'and not obj['witnesses'];eyes.append(dict(machine=m,call=call,expected_and_actual='EMPTY'))
 write(R/'UNKNOWN_RESTRICTED_CONTROLS1081.json',dict(plant_comparisons=rows,eyes=eyes,access=access,specialization=read(R/'RESTRICTED_EYE_CONTROL_FREEZE1081.json')['specialization']));clock('stage2_restricted_controls_complete');checkpoint('restricted generalized solver exactly matches16plant class sets and twoEMPTYEye replays')
if __name__=='__main__':main()
