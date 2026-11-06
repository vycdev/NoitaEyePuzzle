"""Exact endpoint count for a declared eight-swap puzzle subfamily."""
from kc1152_count import api,screen
from kc1152_models import *
def ball(n,k=8):
    # Unsigned Stirling c(n,n-d): permutations with transposition distance d.
    row=[1]+[0]*k
    for size in range(1,n+1):
        old=row[:]
        for d in range(1,k+1):row[d]=old[d]+(size-1)*old[d-1]
    return sum(row[d] for d in range(0,k+1,2))
def allowed(n,a,k=8,inside=False):
    B=ball(n,k);F=ball(n-1,k);off=(B-F)//(n-1)
    assert off*(n-1)==B-F
    return (n-a)*off if inside else B-a*off
def distance(p):
    seen=set();cycles=0
    for i in range(len(p)):
        if i in seen:continue
        cycles+=1;x=i
        while x not in seen:seen.add(x);x=p[x]
    return len(p)-cycles
def validate():
    rows=[]
    for n in range(3,9):
        a=min(3,n-1);Rset=set(range(a));t=n-1
        endpoint=[p for p in itertools.permutations(range(n)) if distance(p)<=8 and distance(p)%2==0]
        legal=[p for p in endpoint if p.index(t) not in Rset]
        assert len(endpoint)==ball(n) and len(legal)==allowed(n,a)
        rows.append(dict(n=n,a=a,endpoints=len(endpoint),legal=len(legal)))
    return rows
def main():
    clock('K0_count_before');rows=validate();n,a=83,27;per=allowed(n,a)
    ap=api();report=ap['admission_report'](label='TC8_FRAME1_T0ID_FREE',mechanical_count=per**26,naming_count=math.factorial(83),alias_classes=per**26*math.factorial(83),reach=[27],first_death=lambda raw:None,samples=64,seed_base=1152210000,proof=dict(declaration='N83,A27,R={0,3,...,78}; S(p)=p+1mod83; pull_a=S composed T_a; T_0=id; independently for a1..26 choose every even permutation at transposition distance<=8 with T_a^-1(S^-1(r_a)) outsideR. Initial glyph naming is completely free. Exactly8nonself swaps allow precisely these even distance<=8endpoints by inverse-pair padding. This is an endpoint submodel of full-support TC/K0, not the historical finite-PRNG seed law or K0Q/K0P conditional sampler.',endpoints='B=sum c(83,83-d), d=0,2,4,6,8. F=same count fixing t, namely the82site ball. Every offdiagonal preimage has (B-F)/82 endpoints by conjugation symmetry. Since t=r_a-1 is outsideR, L=B-27*(B-F)/82.',aliases='All singleton named encryption maps: output of 0^t reveals every initial glyph position because pull0 is the83cycle. Output after a followed by 0^t reveals every entry of pull_a. Thus equal all-finite-source encryption maps force identical q and all26actions.',reach='Every fixed legal prefix emits exactly27distinct glyphs; iid expectation is exact by linearity, not independent key events.'))
    lg=report['mechanical_bits']+report['naming_bits'];upper=1027*math.log2(83/27)-math.log2(1e6);gap=lg-upper
    # A legal concrete witness: one3cycle with an allowed reader crossing for letter1, identity
    # for the other T's. Padding with inverse pairs gives exactly8swaps.
    S=list(range(1,83))+[0];acts=[tuple(S) for _ in range(27)];T=list(range(83))
    T[1],T[3],T[4]=3,4,1;acts[1]=tuple(S[T[p]] for p in range(83))
    assert all(acts[x][r]!=banks()[x] for x in range(27) for r in banks())
    sc=screen(acts);assert sc['noncommuting_copy_relabellings'] and sc['UNARY_SCREEN1100_F']
    report.update(classification='PAD_LIKE' if report['expected_random_alias_classes1027']['log10']>-6 else 'IDENTIFIABLE',ball_endpoints=ball(n),fixed_t_endpoints=ball(n-1),allowed_endpoints_per_letter=per,reduced_exact_endpoint_checks=rows,horizon_status='NOT_RUN; every generic None is unresolved, not a survival observation.',naming_bits_to_remove_for_window=math.ceil(gap),all_naming_bits=math.log2(math.factorial(83)),optimistic_independent_known_plaintext_cells=math.ceil(gap/math.log2(27)),opening_menu_scope='The shared24/20openings expose at most42distinct reset-trie positions (24+20-2), repeated across132body cells. Counting alone does not certify a crib-conditioned window; all required cells must be priced under the actual copied/opening-conditioned null law.',screens=sc,screen_witness=dict(T1_nontrivial_cycle=[1,3,4],all_other_T_identity=True))
    report['generic_api_uniform_survive49_unusable']=report.pop('uniform_survive49')
    write(R/'K0_ENDPOINT_COUNT1152.json',report)
    print(report['label'],report['classification'],lg,report['expected_random_survivors49']['log10'],report['expected_random_alias_classes1027']['log10'],report['optimistic_independent_known_plaintext_cells'],flush=True)
    clock('K0_count_checkpoint')
if __name__=='__main__':main()
