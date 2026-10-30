"""Certified ambient-affine maximum for the independent uniform-pair K law."""
from common511 import *
from fractions import Fraction as F
import numpy as np
from laws511 import rational, metrics
def main():
    clock('stage2_uniform_global_bound_before')
    books=json.loads((D/'BOOKS.json').read_text());langs=[];natural=[];proof=[]
    for lang,A in (('en',27),('fi',30)):
        bs=[b for b in books if b['language']==lang]
        h=[sum(F(b['histogram'][i],b['eligible_fork_pairs']) for b in bs)/len(bs) for i in range(129)]
        curve=[sum(h[1:l+1]) for l in range(1,33)];S=sum(curve)
        T=sum(l*sum(h[l+1:]) for l in range(1,33));kappa=F(A-2,2*(A-1))
        coefficient=T/(A-1)-(1-F(1,A))*kappa*S
        assert coefficient<0
        proof.append(dict(language=lang,A=A,baseline_sum_occupancy=rational(S),divergent_union_bound=rational(T/(A-1)),loss_coefficient=rational(coefficient),nonconstant_update_S2_upper_bound=rational(36*(S+F(2,A)*coefficient)),attaining_key=dict(read=list(range(A)),updates=[[1,A]]*A,initial=[1,0],no_double='B=[0,A-1], h(B)=[A,2A-1], disjoint since2A<=83',update_generated_group='C83')))
        langs.append(curve);nc=[]
        for b in bs:
            text=np.fromfile(ROOT/b['encoded_pin']['path'],dtype=np.uint8);ps=np.memmap(GEN/f"book{b['book']}_pairs.bin",dtype='<u4',mode='r',shape=(b['eligible_fork_pairs'],2));count=[]
            for t in range(1,33):count.append(int(np.count_nonzero(text[ps[:,0]+t]==text[ps[:,1]+t])))
            nc.append([F(v,b['eligible_fork_pairs']) for v in count])
        natural.append([sum(v[t] for v in nc)/len(nc) for t in range(32)])
    curve=[(a+b)/2 for a,b in zip(*langs)];nat=[(a+b)/2 for a,b in zip(*natural)]
    save('UNIFORM_GLOBAL_MAXIMUM.json',dict(status='PROVED',groups=['C83','D83','C83:C41','AGL(1,83)'],maximum=metrics(curve),natural_all_collision_companion=metrics(nat),proof_constants=proof,scope='Exact maximum over the stated ambient-G model, independently uniform unequal pairs before an independently drawn pinned natural K, and independently uniform common letters afterK. This is NOT the maximum for actual correlated natural pair paths. Requiring updates to generate exactly each noncyclicG excludes the attaining all-collision key; the strict upper bounds are then bounds, not attained maxima.',rise_ratio_scope='The ratio of the S2-maximizing key is computed exactly; this does not claim to maximize the rise ratio over other keys.'))
    clock('stage2_uniform_global_bound_checkpoint')
if __name__=='__main__':main()
