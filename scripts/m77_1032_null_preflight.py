from m77_1032_source import *
clock('stage2_null_before');rows=[];faults=[]
for model in MODELS:
 for i in [0,2]:
  ans=read(G/f'answers/control_{model}_{i}.json');parent=ans['ct'];child,cert=make_null(parent,1032070000+10*MODELS.index(model)+i)
  assert cert['status']=='CERTIFIED'and all(cert['checks'].values());rows.append(dict(model=model,case=i,certificate=cert))
  # Each tested corruption provably changes an invariant, selected by exhaustive
  # one-coordinate/letter checks on the actual exposed parent.
  changes={}
  for kind in ['fork','copy','mask']:
   found=None
   for j in range(2):
    for p in range(L[j]):
     for v in range(83):
      if v==child[j][p]:continue
      bad=[r[:]for r in child];bad[j][p]=v
      hit=(kind=='fork'and any(lcp(parent[u],parent[w])!=lcp(bad[u],bad[w])for u,w in itertools.combinations(range(9),2)))or(kind=='copy'and any(pattern(child[u][s:s+n])!=pattern(bad[u][s:s+n])for u,s,w,t,n in COPIES))or(kind=='mask'and [parent[0][t]==parent[1][t]for t in range(98)]!=[bad[0][t]==bad[1][t]for t in range(98)])
      if hit:found=dict(body=j,position=p,old=child[j][p],new=v);break
     if found:break
    if found:break
   assert found,('insensitive null fault',model,kind);changes[kind]=found
  faults.append(dict(model=model,case=i,caught=changes))
write(R/'NULL_FULL18_PREFLIGHT1032.json',dict(status='PASS',actual_constructions=rows,answer_changing_invariant_faults=faults,law='Same1025 supplement to959: full parent E1/W1 mask, all36forks, per-body histograms, detected blocks/borders and no doubles. Required published full mask is a separate positive-parent eligibility check.'))
clock('stage2_null_complete',actual_nulls=len(rows),invariant_faults=12)
