from cg1027_common import *
rows=[]
for i in range(2):
 p=historical(H981/f'inputs/tiny{i}.in');p['cap']=30
 a,sa=solve(f'uniform_branch{i}_original',p,engine='original')
 b,sb=solve(f'uniform_branch{i}_reference',p,engine='reference',trace=True)
 c,sc=solve(f'uniform_branch{i}_port',p,arm=0,model=False,trace=True)
 assert keyset(a)==keyset(b)==keyset(c)
 for k in ['nodes','branches','words','prefix_rejected','hits']:assert sa[k]==sb[k]==sc[k]
 assert sb['stream_hash']==sc['stream_hash']and sc['nodes']>1
 rows.append(dict(case=i,original=sa,reference=sb,port=sc))
write(R/'UNIFORM_BRANCH_STREAM1027.json',dict(status='PASS',reason='Whole-text historical calls only have one node; supplement with nontrivial historical complete branching calls without solver changes',rows=rows))
