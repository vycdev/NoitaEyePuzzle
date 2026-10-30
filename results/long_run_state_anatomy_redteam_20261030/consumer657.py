"""Independent retained-record reducer and status-aware report writer."""
import json, pathlib, collections, itertools, sys
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'
ROLES='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
def consume(rawpath,inventorypath,output,status='PASS'):
 target=pathlib.Path(output)
 if status not in ('PASS','DISCREPANCY','FAILED_CONTROL','BUDGET_STOP'):
  raise ValueError(status)
 if status=='PASS' and (not pathlib.Path(rawpath).is_file() or not pathlib.Path(inventorypath).is_file()):status='MISSING_INPUT'
 if status!='PASS': result={'status':status,'runs':[],'cells':[]}
 else:
  rows=[json.loads(x) for x in pathlib.Path(rawpath).read_text().splitlines()]; inventory=json.loads(pathlib.Path(inventorypath).read_text());
  runs=[r for r in rows if r['length']>=11]; bins=collections.Counter((r['study'],r['family'],r['language'],*r['pair']) for r in runs)
  groups=sorted(set((r['study'],r['id'],r['language']) for r in inventory)); cells=[]
  for study,family,language in groups:
   for i in range(9):
    for j in range(i+1,9):cells.append({'study':study,'family':family,'language':language,'pair':[ROLES[i],ROLES[j]],'count':bins[study,family,language,ROLES[i],ROLES[j]]})
  result={'status':'PASS' if runs else 'EMPTY','runs':runs,'cells':cells}
 target.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n'); return result
def table(result,path):
 lines=['| Study | Family | Language | Pair | Runs ≥11 |','|---|---|---|---|---:|']
 for c in result['cells']:lines.append(f"| {c['study']} | {c['family']} | {c['language']} | {' / '.join(c['pair'])} | {c['count']} |")
 pathlib.Path(path).write_text('\n'.join(lines)+'\n')
if __name__=='__main__':
 res=consume(G/'intervals.jsonl',G/'inventory.json',G/'consumer_rebuilt.json');table(res,P/'TABLE.md')
 assert res==json.loads((G/'census.json').read_text()); (P/'CENSUS.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
