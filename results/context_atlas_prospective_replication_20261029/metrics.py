"""Independent scalar implementation using frequency sufficient counts and lag bins."""
from itertools import combinations
OPEN=(24,24,24,5,9,5,20,20,20)
def scalar(seq):
 counts=[[0]*83 for _ in seq]
 for row,cut,bin in zip(seq,OPEN,counts):
  for a in row[cut:]:bin[a]+=1
 n=[sum(x) for x in counts];N=sum(n)
 b=83*sum(sum(c[k] for c in counts)**2 for k in range(83))-N*N
 c=166*sum(counts[i][k]*counts[j][k] for i,j in combinations(range(9),2) for k in range(83))-2*sum(n[i]*n[j] for i,j in combinations(range(9),2))
 hits=[0]*32;opp=[0]*32
 for i,j in combinations(range(9),2):
  a,z=seq[i],seq[j];end=min(len(a),len(z));d=0
  while d<end and a[d]==z[d]:d+=1
  if not 0<d<end:continue
  for t in range(d+1,min(d+33,end)):
   k=t-d-1;opp[k]+=1;hits[k]+=int(a[t]==z[t])
 total=sum(hits);early=sum(hits[:8])
 return {'b_num':b,'C6_num':c,'den':N,'b':b/N,'C6':c/N,'S2':total,'early':early,'opportunities':sum(opp),'early_opportunities':sum(opp[:8]),'E8':early/total if total else None}
