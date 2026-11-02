from common891 import *
import numpy as np
from scipy.stats import binom
clock('budget_before')
y=read(ROOT/'results/threaded_ancestry_20261102/YIELD.json');ar=read(ROOT/'results/threaded_ancestry_20261102/ARITHMETIC.json')
targets=[4,11,17,34,17];slots=[144,144,288,576,1152];rng=np.random.default_rng(891010)
out={}
for m,tab in y['pooled_table'].items():
 rows=[];sims=[]
 for b,(target,N) in enumerate(zip(targets,slots)):
  ps=sum(t['k'] for t in tab[b][:4])/sum(t['n'] for t in tab[b][:4]);pd=sum(t['k'] for t in tab[b][4:])/sum(t['n'] for t in tab[b][4:])
  def median(n):
   pm=np.convolve(binom.pmf(np.arange(n+1),n,pd),binom.pmf(np.arange(N-n+1),N-n,ps));return int(np.searchsorted(np.cumsum(pm),.5))
  ns=[n for n in range(N+1) if median(n)>=target];n=ns[0] if ns else None
  draws=rng.binomial(n,pd,20000)+rng.binomial(N-n,ps,20000) if n is not None else np.zeros(20000)
  sims.append(draws)
  real=np.array(y['counts'][m+'__REAL'])[b,4:,1].sum()/128
  rows.append(dict(bin=b+1,slots=N,target=target,shallow_rate=ps,deep_rate=pd,depth4plus_needed=n,exact_median=median(n),central80=np.quantile(draws,[.1,.9]).tolist(),REAL_depth4plus=float(real),continuous=(target-N*ps)/(pd-ps)))
 out[m]=dict(bins=rows,S2_depth4plus=sum(r['depth4plus_needed'] for r in rows[:4]),S2_central80=np.quantile(sum(sims[:4]),[.1,.5,.9]).tolist(),REAL_depth4plus=[r['REAL_depth4plus'] for r in rows])
selected=['TA_C1_SCATTER_W32_q5','TA_C1_TEMPLATE_W32_q5','TA_G3L_SCATTER_W32_q5','TA_G3L_TEMPLATE_W32_q5']
write(D/'BUDGET.json',dict(machines=out,previous_laws={k:dict(depth4plus=ar[k]['letters_depth4plus'],forecast=ar[k]['forecast'])for k in selected},table= 'results/threaded_ancestry_20261102/YIELD.json',table_sha=sha(ROOT/'results/threaded_ancestry_20261102/YIELD.json'),simulations=20000))
lines=['# Depth budget, frozen-table arithmetic','', 'Units are pair-position coincidences in the 36 body pairs at fork+lag, counting a slot once when its backward aligned plaintext equality depth is >=4. Bins are 1–4, 5–8, 9–16, 17–32, 33–64. These are not distinct letters, words, runs or independent packet observations. Eye comparators supplied in the task: S2=66 and raw bins [4,11,17,34,17].','', 'For each bin, pool depths0–3 and depths4–5+ separately using only 885’s frozen numerator/denominator table. Choose the smallest integer deep-slot count whose exact convolution median reaches the target. The deep4/5+ mixture is fixed by that table, not fitted here. Remaining slots receive its shallow rate. No data or rate is fitted to the eyes.','', 'The 20,000 simulations give a central80% conditional Bernoulli packet band. The table cannot identify within-packet dependence: this is a model-based packet band, not an empirical or calibrated predictive interval. Rates and required budgets are conditional on 885’s REAL/SUM_F source and key laws. A source with a different depth4/5+ mix or state history can differ.','', '|Machine|deep slots required per bin|conditional bin80% bands|S2 deep slots / simulated80% band|REAL mean deep slots|','|---|---|---|---|---|']
for m,z in out.items():lines.append(f"|{m}|{[r['depth4plus_needed'] for r in z['bins']]}|{[r['central80'] for r in z['bins']]}|{z['S2_depth4plus']} / {z['S2_central80']}|{[round(v,2) for v in z['REAL_depth4plus']]}|")
lines+=['','|885 law|mean deep slots per bin|I_ARC S2 forecast|K_N1 S2 forecast|','|---|---|---:|---:|']
for k in selected:lines.append(f"|{k}|{[round(x,2) for x in ar[k]['letters_depth4plus']]}|{ar[k]['forecast']['I_ARC']['S2']:.2f}|{ar[k]['forecast']['K_N1']['S2']:.2f}|")
lines+=['','The first four required bin medians sum to66; their jointly simulated S2 median can differ by rounding. No claim that every source needs exactly these counts: the conditional table is an accounting forecast. In particular, its shallow baseline can already exceed a late-bin target. All choices here use exposed Eye summary facts.']
(D/'BUDGET.md').write_text('\n'.join(lines)+'\n')
checkpoint('budget_complete',machines=out)
