"""Independent exact bounds for the fully optimized collision relaxation."""
from common import *
from relaxation import PREFIX,slope
from validate import recount
from fractions import Fraction as F
from itertools import combinations

def partitions(n):
    def visit(x):
        if len(x)==n:
            yield tuple(x);return
        for c in range(max(x)+2):yield from visit(x+[c])
    yield from visit([0])

def main():
    clock('Stage2 partition independent audit before')
    raw=json.loads((GEN/'partition_bound.json').read_text())
    S=raw['words'];v=recount(S)
    assert v['bins'][:3]==[0,0,0] and v['bins'][3]==v['S2']==raw['optimal_late_count_at_F1']
    assert not v['doubles']
    tree=[]
    for i,j in combinations(range(9),2):
        tree.append(next(t for t,(a,b) in enumerate(zip(S[i],S[j])) if a!=b))
    assert tuple(tree)==PREFIX
    assert F(*v['b_fraction'])>=F('110.904') and F(*v['C6_fraction'])>=F('32.509')
    # Independent Python exhaustive partition enumeration on each distinct
    # clock-constraint pattern, not all136 repeated copies. The d/lag masks
    # depend only on t, while inactive censoring after98 carries zero reward.
    pairs=list(combinations(range(9),2));allp=list(partitions(9))
    assert len(allp)==21147
    masks={}
    for t in range(57):
        mask=tuple(-1 if t<d else 0 if t<=d+16 else 1 if t<=d+32 else 2 for d in PREFIX)
        masks.setdefault(mask,[]).append(t)
    maxima=[]
    for mask,ts in masks.items():
        optimum=-1
        for p in allp:
            reward=0;valid=True
            for (i,j),state in zip(pairs,mask):
                eq=p[i]==p[j]
                if (state==-1 and not eq) or (state==0 and eq):valid=False;break
                reward+=state==1 and eq
            if valid:optimum=max(optimum,reward)
        assert all(raw['per_clock_maximum'][t]==optimum for t in ts)
        maxima.append(dict(clocks=ts,maximum=optimum))
    L=v['S2']
    dump('PARTITION_BOUND.json',dict(status='CERTIFIED_RELAXATION_OPTIMUM',
        maximum_F_late_fraction=[1,1],maximum_late_count_at_F1=L,
        secondary_slope=slope([0,0,0,L]),scalars=v,
        b=float(F(*v['b_fraction'])),C6=float(F(*v['C6_fraction'])),
        labels=len(set(x for s in S for x in s)),
        partitions_per_clock=21147,cpp_partitions_tested=raw['partitions_tested'],
        independent_distinct_clock_masks=len(masks),independent_mask_maxima=maxima,
        primal='actual83-label output words, exact framing, parity palettes give zero doubles, both scalar floors pass',
        dual='F<=1; at F1 all early equalities are forbidden; complete9-site partition census bounds each clock separately; sum gives Lmax',
        secondary_proof='at F1 only bin4 is positive, so its smoothed weighted log-rate slope is strictly increasing in L',
        limitation='fixed letter-action realizability dropped; no certified full-class S0 maximum or ESCAPE follows'))
    dump('generated/partition_optimal_words.json',S)
    clock('Stage2 exact partition certificate checkpoint PASS')

if __name__=='__main__':main()
