from common import *
from features import *
import itertools
def main():
 clock('Stage1 before feature seal')
 try:os.nice(10);priority='nice+10'
 except OSError as e:priority='sandbox denied nice+10; inherited priority: '+str(e)
 # Literal mechanical fixtures are not sampled population packets.
 S=[[((t*t+7*t+11*i)%83) for t in range(n)] for i,n in enumerate([98,102,117,101,136,123,118,119,113])]
 H=detect(S);v,c=features(S,H=H);permuted=[[int((17*x+9)%83) for x in s] for s in S];w,d=features(permuted)
 assert v==w and c==d
 from card_reference import scalar_count,lag_count,marginals
 canon=scalar_count(S,H);lags=lag_count(S);m=marginals(lags['counts'],lags['bin_opportunities'])
 for k in ['b','bc','flatness','T_b','T_bc','EW_b']:assert abs(v['C.'+k]-(canon[k] or 0))<1e-9,(k,v['C.'+k],canon[k])
 for k,x in zip(['F_early','F_late','log_rate_slope','R_early_over_R_flat'],m):
  if x is not None and np.isfinite(x):assert abs(v['C.'+k]-x)<1e-9,(k,x,v['C.'+k])
 save('PRECHECK.json',dict(priority=priority,label_bijection_invariance=True,canonical_six_scalars=True,canonical_four_marginals=True,feature_count=len(v),block_counts={k:len(x) for k,x in BLOCKS.items()},new_population_draws=0))
 # Load public books and factory code without sampling any packet.
 with (G/'inputs.log').open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),'inputs',str(O/'INPUTS.json')],env=env(),stdout=f,stderr=f,check=True)
 theory='''# Step320 frozen ciphertext feature bank

The unit is one nine-message packet, c1 framing (drop c0 only), lengths
98,102,117,101,136,123,118,119,113 and the unchanged271 opening tree.
Open masks are24,24,24,5,9,5,20,20,20. One global bijection of83 labels
leaves every feature invariant. No feature uses plaintext, keys, arm or book.
All blocks and hyperparameter grids are frozen before population sampling.

## P: pair return strings
For each unordered pair let d be its first unequal clock and r[k] the equality
at d+1+k, through the entire overlap. Thus neither the opening nor the forced
first inequality is a response. Lagbin rates use right-closed boundaries
1,2,3,4,5,6,7,8,16,24,32,48,64,96,infinity, in clocks after divergence.
For lags1..16 autocorr is (n11+.5)/(n10+n11+1) minus
(n01+.5)/(n00+n01+1). Equal-run lengths have bins1,2,3,4,5,6,7,8,12,inf;
successive-hit gaps have bins1,2,3,4,8,16,32,inf. Histograms divide by
their number of observations. Also retain maximum equal-run length, rates
in each pair's first/second half (first takes the extra clock), and cross-EW
versus same-side rates, pooled by opportunity. Persistent state disagreement
can preserve clusters across many clocks; finite-memory state can erase or
recreate them. This is conditional on the frozen natural-text/source prior.

## T: three-message joint returns and the expected link
For decks D_i viewed as maps site->label define Delta_ij=D_i^{-1} D_j.
Exactly Delta_12 Delta_23=Delta_13. After a common pull update U,
Delta'_ij=U^{-1} Delta_ij U, so the three differences remain linked.
At aligned, unguarded readers a shared emission requires a fixed point
of the relevant transported difference. Reader permutations and previous-face
exclusion must be composed into the effective emission maps; their pairwise
differences still compose, but their temporal evolution need not be the
common conjugation law. LF histories or FIFO readers therefore can change
the temporal patterns. Equality transitivity itself holds in EVERY arm;
it is not an exclusive persistent-deck test. No marginal support-size formula
or independence of the three pair strings is assumed.
Use triples(0,1,2),(6,7,8); begin one clock after the first non-all-equal clock,
end at their common overlap. Five partitions are ABC,AAB,ABA,ABB,AAA.
Features: each triple's five frequencies, five pooled frequencies,25 pooled
row-normalized transition frequencies, same-partition rates at lags1..8,
and five first/second-half pooled frequencies. If a triple loses a message
in an omission analysis it contributes zero observations; no replacement.

## S: single-message recurrence and contexts
Within each post-opening suffix retain consecutive same-label recurrence
gaps in bins1,2,3,4,8,16,32,inf; equal-label rates at lags1..16; mean and
population SD of distinct-label/window-size for sliding windows4,8,16,32;
bigram/trigram duplicate excess divided by number of windows, and absolute
unordered equal-window pair counts. Label-count histograms pool all83 labels
per message in bins0,1,2,3,4,5,6,>=7. Mean within-message Shannon entropy
(nats) and collision probability complete the recurrence part.
For every repeated literal3-symbol context with a following symbol retain
FOUR SEPARATE quantities: unordered occurrence-pair opportunities, pairs
with equal next labels, consistency=equal/opportunities, and opportunity>0.
Zero opportunities gives consistency0 AND indicator0. It never gives a
positive consistency witness. Recurrence and occupancy can reflect finite
memory or action mixing without assuming any specific plaintext language.

## C: card block, kept separate
Reuse312 E8 (returns at lags1..8 / lags1..32) and S2 (lags1..32 return
count), postdivergence as above. Six canonical scalars: flatness=chi-square83
on all bodies; b=chi-square83 after fixed opening masks; bc additionally masks
both sides of every canonical maximal isomorph; T_b/T_bc=chi-square6806 on
adjacent ordered unequal-label pairs with both positions unmasked;
EW_b=Spearman midrank correlation of pooled East/West postopening label counts.
Canonical isomorph detection is the published172/312 sliding bijection scan:
remove each body's longest prefix shared with an earlier body; unordered
pairs, all offsets, two-sided maximal windows length>=24, length-distinct>=3,
literal equalities<=length/4. No fitted map/key is used for decoding.
The155 marginals are EXACT bins(1..4,5..8,9..16,17..32): F_early=c0/sum(c),
F_late=c3/sum(c), opportunity-weighted slope of log((c+.5)/opportunity) at
2.5,6.5,12.5,24.5; R_early_over_R_flat=(rate0/rate1:3)/(rate3/rate1:2).
An undefined/infinite ratio is0 with a separate defined indicator.
Also include six lags1..32 equal-run histogram bins1,2,3,4,8,inf, max run,
and312 AC6,SHORT_RUN,GAP_CV2,HAZARD_3_MINUS_1,EW_CONTRAST,AC4_EXCESS,PATTERN3.
The card captures already exposed aggregate distinctions and may overwhelm
subtle temporal differences; it is excluded from the out-of-card classifier.

## Denominators, omissions, and inference
Every other empty rate/histogram/undefined correlation is0. P autocorrelation
uses the fixed half-count smoothing above. Missing C ratio has its indicator.
No imputation is learned from test data. The exact ordered feature list below
is part of this definition. Omission analyses retain original message indices,
openings and full-packet isomorph cuts; passages touching the omitted message
are removed. The full trained classifiers are reused descriptively; typicality
uses synthetic references with the SAME omission. No omitted-eye refitting.

Balanced groups, not arms/messages, are CV and bootstrap units. Logistic
regression is the primary control instrument and primary inferential classifier;
rank-kNN is a companion, not a source of post-test winner selection. Pilot
gates use primary all-block logistic AUC>=.90 for K0/FA16 and <=.60 for
K0/independent-K0. Both classifiers and both feature sets are reported.
Failing either primary control stops before main or any eye read.
Penalty grid .01,.1,1,10,100, sum logistic loss +lambda*||w||^2/2;
unpenalized intercept. Standardize only on each training fold. Inner4-fold
group CV minimizes log loss. Rank-kNN uses per-feature training empirical
midrank percentiles, squared Euclidean distance, stable order ties, k=3,7,15,31,
and probability=(positive neighbours+.5)/(k+1). InnerCV minimizes log loss.
Outer4-fold groups are stratified by language; every arm stays with its group.
Main reports primary logistic for all blocks, out-of-card and each single
block removed, with companion kNN for full and out-of-card. No AUC reversal.
95% intervals resample matched groups within language,2000 fixed replicates;
these are marginal intervals over the frozen nine-book/source/key mixture.
Persistent-pair verdicts use PRIMARY out-of-card estimates and intervals.
All pair directions are frozen by arm order; the second arm is positive.
This finite classifier bank cannot bound ANY possible discriminator or
establish information-theoretic indistinguishability.
'''
 theory+='\n## Ordered feature list\n\n'+'\n'.join('- '+n for n in NAMES_FEATURES)+'\n'
 (O/'THEORY.md').write_text(theory)
 save('FEATURE_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),new_population_draws_before_seal=0,features=NAMES_FEATURES,blocks=BLOCKS,files=[pin(O/f) for f in ['features.py','legacy_counters.py','THEORY.md','worker.cjs','learn.py','ACCESS.json']],input_manifest=pin(O/'INPUTS.json')))
 clock('Stage1 feature bank sealed checkpoint')
if __name__=='__main__':main()
