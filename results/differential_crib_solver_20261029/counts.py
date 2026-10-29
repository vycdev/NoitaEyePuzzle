"""Rebuild Stage1 counts and heuristic support/capacity table, no recovery."""
from model import *
clock('before_count_summary')
packets=json.loads(ROOT.joinpath('generated/full_count_packets.json').read_text());rows=[]
for x in packets:
 cells={(i,t) for e in x['edits'] for i in e['members'] for t in range(e['at'],e['at']+e['L'])};returns=equal=bad=outside=0
 for i in range(9):
  for j in range(i+1,9):
   for t in range(min(map(len,[x['pt'][i],x['pt'][j]]))):
    returns+=x['S'][i][t]==x['S'][j][t];equal+=x['pt'][i][t]==x['pt'][j][t]
    if (i,t) not in cells and (j,t) not in cells:outside+=1;bad+=x['pt'][i][t]!=x['pt'][j][t]
 rows.append({'trial':x['trial'],'book':x['book'],'returns':returns,'nonreturns':3851-returns,'equal_plaintext_pairs':equal,'outside_new_blocks':outside,'unequal_outside_new_blocks':bad,'new_edited_cells':len(cells),'motif_events':len(x['baseline_events'])})
mat=[[0]*9 for _ in range(9)];z=0
for i in range(9):
 for j in range(i+1,9):mat[i][j]=mat[j][i]=PREFIX[z];z+=1
opens=[max(v) for v in mat];base_edges=[];rank=0
for t in range(max(LENGTHS)):
 parent=list(range(9))
 def find(x):
  while parent[x]!=x:x=parent[x]
  return x
 def join(x,y):
  x,y=find(x),find(y)
  if x==y:return 0
  parent[x]=y;return 1
 for i in range(9):
  for j in range(i+1,9):
   if t<mat[i][j]:rank+=join(i,j)
 safe=[i for i in range(9) if t<=opens[i] and not any(i in g and (t==at or at+1<=t<at+4) for at,g,ch in ORIGINAL_FORKS)]
 for x in packets:
  assert not safe or len({x['pt'][i][t] for i in safe})==1
 extra=sum(join(safe[0],i) for i in safe[1:]) if safe else 0;rank+=extra
 if extra:base_edges.append({'clock':t,'bodies':safe,'extra_independent_edges':extra})
assert rank==116
save('STAGE1_COUNTS.json',{'rows':rows,'opening_pair_constraints':240,'independent_opening_equalities':109,'safe_source_independent_equalities':rank,'extra_common_base_edges':base_edges,'all_pair_positions':3851,'post_fork_opportunities':3575})
B=[1]
for n in range(1,10):B.append(sum(math.comb(n-1,k)*B[k] for k in range(n)))
bits=[]
for N,A in [(11,4),(17,6),(29,9),(83,27),(83,30)]:
 p=params(N,A);L=p['lengths'];m=p['m'];support=transposition_domain(N,m);classes=class_count(p)
 cap=sum(math.log2(B[sum(t<x for x in L)]) for t in range(max(L)))
 parameter=math.lgamma(N+1)/math.log(2)+math.log2(math.comb(N,A))+A*math.log2(support)+math.log2(classes)
 bits.append({'N':N,'A':A,'m':m,'lengths':L,'characters':sum(L),'raw_aligned_pair_bits':sum(min(L[i],L[j]) for i in range(9) for j in range(i+1,9)),
 'transitivity_capped_partition_bits':cap,'class_count':classes,'class_bits':math.log2(classes),'distinct_T_count':support,'per_letter_T_support_bits':math.log2(support),'canonical_parameter_support_bit_upper_bound':parameter,
 'note':'Nonuniform support count, overcount across common S decompositions, ignores no-double reduction; not key entropy. Bell capacity is a maximum observation alphabet, not realized information.'})
save('BIT_BALANCE.json',{'bell_numbers':B,'rungs':bits});clock('count_summary_checkpoint')
print(json.dumps({'full_size_counts':rows,'bit_balance_rows':len(bits)}))
