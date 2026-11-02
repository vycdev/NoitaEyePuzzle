"""Separate previous-occurrence, BFS, dictionary-map and oriented-cycle recount.
No imports from observer881/observe886. One author, shared published definitions.
"""
from common886 import *
def cycles(edges):
 graph=collections.defaultdict(list)
 for k,(i,j,d,s,t)in enumerate(edges):
  graph[i].append((j,d,s,t,2*k));graph[j].append((i,-d,s+d,t+d,2*k+1))
 found=set()
 for root in range(9):
  queue=[(root,0,0,L[root],frozenset([root]),())]
  while queue:
   at,offset,lo,hi,seen,path=queue.pop()
   for v,d,s,t,e in graph[at]:
    if path and e==(path[-1]^1):continue
    low=max(lo,s-offset);high=min(hi,t-offset)
    if low>=high:continue
    trail=path+(e,)
    if v==root and offset+d==0:
     if len(trail)>=2:found.add(min(trail,tuple(x^1 for x in trail[::-1])))
    elif v>root and v not in seen:queue.append((v,offset+d,low,high,seen|{v},trail))
 return len(found)
def windows(S):
 cut=[0]*9
 for j in range(1,9):
  for i in range(j):
   k=0
   while k<min(len(S[i]),len(S[j]))and S[i][k]==S[j][k]:k+=1
   cut[j]=max(cut[j],k)
 out=[]
 for i in range(9):
  for j in range(i+1,9):
   for d in range(24-L[i],L[j]-23):
    low=max(cut[i],cut[j]-d,0,-d);high=min(L[i],L[j]-d)
    if high-low<24:continue
    left=low;lastA={};lastB={};pairedA={};pairedB={};candidates=[]
    for x in range(low,high):
     a,b=S[i][x],S[j][x+d];next_left=left
     if a in pairedA and pairedA[a]!=b:next_left=max(next_left,lastA[a]+1)
     if b in pairedB and pairedB[b]!=a:next_left=max(next_left,lastB[b]+1)
     if next_left>left:candidates.append((left,x));left=next_left
     lastA[a]=x;lastB[b]=x;pairedA[a]=b;pairedB[b]=a
    candidates.append((left,high))
    for s,t in candidates:
     a=S[i][s:t];b=S[j][s+d:t+d]
     if t-s>=24 and t-s-len(set(a))>=3 and 4*sum(x==y for x,y in zip(a,b))<=t-s:out.append([i,j,d,s,t])
 return sorted(out)
def recount(S):
 w=windows(S);adj=collections.defaultdict(set)
 for i,j,d,s,t in w:
  for x in range(s,t):a=OFF[i]+x;b=OFF[j]+x+d;adj[a].add(b);adj[b].add(a)
 unseen=set(adj);sizes=[]
 while unseen:
  q=[unseen.pop()];n=0
  while q:
   a=q.pop();n+=1
   for b in adj[a]:
    if b in unseen:unseen.remove(b);q.append(b)
  sizes.append(n)
 merged=[]
 for key in sorted({tuple(h[:3])for h in w}):
  spans=[]
  for s,t in sorted(h[3:]for h in w if tuple(h[:3])==key):
   if spans and s<spans[-1][1]:spans[-1][1]=max(t,spans[-1][1])
   else:spans.append([s,t])
  merged.extend([*key,*x]for x in spans)
 maps=[dict(zip(S[i][s:t],S[j][s+d:t+d]))for i,j,d,s,t in w]
 known={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 is_known=lambda h:(h[0],h[1],h[3],h[3]+h[2],h[4]-h[3])in known
 nc=0
 for a in range(len(w)):
  for b in range(a+1,len(w)):
   if is_known(w[a])and is_known(w[b]):continue
   f,g=maps[a],maps[b]
   for x in f.keys()&g.keys():
    if f[x]in g and g[x]in f:nc+=g[f[x]]!=f[g[x]]
 arcs=collections.defaultdict(list)
 for h,m in zip(w,maps):
  i,j,d,s,t=h;arcs[i].append((j,d,s,t,m));arcs[j].append((i,-d,s+d,t+d,{v:k for k,v in m.items()}))
 tri=bad=0
 for root in range(9):
  for a in arcs[root]:
   for b in arcs[a[0]]:
    if b[0]==root:continue
    for c in arcs[b[0]]:
     if c[0]!=root or a[1]+b[1]+c[1]:continue
     lo=max(a[2],b[2]-a[1],c[2]-a[1]-b[1]);hi=min(a[3],b[3]-a[1],c[3]-a[1]-b[1])
     if lo>=hi:continue
     faces=set(S[root][lo:hi]);n=0
     for x in faces:
      y=x
      for arc in [a,b,c]:y=arc[4][y]
      n+=x!=y
     bad+=n
     if not n:tri=max(tri,len(faces))
 lag=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   f=0
   while f<min(len(S[i]),len(S[j]))and S[i][f]==S[j][f]:f+=1
   for t in range(f+1,min(f+65,len(S[i]),len(S[j]))):lag[t-f-1]+=S[i][t]==S[j][t]
 bins=[sum(lag[a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];S2=sum(lag[:32]);gap=[0]*11
 for body in S:
  for t,x in enumerate(body):
   for d in range(2,min(13,len(body)-t)):
    if x==body[t+d]:gap[d-2]+=1
 R=sum(sizes);J=len(sizes);largest=max(sizes,default=0);cl=cycles(w);cm=cycles(merged);M=len(merged)
 doubles=sum(S[i][t]==S[i][t-1]for i in range(9)for t in range(1,len(S[i])))
 late=45<=S2<=95 and bins[0]<=6 and bins[1]>=8 and bins[2]<=24 and bins[3]>=28 and bins[4]<=24
 base=doubles==0 and 45<=S2<=95 and bins[0]<=6 and bins[1]>=8 and 327<=R<=399 and 100<=J<=122
 cmm=base and M>=12 and cm>=7 and nc>=119 and tri>=25 and bad==0
 return dict(windows=w,S2=S2,bins=bins,gaps=gap,lag=lag,R=R,J=J,largest=largest,M=M,passages=len(w),closures=cl,closures_m=cm,noncommuting=nc,triangle=tri,triangle_fail=bad,doubles=doubles,LATE5=late,CMm=cmm,CMm5=cmm and largest<=5,JOINT51=late and 2<=gap[0]<=8 and 3<=gap[1]<=15 and 18<=gap[2]<=34)
def run(stage='main'):
 checkpoint('recount_'+stage+'_before');tic=time.monotonic();n=collections.Counter();corners=collections.Counter();balanced=collections.Counter();block_indices=set(range(0,1024,128))|set(range(1,1024,128))
 if stage=='pilot':block_indices=set(range(0,128,16))|set(range(1,128,16))
 for slot in [0,1]:
  for p in lines(G/stage/f'part{slot}/packets.jsonl'):
   chosen=block_indices
   if p['control']:
    limit=64 if stage=='pilot'else 512;step=limit//8;chosen=set(range(0,limit,step))|set(range(1,limit,step))
   selected=p['index']in chosen or p['row']['CMm5']or p['row']['JOINT51']
   if not selected:continue
   z=recount(p['S']);r=p['row']
   for k,v in z.items():assert (sorted(v)==sorted(r[k])if k=='windows'else v==r[k]),(p['id'],p['index'],k,v,r[k])
   n[p['id']]+=1
   if p['index']in chosen:balanced[p['id'],p['language']]+=1
   if r['CMm5']or r['JOINT51']:corners[p['id']]+=1
   if sum(n.values())%100==0:print('RECOUNT',stage,sum(n.values()),round(time.monotonic()-tic,2),flush=True)
 write(D/('RECOUNT_'+stage.upper()+'.json'),dict(passed=True,counts=dict(n),corners=dict(corners),balanced={str(k):v for k,v in balanced.items()},all_nine_body_cycles=True,seconds=time.monotonic()-tic));checkpoint('recount_'+stage+'_complete',packets=sum(n.values()),seconds=time.monotonic()-tic)
if __name__=='__main__':run(sys.argv[1]if len(sys.argv)>1 else'main')
