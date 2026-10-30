from common725 import *
import math
clock('stage1_theory_before')
pair=[[0]*9 for _ in range(9)];z=iter(PREFIX)
for i in range(9):
    for j in range(i+1,9):pair[i][j]=pair[j][i]=next(z)
E=sum(LENGTHS[i]-max([pair[i][j] for j in range(i)],default=0) for i in range(9))
K=40*6806*(2**39+1)
bound=math.log2(K)+math.log2(41/83)+(E-1)*math.log2(41/82)
# Deliberately pessimistic fresh bit per tick, with maximum bank size.
r=2*41/83
forecast=40*6806*sum(r**k for k in range(E))
save(D/'THEORY.json',{'catalogue':IDS,'legal_alphabets':list(range(1,42)),'three_anchor_count_scope':[3,41],'nominal_tuple_upper_bound_all_sizes':K,'log2_tuple_upper_bound':math.log2(K),'opening_tree_edges':E,'uniform_tree_null_log2_expected_keys_upper_bound':bound,'independent_bodies_log2_bound':math.log2(K)+9*math.log2(41/83)+(1027-9)*math.log2(41/82),'heuristic_branching_factor':r,'forecast_nodes':forecast,'bound_scope':'uniform no-double labels on a fixed reset-prefix tree only; not a theorem for structured K0 or protected-block nulls','structural_zeros':[]})
clock('stage1_theory_checkpoint')
