"""Independent balanced-loss replay of all calibration grid counts."""
from sj1042_common import *
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
def expand(x,f):
    v=x.tolist()
    if f=='long_only':return v[:8]
    if f=='long_lexical':return v
    return v+[v[i]*v[j] for i in range(8) for j in range(i,8)]
def main():
    clock('closeout_grid_replay_begin');out=G/'grid_replay_scores.jsonl';configs=[]
    with out.open('w') as stream:
        for A in [27,30]:
            freeze=read(R/f'FREEZE_A{A}_1042.json');original=read(R/f'PILOT_A{A}_1042.json')
            ref=list(map(json.loads,(G/f'reference_A{A}_features.jsonl').open()));pilot=list(map(json.loads,(G/f'pilot_A{A}_features.jsonl').open()));use=[r for r in ref if r['kind']!='S7']
            y=np.array([r['kind']=='P' for r in use]);normal=freeze['rule']['contrast']
            for config in original['grid']:
                family=config['family'];lam=config['L2']
                def vector(r):
                    c=normal[str(r['length'])];z=(np.array(r['features'])-c['mean'])/c['scale'];return expand(z,family)+[1.]
                X=np.array([vector(r) for r in use]);XP=X[y];XN=X[~y]
                def objective(b):
                    vp=XP@b;vn=XN@b
                    loss=.5*np.mean(np.logaddexp(0,-vp))+.5*np.mean(np.logaddexp(0,vn))+.5*lam*(b[:-1]@b[:-1])
                    grad=.5*(XP.T@(expit(vp)-1))/len(XP)+.5*(XN.T@expit(vn))/len(XN);grad[:-1]+=lam*b[:-1]
                    return float(loss),grad
                opt=minimize(objective,np.zeros(X.shape[1]),jac=True,method='L-BFGS-B',options={'maxiter':1000,'gtol':1e-9,'ftol':1e-12});assert opt.success
                def value(r):return float(np.array(vector(r))@opt.x)
                limits={};ns={}
                for N in [110,300,1027]:
                    ps=sorted(value(r) for r in pilot if r['length']==N and r['kind']=='P');ns[N]=sorted(value(r) for r in ref if r['length']==N and r['kind'] in ['S4','S5'])
                    limits[N]=max(ps[2],math.nextafter(ns[N][-3],math.inf))
                for r in pilot:
                    v=value(r);rank=(1+sum(x>=v for x in ns[r['length']]))/65
                    accepted=v>=limits[r['length']] and rank<=3/65 and r['closed_tokens']>=8
                    stream.write(json.dumps(dict(A=A,family=family,L2=lam,id=r['id'],kind=r['kind'],length=r['length'],score=v,threshold=limits[r['length']],rank=rank,closed=r['closed_tokens'],accepted=bool(accepted)))+'\n')
                configs.append(dict(A=A,family=family,L2=lam,expected=config['pilot1027'],objective_difference=abs(float(opt.fun)-config['objective'])))
    seal=pin(out);write(R/'GRID_REPLAY_OUTPUT_SEAL1042.json',dict(scores=seal,configurations=len(configs),before_independent_counting=True))
    counts=collections.defaultdict(collections.Counter);n=0
    for r in map(json.loads,out.open()):
        accepted=r['score']>=r['threshold'] and r['rank']<=3/65 and r['closed']>=8;assert accepted==r['accepted'];n+=1
        if r['length']==1027:counts[(r['A'],r['family'],r['L2'])][r['kind']]+=accepted
    for c in configs:
        observed=dict(counts[(c['A'],c['family'],c['L2'])]);assert observed==c['expected'],(c,observed);c['recounted1027']=observed
    write(R/'GRID_REPLAY1042.json',dict(status='PASS',configurations=configs,decisions=n,scores=seal,
       independent_loss='Separate positive and negative mean logistic losses and gradients; no imported fit loss, no frozen artifact overwritten.',
       frozen_judges_changed=False,heldout_scores=0))
    clock('closeout_grid_replay_complete',decisions=n)
if __name__=='__main__':main()
