#!/Users/vycdev/eyeloop/venv/bin/python
"""Exact marginal bound and serialized-cohort reducer rehearsal; not physical data."""
import json, math, random
from scipy.stats import binom
N=256; ALPHA=.025
# Integer tails prevent roundoff disagreement at a critical value.
TAIL={(d,w):sum(math.comb(d,i) for i in range(w,d+1))/2**d for d in range(N+1) for w in range(d+1)}
def reduce(serialized):
    rows=json.loads(serialized)
    if len(rows)!=N or any(len(row)!=3 for row in rows): raise ValueError('bad cohort')
    tests=[]
    for j in (1,2):
        win=sum(a and not row[j] for row in rows for a in [row[0]])
        loss=sum(not a and row[j] for row in rows for a in [row[0]])
        tests.append({'win':win,'loss':loss,'p':TAIL[win+loss,win]})
    return {'tests':tests,'verdict':'REBUILD_CONTRAST_REPLICATES' if all(t['p']<=ALPHA for t in tests) else 'CONTRAST_NOT_ESTABLISHED'}
def exact(r,q):
    wp=r*(1-q); lp=(1-r)*q; dp=wp+lp
    return sum(binom.pmf(d,N,dp)*sum(binom.pmf(w,d,wp/dp) for w in range(d+1) if TAIL[d,w]<=ALPHA) for d in range(N+1))
def draw(rng, rates):
    return [[int(rng.random()<p) for p in rates] for _ in range(N)]
rng=random.Random(645000000)
power=[exact(.15,.04),exact(.15,.02)]
result={'n':N,'alpha_each':ALPHA,'marginal_exact_power':power,'union_bound_whole_power':max(0,sum(power)-1),'plant_rates':[.15,.04,.02],'reducer_cohorts':10000}
passed=0; outcomes=[0,0,0,0]; joint_counts=[0,0,0]
for _ in range(10000):
    rows=draw(rng,[.15,.04,.02])
    # Conditional joint construction J contains C and has target marginal rates.
    joints=[[int(c or rng.random()<(j-p)/(1-p)) for c,j,p in zip(row,[.55,.47,.65],[.15,.04,.02])] for row in rows]
    assert all(not c or j for row,jrow in zip(rows,joints) for c,j in zip(row,jrow))
    for jrow in joints:
        for i,v in enumerate(jrow): joint_counts[i]+=v
    out=reduce(json.dumps(rows,separators=(',',':')))
    passed+=out['verdict']=='REBUILD_CONTRAST_REPLICATES'
    t=out['tests'][0]; outcomes[(t['win']>0)+2*(t['loss']>0)]+=1
result.update({'simulated_whole_passes':passed,'joint_counts':joint_counts,'joint_total_per_arm':10000*N,'discordance_presence_categories':outcomes})
null_pass=0
for _ in range(10000):
    # Independent but identically distributed arms gives exchangeable nondegenerate pairs.
    out=reduce(json.dumps(draw(rng,[.1,.1,.1]),separators=(',',':')))
    null_pass+=out['verdict']=='REBUILD_CONTRAST_REPLICATES'
result['symmetric_null']={'cohorts':10000,'whole_passes':null_pass,'law':'independent Bernoulli(.1) each arm','interpretation':'diagnostic only; no Monte Carlo cutoff'}
assert reduce(json.dumps([[0,0,0]]*N))['tests'][0]['p']==1
assert result['union_bound_whole_power']>=.8
print(json.dumps(result,indent=2))
