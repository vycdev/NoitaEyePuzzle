from common750 import *
import numpy as np
from scipy.stats import binom
from scipy.optimize import brentq
from analysis750 import finalizer,seal_state
def paired_power(n,a,b,coupling):
 overlap=a*b if coupling=='independent' else min(a,b)
 win=a-overlap;loss=b-overlap;q=win+loss
 if q==0:return 0.
 ds=np.arange(n+1);cut=cutoffs(n)
 return float(np.dot(binom.pmf(ds,n,q),binom.sf(cut-1,ds,win/q)))
_CUT={}
def cutoffs(n):
 if n not in _CUT:
  ds=np.arange(n+1);cut=binom.isf(.01,ds,.5).astype(np.int32)+1
  # Strict p<.01: isf gives the smallest k whose sf(k)<=.01; inspect
  # neighboring integer thresholds explicitly to cover floating equalities.
  for d in range(n+1):
   k=max(0,int(cut[d]))
   while k<=d and binom.sf(k-1,d,.5)>=.01:k+=1
   while k>0 and binom.sf(k-2,d,.5)<.01:k-=1
   cut[d]=k
  _CUT[n]=cut
 return _CUT[n]
def needed(n,b,coupling):
 if paired_power(n,1.,b,coupling)<.8:return None
 return float(brentq(lambda a:paired_power(n,a,b,coupling)-.8,b+1e-12,1.))
def necessary(n,a,b,coupling):
 overlap=a*b if coupling=='independent' else min(a,b)
 # Every one-sided .01 rejection needs at least7 wins, regardless of losses.
 return float(binom.sf(6,n,a-overlap))
def exact_caps():
 rows=[]
 for n in (512,1024):
  for c in ('independent','nested'):
   for b in (0,.001,.005,.01,.02,.05):
    rows.append(dict(n=n,coupling=c,opponent_rate=b,minimum_leading_rate_for80=needed(n,b,c),necessary_test_minimum_wins=7))
 save('NECESSARY_TEST_CAPS.json',dict(rule='strict one-sided exact pairedp<.01; necessary>=7 favorable discordances',couplings='independent and nested indicators; nested bound only binds if common random numbers and observed nesting make it plausible; do not assume null nesting',rows=rows))
 return rows
def plan(rows,n=1024,null_n=512):
 rates={m:sum(r['CM'] for r in rows if r['id']==m)/sum(r['id']==m for r in rows) for m in MAIN}
 nullrates={m:sum(r['CM'] for r in rows if r['id']==m+'_NULL')/sum(r['id']==m+'_NULL' for r in rows) for m in MAIN}
 comparisons=[]
 for a,b in [('K0','R_6_3'),('K0','IRREG_R6_3'),('R_6_3','K0'),('IRREG_R6_3','K0')]:
  for c in ('independent','nested'):comparisons.append(dict(leading=a,opponent=b,coupling=c,n=n,power=paired_power(n,rates[a],rates[b],c),necessary_cap=necessary(n,rates[a],rates[b],c),needed=needed(n,rates[b],c)))
 for a in MAIN:
  comparisons.append(dict(leading=a,opponent='OWN_NULL',coupling='independent',n=null_n,power=paired_power(null_n,rates[a],nullrates[a],'independent'),necessary_cap=necessary(null_n,rates[a],nullrates[a],'independent'),needed=needed(null_n,nullrates[a],'independent')))
 # Simulate complete serialized cohorts through the real finalizer. Generating
 # a repeated primitive row per event combination preserves every reducer.
 # The lightweight actual decision function is also called per resample;
 # full real finalizer is rehearsed for each observed pilot-cell pattern.
 from analysis750 import finalize_primitives,state as ledger_state
 production_state=ledger_state()
 branches={k:0 for k in LABELS};rng=np.random.default_rng(750090000);draws=2000
 # In absence of supported dependence, arm-independent coupling is plausible.
 # Nested original indicators is a sensitivity bound; own-null remains independent.
 branch_by_coupling={}
 for coupling in ('independent','nested'):
  counts=collections.Counter()
  for z in range(draws):
   common=rng.random(n);flags={a:(rng.random(n)<rates[a] if coupling=='independent' else common<rates[a]) for a in MAIN};null={a:rng.random(null_n)<nullrates[a] for a in MAIN};d={}
   for a in MAIN:
    k=int(flags[a].sum());ci=cp_cached(k,n);pa=flags[a][:null_n];nb=null[a];plus=int((pa&~nb).sum());minus=int((~pa&nb).sum());d[a]=dict(rate=k/n,lower=ci[0],upper=ci[1],vs_null=exact(plus,minus))
    for b in MAIN:
     if b!=a:d[a]['vs_'+b]=exact(int((flags[a]&~flags[b]).sum()),int((~flags[a]&flags[b]).sum()))
   state=dict(production_state)
   # Power asks what the finalizer would do after this branch's allocation
   # passes. Every control and repair primitive still comes from the sealed
   # production ledger, rather than a fixture default.
   state['powered']=True
   # Same production finalizer, with serialized sufficient primitives; no
   # rare-count pilot cutoff or alternate fixture decision rule is used.
   counts[finalize_primitives(json.loads(json.dumps(state)),json.loads(json.dumps(d)))]+=1
  branch_by_coupling[coupling]={k:dict(count=counts[k],probability=counts[k]/draws,exact95=cp(counts[k],draws)) for k in LABELS}
 # Reaching NEITHER_REACHES is meaningful and often easy even when favored
 # branches are rare: at1024, zero CM has upper.0036<1%.
 reachable={k:branch_by_coupling['independent'][k]['exact95'][0]>=.8 for k in ('NEITHER_REACHES','K0_FAVOURED','CONTEXT_FAVOURED','BOTH_REACH')}
 return dict(n=n,null_n=null_n,pilot_rates=rates,pilot_null_rates=nullrates,comparisons=comparisons,couplings=branch_by_coupling,reachable=reachable,run_main=any(reachable.values()),scope='Plug-in empirical pilot rates, not a rare-count pilot gate. Real production finalizer on serialized sufficient primitives,2000 draws/coupling. Reachability requires independent-coupling lower95 power>=.8 for at least one frozen evidence label; nested remains a report-only sensitivity because no mechanism guarantees nesting. Own nulls never treated as nested.')
_CP={}
def cp_cached(k,n):
 if (k,n) not in _CP:_CP[k,n]=cp(k,n)
 return _CP[k,n]
if __name__=='__main__':exact_caps()
