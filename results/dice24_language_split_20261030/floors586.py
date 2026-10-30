from collections import defaultdict
from itertools import combinations
T={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def decide(g,threshold=T):
 flags={}
 for name,minimum in threshold.items():
  v=g[name]>=minimum
  if name=='triangle_agreements':v=v and g['triangle_failures']==0
  if name=='closures' and (g['closure_status']=='UNKNOWN' or (g['closure_status']=='AT_LEAST' and not v)):v=None
  flags[name]=v
 return {'hits':flags,'joint':False if False in flags.values() else None if None in flags.values() else True}
def count(S,H):
 edges=[]; adj=defaultdict(list);offsets=defaultdict(set); maps=[]; extra=[]
 for i,h in enumerate(H):
  f=dict(h['arrows']);maps.append(f);extra.append((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHORS);offsets[h['i'],h['j']].add(h['offset'])
  for e in ((h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{b:a for a,b in f.items()},2*i+1)):
   edges.append(e);adj[e[0]].append(e)
 noncommuting=0
 for i,j in combinations(range(len(H)),2):
  a,b=maps[i],maps[j]
  if extra[i] or extra[j]:
   noncommuting+=sum(a[b[x]]!=b[a[x]] for x in a.keys() & b.keys() if b[x] in a and a[x] in b)
 best=fail=0
 for a,b,lo,hi,delta,f,_ in edges:
  for v in adj[b]:
   if v[1]==a:continue
   for w in adj[v[1]]:
    if w[1]!=a or delta+v[4]+w[4]!=0:continue
    l=max(lo,v[2]-delta,w[2]-delta-v[4]);h=min(hi,v[3]-delta,w[3]-delta-v[4])
    if l>=h:continue
    checks=[w[5][v[5][f[x]]]==x for x in set(S[a][l:h])];fail+=checks.count(False)
    if all(checks):best=max(best,len(checks))
 found=0;nodes=0;unknown=False
 def visit(root,node,visited,shift,lo,hi,first,previous,depth):
  nonlocal found,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for e in adj[node]:
   if e[6]==previous^1:continue
   lower=max(lo,e[2]-shift);upper=min(hi,e[3]-shift)
   if lower>=upper:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):found+=1
   elif depth+1<8 and e[1]>root and e[1] not in visited:
    visit(root,e[1],visited|{e[1]},shift+e[4],lower,upper,first,e[6],depth+1)
   if unknown or found>=70:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or found>=70:break
  if unknown or found>=70:break
 return {'passages':len(H),'extras':sum(extra),'max_offsets':max(map(len,offsets.values()),default=0),'closures':found,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT','noncommuting':noncommuting,'triangle_agreements':best,'triangle_failures':fail}
def truth():
 rows=[];base=dict(T,closure_status='EXACT',triangle_failures=0)
 for name,t in T.items():
  for change in (-1,0,1):
   g=dict(base);g[name]=t+change;flags={k:not (k==name and change==-1) for k in T};rows.append({'case':name+str(change),'input':g,'expected':{'hits':flags,'joint':change>=0}})
 for label,updates,key,value in [('unknown',{'closure_status':'UNKNOWN'},'closures',None),('lower_bound',{'closure_status':'AT_LEAST','closures':68},'closures',None),('conflict',{'triangle_failures':1},'triangle_agreements',False)]:
  g=dict(base,**updates);flags={k:True for k in T};flags[key]=value;rows.append({'case':label,'input':g,'expected':{'hits':flags,'joint':value}})
 for r in rows:assert decide(r['input'])==r['expected']
 mutations=[]
 for a,b in combinations(T,2):
  thresholds=dict(T);thresholds[a],thresholds[b]=T[b],T[a];detected=any(decide(r['input'],thresholds)!=r['expected'] for r in rows);assert detected;mutations.append({'swap':[a,b],'actual':detected})
 return {'rows':rows,'mutations':mutations}
