"""Disclose frozen validator timeout and aggregate separately preserved continuation."""
from census import *
clock('validation aggregation before')
v=read('SUPPLEMENT_VALIDATION249.json');rows=records(GEN/'supplement_long_closures.jsonl')
assert v['status']=='PASS_WITH_LIMIT' and not v['mismatches'] and v['structure_packets']==48 and v['packets']==192 and v['replayed_groups']==8 and v['summary_reproduced']
assert len(rows)==v['closure_unknown']==5 and all(x['status']=='EXACT' and x['count']>=x['frozen_10_second_count'] for x in rows)
save('VALIDATION249.json',dict(status='PASS',qualification='Frozen validator stopped on a ten-second exact-closure timeout. The separate continuation retained the frozen result and all 48 threshold decisions agreed; an additional 300-second cap produced exact totals for all five previously censored cases. Supplemental orchestration was written after the main seal; neither study results nor the original validation history were changed.',packets=v['packets'],characters_per_direction=v['characters_per_direction'],structure_packets=v['structure_packets'],replayed_groups=v['replayed_groups'],structure_groups=read('PROTOCOL249.json')['independent_full_structure_and_replay'],frozen_closure_timeouts=5,supplemental_exact_closures=rows,summary_reproduced=True,mismatches=v['mismatches'],sources=['POST_FREEZE_DISCREPANCY.json','SUPPLEMENT_VALIDATION249.json','generated/supplement_long_closures.jsonl']))
clock('validation aggregation checkpoint')
