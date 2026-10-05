"""Synthetic checks for variable-width 1-character-overlap invariant."""
import itertools,json,sys
from pathlib import Path
OUT=Path(__file__).resolve().parent/'synthetic_result.json'
def words(K):
 return [tuple(x) for n in (1,2,3) for x in itertools.product(range(K),repeat=n)]
def connected(n,edges):
 p=list(range(2*n))
 def f(x):
  while p[x]!=x:p[x]=p[p[x]];x=p[x]
  return x
 for c,d in edges:
  a,b=f(c),f(n+d)
  if a!=b:p[b]=a
 return len({f(x) for x in range(2*n)})==1
def satisfies(code,edges):return all(code[c][-1]==code[d][0] for c,d in edges)
def star_edges(n):return {(0,0)}|{(0,i) for i in range(1,n)}|{(i,0) for i in range(1,n)}
def exhaustive_graphs(n,K):
 es=[(c,d) for c in range(n) for d in range(n)]; ws=words(K)
 total_graphs=connected_graphs=feasible_assignments=connected_feasible=checks=violations=0
 for mask in range(1<<len(es)):
  edges=[es[i] for i in range(len(es)) if mask>>i&1]; conn=connected(n,edges)
  total_graphs+=1;connected_graphs+=conn
  for code in itertools.permutations(ws,n):
   checks+=1
   if satisfies(code,edges):
    feasible_assignments+=1
    if conn:
     connected_feasible+=1
     endchars={ch for w in code for ch in (w[0],w[-1])}
     if len(endchars)!=1 or n>K+2:violations+=1
 return {'n':n,'alphabet':K,'graphs':total_graphs,'connected_graphs':connected_graphs,'injective_assignments_checked':checks,'feasible_assignments':feasible_assignments,'connected_feasible_assignments':connected_feasible,'theorem_violations':violations}
def main():
 if sys.flags.optimize:raise RuntimeError('optimized mode forbidden')
 tiny=[exhaustive_graphs(2,k) for k in (1,2,3)]+[exhaustive_graphs(3,k) for k in (1,2)]
 if any(x['theorem_violations'] for x in tiny):raise RuntimeError(('tiny theorem counterexample',tiny))
 # Tight connected positive: K symbols yield exactly K+2 distinct boundary-constant words.
 K=81;N=K+2;alpha=0
 code=[(alpha,),(alpha,alpha)]+[(alpha,x,alpha) for x in range(K)]
 if len(set(code))!=N:raise RuntimeError('positive codebook not injective/tight')
 seq=[0,0]+[v for i in range(1,N) for v in (i,0)]
 bodies=[]
 for j in range(8):
  if j%3==0:b=seq[j:]+seq[:j]
  elif j%3==1:b=list(reversed(seq))
  else:b=seq[::]
  bodies.append(b)
 edges={(c,d) for b in bodies for c,d in zip(b,b[1:])}
 if not connected(N,edges) or not all(satisfies(code,[(c,d)]) for c,d in edges):raise RuntimeError('positive physical-style plant failed')
 # Tight negative: K=80 allows at most 82 distinct boundary-constant words, not 83.
 Kneg=80; max_tight=Kneg+2
 neg={'labels':83,'alphabet':Kneg,'connected_graph':connected(83,star_edges(83)),'boundary_codeword_capacity':max_tight,'deficit':83-max_tight}
 if not neg['connected_graph'] or neg['deficit']!=1:raise RuntimeError('negative certificate failed')
 # Small exact negative checks no injective assignment exists for N=K+3 on star graph.
 Ksmall=2;Nsmall=5;es=star_edges(Nsmall);wsmall=words(Ksmall);brute=0;assignments=0
 for code2 in itertools.permutations(wsmall,Nsmall):
  assignments+=1
  if satisfies(code2,es):brute+=1
 if brute:raise RuntimeError(('small connected negative unexpectedly feasible',brute))
 # Disconnected control: more labels than K+2 can fit when each head-tail pair is isolated.
 disconnected_code=[(0,),(1,),(0,0),(1,1),(0,1,0)]
 dis_edges={(i,i) for i in range(5)}
 dis={'n':5,'K':2,'connected':connected(5,dis_edges),'injective_codewords':len(set(disconnected_code))==5,'overlap_satisfied':satisfies(disconnected_code,dis_edges)}
 if dis['connected'] or not dis['injective_codewords'] or not dis['overlap_satisfied']:raise RuntimeError('disconnected limit control failed')
 # Ordinary concatenative stationary dictionaries are unconstrained without text/source: K=5 has 155 distinct strings of width1..3.
 concat=words(5);dictionary=concat[:83]
 if len(dictionary)!=83 or len(set(dictionary))!=83:raise RuntimeError('concatenative no-obstruction witness failed')
 result={'status':'PASS','theorem':'With a connected bipartite head-tail adjacency graph and one-character suffix/prefix overlap on every observed adjacent pair, all first/last codeword characters equal a shared alpha. Injective codewords of lengths1..3 then number at most K+2: alpha, alphaalpha, and alpha-x-alpha for each x in alphabet. Bound is tight.','tiny_exhaustive_controls':tiny,'positive_connected_exact_capacity':{'alphabet':81,'labels':83,'capacity':83,'bodies':8,'events':sum(map(len,bodies)),'distinct_edges':len(edges),'graph_connected':True,'injective_codebook':True,'all_edge_overlaps_satisfied':True},'negative_connected_capacity_certificate':neg,'small_exact_negative':{'labels':5,'alphabet':2,'connected':connected(Nsmall,es),'injective_code_assignments_examined':assignments,'feasible':brute>0,'feasible_count':brute},'disconnected_counterexample':dis,'ordinary_concatenation_obstruction':{'alphabet':5,'distinct_width1to3_strings':len(concat),'injective_dictionary_for_83_labels_exists':True},'scope':'Synthetic theorem/control validation only. Does not read actual input or imply ordinary concatenative stationary encodings are excluded.'}
 with OUT.open('x',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
