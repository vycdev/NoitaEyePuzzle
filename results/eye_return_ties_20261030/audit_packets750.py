print('packet_audit_started',flush=True)
from validate750 import *
print('packet_audit_imports_complete',flush=True)
for stage,name in [('screen','SCREEN_TABLES'),('pilot','PILOT_TABLES')]:
 slow_audit(stage)
 regeneration(stage)
 replay_tables(stage,name)
save('EARLY_VALIDATION.json',dict(status='PASS',stages=['screen','pilot'],slow_balanced16=True,seed_balanced8=True,full_score_and_empty2000draw_rebuild=True))
clock('early_validation_checkpoint')
