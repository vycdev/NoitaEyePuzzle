import json, pathlib, sys, datetime, hashlib
from spec_detector import detect, graph
p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/generated/pilot_packets.jsonl')
rows=[]; counts={0:0,3:0}
with p.open() as f:
 for line in f:
  d=json.loads(line); level=d['level']
  if d['m']!=16 or level not in counts or counts[level]>=8: continue
  counts[level]+=1
  h=detect(d['S']); prod=[(x['i'],x['j'],x['start'],x['other_start'],x['length'],tuple(map(tuple,x['arrows']))) for x in d['H']]
  if sorted(h)!=sorted(prod):
   a=set(h); b=set(prod)
   rows.append({'trial':d['trial'],'level':level,'status':'DISCREPANCY','independent_only':list(a-b)[:2],'production_only':list(b-a)[:2],'counts':[len(a),len(b)]}); break
  g=graph(list(map(len,d['S'])),h); gp=graph(list(map(len,d['S'])),prod)
  assert g==gp
  rows.append({'trial':d['trial'],'level':level,'status':'MATCH','windows':len(h),'direct':len(g['direct']),'closure':len(g['closure']),'rank':g['rank']})
  if min(counts.values())>=8: break
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'counts':counts,'rows':rows}
pathlib.Path('results/tc_repeat_crib_precision_20261029/PRECHECK.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
