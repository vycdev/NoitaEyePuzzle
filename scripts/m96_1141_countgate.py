"""COUNTGATE1141 reusable constant-reach admission, with empirical horizons.

Import admission_report for any deterministic puzzle design. The adapter must
certify N, its mechanical/naming split, alias classes, and exact reachable-set
cardinality. A state count or a PRNG seed's nominal bit length is not evidence.
The expectation test never asserts independent survival between different keys.
"""
from m96_1141_common import *
def summary(values):
    settled=sorted(v for v in values if v is not None)
    return dict(n=len(values),settled=len(settled),right_censored=len(values)-len(settled),minimum=min(settled) if settled else None,mean=sum(settled)/len(settled) if settled else None,maximum=max(settled) if settled else None,band95=[settled[round((len(settled)-1)*p)] for p in [.025,.975]] if settled else None,histogram=dict(sorted(collections.Counter(settled).items())))
def expectation(N,r,k,n=83):
    lg=math.log10(N)+k*math.log10(r/n)
    return dict(log10=lg,value=10**lg if -320<lg<300 else None,expression=f'{N}*({r}/{n})^{k}')
def admission_report(*,label,mechanical_count,naming_count,alias_classes,reach,first_death,proof,fixed_cells=None,n=83,samples=64,seed_base=1141200000,horizon=1027):
    assert isinstance(mechanical_count,int) and isinstance(naming_count,int) and isinstance(alias_classes,int)
    N=mechanical_count*naming_count;assert 0<alias_classes<=N
    assert samples>=64 and len(set(reach))==1,'Nonconstant reach needs a conditional-product adapter, not an average r.'
    r=reach[0];assert 0<r<=n
    e49=expectation(N,r,49,n);e1027=expectation(alias_classes,r,1027,n)
    rows=[];fixed_cells=fixed_cells or {}
    for i in range(samples):
        seed=seed_base+i;rr=random.Random(seed);raw=[rr.randrange(n) for _ in range(horizon)]
        cond=raw.copy()
        for t,g in fixed_cells.items():cond[int(t)]=g
        rows.append(dict(seed=seed,unconditioned=first_death(raw),conditioned=first_death(cond)))
    admitted=e49['log10']>=0 and e1027['log10']<=-6
    return dict(label=label,N=N,mechanical_count=mechanical_count,naming_count=naming_count,mechanical_bits=math.log2(mechanical_count),naming_bits=math.log2(naming_count),alias_classes=alias_classes,aliases_per_class=N//alias_classes if N%alias_classes==0 else None,exact_reach=r,reach_audit=sorted(set(reach)),expected_random_survivors49=e49,expected_random_alias_classes1027=e1027,admitted=admitted,rule='E[paid keys after49]>=1 AND E[alias classes after1027]<=1e-6; measured horizons remain mandatory diagnostics, not an independence approximation.',proof=proof,conditional_fixed_cells=fixed_cells,conditioning='No fixed numeric glyph cells if empty; same seed replay is then intentionally identical. Labelling-invariant admission does not fix numeric glyphs.',random_unconditioned=summary([v['unconditioned'] for v in rows]),random_conditioned=summary([v['conditioned'] for v in rows]),uniform_survive49=sum(v['unconditioned'] is None or v['unconditioned']>49 for v in rows),horizons=rows,maximum_horizon=horizon)
def design_report(d,seed_base=1141200000):
    from m96_1141_models import bank,chart,phase,first_death
    B=bank(d['bank_recipe']);P=d['period'];reaches=[]
    # Translation and each public chart are bijections: all83dial settings,
    # all9bodycharts and allPphases are covered by this factorized audit.
    for b in range(9):
        C=chart(b)
        for k in range(83):reaches.append(len({C[(a+k)%83] for a in B}))
    used={phase(d,b,t) for b,l in enumerate(L) for t in range(l)};assert used==set(range(P))
    return admission_report(label=d['id'],mechanical_count=83**P,naming_count=1,alias_classes=83**P,reach=reaches,first_death=lambda x:first_death(d,x),seed_base=seed_base,proof=dict(paid='P independent83position initial dials; every dial is observed in the full-size framing. No fitted global affine naming.',reach='Exactly27distinct public-bank sites translated by a dial and passed through a bijective body chart.',aliases='Singleton all-text classes: changing dialj changes the ciphertext of source rank0 at any visit toj, irrespective of all other dials. Everyj is reached. Fixed named source order and numeric glyph labels.',expectation='For each fixed key and every legal prefix, the next uniform independent glyph is accepted with probability27/83. Linearity of expectation givesN*(27/83)^k even with correlated key events.',phases_observed=sorted(used)))
def main():
    from m96_1141_models import DESIGNS
    clock('stage1_countgate_before')
    reports=[design_report(d) for d in DESIGNS]
    write(R/'COUNTGATE_DESIGNS1141.json',dict(reports=reports,synthetic_only=True))
    print([(r['label'],r['uniform_survive49'],r['random_unconditioned']['mean']) for r in reports],flush=True)
if __name__=='__main__':main()
