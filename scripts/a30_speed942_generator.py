"""Owned frozen framing; no cohort generation at import, no command entrypoint."""
from a30_speed942_native import *
from a30_speed942_reference import expand
from a30_speed942_physical import rebuild_key
from a30_speed942_builder import Counter,partition,project,source,covered,mapmetrics

def framed(A,rule,seed,e,counter):
 k=sample(A,seed+1);expanded=expand(params(k,rule));assert all(e.expanded(k,rule)[x]==expanded[x]for x in ['deck','read','S','actions'])
 for attempt in range(500):
  pt=project(source(A,seed+2+attempt),3);ct=counter.encode(pt,expanded);hits=counter.count(ct);metrics=mapmetrics(hits)
  assert all(partition(ct[h['i']][h['start']:h['end']],ct[h['j']][h['other_start']:h['other_end']])for h in form()['passages'])
  if all(covered(hits,h)for h in form()['passages'])and metrics['MAPW']:
   assert e.evaluate(ct,k,rule)==pt
   return dict(plaintext=pt,key=k,ciphertext=ct,attempts=attempt+1,metrics=metrics,all18_relations=True,all18_discovered_coverage=True)
 raise RuntimeError('500_FRAMING_DRAWS_EXHAUSTED')

def null939(ct,seed):
 protected=[set()for _ in L];counter=Counter()
 for i,j,n in TREE:
  for b in [i,j]:protected[b].update(range(n+1))
 for h in form()['passages']:
  protected[h['i']].update(range(h['start'],h['end']));protected[h['j']].update(range(h['other_start'],h['other_end']))
 # Preserve maximal charts and their boundary pairs as well as local blocks.
 for h in counter.count(ct):
  for b,s,t in [(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])]:protected[b].update(range(max(0,s-1),min(L[b],t+1)))
 free=[[j for j in range(n)if j not in protected[b]]for b,n in enumerate(L)]
 available=[b for b in range(9)if len(free[b])>=2]
 for trial in range(64):
  rng=random.Random(seed+100*trial);out=[b[:]for b in ct];accepted=0
  for _ in range(4000):
   b=rng.choice(available);u,v=rng.sample(free[b],2);out[b][u],out[b][v]=out[b][v],out[b][u]
   if any(x==y for x,y in zip(out[b],out[b][1:])):out[b][u],out[b][v]=out[b][v],out[b][u]
   else:accepted+=1
  assert all(out[b][j]==ct[b][j]for b in range(9)for j in protected[b]);assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(out,ct))
  assert all(out[i][:n]==out[j][:n]and out[i][n]!=out[j][n]for i,j,n in TREE)
  changes=sum(a!=b for a,b in zip(sum(out,[]),sum(ct,[])));hits=counter.count(out)
  if changes>=30 and all(covered(hits,h)for h in form()['passages'])and mapmetrics(hits)['MAPW']:
   return out,dict(trial=trial+1,accepted_transpositions=accepted,changed_positions=changes,protected_positions=sum(map(len,protected)),preserves_body_histograms=True,preserves_openings_and_all18_blocks=True,preserves_full_MAPW=True)
 raise RuntimeError('64_NULL_FRAMING_TRIALS_EXHAUSTED')

def wrongframed(target,seed,e,counter):
 rule=WRONG[target];k=sample(30,seed+1);expanded=expand(params(k,rule))
 for attempt in range(500):
  pt=project(source(30,seed+2+attempt),3);ct=counter.encode(pt,expanded);hits=counter.count(ct);metrics=mapmetrics(hits)
  if all(covered(hits,h)for h in form()['passages'])and metrics['MAPW']:
   assert decode(ct,rebuild_key(params(k,rule)))==pt
   return dict(plaintext=pt,key=k,ciphertext=ct,attempts=attempt+1,metrics=metrics,all18_relations=True,all18_discovered_coverage=True,generating_rule=rule)
 raise RuntimeError('500_WRONG_RULE_FRAMING_DRAWS_EXHAUSTED')

def geometry(ct):
 hits=Counter().count(ct);metrics=mapmetrics(hits)
 assert all(covered(hits,h)for h in form()['passages'])and metrics['MAPW']
 assert all(ct[i][:n]==ct[j][:n]and ct[i][n]!=ct[j][n]for i,j,n in TREE)
 assert all(x!=y for b in ct for x,y in zip(b,b[1:]));return metrics

def null936(ct,seed):
 protected=[set()for _ in L];counter=Counter()
 for i,j,n in TREE:
  for b in [i,j]:protected[b].update(range(n+1))
 for h in form()['passages']:
  protected[h['i']].update(range(h['start'],h['end']));protected[h['j']].update(range(h['other_start'],h['other_end']))
 # Preserve maximal charts and their boundary pairs as well as local blocks.
 for h in counter.count(ct):
  for b,s,t in [(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])]:protected[b].update(range(max(0,s-1),min(L[b],t+1)))
 free=[[j for j in range(n)if j not in protected[b]]for b,n in enumerate(L)]
 available=[b for b in range(9)if len(free[b])>=2]
 for trial in range(64):
  rng=random.Random(seed+1000000*trial);out=[b[:]for b in ct];accepted=0
  for _ in range(4000):
   b=rng.choice(available);u,v=rng.sample(free[b],2);out[b][u],out[b][v]=out[b][v],out[b][u]
   if any(x==y for x,y in zip(out[b],out[b][1:])):out[b][u],out[b][v]=out[b][v],out[b][u]
   else:accepted+=1
  assert all(out[b][j]==ct[b][j]for b in range(9)for j in protected[b]);assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(out,ct))
  assert all(out[i][:n]==out[j][:n]and out[i][n]!=out[j][n]for i,j,n in TREE)
  changes=sum(a!=b for a,b in zip(sum(out,[]),sum(ct,[])));hits=counter.count(out)
  if changes>=30 and all(covered(hits,h)for h in form()['passages'])and mapmetrics(hits)['MAPW']:
   return out,dict(trial=trial+1,accepted_transpositions=accepted,changed_positions=changes,protected_positions=sum(map(len,protected)),preserves_body_histograms=True,preserves_openings_and_all18_blocks=True,preserves_full_MAPW=True)
 raise RuntimeError('64_NULL_FRAMING_TRIALS_EXHAUSTED')

def null(ct,seed,rule):return (null936 if rule in ("B2","H3")else null939)(ct,seed)
