print('late_packet_audit_started',flush=True)
from validate750 import *
for stage,name in [('main','MAIN_TABLES'),('frame_report','FRAME_REPORT_TABLES')]:
 if (G/stage/'rows.jsonl').exists():
  slow_audit(stage);regeneration(stage);replay_tables(stage,name)
assert load(P/'EARLY_VALIDATION.json')['status']=='PASS'
stages=['screen','pilot','main']+(['frame_report'] if (G/'frame_report/rows.jsonl').exists() else [])
save('VALIDATION.json',dict(status='PASS',stages=stages,every_original_independent_physical=True,every_null_channel_inverted_and_parent_decoded=True,balanced_slow_blocks_per_stage=16,balanced_seed_blocks_per_stage=8,all_scores_recomputed=True,canonical_empty_rebuild=True,whole_block_resamples=2000,retention_rebuild='RETENTION_REBUILD.json',readable_unknown_text=False))
clock('validation_checkpoint')
