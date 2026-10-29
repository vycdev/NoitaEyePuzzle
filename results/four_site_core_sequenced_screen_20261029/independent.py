"""Independent physical scatter decoder, scalar counters and observed-window check."""
import collections,math
def lcp(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def scatter(deck,U):
 # Map each physical source site forward through inverse of the stored pull.
 inverse=[0]*len(U)
 for dest,origin in enumerate(U):inverse[origin]=dest
 out=[None]*len(U)
 for origin,label in enumerate(deck):out[inverse[origin]]=label
 return out
def decode(q,states=False):
 k=q['key'];rs=set(k['read']);result=[];hist=[]
 for ciphertext in q['S']:
  deck=k['deck'][:];last=None;plain=[];history=[deck[:]]
  for c in ciphertext:
   if last is not None:assert deck.index(last) not in rs,'guard not inactive'
   a=next(i for i,site in enumerate(k['read']) if deck[site]==c);plain.append(a)
   deck=scatter(deck,k['actions'][a]);history.append(deck[:]);last=c
  result.append(plain);hist.append(history)
 return (result,hist) if states else result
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
def equal_windows(q,opening):
 plain,hist=decode(q,True);assert plain==q['pt'];seen={};checks=[]
 for i,a in enumerate(plain):
  for start in range(opening[i],len(a)-4):
   word=tuple(a[start:start+4]);before=hist[i][start];after=hist[i][start+4]
   positions={label:p for p,label in enumerate(before)};action=tuple(positions[label] for label in after)
   if word in seen:
    other=seen[word];assert action==other[2];checks.append(dict(i=other[0],start=other[1],j=i,other_start=start,length=4,different_states=hist[other[0]][other[1]]!=before))
   else:seen[word]=(i,start,action)
 return dict(equal_window_pairs=len(checks),different_state_pairs=sum(x['different_states'] for x in checks),examples=checks[:4])
