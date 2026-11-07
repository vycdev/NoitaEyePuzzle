"""Exact occupancy counts for the bank-free relaxation; COUNT1147 unchanged."""
from pb1160_common import *
def logratio(a,b):return math.log10(a)-math.log10(b) if a else None

def support_numerator(n,A,q,e):
    # e disjoint forced-unequal pairs use the unchanged random_packet +1 repair.
    # For fixed S, both pair values land in S in r(r-1)+adj_cycle(S) ways.
    total=0
    for r in range(1,A+1):
        tr=0
        if e==0:tr=math.comb(n,r)*r**q
        else:
            for components in range(1,min(r,n-r)+1):
                count=n*math.comb(r-1,components-1)*math.comb(n-r-1,components-1)//components
                adj=r-components;tr+=count*(r*(r-1)+adj)**e*r**(q-2*e)
        total += (-1)**(A-r)*math.comb(n-r-1,A-r)*tr
    assert total>0
    return total

def degrees(H):
    offsets=[sum(L[:b]) for b in range(9)];parent=list(range(sum(L)))
    def root(a):
        while a!=parent[a]:a=parent[a]
        return a
    def join(a,b):parent[root(b)]=root(a)
    for b in range(1,9):
        same=max(fork(i,b) for i in range(b));ref=next(i for i in range(b) if fork(i,b)==same)
        for t in range(same):join(offsets[b]+t,offsets[ref]+t)
    for t,x in enumerate(MASK):
        if x:join(offsets[1]+t,t)
    obs=list(range(H));q=len({root(a) for a in obs});e=sum(not x and offsets[1]+t<H for t,x in enumerate(MASK));return q,e

def main():
    for n in [5,7,11]:
        for e in [0,1,2]:
            got=0
            for word in itertools.product(range(n),repeat=4):
                v=list(word)
                for j in range(e):
                    if v[2*j]==v[2*j+1]:v[2*j+1]=(v[2*j]+1)%n
                got+=len(set(v))<=2
            assert got==support_numerator(n,2,4,e),(n,e,got)
    count=read(ROOT/'results/pbank_1147_20261106/COUNT1147.json');rows=[]
    defs(ROOT/'scripts/m96_1141_countgate.py',{'summary','expectation','admission_report'},globals())
    bm=read(ROOT/'results/pbank_1147_20261106/BANKMODEL1147.json');adapter=[]
    for v in bm['rows']:
        if v['rung'] not in ['R1','R2']:continue
        a=expectation(v['N'],27,49);b=expectation(v['alias_classes'],27,1027);adapter.append(dict(host=v['host'],rung=v['rung'],E49=a,Eclasses1027=b,admitted=a['log10']>=0 and b['log10']<=-6))
    write(R/'COUNT_ADAPTER1160.json',dict(rows=adapter,source=pin(ROOT/'scripts/m96_1141_countgate.py'),unchanged_functions=['summary','expectation','admission_report'],new_horizon_measurements=0,old_measurements_retained=pin(ROOT/'results/pbank_1147_20261106/COUNT1147.json')))
    for d in [dict(id='P_ECHO',bank_recipe=20),dict(id='P_PAIR',bank_recipe=26)]:
        from pb1160_model import bank
        S=set(bank(d['bank_recipe']));adj=sum((x+1)%83 in S for x in S)
        for m in [49,1027]:
            for law in ['iid','opening_conditioned']:
                q,e=(m,0) if law=='iid' else degrees(m);den=83**q;num=support_numerator(83,27,q,e)
                r1num=(27*26+adj)**e*27**(q-2*e)
                rows.append(dict(host=d['id'],cells=m,law=law,independent_uniform_draws=q,disjoint_unequal_pairs=e,log10_R2_support_probability=logratio(num,den),log10_R2_expected_dial_survivors=49*math.log10(83)+logratio(num,den),log10_R2_expected_translation_classes=48*math.log10(83)+logratio(num,den),log10_R1_known_set_probability=logratio(r1num,den),log10_R1_expected_dial_survivors=49*math.log10(83)+logratio(r1num,den),R1_known_site_cycle_adjacencies=adj))
    write(R/'BANKFREE_COUNT1160.json',dict(rows=rows,COUNT1147=pin(ROOT/'results/pbank_1147_20261106/COUNT1147.json'),COUNT1147_values=dict(R1=dict(log10_E49=98.173807,log10_Eclasses1027=-378.810806),R2=dict(log10_E49=119.881060,log10_Eclasses1027=-359.022631)),qualification='Exact expected dial survivors for the bank-free SUPPORT RELAXATION under a fixed phase schedule, not expected full named-rank-clock solutions. For latent plaintext, the schedule still depends on the rank-to-site naming. No full-model exclusion or power follows from these occupancies. Fixed-history equal-letter/injectivity test instead has probability (83)_r/83^m; R1 (27)_r/83^m for r distinct prescribed ranks. The unchanged COUNT1147 includes bank naming and full legal per-key source choices; these counts are intentionally distinct objects.',proof='IID occupancy DP / inclusion-exclusion. Conditioned law is unchanged pb1147 random_packet: fork and true-mask equalities collapse draws to q, and8 disjoint false-mask pairs replace Y=X by X+1. Sum over r-subsets by cycle component count n/k C(r-1,k-1) C(n-r-1,k-1), then inclusion-exclusion over support<=27. All equalities lie before49, so they use the same opening phase and no body chart; post49 raw inversions are bijections of fresh independent glyphs.'))
if __name__=='__main__':main()
