print('776_CALIBRATION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from native776 import *
clock('calibration_before');pro=load(P/'PROTOCOL.json');pilot=load(P/'PILOT_TABLES.json')['machines'];theory=load(P/'THEORY_SEAL.json')['machines'];rng=np.random.default_rng(776080000)
# The calibration is explicitly the requested independent-clock approximation, not cipher simulation or a third rare-event estimator.
def probabilities(m,mask,S):
 p=theory[m]['pair_return']['median'];out=[];f=mask['fork'];d=0
 for t in range(f,mask['end']+1):
  if t==f:q=0.
  elif t in S:q=1/83
  elif m=='R_6_3'and any(t-3<=s<t for s in S):q=0.
  else:
   committed=sum(s<t-(3 if m=='R_6_3'else 0)for s in S);q=p**committed
  out.append(q)
 return np.array(out)
ref={m:np.concatenate([probabilities(m,mask,pilot[m]['selected']['MASK'+str(i+1)]['S'])for i,mask in enumerate(pro['masks'])])for m in ['K0','R_6_3']}
def logprob(x,p):
 # Exact0 and1 outcomes remain impossible under the proxy law.
 out=np.zeros(len(x));bad=np.zeros(len(x),bool)
 for j,v in enumerate(p):
  if v==0:bad|=x[:,j]
  elif v==1:bad|=~x[:,j]
  else:out+=np.where(x[:,j],math.log(v),math.log1p(-v))
 out[bad]=-np.inf;return out
out={}
for maker,opponent in [('K0','R_6_3'),('R_6_3','K0')]:
 for law in ['own_pilot_Sstar','two_per_unequal_run','four_per_unequal_run']:
  ss=[]
  for i,mask in enumerate(pro['masks']):
   if law=='own_pilot_Sstar':S=pilot[maker]['selected']['MASK'+str(i+1)]['S']
   else:
    n=2 if law.startswith('two')else 4;S=[t for r in mask['runs']if not r['equal']for t in range(r['start'],min(r['end']+1,r['start']+n))]
   ss.append(S)
  p=np.concatenate([probabilities(maker,mask,S)for mask,S in zip(pro['masks'],ss)]);x=rng.random((100000,len(p)))<p;l0=logprob(x,ref[maker]);l1=logprob(x,ref[opponent]);valid=np.isfinite(l0)|np.isfinite(l1);lr=l1-l0;both_impossible=~valid;fav=(lr>=math.log(100))&valid
  out[maker+'/'+law]=dict(pairs=100000,source_S=ss,false_favour_count=int(fav.sum()),false_favour_rate=float(fav.mean()),both_reference_models_impossible=int(both_impossible.sum()),scoring='two fixed pilot-selected proxy source laws; ties always common',toward=opponent)
save('CALIBRATION.json',dict(status='DONE',role='DESCRIPTIVE',cells=out,caveat='Independent-clock moved-support proxy only. It uses p^number_of_committed_edits and treats pending unequal queues as misses; multiple pending edits can cancel, and real outputs correlate. It is not a calibrated cipher likelihood test, a rare-event rate estimator, or label evidence. PilotSstar is stated because mainSstar is not yet known.'))
# Strict omission bound: unequal source letters may read the same card only at one alternate letter, but its order3 conditional mass need not be1/83.
save('OMITTED_EQUALITY_BOUND.json',dict(status='DONE',role='DESCRIPTIVE',included_equal_clocks=[m['mask'].count('=')for m in pro['masks']],pointwise_bound='For a fixed prior history and left letter, the right reader bank is injective, so at most one alternative letter can produce the required equal card. Its exact success mass is at most max_b P(b|right_order3_context,b!=left).',universal_upper_bound=1,why_not_1_over_83='Book conditional mass may concentrate on the unique matching letter; reader histories and key law are not independent uniform labels. Therefore1/83 cannot be promoted to a universal bound over omitted source settings.',consequence='The likelihood and label are conditional on the frozen tied-at-equal menus. Omitting unequal letters at equal clocks has no nontrivial uniform loss guarantee; no global near-copy-source or cipher-family likelihood ratio is claimed.'))
save('STAGE2_CHECKPOINT.json',dict(status='DONE',clock=clock('stage2_checkpoint')))
