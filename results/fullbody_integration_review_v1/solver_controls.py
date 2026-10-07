"""Exercise both new assignment sites on literal synthetic whole-source controls."""
import contextlib
import hashlib
import importlib.util
import itertools
import json
import sys
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
NEW=ROOT/'results/variable_unit_fullbody_solver_v1/solver.py'
BASE=ROOT/'results/variable_unit_lazy_domains_v1/attempt_02/solver.py'
CASES=[('positive',[[0,1,2,3]],['abcd'],True),
 ('joint_contradiction',[[0,1,2,3],[0,1,2,3]],['abcd','abdcabdc'],False),
 ('second_body_match',[[0,1,2,3],[0,1,2,3]],['abcd','zzabcdzz'],True)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,v):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
def load(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 if sys.flags.optimize:raise ValueError('Assertions disabled')
 save('SOLVER_STARTED.json',{'sources':{str(p.relative_to(ROOT)):sha(p) for p in [NEW,NEW.parent/'gate.py',BASE,Path(__file__)]},
  'cases':CASES,'width':1,'node_cap':20000,'cap_controls':1,'expectation':'Exact exhaustive shared-key existence; >=1 new gate call on every uncapped fixture. Compare baseline. Cap1 remains UNKNOWN1. Generated only.'})
 save('SOLVER_EXECUTION.json',{'status':'EXECUTING_DECLARED_MENU'})
 sys.path.insert(0,str(NEW.parent));new=load('integration_new',NEW);old=load('integration_old',BASE)
 rows=[]
 with (OUT/'SOLVER_LOG.txt').open('x',encoding='utf-8') as f,contextlib.redirect_stdout(f):
  for name,bodies,sources,want in CASES:
   units=sorted(set(''.join(sources)))
   witnesses=sum(all(''.join(key[c] for c in body) in source for body,source in zip(bodies,sources)) for key in itertools.product(units,repeat=4))
   assert bool(witnesses)==want
   a=old.solve(bodies,sources,1,20000);b=new.solve(bodies,sources,1,20000)
   assert a['status']==b['status']==('MATCHED_FINITE_SOURCE' if want else 'EXCLUDED_FINITE_SOURCE')
   assert b['placement_gate_metrics']['calls']>0
   if want:new.verify(bodies,sources,b,1)
   else:assert b['placement_gate_metrics']['rejections']>0
   rows.append({'name':name,'exhaustive_witnesses':witnesses,'baseline':a,'integrated':b})
  for solver in [old,new]:
   cap=solver.solve([[0,1,2,3]],['abcd'],1,1)
   assert cap['status']=='UNKNOWN_NODE_CAP' and cap['nodes']==1
 save('SOLVER_COMPLETION.json',{'status':'PASS','cases':rows,'literal_key_assignments':2*4**4+5**4,'cap_preserved':True,
  'source_sha256':sha(NEW),'gate_sha256':sha(NEW.parent/'gate.py'),'scope':'Generated controls only; width3 predicate separately audited. No actual or books.'})
 print(json.dumps({'status':'PASS','cases':3,'gate_exercised_positive_and_negative':True}))
if __name__=='__main__':main()
