"""Eye access decision; no Eye imports in this stage."""
from em1170_common import *
def main():
 clock('stage4_before');gate=read(R/'GATE1170.json') if (R/'GATE1170.json').exists() else read(R/'GATE_NOT_POWERED.json')
 if gate.get('passed') and gate['rung']=='R':
  write(R/'FREEZE1170.json',dict(status='READY_FOR_ONE_R_EYE_DECODE_AFTER_THIS_COMMIT_PUSHED',decoder=pin(R/'DECODER_FREEZE1170.json'),gate=pin(R/'GATE1170.json'),model='M1',rung='R',caps=dict(Eye=900,null=300),parent_nulls=list(range(1170300000,1170300004)),random_strings=list(range(1170600000,1170600008)),LM=pin(R/'LM_FREEZE1170.json'),inputs='Stage5 public input packet from exact path pinned in prior1167 metadata, only after thisfreeze is pushed',success='Complete legal key, nine-body exact reencryption and frozenA27v3 readable text; independently reencrypt. Stop on readable text.'))
 elif gate.get('passed'):
  write(R/'CRIB_MENU_DRAFT_1170_READY.json',dict(status='CRIB_MENU_DRAFT_1170_READY',rung=gate['rung'],gate=pin(R/'GATE1170.json'),Eye_import=False,reason='Only a supplied-crib rung gated; no invented Eye crib menu or import is authorized.'))
 else:write(R/'EYE_NOT_RUN_UNGATED.json',dict(status='EYE_NOT_RUN_UNGATED',gate=gate['status'],Eye_import=False,Eye_read=False,Eye_hash=False,Eye_fit=False,reason='An LM-guided fitted puzzle method must not touch Eyeinput without the recovery gate.',remaining_work='Exposed synthetic convergence and planted-versus-relaxed likelihood diagnostics.'))
 with (ROOT/'notes/EMDEC_20261107.md').open('a') as f:f.write('\nStage 3/4 gate disposition: '+gate['status']+'. '+('R freeze prepared.' if gate.get('passed') and gate['rung']=='R' else 'No Eye input is imported. The frozen synthetic decoder does not release a ciphertext-only Eye run.')+'\n')
 clock('stage4_complete');checkpoint('stage4 record gate-dependent Eye access disposition')
if __name__=='__main__':main()
