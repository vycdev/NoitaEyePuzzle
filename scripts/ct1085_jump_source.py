from ct1085_jump import *
from ct1085_measure import base_source

def source_join(m,q,seed,corpus):
 ns=dict(globals());D=steps(m);ns['table']=lambda _:tuple(tuple((s+d)%83 for d in D)for s in range(83));ns['opening_ok']=lambda ct:all(lcp(ct[i],ct[j])==k for i,j,k in TREE);ns['plaintext']=lambda sd,cp:base_source(sd,cp)[0]
 defs(ROOT/'scripts/m86_1084_source.py',{'source_join'},ns)
 pt,prov=ns['source_join'](m,q,seed,corpus);(_, _),copies=base_source(seed,corpus)
 return pt,dict(**prov,copies=copies)
