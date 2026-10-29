"""Separate forward-location simulator and independent numeric counters."""
import collections,math

def lcp(a,b):
 return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def physical(k,seq,decode=True):
 # Store label -> position; scatter every gather action through its inverse.
 if k['id']=='TB3':
  pos={v:i for i,v in enumerate(k['deck'])};out=[]
  for v in seq:
   a=k['read'].index(pos[v]) if decode else v
   out.append(a if decode else next(c for c,p in pos.items() if p==k['read'][a]))
   inv={p:j for j,p in enumerate(k['actions'][a])};pos={c:inv[p] for c,p in pos.items()}
  return out,0,[]
 def init():return {v:i for i,v in enumerate(k['deck'])}
 def move(pos,U):
  inverse=[0]*83
  for destination,origin in enumerate(U):inverse[origin]=destination
  return {label:inverse[place] for label,place in pos.items()}
 pos=init();reference=init();out=[];states=[];pending=[];hashes=[]
 level=0;wordlen=0;previousWord=-1;lastReset=-8;prevToken=-1;lastFace=-1;guards=0
 for t,v in enumerate(seq):
  if k['id']=='VR':
   pos=init();live={e['at']:e['a'] for e in pending}
   for u in range(t):pos=move(pos,k['actions'][live[u]] if u in live else k['S'])
  sites=[k['frames'][level][p] for p in k['read']] if k['id']=='ER3' else k['read'][:]
  if lastFace in pos and pos[lastFace] in sites:
   at=sites.index(pos[lastFace]);site=next(p for p in k['guard_order'] if p not in set(sites) and p!=pos[lastFace]);sites[at]=site;guards+=1
  a=sites.index(pos[v]) if decode else v;c=next(c for c,p in pos.items() if p==sites[a]);out.append(a if decode else c)
  states.append(dict(t=t,a=a,c=c,sites=sites,deck=[next(c for c,q in pos.items() if q==p) for p in range(83)],reference=[next(c for c,q in reference.items() if q==p) for p in range(83)],level=level,wordlen=wordlen,previousWord=previousWord,lastReset=lastReset,prevToken=prevToken,lastFace=lastFace,pending=[e.copy() for e in pending],hashes=hashes[:]))
  reference=move(reference,k['S'])
  if k['id']=='ER3':pos=move(pos,k['actions'][a]);level=min(6,max(0,level+k['charge'][a]))
  if k['id']=='VR':
   pending.append(dict(at=t,a=a,until=t+k['ttl'][a]+1));pending=[e for e in pending if e['until']>t+1]
  if k['id']=='WH2':
   pos=move(pos,k['actions'][a])
   if a==k['space']:
    if previousWord==k['parities'][0] and wordlen%2==k['parities'][1] and t+1-lastReset>=8:pos=reference.copy();lastReset=t+1
    previousWord=wordlen%2;wordlen=0
   else:wordlen+=1
  if k['id']=='MIN8':
   pos=move(pos,k['actions'][a])
   if prevToken>=0:
    hashes=(hashes+[k['bigram_hash'][prevToken][a]])[-8:]
    if len(hashes)==8 and all(hashes[-1]<h for h in hashes[:-1]):pos=reference.copy()
  prevToken=a;lastFace=c
 return out,guards,states

def independent_lags(S):
 counts=[0]*64;opp=[0]*64
 for i,a in enumerate(S):
  for b in S[:i]:
   diff=[t for t in range(min(len(a),len(b))) if a[t]!=b[t]]
   if not diff or diff[0]==0:continue
   for t in range(diff[0]+1,min(diff[0]+65,len(a),len(b))):
    k=t-diff[0]-1;opp[k]+=1;counts[k]+=int(a[t]==b[t])
 return counts,opp

def expected_deviance(counts,opportunities):
 total=sum(counts[:4])
 if not total:return 1000000.
 observed=[66*x/total for x in counts[:4]];w=[opportunities[0]*14/31,*opportunities[1:4]];expected=[66*x/sum(w) for x in w]
 return max(0.,2*math.fsum(x*math.log(x/e)-x+e if x else e for x,e in zip(observed,expected)))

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
