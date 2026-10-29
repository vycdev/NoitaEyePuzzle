"""Independent step121 scalar recount plus owned detector/structure enumeration."""
import collections,math

def detect(S):
 cuts=[max([0]+[lcp(s,t) for t in S[:i]]) for i,s in enumerate(S)]
 out=[]
 for i,x in enumerate(S):
  for j in range(i+1,len(S)):
   y=S[j]
   for offset in range(1-len(x),len(y)):
    low=max(cuts[i],cuts[j]-offset,0,-offset);high=min(len(x),len(y)-offset)
    if high-low<24:continue
    last=-1
    for start in range(low,high):
     f={};g={};equal=0;end=start
     while end<high:
      a,b=x[end],y[end+offset]
      if (a in f and f[a]!=b) or (b in g and g[b]!=a):break
      f[a]=b;g[b]=a;equal+=a==b;end+=1
     if end>last and end-start>=24 and 4*equal<=end-start and end-start-len(f)>=3:
      out.append(dict(i=i,j=j,start=start,end=end,other_start=start+offset,other_end=end+offset,offset=offset,length=end-start,strength=end-start-len(f),distinct=len(f),literal_equalities=equal,arrows=sorted(f.items())))
     last=end
 return out

def structure(S,H):
 ae={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 def special(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in ae
 offsets=collections.defaultdict(set);maps=[dict(h['arrows']) for h in H];nc=0
 for i,h in enumerate(H):
  offsets[h['i'],h['j']].add(h['offset'])
  for j in range(i):
   if special(h) and special(H[j]):continue
   f,g=maps[i],maps[j]
   for x in set(f)&set(g):
    if f[x] in g and g[x] in f:nc+=g[f[x]]!=f[g[x]]
 edges=[];adj=collections.defaultdict(list)
 for k,h in enumerate(H):
  f=maps[k];r={v:u for u,v in f.items()}
  edges += [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*k),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],r,2*k+1)]
 for e in edges:adj[e[0]].append(e)
 tri=bad=0
 for a,b,low,high,off,f,code in edges:
  for e in adj[b]:
   if e[1]==a:continue
   for z in adj[e[1]]:
    if z[1]!=a or off+e[4]+z[4]:continue
    l=max(low,e[2]-off,z[2]-off-e[4]);r=min(high,e[3]-off,z[3]-off-e[4])
    if l>=r:continue
    labels=set(S[a][l:r]);fail=sum(z[5][e[5][f[x]]]!=x for x in labels)
    bad+=fail
    if not fail:tri=max(tri,len(labels))
 # Enumerate canonical simple cycles, stop after69 witnesses (a floor certificate).
 count=0
 def walk(root,current,visited,offset,low,high,codes):
  nonlocal count
  for e in adj[current]:
   if e[6]==(codes[-1]^1):continue
   l=max(low,e[2]-offset);r=min(high,e[3]-offset)
   if l>=r:continue
   if e[1]==root:
    if 2<=len(codes)+1<=8 and offset+e[4]==0 and codes[0]<(e[6]^1):count+=1
   elif len(codes)+1<8 and e[1]>root and e[1] not in visited:
    walk(root,e[1],visited|{e[1]},offset+e[4],l,r,codes+[e[6]])
   if count>=69:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],[e[6]])
   if count>=69:break
  if count>=69:break
 return dict(passages=len(H),extras=sum(not special(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=count,noncommuting=nc,triangle_agreements=tri,triangle_failures=bad)
def lcp(a,b):
 return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pearson(seq,bins):
 co=collections.Counter(seq);n=sum(co.values());return sum(v*v for v in co.values())*bins/n-n
def ranks(v):
 a=sorted(set(v));r={x:(sum(y<x for y in v)+(sum(y==x for y in v)-1)/2) for x in a};return [r[x] for x in v]
def measure(q,opening):
 S,H=q['S'],q['H'];b=[set(range(o)) for o in opening];bc=[x.copy() for x in b]
 for h in H:
  bc[h['i']].update(range(h['start'],h['end']));bc[h['j']].update(range(h['other_start'],h['other_end']))
 def values(mask):return [v for i,a in enumerate(S) for t,v in enumerate(a) if t not in mask[i]]
 def pairs(mask):return [(a[t],a[t+1]) for i,a in enumerate(S) for t in range(len(a)-1) if t not in mask[i] and t+1 not in mask[i]]
 E=collections.Counter(v for i,a in enumerate(S) if i%2==0 for t,v in enumerate(a) if t not in b[i]);W=collections.Counter(v for i,a in enumerate(S) if i%2 for t,v in enumerate(a) if t not in b[i]);er,wr=ranks([E[v] for v in range(83)]),ranks([W[v] for v in range(83)]);em,wm=sum(er)/83,sum(wr)/83
 rho=math.fsum((x-em)*(y-wm) for x,y in zip(er,wr))/math.sqrt(math.fsum((x-em)**2 for x in er)*math.fsum((y-wm)**2 for y in wr))
 counts=[collections.Counter(a[o:]) for a,o in zip(S,opening)];ns=[len(a)-o for a,o in zip(S,opening)];N=sum(ns)
 C6=math.fsum(83/N*2*math.fsum((counts[i][v]-ns[i]/83)*(counts[j][v]-ns[j]/83) for v in range(83)) for i in range(9) for j in range(i+1,9))
 lag=[0]*32
 for i in range(9):
  for j in range(i+1,9):
   d=lcp(S[i],S[j]);end=min(len(S[i]),len(S[j]))
   if not 0<d<end:continue
   for k in range(1,33):
    if d+k<end:lag[k-1]+=S[i][d+k]==S[j][d+k]
 S2=sum(lag)
 return dict(flatness=pearson([v for a in S for v in a],83),b=pearson(values(b),83),bc=pearson(values(bc),83),T_b=pearson(pairs(b),6806),T_bc=pearson(pairs(bc),6806),EW_b=rho,C6=C6,S2=S2,E8=sum(lag[:8])/S2 if S2 else None)
