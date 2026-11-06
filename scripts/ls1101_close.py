"""Serial closeout for the frozen LATENT_WEAK2 branch; no new experiment."""
from ls1101_common import *
def main():
 pilot=read(R/'PILOT1101.json');assert not pilot['passed']
 clock('stage3_before');write(R/'STAGE3_SKIPPED1101.json',dict(reason='LATENT_WEAK2: both exposed P4 arms below2/4; task explicitly directs Stage5.',fresh_plants=0,ladder_calls=0,wrong_crib_calls=0,wrong_origin_calls=0));clock('stage3_checkpoint',status='SKIPPED_BY_FROZEN_RULE')
 clock('stage4_before');write(R/'STAGE4_INELIGIBLE1101.json',dict(reason='No fresh P2/P1 recovering rung; draft condition false.',draft=False,price=None,submitted=False,lowest_reliable_rung='FULLTEXT inherited1092'));clock('stage4_checkpoint',status='INELIGIBLE')
 clock('stage5_before');status('stage5')
 for script in ['recount','stress_recount','replay','finish']:
  subprocess.run([PY,'-B',f'scripts/ls1101_{script}.py'],check=True)
 clock('stage5_research_checkpoint',verdict=pilot['verdict'])
if __name__=='__main__':main()
