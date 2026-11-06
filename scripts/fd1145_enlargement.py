"""Independent full-bijection digit-transposition legality proof controls."""
from fd1145_sources import *
def run():
 clock('stage3_named_enlargement_before');rows=[]
 for case,N in enumerate([2,3,4,2,3,4]):
  weights=[2,1,1,0];hist=collections.Counter();checks=0
  for c in itertools.product(range(4),repeat=N):
   freq=collections.Counter(c);bound=sum(x*y for x,y in zip(sorted([freq[g] for g in range(4)]),sorted(weights)));ex=False;best=-1
   for S in itertools.permutations(range(4)):
    inv={g:v for v,g in enumerate(S)};score=sum(weights[inv[g]] for g in c);best=max(best,score);ex|=score>=N;checks+=1
   assert best==bound and ex==(bound>=N);hist[ex]+=1
  rows.append(dict(case=case,N=N,all_ciphertexts=4**N,all_bijections=24,bijection_ciphertext_checks=checks,SAT=hist[True],UNSAT=hist[False],disagreements=0))
 ct=read(G/'outputs/joint_witness.json')['ciphertext'];o=named_solve(ct);assert o['status']=='SAT' and named_literal(o['key'],o['plaintext'])==ct
 p=G/'outputs/full_witness_DIGIT_TRANS_NAMED.json';write(p,o|dict(ciphertext=ct));write(R/'NAMED_DIGIT_TRANS1145.json',dict(status='PASS',parent_class='DIGIT_TRANS',concrete_member='DIGIT_TRANS_NAMED',key='All(3N)!digit permutations plus all83!glyph bijections; identity extension on83..124. No fitted alphabet recipe or seed menu.',criterion='max_sigma zero_digits(sigma^-1(ciphertext))>=N; maximum is dot(sorted histogram,sorted zero weights).',proof='Necessity: every A27 rank0..26 has at least one0 in base5. Sufficiency: reserve N zero digits for the high positions and pair all remaining2Ndigits to form N ranks0..24. A literal permutation maps them to the target. The rearrangement inequality exactly maximizes zeros over all83!glyph assignments.',reduced=rows,full_witness=pin(p),flatness_bound=dict(mean_zero_digits=62/83,variance_zero_digits=3626/6889,necessary_Pearson_for_any_naming=sum(L)*(1-62/83)**2/(3626/6889),scope='Cauchy-Schwarz necessary bound only; sorted-count criterion is exact and sharper. Both are frozen before Eye.'),all_text_aliases='Canonical fixed-sigma digit permutations have distinct total125-output functions: independently varying each source character distinguishes the high/middle/low digit functions and every position. Adding glyph namings cannot merge previously distinct functions, so at least(3N)!alias classes. Exact total alias count is not assumed.',Eye_reads=0))
 clock('stage3_named_enlargement_complete',instances=6);return rows
if __name__=='__main__':run()
