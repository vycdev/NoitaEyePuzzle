"""Stage-1 arithmetic audit only. No physical encoder or prose plants run."""
from common504 import *
from fractions import Fraction as F
import itertools
import numpy as np
from machines504 import IDS,key,validate
from predict504 import curve,operators

def rational_toy(N):
    # A purpose-written 3-symbol finite action fixture, independent of menu
    # scaling. Distinct reader sites and actual permutations; no plant encoding.
    shifts=(1,2,N-1)
    U=[[(i+s)%N for i in range(N)] for s in shifts]
    U[1][0],U[1][3]=U[1][3],U[1][0]
    k=dict(N=N,A=3,read=[0,2,4],actions=U)
    pi=[F(1,6),F(1,3),F(1,2)];neq=1-sum(p*p for p in pi)
    def step(H,different):
        result=[[F(0) for _ in range(N)] for _ in range(N)]
        for a in range(3):
            for b in range(3):
                if different and a==b:continue
                if not different and a!=b:continue
                weight=pi[a]*pi[b]/neq if different else pi[a]
                for i in range(N):
                    for j in range(N):result[i][j]+=weight*H[U[a][i]][U[b][j]]
        return result
    def reward(H,different):
        out=F(0)
        for a in range(3):
            for b in range(3):
                if (a!=b)!=different:continue
                weight=pi[a]*pi[b]/neq if different else pi[a]
                out+=weight*H[k['read'][a]][k['read'][b]]
        return out
    ks=[(1,F(1,4)),(3,F(1,2)),(9,F(1,4))]
    total=[F(0)]*8
    for K,w in ks:
        H=[[F(int(i==j)) for j in range(N)] for i in range(N)]
        for t in range(9):
            if t:total[t-1]+=w*reward(H,t<K)
            H=step(H,t<K)
    hist=[0]*129;hist[1]=1;hist[3]=2;hist[9]=1
    actual=curve(k,np.array([float(p) for p in pi]),hist,T=8)
    error=max(abs(float(x)-y) for x,y in zip(total,actual))
    assert error<1e-12
    # This also explicitly catches the tempting, incorrect use of pi instead
    # of pi^2 in the diagonal subtraction in the unequal operator.
    C,B,_=operators(k,np.array([float(p) for p in pi]));H=np.eye(N)
    M=np.zeros((N,N))
    for a,u in enumerate(U):M[np.arange(N),u]+=float(pi[a])
    wrong=(M@H@M.T-C(H))/(1-sum(float(p*p) for p in pi))
    correct=np.array(step([[F(int(i==j)) for j in range(N)] for i in range(N)],True),float)
    operator_error=float(np.max(np.abs(B(H)-correct)))
    assert operator_error<1e-12 and np.max(np.abs(wrong-correct))>.1
    return dict(N=N,exact_lag=[str(x) for x in total],max_error=error,
                unequal_operator_error=operator_error,wrong_weight_mutant_rejected=True)

def independent_per_K(k,pi,hist,T=8):
    # Independent organization: enumerate each K=1..T and a K>T tail, rather
    # than mixing stopped/continuing masses in the production recurrence.
    C,B,reward=operators(k,pi)
    p=np.asarray(hist,float);p/=p.sum()
    ans=np.zeros(T)
    for K in range(1,T+2):
        weight=p[K] if K<=T else float(p[T+1:].sum())
        H=np.eye(k['N'])
        for t in range(T+1):
            if t:ans[t-1]+=weight*reward(H,t<K)
            H=(B if t<K else C)(H)
    return ans

def main():
    clock('stage1_arithmetic_audit_start',3600)
    toys=[rational_toy(N) for N in (7,8,9)]
    laws=read('SOURCE_LAWS.json')['books'];pred=read('PREDICTIONS.json');errors=[]
    for name in IDS:
        row=next(r for r in pred['rows'] if r['id']==name)
        for b,stored in zip(laws,row['books']):
            assert b['book']==stored['book']
            k=key(name,len(b['alphabet']));pi=np.array(b['counts'],float)/b['total']
            expected=independent_per_K(k,pi,b['K_histogram'])
            errors.append(float(np.max(np.abs(expected-np.array(stored['lag'][:8])))))
            assert errors[-1]<1e-12
            v=validate(k);assert v['injective'] and not v['universal_doubles']
    assert max(errors)<1e-12
    # Pure algebraic conveyor: fixed reader0 traverses a length4 moved zone
    # under the common 8-cycle. This is a proof witness, not the unrun Stage2
    # physical positive control and not a natural-source pilot.
    N=8;U0=np.roll(np.arange(N),-1);T=np.array([1,2,3,0,4,5,6,7]);U1=U0[T]
    delta=np.argsort(U0)[U1];path=[]
    for ell in range(1,9):
        path.append(int(delta[0]==0));delta=np.argsort(U0)[delta[U0]]
    assert path==[0,0,0,0,1,1,1,1]
    readers=[0,4]
    assert all(u[readers[b]]!=readers[a] for a,u in enumerate([U0,U1]) for b in range(2))
    # Geometry is supplied/public, not read from an Eye body.
    lengths=(98,102,117,101,136,123,118,119,113)
    prefix=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
    pairs=list(zip(itertools.combinations(range(9),2),prefix))
    assert len(pairs)==36 and sum(lengths)==1027
    assert all(min(lengths[i],lengths[j])-d-1>=64 for (i,j),d in pairs)
    assert len([1 for (i,j),d in pairs if i not in (0,1) and j not in (0,1)])==21
    assert not pred['kept'] and all(not x['qualifies'] for x in pred['rows'])
    audit=dict(status='PASS',scope='Stage1 prediction arithmetic and proof witness only; binding selection stop forbids Stage2 physical controls, pilot, and main.',
               rational_fixtures=toys,fullsize_per_K_comparisons=len(errors),fullsize_max_error=max(errors),
               mathematical_conveyor=dict(N=8,readers=readers,U0=U0.tolist(),U1=U1.tolist(),fork=[0,1],common_suffix_symbol=0,lag=path,early=0,late=1,S2_cost='At least144 if all36 pairs followed this ideal path. Not a natural-source candidate.'),
               geometry=dict(pairs=36,opportunities_per4lag_bin=144,drop_bodies_pairs=21,drop_bodies_opportunities=84,no_censor_through64=True),
               no_physical_encoder_run=True,no_prose_groups_generated=True)
    save('ARITHMETIC_AUDIT.json',audit)
    save('STAGE_STATUS.json',dict(stage1='COMPLETE: RISING_UNREACHABLE_IN_MENU',stage2='NOT_RUN_RULE_STOP',stage3='NOT_RUN_RULE_STOP',stage4='NOT_RUN_RULE_STOP',
         binding_rule='Stage1 failure: if no arm qualifies, write RISING_UNREACHABLE_IN_MENU and skip to Outputs.',
         rule_source='Owner/orchestrator task504, Stage1(c).',external_blocker=None,unfinished_authorized_stages=False))
    save('VERDICT.json',dict(verdict='RISING_UNREACHABLE_IN_MENU',arms_screened=12,deck_arms=8,register_arms=4,qualifiers=0,
         modest_positive_slopes=sum(x['late']>x['early'] for x in pred['rows']),
         best_ratio=max(pred['rows'],key=lambda x:x['ratio'])['id'],
         weights={'Heavy':1,'Letter-dependent':-1},weight_scope='Task-predeclared finite-menu bookkeeping only; no shared ledger modified, no universal mechanism exclusion or source necessity proved.',
         observed_occupancy=None,observed_S2=None,joint_floors=None,corner_rates=None,
         readable_unknown_text=False,actual_input_fit=False,recovery_gate_credit=0))
    clock('stage1_arithmetic_audit_checkpoint',3600)
    print(json.dumps(dict(status='PASS',max_error=max(errors),comparisons=len(errors))))

if __name__=='__main__':main()
