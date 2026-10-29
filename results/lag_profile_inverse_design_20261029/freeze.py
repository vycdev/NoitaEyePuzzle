"""Freeze target envelopes and finite grid BEFORE evaluating any model point."""
from common import *
from scipy.stats import chi2

def interval(count,opportunity):
    return [float(chi2.ppf(.025,2*count)/(2*opportunity)) if count else 0.,
            float(chi2.ppf(.975,2*(count+1))/(2*opportunity))]

def main():
    clock('before_stage1_parameterization')
    assert read('REPRODUCTION.json')['status']=='PASS'
    control_path=ROOT/'results/tc_late_onset_20261029/CONFIRM.json'
    if not control_path.exists():
        control_path=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/CONFIRM.json')
    control=json.loads(control_path.read_text())['cells']['TB3']
    edges=[(0,4),(4,8),(8,16),(16,32),(32,64)]
    control_counts=[sum(control['lag_counts'][a:b]) for a,b in edges]
    opportunities=[144,144,288,576,1152]
    counts=[4,11,17,34,17]
    n=control['n'];assert n==256
    # An identity adapter is intentionally NOT used to force the control to pass.
    target=dict(counts=counts,opportunities=opportunities,
                intervals=[interval(c,o) for c,o in zip(counts,opportunities)],S2=[50,84])
    mu=sum(control_counts[:4])/n
    pooled=dict(counts=control_counts,opportunities=[n*x for x in opportunities],
                rates=[c/(n*o) for c,o in zip(control_counts,opportunities)],
                intervals=[interval(c,n*o) for c,o in zip(control_counts,opportunities)],
                S2=[50*mu/66,84*mu/66],mean_S2=mu)
    frozen=dict(step=158,start_utc=START.isoformat(),seed_namespace=158000000,
        status='FROZEN_BEFORE_SEARCH',bins=[[a+1,b] for a,b in edges],
        target=target,control=pooled,control_pin=pin(control_path),
        opportunity_matrix=[[1]*64 for _ in range(36)],
        family=dict(N=83,F=41,N_other=42,
          equation='M=alpha I+(z-alpha) B+(1-z) J; z=1-epsilon; B=diag(J41,J42); J=J83',
          reward='p(t)=g+(f-g) z**(t-1)+(1-r-f) alpha**(t-1)',
          f='1-kF/41',g='1-(kF+kN)/83',w='any normalized reader weights supported in F; r=w(initial moved sites)',
          v1='fixed-point indicators of an initial even relative permutation with kF/kN moved sites',
          additional_parameters={'kN':'initial damage outside F determines the global late floor',
                                 'alpha':'within-class nonconstant mode controls exponential refractory relaxation'},
          coverage='Ideal annealed TC: z=1; global uniform mixing: alpha=z=0. These are first-moment action relaxations, not the rejected fixed-key historical prior.',
          mechanism='For 0<=alpha<=z<=1, M is a convex mixture of identity, within-class uniform permutations and global uniform permutations. Negative alpha is admitted only when every entry stays nonnegative. All such M are doubly stochastic.',
          source_assumption='One initial fork, then iid shared continuation. Initial high r creates an early deficit; no unmodelled extra differing letters are inserted.',
          limitation='A fixed-letter action table, universal no-double conditioning, natural source memory and TC structure do not follow from this first moment. The mandatory TC+BE3 control is binding.'),
        grid=dict(kF=list(range(42)),kN=list(range(43)),
                  alpha=[-1/40,-1/41,-1/82]+[i/200 for i in range(201)],
                  z=sorted(set([i/200 for i in range(201)]+[1-.015673386])),
                  r='continuous [0,1], intersect every linear bin/S2 inequality analytically; r=0 if kF=0, r=1 if kF=41',
                  filter='alpha<=z; every matrix entry>=0; kF+kN=0 or >=3',
                  numerical_guard=1e-12),
        search=dict(no_random_draws=True,objective='minimum sum of squared differences to the five target rates, standardized by envelope width; feasible points only',
                    tie_break='kF,kN,alpha,z,r ascending',
                    certificate='Each grid (kF,kN,alpha,z) has exact affine dependence on r. Empty conservative interval intersections certify the finite grid, not parameters between grid points.',
                    control_gate='The same grid/envelope search must contain the known TC+BE3 model point. An empty control region or inability to embed its source/action law is UNRELIABLE and stops stage3. No refit after control failure.'),
        stage3=dict(pilot=[32,32],seed_best=158020000,seed_control=158030000,
                    test='two-sided Mann-Whitney asymptotic tie/continuity-corrected; Bonferroni over F_early and log-rate slope, min raw p<.005 so family p<.01',
                    screen=128,screen_seed=158040000,
                    gate='>=5/128 onset+shape hits, card v4 JOINT and structure; no confirmation',
                    prerequisite='nonempty analytic region, reliable mandatory control and an explicit causal deck encoder for the selected point'),
        safety=dict(synthetic_only=True,Eye_numbers='Only task-supplied scalars and already published bin counts/opportunities',
                    step156_access=False,quarantine_Q4_access=False,workers=1))
    assert not (OUT/'FROZEN.json').exists()
    save('FROZEN.json',frozen)
    save('FROZEN_PIN.json',pin(OUT/'FROZEN.json'))
    clock('stage1_checkpoint_frozen')

if __name__=='__main__':main()
