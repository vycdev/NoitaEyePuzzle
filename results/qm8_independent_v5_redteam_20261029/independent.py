"""Separate forward-location simulator and independent numeric counters."""
import collections,math

def lcp(a,b):
 return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def physical(k,seq,decode=True):
 # State stores a label's physical site, rather than the codec's site->label deck.
 pos={v:i for i,v in enumerate(k['deck'])};hist=[];recent=[];pending=[-1]*4;out=[];guards=0;states=[]
 for t,v in enumerate(seq):
  sites=k['read'][:]
  if k['id']=='TS4':
   for a in hist:sites=[k['fast'][a][p] for p in sites]
  banned=recent[:] if k['id']=='HG4' else recent[-1:]
  for c in banned:
   p=pos[c]
   if p in sites:
    j=next(j for j in range(83) if j not in sites and all(pos[b]!=j for b in banned));other=next(x for x in pos if pos[x]==j);pos[c],pos[other]=j,p;guards+=1
  a=sites.index(pos[v]) if decode else v;c=next(x for x in pos if pos[x]==sites[a]);out.append(a if decode else c)
  states.append(dict(t=t,a=a,c=c,sites=sites,deck=[next(x for x in pos if pos[x]==p) for p in range(83)],pending=pending[:],history=hist[:]))
  if k['id']=='D4':
   inv={p:j for j,p in enumerate(k['S'])};pos={x:inv[p] for x,p in pos.items()};old=pending.pop(0);pending.append(a)
   if old>=0:
    for x,y in k['pairs'][old]:pos={c:y if p==x else x if p==y else p for c,p in pos.items()}
  else:
   inv={p:j for j,p in enumerate(k['actions'][a])};pos={x:inv[p] for x,p in pos.items()}
  hist=(hist+[a])[-4:];recent=(recent+[c])[-4:]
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

def action_law(k):
 if k['id']=='TB3':return
 q=k['quarantine'];active=[p for p in k['F'] if p not in q]
 assert len(q)==4 and not set(q)&set(k['read'])
 for a,p in enumerate(k['read']):
  if k['id'].startswith('QM'):
   U=k['activeS'][:]
   for region,pairs in zip([active,k['N']],k['mixes'][a]):
    assert all(x in region and y in region and x!=y for x,y in pairs)
    for x,y in pairs[:k['mix_count']]:U[x],U[y]=U[y],U[x]
  else:
   old=k['tc_actions'][a];U=list(range(83));unseen=set(range(83))
   # Erase FIFO coordinates independently by enumerating complete TC cycles.
   while unseen:
    cycle=[];t=min(unseen)
    while t not in cycle:cycle.append(t);unseen.remove(t);t=old[t]
    kept=[v for v in cycle if v not in q]
    for i,v in enumerate(kept):U[v]=kept[(i+1)%len(kept)]
  j=U.index(p);U[j]=q[0]
  for i in range(3):U[q[i]]=q[i+1]
  U[q[3]]=p;assert U==k['actions'][a];assert sorted(U)==list(range(83))
  assert U[q[3]]==p and all(U[q[i]]==q[i+1] for i in range(3))

def marginal_recount(lag,op):
 edges=((0,4),(4,8),(8,16),(16,32));c=[sum(lag[a:b]) for a,b in edges];o=[sum(op[a:b]) for a,b in edges];total=sum(c)
 if total==0 or min(o)==0:return [None]*4
 x=(2.5,6.5,12.5,24.5);y=[math.log((v+.5)/n) for v,n in zip(c,o)];w=sum(o);sx=sum(o[i]*x[i] for i in range(4));sy=sum(o[i]*y[i] for i in range(4));sxx=sum(o[i]*x[i]*x[i] for i in range(4));sxy=sum(o[i]*x[i]*y[i] for i in range(4));slope=(w*sxy-sx*sy)/(w*sxx-sx*sx)
 e=(c[0]/o[0])/(sum(c[1:])/sum(o[1:])) if sum(c[1:]) else None
 f=(c[3]/o[3])/(sum(c[1:3])/sum(o[1:3])) if sum(c[1:3]) else None
 ratio=e/f if e is not None and f else (math.inf if e and f==0 else None)
 return [c[0]/total,c[3]/total,slope,ratio]
