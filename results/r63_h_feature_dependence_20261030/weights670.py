"""Independent source-ID weight/denominator consumer, without bootstrap producer imports."""
from base670 import *
import numpy as np

def run():
 clock('independent_weights_before');t=time.monotonic();rs=list(rows(G/'rows670.jsonl'));jobs=load(SRC/'generated/main/jobs.json');trials=list(dict.fromkeys(q['trial'] for q in jobs));bi={trial:i for i,trial in enumerate(trials)};w=np.load(G/'weights.npy');assert w.shape==(2000,4096)
 meta={};available=collections.defaultdict(set)
 for r in rs:
  available[r['trial']].add(r['id']);key=(r['language'],bookid(r))
  if r['trial'] in meta:assert meta[r['trial']]==key
  meta[r['trial']]=key
 strata=collections.defaultdict(list)
 for trial in trials:strata[meta[trial]+(tuple(sorted(available[trial])),)].append(bi[trial])
 for ids in strata.values():assert np.all(w[:,ids].sum(1)==len(ids))
 with np.load(G/'bootstrap/draws.npz') as archive:arr={key:archive[key] for key in ('N','complete_N','masses')}
 nchecked=0;k=0;cornerchecked=0
 for scope in SCOPES:
  for arm in ARMS:
   base=[r for r in rs if r['id']==arm and (scope=='all' or r['language']==scope)]
   for subset in SUBSETS:
    # Express the predicate again using exact integer cross-products.
    def iscorner(r):
     c=r['lag_counts'];o=r['opportunities'];return r['joint'] and 45<=sum(c[:32])<=95 and 144*sum(c[:4])<=6*sum(o[:4]) and 144*sum(c[4:8])>=8*sum(o[4:8])
    selected=base if subset=='overall' else [r for r in base if iscorner(r)];cornerchecked+=len(base) if subset=='corner' else 0
    for r in base:assert iscorner(r)==r['group_corner']
    ix=np.array([bi[r['trial']] for r in selected],int);W=w[:,ix].astype(np.int64);valid=np.array([[r[f] is not None for f in H] for r in selected],bool).reshape((-1,16));inf=np.array([[r[f]=='INF' for f in H] for r in selected],bool).reshape((-1,16));cache={}
    for i in range(16):
     for j in range(16):
      mask=valid[:,i]&valid[:,j];key=mask.tobytes()
      if key not in cache:cache[key]=W@mask.astype(np.int64)
      assert np.array_equal(cache[key],arr['N'][:,k,i,j]);nchecked+=2000
    assert np.array_equal(W@valid.all(1).astype(np.int64),arr['complete_N'][:,k]);assert np.array_equal(W@(~valid).astype(np.int64),arr['masses'][:,k,:,0]);assert np.array_equal(W@inf.astype(np.int64),arr['masses'][:,k,:,1]);k+=1
 assert k==42
 save('WEIGHT_RECONSTRUCTION.json',dict(status='PASS',draws=2000,cohorts=42,pair_denominator_cells=nchecked,source_order='deduplicated authenticated jobs; independent of bootstrap plan/index code',source_blocks=len(trials),fixed_allocation_strata=len(strata),corners_reexpressed_integer_cross_products=cornerchecked,null_infinite_common_N_reconstructed=True,available_arms_remain_together=True,seconds=time.monotonic()-t))
 clock('independent_weights_checkpoint')
if __name__=='__main__':run()
