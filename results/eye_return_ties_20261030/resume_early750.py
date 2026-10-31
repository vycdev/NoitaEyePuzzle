print('pilot_independent_audit_started',flush=True)
from validate750 import *
assert load(P/'SCREEN_REBUILD.json')['status']=='PASS'
slow_audit('pilot');regeneration('pilot');replay_tables('pilot','PILOT_TABLES')
save('EARLY_VALIDATION.json',dict(status='PASS',stages=['screen','pilot'],slow_balanced16=True,seed_balanced8=True,full_score_and_empty2000draw_rebuild=True,canonical_adapter_correction='COMPARISON_DIAGNOSIS.json;SCREEN_REBUILD.json'))
clock('early_validation_checkpoint')
