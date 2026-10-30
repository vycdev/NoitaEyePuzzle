import json,subprocess,time,sys
from pathlib import Path
from evaluate587 import evaluate
from weights587 import weight
root=Path(__file__).parent; gen=root/'generated';output=gen/sys.argv[1];output.mkdir(exist_ok=False)
exe=gen/'enumerate587';rows=[]
for tag in range(463000000,463000012):
 start=time.monotonic();packet=json.loads((gen/'inputs'/f'packet{tag}.input.json').read_text());native=gen/'inputs'/f'{tag}.native';representations=[];stats=[]
 for mode in (0,1):
  raw=output/f'{tag}.{mode}.raw';r=subprocess.run([str(exe),str(mode),str(native),str(raw),'300'],capture_output=True,text=True)
  st=json.loads(r.stderr);stats.append(st)
  if not st['complete'] or r.returncode:
   (output/'progress.json').write_text(json.dumps({'status':'INCOMPLETE','rows':rows,'tag':tag,'mode':mode,'stats':st},indent=2)+'\n');raise SystemExit(2)
  representations.append(evaluate(packet,raw,weight) if mode else evaluate(packet,raw))
 same=representations[0]==representations[1]
 (output/f'{tag}.json').write_text(json.dumps(representations[0],indent=2,sort_keys=True)+'\n')
 if not same:
  (output/f'{tag}.inverse.json').write_text(json.dumps(representations[1],indent=2,sort_keys=True)+'\n')
  (output/'progress.json').write_text(json.dumps({'status':'DISCREPANCY','rows':rows,'tag':tag},indent=2)+'\n');raise SystemExit(1)
 rows.append(dict(tag=tag,positive_classes=representations[0]['positive_classes'],key_witnesses=representations[0]['key_witnesses'],centres=len(representations[0]['centres']),stats=stats,seconds=time.monotonic()-start))
 (output/'progress.json').write_text(json.dumps({'status':'RUNNING','rows':rows},indent=2)+'\n')
 print(tag,rows[-1]['positive_classes'],round(rows[-1]['seconds'],3),flush=True)
(output/'progress.json').write_text(json.dumps({'status':'COMPLETE','rows':rows},indent=2)+'\n')
