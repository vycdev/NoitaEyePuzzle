#!/Users/vycdev/eyeloop/venv/bin/python
"""Post-seal independent full regeneration into a new owned directory."""
import json,sys
import study350 as s
import report350,run350
if len(sys.argv)!=2 or not sys.argv[1].isalnum():raise SystemExit('pass a new alphanumeric tag')
root=s.G/('reproduction_'+sys.argv[1]);root.mkdir(exist_ok=False)
seal=json.loads((s.O/'PREPILOT_SEAL.json').read_text());run350.validate_code(seal['pins'])
main=json.loads((s.O/'MAIN_SEAL.json').read_text());pilot=json.loads((s.O/'PILOT.json').read_text());collect={'PILOT':{},'MAIN':{}};checked={}
for phase,start,n,families in [('pilot',350010000,12,s.FAMILIES),('main',350100000,32,main['advanced'])]:
 for family in families:
  print('reproduction',phase,family,flush=True);tag=phase+'_'+family
  rows,meta=s.stage(family,start,n,tag,root)
  for ext in ('_raw.jsonl','_closed.jsonl'):
   if s.filehash(root/(tag+ext))!=s.filehash(s.G/(tag+ext)):raise ValueError('stream mismatch '+tag+ext)
  collect[phase.upper()][family]=rows;checked[tag]={'raw_and_closed_identical':True,'records':len(rows)}
for name in ('PILOT','MAIN'):
 summary=report350.render(collect[name],root,name)
 for ext in ('_summary.json','_cases.csv'):
  if s.filehash(root/(name+ext))!=s.filehash(s.O/(name+ext)):raise ValueError('table mismatch '+name+ext)
 if name=='PILOT':
  for family in s.FAMILIES:
   if summary[family]['signs']!=pilot['families'][family]['signs'] or s.power(summary[family]['signs'])!=pilot['families'][family]['power_n32']:raise ValueError('pilot inference mismatch')
s.dump(root/'REPRODUCED.json',{'streams':checked,'tables_identical':True,'pilot_inference_identical':True,'advanced':main['advanced']})
print(json.dumps({'complete':True,'streams':checked,'advanced':main['advanced']}))
