"""Stage2-only independent protected-array feasibility and diagnostic audits."""
import os
for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[key]='1'
import collections
import json
import math
import sys
import numpy as np
from scipy.stats import rankdata,norm
from repeat_map_redteam_rebuild_20261029 import OUT,checkpoint
from selection_matched_families_diagnostics_20261028 import diagnostic
GEN=OUT/'generated'
def target_audit():
    checkpoint('2_before_independent_target_audit')
    S=json.loads((GEN/'NULL_INPUT.json').read_text());design=json.loads((GEN/'NULL_STARTS.json').read_text())
    allowed=design['allowed'];opens=[24,24,24,5,9,5,20,20,20]
    windows=[(6,67,7,70,34),(7,33,8,32,33),(7,67,8,65,33),(1,28,2,33,28),(6,67,8,68,30)]
    blocks=[set() for _ in S]
    for i,a,j,b,L in windows:blocks[i].update(range(a,a+L));blocks[j].update(range(b,b+L))
    def physical(P):
        for i,s in enumerate(S):
            counts=collections.Counter(s);fixed={}
            for t,x in enumerate(s):
                if t<=opens[i] or t in blocks[i]:
                    y=x if t<=opens[i] else P[x];counts[y]-=1;fixed[t]=y
            if any(v<0 for v in counts.values()):return False
            if any(t+1 in fixed and y==fixed[t+1] for t,y in fixed.items()):return False
        return True
    rng=np.random.default_rng(202610290201+77117);n=legal=0
    for k in range(2048):
        P=design['starts'][k%8].copy()
        for _ in range(k%7):
            a,b=rng.choice(83,2,replace=False);P[a],P[b]=P[b],P[a]
        inferred=all(allowed[u][v] for u,v in enumerate(P));direct=physical(P)
        assert inferred==direct
        n+=1;legal+=direct
    result={'pass':True,'permutations_checked':n,'legal':legal,'illegal':n-legal,'independent_method':'fill protected positions physically, debit exact body multisets, reject equal adjacent protected values; compare to bipartite allowed-edge criterion; no sampler code imported',
            'stationary_target_argument':'Each transposition or directed source cycle has an equally likely inverse, including rejection self loops. Alternating cycles connect feasible perfect matchings. Uniform feasible P is stationary; residual multiset shuffling and no-double rejection is uniform conditional on P. Empirical mixing is a separate requirement, not proved by this audit.'}
    (OUT/'NULL_TARGET_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
    checkpoint('2_after_independent_target_audit');print(json.dumps(result))

def direct_diagnostic(x):
    n=x.shape[1]//2;s=np.concatenate((x[:,:n],x[:,-n:]))
    z=norm.ppf((rankdata(s).reshape(s.shape)-.375)/(s.size+.25))
    f=norm.ppf((rankdata(abs(s-np.median(s))).reshape(s.shape)-.375)/(s.size+.25))
    def rhat(a):
        if np.ptp(a)==0:return 1.
        m,n=a.shape;within=np.mean(np.var(a,axis=1,ddof=1));between=n*np.var(np.mean(a,axis=1),ddof=1)
        return math.sqrt((within*(n-1)/n+between/n)/within) if within else math.inf
    if np.ptp(z)==0:return {'Rhat':1.,'bulk_ESS':float(z.size)}
    m,n=z.shape;within=np.var(z,axis=1,ddof=1).mean();vplus=within*(n-1)/n+np.var(z.mean(axis=1),ddof=1)
    centered=z-z.mean(axis=1,keepdims=True)
    covariance=np.array([np.correlate(a,a,mode='full')[n-1:] for a in centered]).mean(axis=0)/n
    rho=1-(within-covariance)/vplus;rho[0]=1.;prev=math.inf;psum=0
    for t in range(0,n-1,2):
        pair=rho[t]+rho[t+1]
        if pair<0:break
        prev=min(prev,pair);psum+=prev
    return {'Rhat':max(rhat(z),rhat(f)),'bulk_ESS':min(z.size,z.size/max(1.,2*psum-1))}

def audit_diagnostics(phase):
    checkpoint('2_before_independent_'+phase+'_diagnostic_audit')
    c=json.loads((GEN/(phase+'_config.json')).read_text());rows=[json.loads(s) for s in (GEN/(phase+'_trace.jsonl')).read_text().splitlines()]
    checks={}
    for field in ['not_fully_linked_count','wholly_unlinked_count','total_self','changed_positions']:
        a=np.array([q[field] for q in rows]).reshape(c['chains'],c['draws']);direct=direct_diagnostic(a);fft=diagnostic(a)
        assert abs(direct['Rhat']-fft['Rhat'])<1e-10 and abs(direct['bulk_ESS']-fft['bulk_ESS'])<1e-5
        checks[field]=direct
    (OUT/('NULL_'+phase.upper()+'_DIAGNOSTIC_AUDIT.json')).write_text(json.dumps({'pass':True,'method':'direct time-domain autocorrelation, separate split rank/folded Rhat and monotone positive paired ESS calculation; compared against historical FFT calculation','metrics':checks},indent=2)+'\n')
    checkpoint('2_after_independent_'+phase+'_diagnostic_audit');print(json.dumps({'pass':True,'phase':phase,'metrics':checks}))
if __name__=='__main__':
    if sys.argv[1]=='target':target_audit()
    else:audit_diagnostics(sys.argv[1])
