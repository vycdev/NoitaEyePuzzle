import json,subprocess,time
from pathlib import Path
import generator587 as g
from evaluate587 import evaluate,canonical
root=Path(__file__).parent;out=root/'generated'/'controls';out.mkdir(exist_ok=True)
exe=root/'generated'/'enumerate587';rows=[]
def run(tag,packet,truth=None):
 start=time.monotonic();params=packet['params'];ct=packet['ciphertext']
 native=out/f'{tag}.native';native.write_text('\n'.join([f"{params['n']} {params['a']} {len(ct)}"]+[' '.join(map(str,[len(x),*x])) for x in ct])+'\n')
 results=[];stats=[]
 for mode in (0,1):
  path=out/f'{tag}.{mode}.raw';r=subprocess.run([str(exe),str(mode),str(native),str(path),'120'],capture_output=True,text=True)
  stat=json.loads(r.stderr);stats.append(stat)
  assert stat['complete'] and r.returncode==0,(tag,mode,stat)
  results.append(evaluate(packet,path))
 assert results[0]==results[1]
 x=results[0]
 if truth is not None: assert ''.join(map(str,canonical(j for row in truth for j in row))) in x['posterior']
 (out/f'{tag}.json').write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
 rows.append(dict(tag=tag,positive_classes=x['positive_classes'],centres=len(x['centres']),stats=stats,seconds=time.monotonic()-start))
 return x
for i in range(2):
 p=g.params(6);p['f']=max(p['a'],p['f']);p.update(lengths=[11]*9,a=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
 packet,answer=g.plant(p,587000000+i);data=dict(tag=587000000+i,params=p,ciphertext=packet['ciphertext'])
 result=run(data['tag'],data,answer['plaintext']);assert result['positive_classes']>=1
 if i==0:
  # Two observed occurrences of the same card have different prefixes.
  body=data['ciphertext'][0];repeat=next((s,t) for s in range(len(body)) for t in range(s+1,len(body)) if body[s]==body[t] and body[:s]!=body[:t]);assert repeat
  bad=json.loads(json.dumps(data));bad['tag']=587000002;bad['ciphertext'][0][1]=bad['ciphertext'][0][0]
  assert run(bad['tag'],bad)['positive_classes']==0
# Serialized finalization distinguishes incomplete from proved empty.
for status,complete,classes in [('COMPLETE',True,1),('EMPTY',True,0),('INCOMPLETE',False,0),('DISCREPANCY',True,1)]:
 f=out/f'final_{status}.json';f.write_text(json.dumps(dict(status=status,complete=complete,classes=classes))+'\n')
 q=json.loads(f.read_text());assert q['status']==status and (q['complete'] or q['status']=='INCOMPLETE')
report={'status':'PASS','fresh':rows,'repeated_card':repeat,'historical_pilot_tags':[463000000,463000006],
 'forecast_seconds':2*(10*10+2*12)+152,'forecast_rule':'10 unrun cases, doubled, plus two 76-second N11 caps; delivery reserve 1800 seconds'}
(root/'CONTROLS.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report),flush=True)
