"""Fast exact administrative arithmetic, no target bytes and no solver calls."""
from af1161_models import *

def universal_chart_gauge(n=83):
 # Every universal naming gauge must commute with all public charts, since
 # varying a legal phase shift makes every field site a possible raw output.
 # Enumerate H(0); propagate a permutation using the chart generators.
 cs=[chart(b,n) for b in range(1,9)];invs=[]
 for C in cs:
  inv=[0]*n
  for x,y in enumerate(C):inv[y]=x
  invs.append(tuple(inv))
 cs+=invs;survivors=[];proof=[]
 for image in range(n):
  H={0:image};used={image:0};queue=collections.deque([0]);failure=None
  while queue and failure is None:
   x=queue.popleft();y=H[x]
   for C in cs:
    u,v=C[x],C[y]
    if u in H:
     if H[u]!=v:failure=dict(x=x,generator=cs.index(C),left=H[u],right=v);break
    elif v in used:failure=dict(collision=[used[v],u],value=v);break
    else:H[u]=v;used[v]=u;queue.append(u)
  if failure is None:
   assert len(H)==n,'Disconnected chart action: cannot infer global centralizer from one anchor'
   survivors.append([H[x] for x in range(n)])
  proof.append(dict(anchor_image=image,assigned=len(H),contradiction=failure))
 assert survivors==[list(range(n))]
 return dict(count=1,full_symmetric_group_centralizer=True,anchor=0,enumerated_anchor_images=n,proof=proof,scope='Universal all-keys gauge only. This is not a tuple-specific alias census.')

def conditional(name,opening):
 cc,neq=union_geometry(copies=[]);neighbors=collections.defaultdict(set)
 for a,b in neq:neighbors[a].add(b);neighbors[b].add(a)
 for row in cc:
  for a,b in zip(row,row[1:]):neighbors[a].add(b);neighbors[b].add(a)
 known={cc[b][t] for b in range(9) for t in range(min(opening,OPEN[b]))};seen=set();lg=math.log10(key_count(name))+math.lgamma(84)/math.log(10);hist=collections.Counter()
 for row in cc:
  for root in row:
   if root in seen:continue
   d=len(neighbors[root]&seen);hist[d]+=1;seen.add(root);lg+=math.log10((1 if root in known else 27)/(83-d))
 return dict(opening=opening,distinct_cells=len(seen),known_cells=len(known),log10_expected_class_upper=lg,neighbors=dict(hist),identifiability_count_bound='IDENTIFIABLE_UPPER_BOUND' if lg<=-6 else 'PAD_LIKE_UPPER_BOUND_INCONCLUSIVE')

def main():
 rows=[]
 for name in DESIGNS:
  K=key_count(name);N=math.factorial(83);lg=math.log10(K*N)
  rows.append(dict(design=name+'-FN',mechanical_count=str(K),naming_count=str(N),paid_count=str(K*N),universal_gauge=1,all_text_class_count='NOT_SETTLED: accidental tuple aliases and unused naming entries must also be quotiented',class_upper_count=str(K*N),log10_Epaid49=lg+49*math.log10(27/83),log10_Eclasses1027_upper=lg+1027*math.log10(27/83),COUNTGATE1141_rule_clears_by_upper_bound=True,conditional=[conditional(name,k) for k in (0,12,24)],crib_needed_by_upper_bound=0))
 write(R/'COUNT1161.json',dict(rows=rows,universal_gauge=universal_chart_gauge(),same_plaintext_alias_formula='For fixed phase tuple k, exactly (83-|U(k)|)! namings give each all-text encoder, where U(k)=union over phase j, body b, a of C_b(F_j(B[a])). Between different phase tuples, extra coincidences must be counted separately; universal gauge1 does not remove this obligation.',naming_free_constraints=['Equality pattern, each pre49 phase has at most27distinct labels; each phase/body chart image also at most27.', 'At one phase/chart, identical ciphertext forces identical plaintext; distinct ciphertext forces distinct plaintext.', 'Cross-phase labels couple X through the unchanged bank and charts; no equality of plaintext is inferred across phases.', 'When two occurrences are declared to copy the same source at aligned phases, N C_j C_i^-1 N^-1 relates them. This is not generally affine in X=N^-1.'],AFFCOORD=dict(coordinate_assignments= str(math.factorial(83)),affine_gauge=6806,coordinate_classes=str(math.factorial(83)//6806),actions_per_nonempty_window_max=6806,naming_only_condition=True,COUNTGATE1141='NOT_APPLICABLE: no A27source, causal next-output set or plaintext consumer; arbitrary copy maps are existential window relations. Pricing 27/83 here would be false.',opening_identifiability='No plaintext variables, so no/12/24letter crib identifiability does not apply.')))
if __name__=='__main__':main()
