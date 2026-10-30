"""Independent lag counter and frozen decision predicate, step 678."""
from itertools import combinations

def lag_arrays(messages):
 hits=[0]*64; opportunities=[0]*64
 for left,right in combinations(messages,2):
  end=min(len(left),len(right)); first=0
  while first<end and left[first]==right[first]: first+=1
  if not first or first==end: continue
  for lag in range(1,65):
   t=first+lag
   if t>=end: break
   opportunities[lag-1]+=1
   if left[t]==right[t]: hits[lag-1]+=1
 return hits,opportunities

def literal_arrays(messages):
 hits=[]; opportunities=[]
 for lag in range(1,65):
  paircount=match=0
  for i in range(len(messages)):
   for j in range(i):
    a,b=messages[i],messages[j]; n=min(len(a),len(b))
    dif=[x for x in range(n) if a[x]!=b[x]]
    if dif and dif[0]>0 and dif[0]+lag<n:
     paircount+=1;match+=a[dif[0]+lag]==b[dif[0]+lag]
  hits.append(match);opportunities.append(paircount)
 return hits,opportunities

def decisions(struct,hits,opps,doubles):
 cuts={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
 floors={k:struct[k]>=v for k,v in cuts.items()}
 floors['closures'] &= struct['closure_status']!='UNKNOWN'
 floors['triangle_agreements'] &= struct['triangle_failures']==0
 joint=all(floors.values()); s2=sum(hits[:32]); early=(sum(hits[:4]),sum(opps[:4])); late=(sum(hits[4:8]),sum(opps[4:8]))
 c5=bool(joint and doubles==0 and 45<=s2<=95 and early[1]>0 and late[1]>0 and 144*early[0]<=6*early[1] and 144*late[0]>=8*late[1])
 return floors,joint,c5

def graph(messages, passages, limit=20000000):
 from collections import defaultdict
 from discovery678 import triangle
 reserved={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 def is_reserved(h): return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in reserved
 adj=defaultdict(list); offsets=defaultdict(set); maps=[dict(h['arrows']) for h in passages]; noncomm=0
 for i,h in enumerate(passages):
  offsets[h['i'],h['j']].add(h['offset']); f=maps[i]
  for j in range(i):
   if is_reserved(h) and is_reserved(passages[j]):continue
   g=maps[j]
   for x in f.keys() & g.keys():
    if f[x] in g and g[x] in f and f[g[x]]!=g[f[x]]: noncomm+=1
  adj[h['i']].append((h['j'],h['start'],h['end'],h['offset'],2*i))
  adj[h['j']].append((h['i'],h['other_start'],h['other_end'],-h['offset'],2*i+1))
 best,bad=triangle(messages,passages); nodes=0; closed=0; unknown=False
 def visit(root,here,seen,offset,lo,hi,first,last,depth):
  nonlocal nodes,closed,unknown
  nodes+=1
  if nodes>limit: unknown=True; return
  for to,a,b,shift,code in adj[here]:
   if code==last^1:continue
   start=max(lo,a-offset);end=min(hi,b-offset)
   if start>=end:continue
   if to==root:
    if depth+1<=8 and offset+shift==0 and first<(code^1):closed+=1
   elif depth+1<8 and to>root and to not in seen:
    visit(root,to,seen|{to},offset+shift,start,end,first,code,depth+1)
   if closed>=69 or unknown:return
 for root in range(9):
  for to,lo,hi,offset,code in adj[root]:
   if to>root:visit(root,to,{root,to},offset,lo,hi,code,code,1)
   if closed>=69 or unknown:break
  if closed>=69 or unknown:break
 return {'passages':len(passages),'extras':sum(not is_reserved(h) for h in passages),'max_offsets':max((len(x) for x in offsets.values()),default=0),'closures':closed,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if closed>=69 else 'EXACT','noncommuting':noncomm,'triangle_agreements':best,'triangle_failures':bad}

def measure(packet):
 S=packet['S'];z=graph(S,packet['H']);hits,opp=lag_arrays(S);assert (hits,opp)==literal_arrays(S)
 spans=((0,4),(4,8),(8,16),(16,32),(32,64));bins=[[sum(hits[a:b]),sum(opp[a:b])] for a,b in spans]
 doubles=sum(a==b for seq in S for a,b in zip(seq,seq[1:]));floors,joint,c5=decisions(z,hits,opp,doubles);s2=sum(hits[:32])
 upper=joint or (z['closure_status']=='UNKNOWN' and all(v for k,v in floors.items() if k!='closures'))
 e,l=bins[:2]; c_upper=bool(upper and doubles==0 and 45<=s2<=95 and e[1] and l[1] and 144*e[0]<=6*e[1] and 144*l[0]>=8*l[1])
 z.update(hits=floors,joint=joint,joint_upper=upper,C5=c5,C5_upper=c_upper,id=packet['id'],trial=packet['trial'],language=packet['language'],book=packet['book'],S2=s2,E8=sum(hits[:8])/s2 if s2 else None,doubles=doubles,lag_counts=hits,opportunities=opp,bins=bins,occupancies=[a/b if b else None for a,b in bins])
 return z
