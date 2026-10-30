"""Step 663 independent counters; inputs are synthetic ciphertext and canonical alignments."""
from collections import defaultdict
from itertools import combinations
REFERENCE=frozenset(((6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)))
BOUNDS=(0,4,8,16,32,64)
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
def ref(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in REFERENCE

def lag(seq,bug=False):
 hits=[0]*64;op=[0]*64
 for x,y in combinations(seq,2):
  n=min(len(x),len(y));d=next((i for i in range(n) if x[i]!=y[i]),n)
  if d==0 or d==n:continue
  for t in range(d+1,min(n,d+65)):
   lag=t-d-1;op[lag]+=1;hits[lag]+=int(x[t if not bug else t-1]==y[t if not bug else t-1])
 return hits,op

def graph(seq,passages,cap=20000000):
 maps=[dict(p['arrows']) for p in passages]; comm=0
 for i,j in combinations(range(len(passages)),2):
  if ref(passages[i]) and ref(passages[j]):continue
  a,b=maps[i],maps[j]
  for x in a.keys() & b.keys():
   if b[x] in a and a[x] in b:comm+=int(a[b[x]]!=b[a[x]])
 arcs=[];pair_offsets=defaultdict(set)
 for n,p in enumerate(passages):
  a,b=p['i'],p['j'];d=p['offset'];m=maps[n];pair_offsets[a,b].add(d)
  arcs.extend(((a,b,p['start'],p['end'],d,m,2*n),(b,a,p['other_start'],p['other_end'],-d,{y:x for x,y in m.items()},2*n+1)))
 adjacent=defaultdict(list)
 for a in arcs:adjacent[a[0]].append(a)
 triangle=conflicts=0
 for e in arcs:
  for f in adjacent[e[1]]:
   if f[1]==e[0]:continue
   for g in adjacent[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
    begin=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);end=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    if begin>=end:continue
    labels=set(seq[e[0]][begin:end]);failure=sum(g[5][f[5][e[5][x]]]!=x for x in labels);conflicts+=failure
    if not failure:triangle=max(triangle,len(labels))
 total=visits=0;unknown=False
 def walk(root,at,seen,shift,start,end,first,last,depth):
  nonlocal total,visits,unknown
  visits+=1
  if visits>cap:unknown=True;return
  for e in adjacent[at]:
   if e[6]==(last^1):continue
   low=max(start,e[2]-shift);high=min(end,e[3]-shift)
   if low>=high:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):total+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:
    walk(root,e[1],seen|{e[1]},shift+e[4],low,high,first,e[6],depth+1)
   if total>=69 or unknown:return
 for root in range(len(seq)):
  for e in adjacent[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if total>=69 or unknown:break
  if total>=69 or unknown:break
 return dict(passages=len(passages),extras=sum(not ref(p) for p in passages),max_offsets=max(map(len,pair_offsets.values()),default=0),closures=total,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if total>=69 else 'EXACT',noncommuting=comm,triangle_agreements=triangle,triangle_failures=conflicts)

def classify(r):
 checks={name:r[name]>=value for name,value in FLOORS.items()};checks['closures'] &= r['closure_status']!='UNKNOWN';checks['triangle_agreements'] &= r['triangle_failures']==0
 r['floor_hits']=checks;r['J5']=all(checks.values());c=r['bin_hits'];o=r['bin_opportunities']
 r['C5']=bool(r['J5'] and r['doubles']==0 and 45<=r['S2']<=95 and o[0] and o[1] and 144*c[0]<=6*o[0] and 144*c[1]>=8*o[1]);return r

def measure(p,bug=False,cap=20000000):
 s=p['S'];h=p['H'];v=graph(s,h,cap);hits,op=lag(s,bug);v.update(lag_counts=hits,opportunities=op,bin_hits=[sum(hits[BOUNDS[i]:BOUNDS[i+1]]) for i in range(5)],bin_opportunities=[sum(op[BOUNDS[i]:BOUNDS[i+1]]) for i in range(5)],doubles=sum(x==y for z in s for x,y in zip(z,z[1:])),S2=sum(hits[:32]));v['E8']=sum(hits[:8])/v['S2'] if v['S2'] else None;return classify(v)
