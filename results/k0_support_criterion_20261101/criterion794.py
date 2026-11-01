"""Exact characterization of eight-swap *proposal-language* support feasibility.

The finite seeded generator is a distinct question, explicitly left PARTIAL.
"""
print('794_CRITERION_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import json

CAP=100000
STEPS=8
CROSS_NUM=15673386
CROSS_DEN=1000000000

def parse(text):
    x=json.loads(text)
    required={'id','S','read','regionF','regionN','WF','WN','steps','cap'}
    if not isinstance(x,dict) or not required <= x.keys():
        raise ValueError('missing required frame field; missing is never zero')
    n=len(x['S'])
    for k in ('S','read','regionF','regionN','WF','WN'):
        a=x[k]
        if not isinstance(a,list) or any(type(t) is not int for t in a) or len(set(a))!=len(a):
            raise ValueError('not a distinct integer list: '+k)
        if any(t<0 or t>=n for t in a):raise ValueError('site outside frame')
    if sorted(x['S'])!=list(range(n)):raise ValueError('S is not a permutation')
    F,N=set(x['regionF']),set(x['regionN'])
    if F&N or F|N!=set(range(n)):raise ValueError('regions do not partition sites')
    if not set(x['read'])<=F:raise ValueError('TC109 read bank must lie in F')
    if not set(x['WF'])<=F or not set(x['WN'])<=N:raise ValueError('support leaks its region')
    if x['steps']!=STEPS or x['cap']!=CAP:raise ValueError('changed unchanged-law constants')
    return x

def legal_pairs(x):
    # Both branch probabilities are strictly positive; self swaps are filtered.
    W=x['WF']+x['WN']
    return [(p,q) for p in W for q in W if p!=q]

def replay(x,tape):
    if len(tape)!=STEPS:raise ValueError('not exactly eight steps')
    pairs=set(legal_pairs(x))
    T=list(range(len(x['S'])))
    for pair in tape:
        if len(pair)!=2 or tuple(pair) not in pairs:raise ValueError('pair has zero legal probability')
        p,q=pair
        T[p],T[q]=T[q],T[p]
    U=[x['S'][p] for p in T]
    return T,U

def decide(x):
    R=set(x['read']);W=x['WF']+x['WN'];WS=set(W)
    inv=[0]*len(x['S'])
    for p,v in enumerate(x['S']):inv[v]=p
    rows=[]
    for a,r in enumerate(x['read']):
        t=inv[r];tape=None;reason=None
        if len(W)<2:reason='EMPTY_PAIR_LANGUAGE'
        elif t not in R:tape=[W[:2]]*STEPS
        elif t not in WS:reason='FIXED_READ_PREIMAGE'
        elif not WS-R:reason='NO_SUPPORTED_ESCAPE_SITE'
        elif len(W)==2:reason='EIGHT_STEP_EVEN_PARITY'
        else:
            q=next(p for p in W if p not in R)
            z=next(p for p in W if p not in (t,q))
            tape=[[t,q],[t,z]]+[[t,q],[t,q]]*3
        row=dict(letter=a,target=r,preimage=t,possible=tape is not None,
                 certificate=reason,tape=tape)
        if tape is not None:
            T,U=replay(x,tape)
            assert all(U[p]!=r for p in R)
            row['escape_site']=T.index(t)
            row['action']=U
            row['inverse']=[U.index(p) for p in range(len(U))]
        rows.append(row)
    return dict(id=x['id'],n=len(x['S']),read_count=len(R),support_sizes=[len(x['WF']),len(x['WN'])],
        proposal_language_possible=all(v['possible'] for v in rows),letters=rows,
        total_generator_defined=len(x['WF'])>=2 and len(x['WN'])>=2,
        empty_read_vacuous=not R,
        seeded_generator_verdict='NOT_DECIDED',
        acceptance_probability='NOT_MEASURED',cap_success_probability='NOT_MEASURED',
        cap_is_impossibility_proof=False,existence_is_likelihood=False)

def minimum_language(x,order=None):
    R=set(x['read']);P={p for p in R if x['S'][p] in R}
    # This minimum requires the restricted generator to be defined on EVERY draw.
    # With positive within/cross choices, each side needs at least two sites.
    if len(x['regionF'])<2 or len(x['regionN'])<2:
        return dict(scope='total well-defined generator',possible=False)
    f=x['regionF'] if order is None else [p for p in order if p in set(x['regionF'])]
    n=x['regionN'] if order is None else [p for p in order if p in set(x['regionN'])]
    nf=max(2,len(P)) if order is None else max([2]+[f.index(p)+1 for p in P])
    WF=list(sorted(P)) if order is None else f[:nf]
    if order is None:
        WF+=nextfill(f,set(WF),nf-len(WF))
    y=dict(x,WF=WF,WN=n[:2])
    assert decide(y)['proposal_language_possible']
    return dict(scope='total well-defined generator; proposal-language existence only',
                possible=True,minimum_sizes=[nf,2],mandatory=sorted(P),WF=WF,WN=n[:2])

def nextfill(xs,used,n):
    return [p for p in xs if p not in used][:n]

def exact_finite_prng_spec():
    return dict(state_bits=32,per_attempt_draws=24,step_increment=0x6D2B79F5,
        cap=CAP,algorithm='Enumerate each permitted initial uint32 state; reproduce all 24 actual below() draws per attempt and the actual acceptance predicate. For cap success, advance the state after each rejected tape, up to 100000 attempts per letter, carrying the post-acceptance state to the next letter. Count accepted initial states; zero is a checkable exhaustive certificate only after every state is covered.',
        status='SPECIFIED_NOT_EXECUTED',iid_formula_is_actual_probability=False)
