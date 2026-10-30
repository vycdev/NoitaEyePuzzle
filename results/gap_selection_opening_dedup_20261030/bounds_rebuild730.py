import json,collections,run730 as R,pathlib
b=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/coded_input_deck_20261030/OPENING_ARITY.json'); rows=json.loads(b.read_text())['rows'];lc=[[24]*9 for _ in range(9)]
for row in rows:
 for i,a in enumerate(row['children']):
  for c in row['children'][i+1:]:
   for x in a:
    for y in c:lc[x][y]=lc[y][x]=row['t']
target=json.loads((R.P/'EYE_OPENING_BOUNDS.json').read_text())['per_gap']; out={}
for g,c in zip(R.G,R.E):
 ws=[]
 for t in range(g,24):
  seen=set()
  for i in range(9):
   grp=tuple(j for j in range(9) if j==i or lc[i][j]>t)
   if len(grp)>1 and grp not in seen:seen.add(grp);ws.append(len(grp))
 private=1027-9*g-sum(ws); states={(0,0,0)}
 for w in ws:
  states |= {(a+w,b+w,u+1) for a,b,u in states if a+w<=c}
 candidates=[(c-b,u+c-a) for a,b,u in states if 0<=c-a<=private]
 calculated={'shared_opening_opportunities':sum(ws),'shared_node_pairs':len(ws),'private_opportunities':private,'remove_both_shared_count_bounds':[min(x[0] for x in candidates),max(x[0] for x in candidates)],'distinct_node_pair_count_bounds':[min(x[1] for x in candidates),max(x[1] for x in candidates)]}
 assert all(target[str(g)][k]==v for k,v in calculated.items());out[str(g)]=calculated
R.dump('BOUND_REBUILD.json',{'independent_tree_from_pair_divergences_and_joint_subset_states':'PASS','gaps':out})
