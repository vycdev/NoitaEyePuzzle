#!/usr/bin/env python3
import json,math,sys,hashlib
from pathlib import Path
import runner340 as R,measure340 as M,returns340 as T
sys.path.insert(0,str(R.ROOT/'results/canonical_saved_card_census_20261029'))
import counters as C

def same(x,y):
 if isinstance(x,float) or isinstance(y,float):return x is None and y is None or (x is not None and y is not None and (math.isclose(x,y,rel_tol=1e-12,abs_tol=1e-12)))
 return x==y

def main():
 R.clock('extended barrier start');rows=R.load(R.G/'fixtures/packets.jsonl',R.balanced(340000000,2));checks=0
 for q in rows:
  for left,right in [(M.scalar(q['S'],q['H']),C.scalar_count(q['S'],q['H'])),(M.structure(q['S'],q['H']),C.structure_count(q['S'],q['H']))]:
   for k in left.keys()&right.keys():assert same(left[k],right[k]),(q['id'],k,left[k],right[k]);checks+=1
  independent=T.count(q['S']);a=M.returns(q['S']);assert independent['lag_counts']==a['lag_counts'] and independent['opportunities']==a['opportunities'] and independent['runs']==a['run_histogram']
 def rows_for(hits):
  x=list(range(70));y=[0]+[1000+i for i in range(1,70)]
  for lag in hits:y[1+lag]=x[1+lag]
  return [x,y]
 assert M.returns(rows_for([1,5,9,17]))['marginals'][3]>0
 assert M.returns(rows_for([5,9,17]))['marginals'][3]==0
 assert M.returns(rows_for([]))['marginals'][3] is None
 assert math.isinf(M.returns(rows_for([1,5,9]))['marginals'][3])
 T.test();mixed={1:2,'13':3,17:1};f=R.G/'fixtures/mixed_report.json';R.write(f,{'histogram':mixed,'ratios':[1.0,0.0,None,math.inf]});assert json.loads(f.read_text())=={'histogram':{'1':2,'13':3,'17':1},'ratios':[1.0,0.0,None,'Infinity']}
 rebuild=R.G/'fixtures_clean';p=R.export(rebuild,R.balanced(340000000,2),'fixtures');R.process(p,R.balanced(340000000,2),rebuild)
 assert p.read_bytes()==(R.G/'fixtures/packets.jsonl').read_bytes()
 assert (rebuild/'report.json').read_bytes()==(R.G/'fixtures/report.json').read_bytes()
 receipt={'status':'PASS','canonical_primitive_comparisons':checks,'production_fixture_records':len(rows),'ratios':['positive','zero','undefined','infinite'],'mixed_histogram_json_keys':True,'full_export_clean_rebuild_identical':True,'definition_shared':'canonical saved card census counters.py pinned below for independent cross-check; measured values retain independent 329 implementations'}
 f=R.ROOT/'results/canonical_saved_card_census_20261029/counters.py';receipt['canonical_pin']=R.digest(f);R.write(R.P/'BARRIER_EXTRA.json',receipt);R.clock('extended barrier checkpoint');print(json.dumps(receipt))
if __name__=='__main__':main()
