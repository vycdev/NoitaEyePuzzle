import json
import numpy as np
import census263 as C
C.clock('before supplementary controls')
# A packet-level opportunity schedule represented as 36 independent pair strings;
# no claim that these pairs arise from nine mutually consistent messages.
witness={}
for name,target in [('hump',[3,12,23,46,5]),('flat',[4,4,8,16,32]),('monotone',[20,16,24,32,32])]:
 pairs=[[[0]*67,[0,1]+[1]*65] for _ in range(36)]
 for (lo,hi),want in zip(C.B,target):
  slots=[(i,k) for i in range(36) for k in range(lo+1,hi+1)]
  for i,k in slots[:want]:pairs[i][1][1+k]=0
 c=[0]*64;o=[0]*64
 for a,b in pairs:
  x,y=C.direct([a,b]);assert (x,y)==C.stream([a,b]);c=[i+j for i,j in zip(c,x)];o=[i+j for i,j in zip(o,y)]
 assert C.bins(o)==[144,144,288,576,1152] and C.bins(c)==target
 witness[name]=dict(pairs=pairs,counts=target,opportunities=C.bins(o),hump=C.decision(target,C.bins(o))[1])
assert witness['hump']['hump'] and not witness['flat']['hump'] and not witness['monotone']['hump']
C.dump(C.G/'EQUALITY_WITNESSES.json',witness)
# Independent flat-vs-flat diagnostic; no change to frozen criterion.
rng=np.random.default_rng(263000001);O=np.array([144,144,288,576,1152]);out={}
for n in [128,256]:
 def draw():
  x=rng.binomial(O,.04,size=(2048,n,5));e=x[:,:,0];m=x[:,:,1:4].sum(axis=2);t=x[:,:,4];return ((e*1008<m*144)&(t*144<e*1152)&(t*1008<m*1152)).mean(axis=1)
 a=draw();b=draw();out[str(n)]=dict(mean_difference=float((a-b).mean()),fraction_separation_ge_0_5=float(((a-b)>=.5).mean()),identical_self_difference_max=0.0)
C.dump(C.P/'SUPPLEMENT.json',dict(witnesses=C.sha(C.G/'EQUALITY_WITNESSES.json'),flat_self_null=out,post_freeze=True));C.clock('supplementary controls checkpoint')
