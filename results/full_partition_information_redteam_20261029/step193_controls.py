import itertools as it, collections as co, json, math
from pathlib import Path
import step193_census as c
D=Path(__file__).parent
ks,ss,J,pri,paths=c.enumerate_all(4); keyset=set(ks); k=ks[0]; src=ss[0]
g=(1,0,2,3); gi=tuple(g.index(i) for i in range(4))
def conjug(p): return tuple(g[p[gi[i]]] for i in range(4))
s,r,t0,t1,u,v=k
kg=(conjug(s),tuple(g[i] for i in r),conjug(t0),conjug(t1),conjug(u),conjug(v)); assert kg in keyset
x=c.path(k,src); y=c.path(kg,src); assert y==tuple(g[i] for i in x) and c.canon(x)==c.canon(y) and x!=y
# Under identity D0, coordinate-conjugate hypotheses have distinct named outputs and equal Q.
perm=(2,3,1,0); assert c.canon(tuple(perm[i] for i in x))==c.canon(x)
kswap=(s,(r[1],r[0]),t1,t0,v,u); assert kswap in keyset
assert c.path(k,src)==c.path(kswap,tuple(1-i for i in src))
dups=[e for e,n in pri.items() if n>1]; assert dups
wrong=sum(1 for _ in pri)*64; assert wrong!=sum(J.values())
a=(0,1,0,1,0,2,3,2); b=(0,1,2,1,0,2,3,2); assert c.mask(a)==c.mask(b) and c.canon(a)!=c.canon(b)
# Rational posterior mass and independently formed joint entropy identity.
obs=co.Counter(); po=co.Counter(); pp=co.Counter()
for (e,p,q),n in J.items(): obs[q]+=n; po[p,q]+=n; pp[p]+=n
N=sum(J.values()); hpost=sum(-n/N*math.log2(n/obs[q]) for (p,q),n in po.items()); hidentity=c.ent(po)-c.ent(obs); assert abs(hpost-hidentity)<1e-10
bayes=sum(max(n for (p,qq),n in po.items() if qq==q) for q in obs)
assert 0<bayes<=N
out={'coordinate_gauge_and_global_label_permutation':'pass','global_plaintext_relabel':'pass','legal_nonuniform_counterexample':{'key1':k,'key2':kg,'source':src,'identity_deck_outputs':[x,y],'Q':c.canon(x),'named_information_bits':1,'partition_information_bits':0},'duplicate_E_count':len(dups),'incorrect_deduplicated_mass':wrong,'correct_mass':N,'dropped_cross_clock_fixture':'pass','posterior_sum':sum(po.values()),'bayes_numerator':bayes,'entropy_identity_error':abs(hpost-hidentity)}
(D/'CONTROLS.json').write_text(json.dumps(out,indent=2)+'\n')
