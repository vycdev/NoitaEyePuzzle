"""Production selection:512 parents/cell; paired nulls are pilot/confirmation work.
Same run894 source/key/counter path and exact selector; no extra null is needed
for selecting the largest parent joint count. This only avoids unused work.
"""
from run894 import *
verify_freeze();clock('selection_runner_freeze_before')
write(D/'SELECTION_RUNNER_FREEZE.json',dict(pins={n:sha(D/n)for n in ['selection894.py','run894.py','decision894.py']},source_and_key_draws='identical parent seeds to run894 selection; no scientific rule changes',nulls='paired pilot and both confirmations; selection is parent counts only'))
fc=read(D/'FORECAST.json');eligible=read(D/'PILOT.json')['eligible'];cells={st:[m for m in MACHINES if st+'__'+m in eligible]for st in fc['kept']};cells={st:ms for st,ms in cells.items()if ms}
out=run('selection',cells,512,null=False);chosen={}
for law in sorted({BYID[st]['law']for st in cells}):
 for m in MACHINES:
  ss=[st for st in cells if BYID[st]['law']==law and m in cells[st]]
  if ss:chosen[law+'__'+m]=min(ss,key=lambda st:(-out['groups'][st+'__'+m]['events']['joint_map_late'],-out['groups'][st+'__'+m]['events']['LATE5'],st))
out['selected']=chosen;out['selection_nulls']='not required by protocol; paired nulls at pilot and confirmation';write(D/'SELECTION.json',out);checkpoint('selection_choices_complete',selected=chosen)
