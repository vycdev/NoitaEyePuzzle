from mtn973_common import *
from mtn973_stage1 import replay
from mtn973_pilot import freeze,one_cell,classify,longs
if __name__=='__main__':
 # Corrected comparator: capped node totals vary with machine load. Statuses and
 # ordered witnesses must match; full stats must match on exhaustive replays.
 write(R/'REPAIRS.json',dict(comparator='Original replay unnecessarily demanded identical nodes in wall-capped calls; removed only for capped calls. No engine change. Original failed invocation charged30seconds.',engine_wrong_controls=0))
 stage('stage1_untied_replay_corrected',replay)
 clock('stage1_complete');freeze();clock('stage2_before')
 for rule in RULES:
  for A in[27,30]:one_cell(rule,A);classify()
 clock('stage2_ladder_checkpoint');longs();clock('stage2_complete')
