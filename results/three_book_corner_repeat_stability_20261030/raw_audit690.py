#!/Users/vycdev/eyeloop/venv/bin/python
"""Literal independent slow floor and lag reconstruction for sampled packets."""
import collections,itertools
BASE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def lags(seqs):
 hits=[0]*64; opp=[0]*64
 for i,j in itertools.combinations(range(len(seqs)),2):
  a,b=seqs[i],seqs[j];lim=min(len(a),len(b));prefix=0
  while prefix<lim and a[prefix]==b[prefix]:prefix+=1
  if prefix==0 or prefix==lim:continue
  for k in range(64):
   z=prefix+1+k
   if z<lim:opp[k]+=1;hits[k]+=a[z]==b[z]
 return hits,opp

def floors(seq,H):
 maps=[dict(h['arrows']) for h in H];fixed=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) in BASE for h in H]
 noncommute=0
 for i,j in itertools.combinations(range(len(H)),2):
  if fixed[i] and fixed[j]:continue
  a,b=maps[i],maps[j]
  for x in a.keys() & b.keys():
   if a[x] in b and b[x] in a:noncommute+=int(a[b[x]]!=b[a[x]])
 # Directed orientations preserve position intervals and inverse maps.
 directed=[]
 for i,h in enumerate(H):
  f=maps[i];directed.extend([(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*i+1)])
 bysource=collections.defaultdict(list)
 for e in directed:bysource[e[0]].append(e)
 triangle=bad=0
 for e in directed:
  for f in bysource[e[1]]:
   if f[1]==e[0]:continue
   for g in bysource[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
    symbols=set(seq[e[0]][lo:hi]) if lo<hi else set()
    failures=sum(g[5][f[5][e[5][x]]]!=x for x in symbols);bad+=failures
    if failures==0:triangle=max(triangle,len(symbols))
 # Enumerate simple oriented body cycles using interval intersection, deduplicate reversals.
 closures=0
 def walk(root,body,visited,offset,lo,hi,first,last,depth):
  nonlocal closures
  for e in bysource[body]:
   if closures>=69:return
   if e[6]==(last^1):continue
   l=max(lo,e[2]-offset);h=min(hi,e[3]-offset)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and offset+e[4]==0 and first<(e[6]^1):closures+=1
   elif depth+1<8 and e[1]>root and e[1] not in visited:
    walk(root,e[1],visited|{e[1]},offset+e[4],l,h,first,e[6],depth+1)
 for root in range(len(seq)):
  for e in bysource[root]:
   if e[1]>root and closures<69:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
 return {'passages':len(H),'extras':sum(not x for x in fixed),'closures':closures,'closure_status':'AT_LEAST' if closures>=69 else 'EXACT','noncommuting':noncommute,'triangle_agreements':triangle,'triangle_failures':bad}

def audit(p,r):
 h,o=lags(p['S']);assert h==r['lag_counts'] and o==r['opportunities']; assert sum(h[:32])==r['S2']
 assert sum(a==b for seq in p['S'] for a,b in zip(seq,seq[1:]))==r['doubles']
 f=floors(p['S'],p['H'])
 for k,v in f.items():assert v==r[k],(k,v,r[k],p['trial'],p['id'])
 return True

def rediscover(seqs):
 # Independent literal maximal bijection windows; no ciphertext-label graph edges.
 cuts=[]
 for i,s in enumerate(seqs):
  lengths=[]
  for other in seqs[:i]:
   k=0
   while k<min(len(s),len(other)) and s[k]==other[k]:k+=1
   lengths.append(k)
  cuts.append(max(lengths,default=0))
 found=[]
 for i in range(len(seqs)):
  for j in range(i+1,len(seqs)):
   a,b=seqs[i],seqs[j]
   for delta in range(1-len(a),len(b)):
    lo=max(0,-delta,cuts[i],cuts[j]-delta);hi=min(len(a),len(b)-delta)
    if hi-lo<24:continue
    prior_end=-1
    for start in range(lo,hi):
     forward={};reverse={};equal=0;end=start
     while end<hi:
      x,y=a[end],b[end+delta]
      if (x in forward and forward[x]!=y) or (y in reverse and reverse[y]!=x):break
      forward[x]=y;reverse[y]=x;equal+=int(x==y);end+=1
     length=end-start
     if end!=prior_end and length>=24 and equal*4<=length and length-len(forward)>=3:
      found.append({'i':i,'j':j,'start':start,'end':end,'other_start':start+delta,'other_end':end+delta,'offset':delta,'length':length,'strength':length-len(forward),'distinct':len(forward),'literal_equalities':equal,'arrows':[list(p) for p in sorted(forward.items())]})
     prior_end=end
 return found
