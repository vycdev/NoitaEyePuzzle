"""Stage3 exhaustive boundary extension for the already rehearsed quantile consumer."""
import sys
sys.dont_write_bytecode=True
from common740 import *
from controls740 import fixture,coherent,primitives

def run():
 clock('stage3_exhaustive_quantiles_before');checked=0;digest=hashlib.sha256();ps=(0,.025,.25,.75,.975,1)
 for n in range(1025):
  candidates={0,n,n//2,max(0,n//2-1),min(n,n//2+1)}
  for p in ps:
   rank=max(0,min(n-1,math.ceil(p*n)-1)) if n else 0
   candidates.update(k for k in (rank,rank+1,rank+2) if 0<=k<=n)
  for k in sorted(candidates):
   a=[0]*k+[1]*(n-k);z=qs(a)
   expected=None if not n else (int(k<=n//2) if n%2 else (int(k<=n//2-1)+int(k<=n//2))/2)
   assert z['median']==expected
   for p in ps:
    idx=max(0,min(n-1,math.ceil(p*n)-1)) if n else 0;want=None if not n else int(idx>=k);assert quant(a,p)==want
   digest.update(json.dumps([n,k,z],sort_keys=True).encode());checked+=1
 # Three actual serialized whole-rule fixtures cross the arithmetic even-sample median.
 cases=[]
 for k in (511,512,513):
  rr=fixture(allarms=False)
  for r in rr:
   if r['id']=='IRREG_R6_3':r['component_sizes']=[4]*(29 if r['trial']<k else 51)
  coherent(rr);z=finalize(json.loads(json.dumps(rr)),primitives());m=z['groups']['IRREG_R6_3/all']['J']['median'];expected='EDGE_SURVIVES' if k==512 else 'EDGE_UNSUPPORTED';assert z['verdict']==expected;assert markdown(z).startswith(expected);cases.append({'low_J_count':k,'median_J':m,'verdict':z['verdict']})
 save('QUANTILE_BOUNDARIES.json',{'status':'PASS','stage':'3 power boundary expansion, before main','existing_consumer':'common740.qs/quant, already rehearsed and sealed before pilot; no implementation or threshold change','all_sample_sizes':list(range(1025)),'nearest_rank_boundaries':list(ps),'all_binary_step_and_even_median_transition_cases':checked,'case_hash':digest.hexdigest(),'actual_serialized_finalizer_cases':cases})
 clock('stage3_exhaustive_quantiles_checkpoint')
if __name__=='__main__':run()
