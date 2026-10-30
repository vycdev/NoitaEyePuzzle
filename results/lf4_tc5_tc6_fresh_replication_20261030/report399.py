from common import FLOORS
import json

def render(status, final=None, historical=None):
 lines=['# Fresh TC5/TC6 replication', '', 'Status: '+status]
 if final:
  lines+=['', '|Arm|S2|E8|Joint|Triangle|S2 band|E8 gate|Joint gate|Holm floor gate|Zero doubles|', '|---|---:|---:|---:|---:|---|---|---|---|---|']
  for arm in ('TC5','TC6','TC7'):
   c=final['cells'][arm];g=final['gates'][arm]
   lines.append('|'+ '|'.join(map(str,[arm,c['S2']['median'],c['E8']['median'],c['joint'],c['six_floors']['triangle_agreements'],g['S2_band'],g['E8'],g['joint_floors'],g['floors_vs_LF4'],g['zero_doubles']]))+'|')
  lines+=['', 'Named floors: '+json.dumps({a:{k:final['cells'][a]['six_floors'][k] for k in FLOORS} for a in ('TC5','TC6','TC7')},sort_keys=True), '', 'Original operational verdict: '+final['verdict']]
 if historical:
  lines+=['', 'Historical keyed cohort (separate, not pooled):', '', '|Arm|S2|E8|Joint|Triangle|', '|---|---:|---:|---:|---:|']
  for a in ('TC5','TC6','TC7'):
   c=historical['cells'][a];lines.append(f"|{a}|{c['S2']['median']}|{c['E8']['median']}|{c['joint']}|{c['six_floors']['triangle_agreements']}|")
 return '\n'.join(lines)+'\n'
