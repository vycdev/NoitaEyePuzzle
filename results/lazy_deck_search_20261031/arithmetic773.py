print('773_ARITHMETIC_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
# Independent branching approximation: random mixing at every read. Correlated
# persistent bank orbits violate this approximation, as the random row proves.
rows=[]
for tag in [749200000,749200100,749300000]:
 pk=packet(tag);p=pk['params'];n=p['n'];a=p['a'];seen=set();generators=[];width=1.;nodes=1.
 for label in flatten(pk['ciphertext']):
  if label in seen:generators.append(('old',a/n));width*=a/n
  else:generators.append(('new',(n-len(seen))/n));width*=a*(n-len(seen))/n;seen.add(label)
  nodes+=width
 survival=[]
 for depth in range(1,len(generators)+1):
  s=1.
  for kind,q in reversed(generators[:depth]):s=q*s if kind=='old' else -math.expm1(a*math.log1p(-q*s)) if q*s<1 else 1.
  survival.append(s)
 rows.append(dict(tag=tag,n=n,a=a,independent_mixing_expected_DL=sum(survival),independent_mixing_expected_nodes=nodes,independent_mixing_full_probability=survival[-1],branches_on_unbound='Binomial(A,(N-b)/N)',survival_on_bound='Bernoulli(A/N)',q_depth=survival))
# Full-size public framing, synthetic label first-occurrence abstraction only.
n=83;a=27;L=1027;labels=[i%n for i in range(L)];seen=set();gens=[];width=1.;nodes=1.
for label in labels:
 if label in seen:gens.append(('old',a/n));width*=a/n
 else:gens.append(('new',(n-len(seen))/n));width*=a*(n-len(seen))/n;seen.add(label)
 nodes+=width
survival=[]
for depth in range(1,L+1):
 s=1.
 for kind,q in reversed(gens[:depth]):s=q*s if kind=='old' else -math.expm1(a*math.log1p(-q*s)) if q*s<1 else 1.
 survival.append(s)
rows.append(dict(n=n,a=a,framing='one cycle through all83 labels then repeat, not an Eye read or actual packet forecast',independent_mixing_expected_DL=sum(survival),independent_mixing_expected_nodes=nodes,independent_mixing_full_probability=survival[-1]))
save('BRANCHING_ARITHMETIC.json',dict(before_search=True,rows=rows,warning='Explicit annealed independence approximation, not an expected-value theorem for static actions. Actual packets reuse actions and labels across bodies; even qualitative tail rates can differ by many orders of magnitude. The true expectation is E[maximum legal prefix over global injections], not (A/N)^L. Native Monte Carlo gives conditional empirical expectations.',stage3_rate='For a packet, p_class is native random independent legal abstract-key class count / draws, measured with same node cap and finished source check. Forecast hits in240CPU seconds = 240*evaluation_rate*p_class; probability at least1=1-(1-p_class)^(240*rate). A0-hit estimate is not a zero population probability.'))
print([(r.get('tag',83),r['independent_mixing_expected_DL'],r['independent_mixing_expected_nodes']) for r in rows],flush=True)
