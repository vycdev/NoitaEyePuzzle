from common419 import *
from scipy.stats import spearmanr
import numpy as np
start=clock('posthoc descriptive begin')
ss=rows(GEN/'main_scores.jsonl');out={}
for a in sorted({s['id'] for s in ss}):
 r=[s for s in ss if s['id']==a];b=[s['b'] for s in r];bc=[s['bc'] for s in r];pairs=[(x,y) for x,y in zip(b,bc) if x is not None and y is not None]
 cor=spearmanr(*zip(*pairs)).statistic if len(pairs)>1 else None
 out[a]=dict(b_median=statistics.median(b) if all(x is not None for x in b) else None,bc_median=statistics.median(bc) if all(x is not None for x in bc) else None,b_bc_spearman=clean(float(cor)) if cor is not None else None,lag_window_medians=[statistics.median(q['counts'][j] for q in r) for j in range(5)],lag_window_pooled=[sum(q['counts'][j] for q in r) for j in range(5)],identical_fork_actions=sum(q.get('fork_identical_actions',0) for q in r),fork_pairs=sum(q.get('fork_pairs',0) for q in r))
save('DESCRIPTIVE.json',dict(scope='posthoc descriptive only',cells=out,mechanical_key_space={str(a):dict(count=6806*2**(a-3),bits=math.log2(6806)+(a-3)) for a in [27,30]},generic_label_permutation_bits=math.lgamma(84)/math.log(2),seconds=clock('posthoc descriptive complete')-start))
