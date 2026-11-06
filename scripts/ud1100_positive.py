"""Minimal single-cell recurrence insertions into four prior public puzzle plants."""
from ud1100_stage1 import *
def main():
 clock('stage1_positive_before');f=read(R/'FACT1100.json')['selected_facts'][0];coords=[tuple(c) for c in f['coordinates']];assert coords==[(4,30),(2,31)]
 rows=[]
 for c in gate_calls()[:4]:
  d=read(ROOT/c['input']['path']);m=d['recipe'];ct=d['ciphertext'];T=physical(m,ct);assert all(unary(m,ct,T).values());options=[]
  for dest,src in [coords,coords[::-1]]:
   b,t=dest;j,u=src;child=copy.deepcopy(ct);child[b][t]=child[j][u]
   nodouble=not any(x==y for row in child for x,y in zip(row,row[1:]));forks=all(lcp(child[i],child[j])==k for i,j,k in TREE);mask=[x==y for x,y in zip(child[0][:49],child[1][:49])]==MASK
   freq=collections.Counter(sum(child,[]));flat=sum((freq[y]-1027/83)**2/(1027/83) for y in range(83))<=180;bound=max(freq.values())<=35;labels=len(freq)==83
   options.append((all([nodouble,forks,mask,flat,bound,labels]),dest,src,child,dict(no_doubles=nodouble,forks=forks,mask49=mask,flat=flat,maxcount=bound,all83labels=labels)))
  ok,dest,src,child,checks=next((z for z in options if z[0]),options[0]);assert ok,checks
  assert ct[coords[0][0]][coords[0][1]]!=ct[coords[1][0]][coords[1][1]]
  assert sum(x!=y for a,b in zip(ct,child) for x,y in zip(a,b))==1
  b,t=dest;y=child[b][t];cert=certify(m,child,T,y,coords);assert any(not v for v in unary(m,child,T).values())
  # All other occurrence facts are byte-for-byte unchanged and retain every
  # planted witness; the sole changed occurrence creates the impossible pair.
  p=G/f'controls/fact_positive_{len(rows)}.json';write(p,dict(recipe=m,parent=ct,edited=child,destination=dest,source=src,core=cert,checks=checks))
  rows.append(dict(parent_label=c['label'],changed_cells=1,minimum_changes_proof='Parent lacks the equality, so at least1cell must change; displayed edit uses1.',parent_nonempty=True,edited_empty=True,all_unedited_facts_unchanged=True,all1054_scalar_facts_preserved=checks,certificate=cert,artifact=pin(p)))
 # Count persistence of the exact fixed recurrence in every reachable null.
 total=0;same=0;sample=0
 samplelabels={r['label'] for r in read(G/'stage1_cores.json')['cores'] if r['kind']=='null'}
 for row in historical_calls():
  if row['kind']!='null':continue
  ct=read(ROOT/row['call']['input']['path'])['ciphertext'];present=len({ct[b][t] for b,t in coords})==1;total+=1;same+=present;sample+=present and row['call']['label'] in samplelabels
 write(R/'FACT_POSITIVES1100.json',dict(status='PASS',plants=rows,exact_F_null_calls=same,total_null_calls=total,exact_F_sample_null_calls=sample,sample_nulls=40,scope='Edited packets are controlled negative tests, not legal encodings or gate cases. Only1unary occurrence is changed; every unedited occurrence and legal original key is preserved. All1054scalar facts still pass; source-copy semantics are not asserted after a ciphertext edit.'))
 clock('stage1_complete',positive_plants=len(rows),minimal_edits=4,exact_F_null_calls=same);checkpoint('stage1 certify all399 unary deaths by two shared prefix facts')
if __name__=='__main__':main()
