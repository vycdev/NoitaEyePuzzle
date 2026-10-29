import json,subprocess,time,sys,math
from pathlib import Path
from score201 import score,physical,lag_second,marginal_second
R=Path(__file__).parent
pins=json.loads((R/'ALLOWLIST.json').read_text());packets=[];scores={}
for x in pins:
 if not x['path'].endswith('packets.jsonl'):continue
 p=Path(x['path']); path=str(p); sp=Path(path.replace('packets.jsonl','scores.jsonl')); grouped={}
 for line in p.open():
  q=json.loads(line);grouped.setdefault((q['id'],q.get('control')),[]).append(q)
 for g in grouped.values():
  for q in sorted(g,key=lambda z:z['trial'])[:2]:packets.append((path,q))
 for line in sp.open():
  q=json.loads(line);scores[(path,q['id'],q.get('control'),q['trial'])]=q
start=time.monotonic();data=''.join(json.dumps(q,separators=(',',':'))+'\n' for _,q in packets)
proc=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(R/'detect201.cjs')],input=data,text=True,capture_output=True,check=True)
outs=list(map(json.loads,proc.stdout.splitlines()));assert len(outs)==len(packets)
def diff(a,b,path=''):
 if isinstance(a,dict) and isinstance(b,dict):return [e for k in a.keys()&b.keys() for e in diff(a[k],b[k],path+'/'+k)]
 if isinstance(a,list) and isinstance(b,list):return [path+': length'] if len(a)!=len(b) else [e for i,(x,y) in enumerate(zip(a,b)) for e in diff(x,y,path+'/'+str(i))]
 if isinstance(a,(int,float)) and isinstance(b,(int,float)) and not isinstance(a,bool) and not isinstance(b,bool):return [] if abs(a-b)<=1e-9 else [f'{path}: {a} != {b}']
 return [] if a==b else [f'{path}: {a} != {b}']
rows=[]
for (path,q),d in zip(packets,outs):
 actual=score(q['S'],d['H']); original=scores[(path,q['id'],q.get('control'),q['trial'])]
 hd=diff(d['H'],q['H'],'H'); sd=diff(actual,original,'score'); co,op=lag_second(q['S']); spans=((0,4),(4,8),(8,16),(16,32)); cb=[sum(co[a:b]) for a,b in spans];ob=[sum(op[a:b]) for a,b in spans]
 second=(co,op)==(actual['lag_counts'],actual['opportunities']) and not diff(marginal_second(cb,ob),actual['marginals'])
 if 'shape' in original:sd+=diff(actual['D66'],original['shape'],'shape')
 try:phy=physical(q)==q['pt']; err=None
 except Exception as e:phy=False;err=repr(e)
 rows.append({'id':q['id'],'trial':q['trial'],'control':q.get('control'),'H_discrepancies':hd[:10],'score_discrepancies':sd[:10],'physical':phy,'physical_error':err,'second_lag':second})
out={'seconds':time.monotonic()-start,'rows':rows,'pass':all(not z['H_discrepancies'] and not z['score_discrepancies'] and z['physical'] and z['second_lag'] for z in rows)}
(R/'PILOT_DEVELOPMENT.json').write_text(json.dumps(out,indent=2)+'\n')
print('pass',out['pass'],'seconds',out['seconds']);
for x in rows:
 if x['H_discrepancies'] or x['score_discrepancies'] or not x['physical'] or not x['second_lag']: print(x)
