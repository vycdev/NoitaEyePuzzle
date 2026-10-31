print('771_RECEIPTS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common771 import *
def values():
 if(P/'EYE_RECEIPT_VALUES.json').exists():return load(P/'EYE_RECEIPT_VALUES.json')['values']
 native();paths=[ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json',ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json',ROOT/'results/eye_return_ties_20261030/SITES.json'];hh=load(paths[1])['passages'];sites=load(paths[2])['all_sites'];sizes=sorted(map(len,bfs(hh)));hist={str(k):v for k,v in collections.Counter(sizes).items()};assert hist=={'2':41,'3':17,'4':35,'5':18}
 bins=[0]*5;events=[set()for _ in range(5)];opps=[set()for _ in range(5)];ranks=[0]*5;by=collections.defaultdict(list)
 for i,j,t in sites:by[t].append((i,j,S.FORK[i,j]))
 for t in range(max(L)):
  prefix=R.UF(9)
  for i,j,f in S.TREE:
   if t<f:prefix.union(i,j)
  for i,j,f in S.TREE:
   lag=t-f
   if t<min(L[i],L[j])and 1<=lag<=64:
    b=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4;opps[b].add((t,*sorted([prefix.root(i),prefix.root(j)])))
  uf=R.UF(9)
  for i,j,f in sorted(by[t],key=lambda z:(t-z[2],z[0],z[1])):
   lag=t-f;b=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4;bins[b]+=1;events[b].add((t,*sorted([prefix.root(i),prefix.root(j)])))
   if uf.root(i)!=uf.root(j):uf.union(i,j);ranks[b]+=1
 assert bins[:4]==[4,11,17,34]and list(map(len,opps))==[50,62,148,514,1152]
 mm=merged(hh);cu=closures(hh);cm=closures(mm);sets={tuple(map(tuple,c))for c in bfs(hh)};runs=[]
 for c in sets:
  if tuple((i,t-1)for i,t in c)in sets:continue
  n=1
  while tuple((i,t+n)for i,t in c)in sets:n+=1
  runs.append(n)
 v=dict(S2=66,E8=15/66,R=sum(sizes),J=len(sizes),M=sum(sizes)-len(sizes),largest=max(sizes),n5=sizes.count(5),histogram_distance=0,passages=len(hh),extras=13,closures=69,closures_u=cu['total'],closures_m=cm['total'],windows_m=len(mm),X=len(hh)-len(mm),noncommuting=119,triangle_agreements=25,share=sum(O.BLOCK[h['i']]==O.BLOCK[h['j']]for h in hh)/len(hh),rigid_runs=len(runs),longest_run=max(runs),bins=bins,event_bins=list(map(len,events)),rank_bins=ranks,class_histogram=hist)
 save('EYE_RECEIPT_VALUES.json',dict(status='PASS',role='DESCRIPTIVE_MIDRANK_ONLY',values=v,inputs=[dict(path=str(p.relative_to(ROOT)),sha256=sha(p))for p in paths],no_raw_eye_read=True,no_source_law_use=True,meaning='Geometry and return sites from the three approved receipts only; five named floor values are supplied in task. Public-prefix nodes suffice for same-clock event identities; no ciphertext labels are accessed.'))
 return v
def run():
 v=values();print(canon(v),flush=True)
