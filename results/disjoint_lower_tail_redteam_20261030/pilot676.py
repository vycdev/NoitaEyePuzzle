import json,time,subprocess,sys,collections as C
from rebuild676 import *
from floors676 import calculate
from physical676 import verify

def nullcheck(q,p):
 r=q['null_receipt'];perm=r['P'];assert sorted(perm)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=n<=100000 for n in r['attempts'])
 for i,(old,new) in enumerate(zip(p['S'],q['S'])):
  assert C.Counter(old)==C.Counter(new) and all(a!=b for a,b in zip(new,new[1:]))
  opening=max(next((k for k,(a,b) in enumerate(zip(old,x)) if a!=b),min(len(old),len(x))) for j,x in enumerate(p['S']) if i!=j)
  assert old[:opening+1]==new[:opening+1]
 for h in p['H']:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert q['S'][i][start:start+h['length']]==[perm[x] for x in p['S'][i][start:start+h['length']]]
clock('pilot_before');design=json.loads((OLD/'DESIGN.json').read_text());report={}
for s,d in design.items():
 ts=d['trials'];selected=set([t for t in ts if t%9<3][:2]+[t for t in ts if t%9>=3][:2]);old={(r['trial'],r['id']):r for r in json.loads((OLD/'generated'/('rows_'+s+'.json')).read_text())};qs=[q for q in load_packets(s) if q['trial'] in selected]; assert len(qs)==4*len(ARMS[s]);t=time.monotonic();by={};chars=0;nulls=0
 for q in qs:
  key=q['trial'],q['id'];g=index_graph(q['H']);assert g==pair_graph(q['H'])==old[key]['graphs'];f=calculate(q['S'],q['H']);assert f==old[key]['floors']
  if q['control']:nullcheck(q,by[q['trial'],q['parent_id']]);nulls+=1
  else:chars+=verify(q);by[key]=q
 measure=time.monotonic()-t
 inp=G/f'pilot_{s}.jsonl';out=G/f'pilot_{s}_discovery.jsonl';inp.write_text(''.join(json.dumps({'study':s,'id':q['id'],'trial':q['trial'],'S':q['S']})+'\n' for q in qs));t=time.monotonic()
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'discover676.cjs'),str(inp),str(out)],check=True)
 for q,line in zip(qs,out.open()):assert q['H']==json.loads(line)['H']
 report[s]={'trials':sorted(selected),'carriers':len(qs),'measure_seconds':measure,'discovery_seconds':time.monotonic()-t,'physical_characters':chars,'nulls_checked':nulls,'graphs_and_floors':'PASS','discovery':'PASS'};clock('pilot_'+s+'_checkpoint')
save('PILOT.json',{'status':'INCOMPLETE','studies':report,'missing':'Actual seed replay and full consumer rehearsal/forecast are not yet complete; no main census authorized.'});clock('pilot_checkpoint')
