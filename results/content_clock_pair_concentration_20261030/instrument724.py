"""Independent clipped pair return instrument. Zero-based positions, inclusive endpoints."""
import itertools
PAIRS=list(itertools.combinations(range(9),2))
def literal(a,b,limit=64):
 n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),n)
 lo=d+1; hi=min(n,d+limit+1); runs=[]; start=None
 for i in range(lo,hi):
  if a[i]==b[i]:
   if start is None:start=i
  elif start is not None:
   runs.append((start,i-1));start=None
 if start is not None:runs.append((start,hi-1))
 hit=sum(a[i]==b[i] for i in range(lo,min(n,d+33)))
 return d, runs, hit, hi

def bits(a,b,limit=64):
 n=min(len(a),len(b)); unequal=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
 d=unequal[0] if unequal else n; lo=d+1; hi=min(n,d+limit+1)
 mask=sum((1<<(i-lo)) for i in range(lo,hi) if a[i]==b[i]); hit=(mask & ((1<<32)-1)).bit_count(); runs=[]
 while mask:
  first=(mask&-mask).bit_length()-1; shifted=mask>>first; length=0
  while shifted&1:length+=1;shifted>>=1
  runs.append((lo+first,lo+first+length-1));mask &= ~(((1<<length)-1)<<first)
 return d,runs,hit,hi

def measure(S,route=literal):
 assert len(S)==9
 pairs=[]
 for i,j in PAIRS:
  a,b=S[i],S[j]; d,runs,h,hi=route(a,b); full=route(a,b,max(len(a),len(b)))[1]
  maxima=max((e-s+1 for s,e in runs),default=0)
  rr=[{'start':s,'end':e,'length':e-s+1,'left_clipped':s==d+1,'right_clipped':e==hi-1,'right_boundary':'body_end' if hi==min(len(a),len(b)) else 'lag64'} for s,e in runs if e-s+1>=8]
  pairs.append({'pair':[i,j],'first_mismatch':d if d<min(len(a),len(b)) else None,'opportunities64':max(0,hi-d-1),'maximum':maxima,'runs':rr,'hits32':h,'full_maximum':max((e-s+1 for s,e in full),default=0)})
 maxima=sorted((p['maximum'] for p in pairs),reverse=True);hits=[p['hits32'] for p in pairs]; s=sum(hits); sortedhits=sorted(hits,reverse=True); top=sortedhits[0]
 fixed=hits[PAIRS.index((0,1))]+hits[PAIRS.index((6,8))] # verified separately before any census
 return {'pairs':pairs,'n4':sum(p['maximum']>=4 for p in pairs),'n8':sum(p['maximum']>=8 for p in pairs),'n13':sum(p['maximum']>=13 for p in pairs),'maximum':maxima[0],'rest':maxima[1], 'isolated8':maxima[0]>=8 and maxima[1]<=3,'isolated13':maxima[0]>=13 and maxima[1]<=3,'S2':s,'top2':[sum(sortedhits[:2]),s] if s else None,'fixed2':[fixed,s] if s else None,'top_pair_ties':[p['pair'] for p in pairs if p['hits32']==top] if s else [],'compare29_66':(sum(sortedhits[:2])*66>29*s)-(sum(sortedhits[:2])*66<29*s) if s else None,'full_maximum':max(p['full_maximum'] for p in pairs),'runs8':sum(len(p['runs']) for p in pairs),'runs13':sum(sum(r['length']>=13 for r in p['runs']) for p in pairs),'dominant_ties':[p['pair'] for p in pairs if p['maximum']==maxima[0]]}
