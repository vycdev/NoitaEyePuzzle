import json,copy,hashlib,itertools,math
from pathlib import Path
from independent473 import *
R=Path(__file__).resolve().parent; G=R/'generated'
rows=json.loads((G/'finite_n4.json').read_text()); authority={tuple(itertools.chain.from_iterable(x['cipher'])):x for x in rows}
def validate(candidate):
 assert len(candidate)==256; seen=set()
 for r in candidate:
  p={'n':4,'reads':[0,2],'words':[[0,1],[1,0]],'cipher':r['cipher']}; k=tuple(itertools.chain.from_iterable(r['cipher'])); assert k not in seen and k in authority; seen.add(k)
  # Rebuilt authority contains the entire independently exhausted physical fibre.
  for field in ['physical','baseline','canonical','symmetry']:
   parsed=[(tuple(v[0]),tuple(map(tuple,v[1]))) for v in r[field]]
   assert len(parsed)==len(set(parsed)); assert all(physical(p,x)==p['cipher'] for x in parsed)
   assert set(parsed)=={(tuple(v[0]),tuple(map(tuple,v[1]))) for v in authority[k][field]}
def reject(name,mutate):
 x=copy.deepcopy(rows); mutate(x); raw=json.dumps(x,sort_keys=True).encode(); digest=hashlib.sha256(raw).hexdigest()
 try: validate(json.loads(raw))
 except (AssertionError,KeyError,ValueError): return {'name':name,'rehash':digest,'rejected':True}
 raise AssertionError(name)
i=next(i for i,r in enumerate(rows) if r['physical']); j=next(i for i,r in enumerate(rows) if len(r['physical'])>len(r['canonical']))
def bad_action(x): x[i]['baseline'][0][1][0]=[0,0,0,0]
def bad_order(x): x[j]['symmetry'][0]=next(k for k in x[j]['physical'] if k not in x[j]['canonical'])
checks=[reject('missing packet',lambda x:x.pop()),reject('duplicate packet',lambda x:x.__setitem__(-1,x[0])),reject('missing key',lambda x:x[i]['baseline'].pop()),reject('duplicate key',lambda x:x[i]['baseline'].append(x[i]['baseline'][0])),reject('illegal action',bad_action),reject('bad ordering',bad_order)]
main=json.loads((R/'MAIN.json').read_text()); table=(R/'TABLE.md').read_text()
def verify_report(m,t):
 aud=json.loads((G/'main'/'AUDIT.json').read_text()); assert m['rows']==aud
 lines=['| Seed | Unseen labels | Independent base / symmetry | Reference base / symmetry |','| --- | --- | --- | --- |']
 for seed in range(473100000,473100004):
  rr={r['arm']:r for r in aud if r['seed']==seed}; u=rr['own_base']['unseen']; f=lambda a:f"{rr[a]['status']} {rr[a]['seconds']:.3f}s"
  lines.append(f"| {seed} | {','.join(map(str,u)) if u else 'none'} | {f('own_base')} / {f('own_sym')} | {f('reference_base')} / {f('reference_sym')} |")
 assert t=='\n'.join(lines)+'\n'
for name,m,t in [('false count',copy.deepcopy(main),table),('false report',main,table.replace('SAT','UNKNOWN',1))]:
 if name=='false count': m['rows'][0]['clauses']+=1
 hashed=hashlib.sha256((json.dumps(m)+t).encode()).hexdigest()
 try: verify_report(m,t)
 except AssertionError: checks.append({'name':name,'rehash':hashed,'rejected':True})
 else: raise AssertionError(name)
(R/'TAMPER.json').write_text(json.dumps({'postfreeze_followup':True,'checks':checks},indent=2)+'\n'); print('rehash controls',len(checks),'pass')
