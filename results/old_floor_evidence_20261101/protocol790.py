print('790_PROTOCOL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common790 import *
from fractions import Fraction
from functools import lru_cache
from scipy.stats import binom
# This program computes finite planning sums ONLY. It has no encoder/source/key
# generation function, scheduler import, process creation, or automatic fresh run.
@lru_cache(None)
def boundary(d,den=800):
 # Strict upper one-sided Bin(d,1/2) tail < 1/den, using integer arithmetic.
 total=1<<d;tail=0;critical=d+1
 for k in range(d,-1,-1):
  tail+=math.comb(d,k)
  if tail*den<total:critical=k
  else:break
 return critical
@lru_cache(None)
def conditional(d,share='2:1',den=800,minimum=64):
 if d<minimum:return 0.
 k=boundary(d,den)
 if k>d:return 0.
 if share=='1:0':return 1.
 if share=='1:1':return float(Fraction(sum(math.comb(d,j)for j in range(k,d+1)),1<<d))
 assert share=='2:1'
 return float(Fraction(sum(math.comb(d,j)*(1<<j)for j in range(k,d+1)),3**d))
def power(n,q,share='2:1',den=800,minimum=64,maxd=512):
 # Finite binomial mixture, no simulations. Count-boundary and share tails are
 # exact rational arithmetic. Floating binomial pmf is SciPy; unsummed tail is
 # an explicit rigorous truncation allowance, never treated as zero.
 stop=min(n,maxd);value=math.fsum(float(binom.pmf(d,n,q))*conditional(d,share,den,minimum)for d in range(stop+1));tail=float(binom.sf(stop,n,q))
 return dict(n=n,discordance_rate=q,share=share,alpha='1/'+str(den),minimum_discordances=minimum,power_lower=max(0,value-2e-12),power_upper=min(1,value+tail+2e-12),unsummed_D_tail=tail,finite_D_max=stop)
def required(q,den=800,share='2:1',minimum=64):
 lo,hi=1,1000
 while power(hi,q,share,den,minimum)['power_lower']<.8:
  hi*=2
  if hi>500000:return dict(status='ABOVE500000')
 while lo<hi:
  mid=(lo+hi)//2
  if power(mid,q,share,den,minimum)['power_lower']>=.8:hi=mid
  else:lo=mid+1
 return dict(n=lo,power=power(lo,q,share,den,minimum),previous=power(lo-1,q,share,den,minimum))
def first_match(control_ok,complete,source_ok,null_checks,endpoint_checks):
 if not control_ok:return'FAILED_CONTROL'
 if not complete:return'INPUT_INCOMPLETE'
 if not source_ok:return'SOURCE_LAW_FAILURE'
 if any(c['null_hits']>=1 and not c['passes']for c in null_checks):return'NULL_REACHES'
 if any(c['discordances']<16 for c in null_checks):return'NULL_EVENT_INSUFFICIENT'
 if not all(c['passes']for c in null_checks):return'NULL_UNRESOLVED'
 if any(c['discordances']<64 for c in endpoint_checks):return'RETENTION_EVENT_INSUFFICIENT'
 if all(c['passes']for c in endpoint_checks):return'BOTH_CARDS_RETAIN_MORE_UNDER_FROZEN_PRIORS'
 old=[c for c in endpoint_checks if c['endpoint']=='CM5F'];merged=[c for c in endpoint_checks if c['endpoint']=='CMm5']
 if all(c['passes']for c in old):return'OLD_ENDPOINT_ONLY'
 if all(c['passes']for c in merged):return'MERGED_ENDPOINT_ONLY'
 return'RETENTION_UNRESOLVED'
def make_protocol():
 pins=read(D/'INPUT_PINS.json');law_names=['results/arc_family_20261031/adapter787.py','results/fence_rail_parity_20261031/base782.py','results/site_lead_text_20261031/base779.py','results/fair_back_text_20261031/base775.py','results/delay_window_text_20261031/base772.py','results/map_corner_redteam_20261031/source759.py','results/map_corner_redteam_20261031/stages759.py','results/arc_family_20261031/keys787.cjs','results/fair_back_text_20261031/keys775.cjs','results/map_corner_redteam_20261031/keys759.cjs','results/floor_multiplicity_20261031/walk770.cpp','results/flat_arm_redteam_20261030/core751.cpp']
 laws=[dict(path=p,sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size)for p in law_names]
 return dict(public_book_pin=dict(path='results/eye_map_source_20261030/generated/books.json',bytes=6307035,sha256='051eb94517394350602e9393a6b3b88e5bfac276196e8e6ad6f44b4534d03cfe',provenance='787 ADDITIONAL_CODE_PINS.json; metadata only, book file not opened here'),queue_item=882,status='NOT_READY',executed=False,primary_question='On fresh independent draws under unchanged 787 priors, does fixed I_ARC retain more trials than each own-text K0_F1L and K0_FSL reference, separately on CM5F and CMm5?',candidate='I_ARC',references=['K0_F1L','K0_FSL'],source_law=dict(candidate='Unchanged 787.sourcearm(I_ARC)=IRREG_SB3L -> 782.source782 -> unedited SB3L/BACK3X map+L32 sites, feasible global no24 before encoding',references='Unchanged 782 own K0_F1L and K0_FSL source plans; settling0; no forced SB3L replacement',books='Same public nine-book normalized object and 759 book_for(index) rotation; even EN/odd FI; record object hash from committed 787 additional pins; no new vocabulary or openings',admission='All source kinds sampled first; any global no24/source failure drops trial from every cell before key use, and increments same-language attempted index by two. No outcome-based rejection.'),key_law=dict(candidate='Exact adapter787.makekey(I_ARC): base IRREG_R6_3; cycle83 S=+1; same FIFO3 independent bank; support_X=first14 sorted X, support_Y=first13 sorted complement; independently permute each support per letter, take first3 disjoint pairs each; actions S[P[p]], guard false. A=27 EN or30 FI.',references='Exact unchanged base K0 keys returned by 787 base-key constructor, each own source dial. No fitted key, support dial, span restriction or reader rebuild.',seed='Freeze a new disjoint source/key namespace and public start commitment in a later authorized execution before draws. Current task deliberately allocates no fresh seed and draws nothing; until this field is sealed the protocol is NOT_READY.'),paired_unit='One fresh trial: shared book/language/index and base key object across candidate/references. Candidate vs K0 is different own-text, not same-text causal comparison. Never pool historical or pilot rows.',endpoints=dict(old='CM5F: unchanged759 old joint AND six nonfloor gates AND largest<=5 AND n5>=12',merged='CMm5: unchanged770 MF AND same six nonfloor gates AND largest<=5',diagnostics='Common no-floor B, B5 and B5F old/new four-way tables, full book/language distributions, failures, raw closure lower-bound statuses, exact merged cycles; no fitted score/classifier'),nulls=dict(channel='Unchanged stages759.null_packet independently for each of the three parents: 2048 feasible common-label transpositions then histogram-conditioned residual shuffle, protected detector positions, fixed opening+1, parent body histograms and no doubles. Not iid noise or resegmentation.',count='One saved/null packet for every fresh parent on every trial; no base-conditioned replacement sampling. Record parent/null S2 2x2 and both unconditional and own-base conditional rates.',qualification='Zero null base support makes the conditional rate UNDEFINED. No global specificity or cipher odds inferred.'),incremental_graph_information=dict(status='UNIDENTIFIED',reason='Family retention tests do not test information conditional on the entire merged repeat graph. Algebraic resegmentation is not a lawful ciphertext null.',needed_design='Before a separate graph-information claim, supply and validate an outcome-independent lawful graph-matched channel or exact conditional law with positivity and unchanged source/key priors. No such channel is supplied by the saved rows; do not manufacture one by shuffling labels.'),laws=laws,controls=dict(pilot='Before fresh allocation: task790 finite/multiplicity/cap69 controls plus first16 balanced end-to-end fresh pilot trial packets (retired independent namespace); strict key/source/null identity, native/independent scanners, predicates, serialized joins, real first-match renderer/validator; source/codec controlled independently.',failures='Any unresolved control fault kills before power or retention. Missing files/children are not zeros. One serial worker, library threads1; own-child collector and 90wall/<1CPU startup watchdog.',replay='Every final source/null/physical decode checked; all corners plus first64 noncorners/cell independently scanned; complete input-count-first empty canonical replay and input preservation.'),inference=dict(global_alpha='.01 Bonferroni across 6 null endpoint tests and 4 family endpoint tests',null_alpha='1/1200 each (total .005); minimum16 discordances; strict parent-above-own-null tail',family_alpha='1/800 each (total .005); minimum64 discordances; strict candidate-above-reference tail',familywise_choices='No posthoc choice: both references and both endpoints are separate claims. Alternative alpha=1/100 single,1/200 two,1/400 four are power diagnostics only.',first_match=['FAILED_CONTROL','INPUT_INCOMPLETE','SOURCE_LAW_FAILURE','NULL_REACHES','NULL_EVENT_INSUFFICIENT','NULL_UNRESOLVED','RETENTION_EVENT_INSUFFICIENT','BOTH_CARDS_RETAIN_MORE_UNDER_FROZEN_PRIORS','OLD_ENDPOINT_ONLY','MERGED_ENDPOINT_ONLY','RETENTION_UNRESOLVED'],null_first='Retention positives impossible until all6 null comparisons pass and minimum events are met. Under dependent endpoints/comparisons, joint final power is bounded below by max(0,1-sum(1-marginal_power)) and above by the minimum marginal; no independence product asserted.'),sample=dict(nominal_N=4096,minimum_family_discordances=64,minimum_null_discordances=16,power_target=.8,later_cap_seconds=14400,delivery_reserve=1500,pilot_setup_reserve=1500,validation_reserve=900),card_changes=False,scoreboard_applied=False,discovery='RESTING_THROUGH793')
def main():
 clock('protocol_before');cfg=make_protocol();save('PROSPECTIVE_PROTOCOL.json',cfg)
 # Forecast from the exposed 787 one-worker service times, no new throughput run.
 cc=[read(P787/f'MAIN_COUNTS_PART{i}.json')for i in range(2)];parts=collections.Counter()
 for c in cc:parts.update(c['components'])
 pertrial=dict(source=parts['sources']/4096,basekeys=parts['keys']/4096,three_originals=3*parts['originals']/(7*4096),three_nulls=3*parts['nulls']/(3*1024))
 nominal=sum(pertrial.values());conservative=2*nominal;available=14400-1500-1500-900;nmax=int(available/conservative)
 out=dict(method='Exact integer paired-binomial boundaries and rational conditional tails, finite Bin(N,q) mixture; scipy pmf rounding allowance2e-12 and explicit D>512 residual; no Monte Carlo',service_seconds_per_trial=pertrial,nominal_seconds_per_trial=nominal,conservative_seconds_per_trial=conservative,one_worker_available_seconds=available,max_N_conservative=nmax,nominal_N4096_forecast_seconds=4096*conservative,per_endpoint=[],required80={},familywise_diagnostics=[],null_first=[])
 for q in [.001,.005,.01,.02]:
  out['required80'][str(q)]=required(q)
  for n in [4096,nmax]:
   for sh in ['2:1','1:1']:out['per_endpoint'].append(power(n,q,sh))
  for den in [100,200,400,800]:out['familywise_diagnostics'].append(power(nmax,q,'2:1',den))
  for sh in ['1:0','2:1','1:1']:out['null_first'].append(power(nmax,q,sh,1200,16))
 # Marginals from saved discordances are descriptive planning inputs, not guarantees.
 main=read(G/'census/CENSUS_ALL.json');saved=[]
 for ref in ['K0_F1L','K0_FSL']:
  p=main['paired']['787/I_ARC:'+ref+'/all']['endpoints']
  for ep in ['CM5F','CMm5']:
   d=p[ep]['discordances'];q=d/p[ep]['n'];saved.append(dict(reference=ref,endpoint=ep,saved_discordances=d,saved_n=p[ep]['n'],saved_rate=q,power_at_2to1=power(nmax,q),interpretation='Retrospective rate only; 2:1 share remains hypothetical'))
 out['saved_rate_forecast']=saved;out['joint_power_bounds_example_at_1percent']=dict(lower=max(0,1-4*(1-power(nmax,.01)['power_lower'])),upper=power(nmax,.01)['power_upper'],null_gate='Upper bound before6 null-first requirements; joint can be lower')
 out['status']='NOT_READY';out['needed_design_change']='At least the old endpoint lacks80% power at2:1 within conservative4h. Freeze a scientifically justified larger budget/sample or a different predeclared estimand with adequate event support; obtain a lawful graph-conditioned null before claiming incremental graph information. Do not select a looser card, threshold or score from these rows.'
 save('POWER.json',out);clock('protocol_checkpoint',status='NOT_READY',max_N=nmax)
if __name__=='__main__':main()
