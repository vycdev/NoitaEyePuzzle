"""Gated Stage4 control constructor; never imported before Eye release."""
from em1173_inputs import *
ct=read(sys.argv[1])['ciphertext'];L[:]=list(map(len,ct))
# Match the observed framing and public opening equalities, without key fitting.
TREE[:]=[(i,j,lcp(ct[i],ct[j])) for i,j in itertools.combinations(range(len(ct)),2)]
MASK[:]=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]
kind=sys.argv[3];seed=int(sys.argv[4]);obj=parent_null(ct,seed) if kind=='parent' else dict(status='PASS',ciphertext=random_packet(seed,True));write(sys.argv[2],obj)
