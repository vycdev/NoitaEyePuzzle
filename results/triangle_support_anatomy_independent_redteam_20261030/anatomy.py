"""Independent canonical aligned-strip passage and realized-support geometry."""
from collections import defaultdict
from itertools import combinations, product

def cuts(S):
 out=[]
 for i,x in enumerate(S):
  c=0
  for y in S[:i]:
   k=0
   while k<min(len(x),len(y)) and x[k]==y[k]: k+=1
   c=max(c,k)
  out.append(c)
 return out

def detect(S, minlen=24, identity_quarters=1, excess=3, slow=False):
 C=cuts(S); out=[]
 for i,j in combinations(range(len(S)),2):
  x,y=S[i],S[j]
  for d in range(1-len(x),len(y)):
   lo=max(C[i],C[j]-d,0,-d); hi=min(len(x),len(y)-d)
   if hi-lo<minlen: continue
   last=lo-1
   for s in range(lo,hi):
    f={};r={}; e=s
    while e<hi:
     a,b=x[e],y[e+d]
     if slow:
      if any((x[t]==a)!=(y[t+d]==b) for t in range(s,e)): break
     elif (a in f and f[a]!=b) or (b in r and r[b]!=a): break
     f[a]=b;r[b]=a;e+=1
    if e>last:
     n=e-s; eq=sum(x[t]==y[t+d] for t in range(s,e))
     if n>=minlen and 4*eq<=identity_quarters*n and n-len(f)>=excess:
      out.append(dict(i=i,j=j,start=s,end=e,other_start=s+d,other_end=e+d,offset=d,length=n,strength=n-len(f),distinct=len(f),literal_equalities=eq,arrows=sorted([a,b] for a,b in f.items())))
     last=e
 return out

def triangle_records(S,H):
 edges=defaultdict(list)
 for h in H: edges[h['i'],h['j']].append(h)
 records=[]
 for a,b,c in combinations(range(len(S)),3):
  for ab,bc,ac in product(edges[a,b],edges[b,c],edges[a,c]):
   dab,dbc,dac=ab['offset'],bc['offset'],ac['offset']
   if dab+dbc!=dac:continue
   lo=max(ab['start'],bc['start']-dab,ac['start']);hi=min(ab['end'],bc['end']-dab,ac['end'])
   if hi<=lo:continue
   abmap=dict(ab['arrows']);bcmap=dict(bc['arrows']);acmap=dict(ac['arrows'])
   labels=sorted(set(S[a][lo:hi])); conflicts=[v for v in labels if v not in abmap or abmap[v] not in bcmap or v not in acmap or bcmap[abmap[v]]!=acmap[v]]
   records.append(dict(bodies=[a,b,c],offsets=[dab,dbc,dac],interval=[lo,hi],overlap=hi-lo,labels=labels,support=len(labels)-len(conflicts),conflicts=conflicts,edges=[[h['start'],h['end'],h['offset']] for h in (ab,bc,ac)]))
 return records

def summarize(S,H):
 t=triangle_records(S,H); m=max((z['support'] for z in t),default=0);o=max((z['overlap'] for z in t),default=0); conflicts=sum(bool(z['conflicts']) for z in t)
 category='no_triangles' if not t else 'short_overlap' if o<25 else 'repeated_label_long_overlap' if m<25 else 'support_at_least_25'
 return dict(triangles=len(t),directed_orientations=6*len(t),max_support=m,max_overlap=o,conflicts=conflicts,sixth_floor=m>=25 and conflicts==0,category=category,witnesses=t)

def independent_triangles(S,H):
 # Scan each individual triple of edges and follow all six ordered directions.
 from itertools import permutations
 totals=[]
 for triple in combinations(H,3):
  vertices=sorted({h['i'] for h in triple}|{h['j'] for h in triple})
  if len(vertices)!=3 or len({(h['i'],h['j']) for h in triple})!=3:continue
  def edge(a,b):
   for h in triple:
    if (h['i'],h['j'])==(a,b):return h['offset'],h['start'],h['end'],dict(h['arrows'])
    if (h['j'],h['i'])==(a,b):return -h['offset'],h['other_start'],h['other_end'],{v:k for k,v in h['arrows']}
   raise ValueError('missing edge')
  per=[]
  for a,b,c in permutations(vertices):
   d,l,r,m=edge(a,b);e,l2,r2,n=edge(b,c);f,l3,r3,p=edge(a,c)
   if d+e!=f:continue
   lo=max(l,l2-d,l3);hi=min(r,r2-d,r3)
   if hi<=lo:continue
   labels=set(S[a][lo:hi]);bad={x for x in labels if x not in m or m[x] not in n or x not in p or n[m[x]]!=p[x]}
   per.append((len(labels)-len(bad),hi-lo,bool(bad)))
  if per:
   assert len(per)==6 and len(set(per))==1,per
   totals.append(per[0])
 return dict(triangles=len(totals),directed_orientations=6*len(totals),max_support=max((x[0] for x in totals),default=0),max_overlap=max((x[1] for x in totals),default=0),conflicts=sum(x[2] for x in totals))
