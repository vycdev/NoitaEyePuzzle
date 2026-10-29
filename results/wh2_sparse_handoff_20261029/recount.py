"""Separate structure and run counters, with no producer/card imports."""
import collections,itertools,re
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def exact(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
def lcp(a,b):return next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def detect(S):
 cuts=[max([0]+[lcp(s,t) for t in S[:i]]) for i,s in enumerate(S)];H=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   x,y=S[i],S[j]
   for off in range(1-len(x),len(y)):
    lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
    if hi-lo<24:continue
    last=-1
    for start in range(lo,hi-23):
     f={};g={};ident=0;end=start
     while end<hi:
      a,b=x[end],y[end+off]
      if (a in f and f[a]!=b) or (b in g and g[b]!=a):break
      f[a]=b;g[b]=a;ident+=a==b;end+=1
     if end<=last:continue
     last=end;length=end-start
     if length>=24 and 4*ident<=length and length-len(f)>=3:
      H.append(dict(i=i,j=j,start=start,end=end,other_start=start+off,other_end=end+off,offset=off,length=length,strength=length-len(f),distinct=len(f),literal_equalities=ident,arrows=sorted(map(list,f.items()))))
 return H

def structure(S,H):
 maps=[dict(h['arrows']) for h in H];nc=0
 for a,b in itertools.combinations(range(len(H)),2):
  if exact(H[a]) and exact(H[b]):continue
  f,g=maps[a],maps[b]
  for label in f.keys()&g.keys():
   fg=f.get(g[label]);gf=g.get(f[label])
   if fg is not None and gf is not None:nc+=fg!=gf
 adj=collections.defaultdict(list);edges=[]
 for i,h in enumerate(H):
  f=maps[i]
  for a,b,lo,hi,d,m,code in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1)]:
   e=(a,b,lo,hi,d,m,code);edges.append(e);adj[a].append(e)
 best=bad=0
 for e in edges:
  for f in adj[e[1]]:
   if f[1]==e[0]:continue
   for g in adj[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    if lo>=hi:continue
    labels=set(S[e[0]][lo:hi]);failure=sum(g[5][f[5][e[5][v]]]!=v for v in labels);bad+=failure
    if not failure:best=max(best,len(labels))
 cycles=set()
 def extend(root,at,visited,offset,lo,hi,codes):
  for e in adj[at]:
   if codes and e[6]==(codes[-1]^1):continue
   low=max(lo,e[2]-offset);high=min(hi,e[3]-offset)
   if low>=high:continue
   off=offset+e[4];path=codes+[e[6]]
   if e[1]==root:
    if 2<=len(path)<=8 and off==0:
     reverse=tuple(c^1 for c in path[::-1]);cycles.add(min(tuple(path),reverse))
   elif len(path)<8 and e[1]>root and e[1] not in visited:extend(root,e[1],visited|{e[1]},off,low,high,path)
   if len(cycles)>=69:return
 for root in range(len(S)):
  extend(root,root,{root},0,0,len(S[root]),[])
  if len(cycles)>=69:break
 offsets=collections.defaultdict(set)
 for h in H:offsets[h['i'],h['j']].add(h['offset'])
 return dict(passages=len(H),extras=sum(not exact(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=min(69,len(cycles)),noncommuting=nc,triangle_agreements=best,triangle_failures=bad)

def runs(S):
 runs=[];whole=[]
 for i,a in enumerate(S):
  for b in S[:i]:
   d=lcp(a,b)
   if not 0<d<min(len(a),len(b)):continue
   text=''.join('1' if a[t]==b[t] else '0' for t in range(d+1,min(len(a),len(b))))
   runs.extend(len(m.group()) for m in re.finditer('1+',text[:64]));whole.append(max((len(m.group()) for m in re.finditer('1+',text)),default=0))
 total=sum(runs)
 return dict(Lmax=max(runs,default=0),N4=sum(x>=4 for x in runs),N8=sum(x>=8 for x in runs),RF=sum(x for x in runs if x>=2)/total if total else None,whole_overlap_longest=max(whole,default=0),whole_overlap_pairs_ge8=sum(x>=8 for x in whole))
