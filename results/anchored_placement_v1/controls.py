"""Prospective scalar-oracle and full solver controls, generated strings only."""
import contextlib
import hashlib
import importlib.util
import itertools
import json
import random
import sys
from datetime import datetime,timezone
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
BASE=ROOT/'results/variable_unit_lazy_domains_v1/attempt_02/solver.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):
 with (OUT/n).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
def load(n,p):
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def scalar(labels,text,key,width,boundary,direction):
 live={boundary}
 for c in labels:
  nxt=set()
  for p in live:
   if c in key:
    u=key[c];a=p if direction==1 else p-len(u)
    if a>=0 and text[a:a+len(u)]==u:nxt.add(p+len(u) if direction==1 else a)
   else:
    for k in range(1,width+1):
     q=p+direction*k
     if 0<=q<=len(text):nxt.add(q)
  live=nxt
 return bool(live)
def main():
 if sys.flags.optimize:raise ValueError('Optimized Python')
 paths=[OUT/'gate.py',OUT/'solver.py',Path(__file__),BASE]
 save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'sources':{p.relative_to(ROOT).as_posix():sha(p) for p in paths},
  'hypothesis':'Anchored relaxed halves reject impossible branches without discarding any exact full-source witness; unassigned equality is relaxed.',
  'menu':{'seed':202610081,'random_half_cases':4096,'alphabet':'a.*\n\u00e4','body_lengths':[0,10],'text_lengths':[0,24],'widths':[1,2,3],
   'solver_seed':202610082,'solver_cases':120,'solver_alphabet':'ab','text_lengths':[2,8],'body_lengths':[1,6],'labels':[0,1,2,3],
   'solver_width':2,'solver_node_cap':200000,'two_fixed_four_label_cases':[['abcd','abdcabdc'],['abcd','zzabcdzz']]},
  'scope':'Generated only; exact literal exhaustive key existence for tiny solver cases; caps unknown, no actual/books.'})
 save('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat()})
 gate=load('anchor_gate_control',OUT/'gate.py');base=load('anchor_base',BASE)
 rng=random.Random(202610081);alphabet='a.*\n\u00e4'
 for trial in range(4096):
  width=rng.randint(1,3);text=''.join(rng.choice(alphabet) for _ in range(rng.randint(0,24)))
  body=[rng.randrange(4) for _ in range(rng.randint(0,10))]
  key={c:''.join(rng.choice(alphabet) for _ in range(rng.randint(1,width))) for c in range(4) if rng.random()<.6}
  boundary=rng.randrange(len(text)+1);index=base.occurrence_index(text,width)
  for direction in (-1,1):
   assert gate.half_possible(body,boundary,len(text),index,key,width,direction)==scalar(body,text,key,width,boundary,direction)
 sys.path.insert(0,str(OUT));solver=load('anchor_solver_control',OUT/'solver.py')
 rng=random.Random(202610082);rows=[]
 with (OUT/'SOLVER_LOG.txt').open('x',encoding='utf-8') as f,contextlib.redirect_stdout(f):
  for trial in range(120):
   count=rng.randint(1,2);bodies=[[rng.randrange(4) for _ in range(rng.randint(1,6))] for _ in range(count)]
   sources=[''.join(rng.choice('ab') for _ in range(rng.randint(2,8))) for _ in range(count)]
   labels=sorted({c for b in bodies for c in b});units=['a','b','aa','ab','ba','bb']
   witness=False
   for values in itertools.product(units,repeat=len(labels)):
    key=dict(zip(labels,values))
    if all(''.join(key[c] for c in b) in s for b,s in zip(bodies,sources)):witness=True;break
   result=solver.solve(bodies,sources,2,200000)
   assert result['status']==('MATCHED_FINITE_SOURCE' if witness else 'EXCLUDED_FINITE_SOURCE')
   if witness:solver.verify(bodies,sources,result,2)
   rows.append({'trial':trial,'witness':witness,'nodes':result['nodes'],'checks':result['anchor_metrics']})
  for sources in [['abcd','abdcabdc'],['abcd','zzabcdzz']]:
   r=solver.solve([[0,1,2,3],[0,1,2,3]],sources,1,200000)
   assert (r['status']=='MATCHED_FINITE_SOURCE')==(sources[1]=='zzabcdzz')
   assert r['anchor_metrics']['checks']>0
   if r['status']=='MATCHED_FINITE_SOURCE':solver.verify([[0,1,2,3],[0,1,2,3]],sources,r,1)
  capped=solver.solve([[0,1,2,3]],['abcd'],1,1)
  assert capped['status']=='UNKNOWN_NODE_CAP' and capped['nodes']==1
 save('COMPLETION.json',{'status':'PASS','half_oracle_comparisons':8192,'tiny_solver_cases':rows,'fixed_four_label_cases':2,'cap_preserved':True,'actual_access':False})
 print(json.dumps({'status':'PASS','half_comparisons':8192,'tiny_solver_cases':120,'four_label_cases':2}))
if __name__=='__main__':main()
