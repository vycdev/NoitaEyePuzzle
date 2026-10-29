#!/usr/bin/env python3
import collections,datetime,hashlib,itertools,json,math,pathlib,statistics,sys
from fractions import Fraction
O=pathlib.Path(__file__).resolve().parent; OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon19_covariant_forgetting_20261029/generated'); STAGES=('confound','screen','calibration','pilot');OPEN=(24,24,24,5,9,5,20,20,20);LENS=(98,102,117,101,136,123,118,119,113);BINS=((0,4),(4,8),(8,16),(16,32),(32,64)); NAMES=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements');THRESH=(18,13,4,69,119,25);AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def load(stage):
 # Explicit allowlist: exclude old H, values and any score or derived data.
 allow=('id','trial','stage','control','parent_id','S','pt','key','source_hash','key_hash','base_key_hash','language','book','trace','edits','structural_attempts')
 for line in (OLD/(stage+'_packets.jsonl')).open():
  q=json.loads(line); yield {k:q[k] for k in allow if k in q}
def pairs(S):
 out=[]
 for i,j in itertools.combinations(range(len(S)),2):
  x,y=S[i],S[j]; end=min(len(x),len(y));d=next((p for p in range(end) if x[p]!=y[p]),end); bits=[int(x[d+k]==y[d+k]) if 0<d<end and d+k<end else None for k in range(1,65)];out.append({'i':i,'j':j,'d':d,'bits':bits})
 return out
def streaming(S):
 h=[0]*64;o=[0]*64;hist=collections.Counter()
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j];d=0;n=min(len(a),len(b))
  while d<n and a[d]==b[d]:d+=1
  run=0
  for k in range(1,65):
   valid=0<d<n and d+k<n
   eq=valid and a[d+k]==b[d+k]
   if valid:o[k-1]+=1;h[k-1]+=eq
   if eq:run+=1
   elif run:hist[run]+=1;run=0
  if run:hist[run]+=1
 return h,o,dict(hist)
def summarize(pr):
 lag=[sum(p['bits'][k]==1 for p in pr) for k in range(64)];opp=[sum(p['bits'][k] is not None for p in pr) for k in range(64)];runs=[]
 for p in pr:
  n=0
  for b in p['bits']+[None]:
   if b==1:n+=1
   elif n:runs.append(n);n=0
 bins=[sum(lag[a:b]) for a,b in BINS]; opportunities=[sum(opp[a:b]) for a,b in BINS]; s=sum(bins[:4]); E=sum(bins[:2])/s if s else None
 m=[None]*4
 if s and all(opportunities[:4]):
  c=bins;o=opportunities;x=(2.5,6.5,12.5,24.5);w=o[:4];y=[math.log((c[i]+.5)/w[i]) for i in range(4)];W=sum(w);xb=sum(w[i]*x[i] for i in range(4))/W;yb=sum(w[i]*y[i] for i in range(4))/W;slope=sum(w[i]*(x[i]-xb)*(y[i]-yb) for i in range(4))/sum(w[i]*(x[i]-xb)**2 for i in range(4))
  if sum(c[1:4]) and sum(c[1:3]) and c[3]:ratio=(c[0]*sum(o[1:4])*o[3]*sum(c[1:3]))/(o[0]*sum(c[1:4])*c[3]*sum(o[1:3]))
  elif c[3]==0 and c[0] and sum(c[1:4]) and sum(c[1:3]):ratio='inf'
  else:ratio=None
  m=[c[0]/s,c[3]/s,slope,ratio]
 total=sum(lag);hist=collections.Counter(runs)
 return {'lag_counts':lag,'opportunities':opp,'bins':bins,'bin_opportunities':opportunities,'occupancies':[a/b if b else None for a,b in zip(bins,opportunities)],'S2':s,'E8':E,'marginals':m,'run_hist':dict(sorted(hist.items())),'Lmax':max(runs,default=0),'N4':sum(k>=4 for k in runs),'N8':sum(k>=8 for k in runs),'RF':sum(k for k in runs if k>=2)/total if total else None,'run_exact13':sum(k==13 for k in runs),'run_atleast13':sum(k>=13 for k in runs)}
def scalars(S):
 cs=[collections.Counter(s[cut:]) for s,cut in zip(S,OPEN)];n=sum(sum(c.values()) for c in cs);freq=sum(cs,collections.Counter());b=Fraction(83*sum(v*v for v in freq.values())-n*n,n); cross=sum((Fraction(cs[i][a])-Fraction(sum(cs[i].values()),83))*(Fraction(cs[j][a])-Fraction(sum(cs[j].values()),83)) for i in range(9) for j in range(i+1,9) for a in range(83));c6=Fraction(166,n)*cross
 return {'b':float(b),'b_fraction':str(b),'C6':float(c6),'C6_fraction':str(c6)}
def floors(S,H):
 maps=[dict(h['arrows']) for h in H];adj=collections.defaultdict(list);offsets=collections.defaultdict(set);noncomm=0
 for i,f in enumerate(maps):
  for j,g in enumerate(maps[:i]):
   a,b=H[i],H[j];ae=lambda z:(z['i'],z['j'],z['start'],z['other_start'],z['length']) in AE
   if ae(a) and ae(b):continue
   for x in f.keys()&g.keys():
    if g[x] in f and f[x] in g:noncomm+=f[g[x]]!=g[f[x]]
 for z,h in enumerate(H):
  f=maps[z];i,j=h['i'],h['j'];d=h['offset'];offsets[i,j].add(d)
  adj[i].append((j,h['start'],h['end'],d,f,2*z));adj[j].append((i,h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()},2*z+1))
 best=bad=0
 for a in range(9):
  for b,s,t,d,f,_ in adj[a]:
   for c,u,v,e,g,_ in adj[b]:
    if c==a:continue
    for dest,q,r,h,k,_ in adj[c]:
     if dest!=a or d+e+h:continue
     lo=max(s,u-d,q-d-e);hi=min(t,v-d,r-d-e)
     if lo>=hi:continue
     agree=fail=0
     for x in set(S[a][lo:hi]):
      if k[g[f[x]]]==x:agree+=1
      else:fail+=1
     bad+=fail
     if not fail:best=max(best,agree)
 count=0;nodes=0;cap=20000000
 def visit(root,at,seen,delta,lo,hi,first,last,depth):
  nonlocal count,nodes
  nodes+=1
  if nodes>cap:return
  for b,s,t,d,f,code in adj[at]:
   if code==last^1:continue
   low=max(lo,s-delta);high=min(hi,t-delta)
   if low>=high:continue
   if b==root:
    if depth+1<=8 and delta+d==0 and first<(code^1):count+=1
   elif depth+1<8 and b>root and b not in seen:visit(root,b,seen|{b},delta+d,low,high,first,code,depth+1)
   if nodes>cap or count>=69:return
 for root in range(9):
  for b,s,t,d,f,code in adj[root]:
   if b>root:visit(root,b,{root,b},d,s,t,code,code,1)
   if nodes>cap or count>=69:break
  if nodes>cap or count>=69:break
 vals=(len(H),sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in AE for h in H),max(map(len,offsets.values()),default=0),count,noncomm,best);hits={n:v>=t and not(n=='closures' and nodes>cap) and not(n=='triangle_agreements' and bad) for n,v,t in zip(NAMES,vals,THRESH)}
 return {'values':dict(zip(NAMES,vals)),'hits':hits,'joint':all(hits.values()),'closure_status':'UNKNOWN' if nodes>cap else 'AT_LEAST' if count>=69 else 'EXACT','triangle_failures':bad}
def direct_detector(S):
 # Deliberately simple rebuild on short inputs, exhaustive all possible starts.
 cuts=[max([0]+[next((p for p in range(min(len(s),len(t))) if s[p]!=t[p]),min(len(s),len(t))) for t in S[:i]]) for i,s in enumerate(S)];hits=[]
 for i,j in itertools.combinations(range(len(S)),2):
  x,y=S[i],S[j]
  for off in range(1-len(x),len(y)):
   lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
   for s in range(lo,hi-23):
    f={};g={};e=s;ident=0
    while e<hi and (x[e] not in f or f[x[e]]==y[e+off]) and (y[e+off] not in g or g[y[e+off]]==x[e]):
     f[x[e]]=y[e+off];g[y[e+off]]=x[e];ident+=x[e]==y[e+off];e+=1
    if e-s<24 or e-s-len(f)<3 or 4*ident>e-s:continue
    if s>lo and (x[s-1] not in f or f[x[s-1]]==y[s-1+off]) and (y[s-1+off] not in g or g[y[s-1+off]]==x[s-1]):continue
    hits.append({'i':i,'j':j,'start':s,'end':e,'other_start':s+off,'other_end':e+off,'offset':off,'length':e-s,'strength':e-s-len(f),'distinct':len(f),'literal_equalities':ident,'arrows':[[a,f[a]] for a in sorted(f)]})
 return hits
def tests():
 for n in range(10):
  for mask in itertools.product((0,1),repeat=n):
   a=[0,1]+[2]*n;b=[0,2]+[2 if z else 3 for z in mask];pr=pairs([a,b]);z=summarize(pr);h,o,r=streaming([a,b]);assert (z['lag_counts'],z['opportunities'],z['run_hist'])==(h,o,r)
 for pattern,expected in [([1]*13,(13,1)),([1]*17,(17,0)),([1]*8+[0]+[1]*5,(8,0)),([1]*64+[1]*5,(64,0))]:
  z=summarize(pairs([[0,1]+[2]*len(pattern),[0,2]+[2 if k else 3 for k in pattern]]));assert (z['Lmax'],z['run_exact13'])==expected
 z=summarize([{'bits':[1,None,1]+[None]*61}]);assert z['run_hist']=={1:2} and z['opportunities'][:3]==[1,0,1]
 z=summarize([{'bits':[0]*64}]);assert z['E8'] is None and z['RF'] is None and z['marginals']==[None]*4
 return 'PASS'
def sha(obj):return hashlib.sha256(json.dumps(obj,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def verify(q):
 assert q['stage'] in STAGES and not q['control'] and q['id']==q['key']['id'] and q['trial']==q['key']['trial'];assert q['language']==('en' if q['trial']%9<3 else 'fi') and q['book']['language']==q['language'];assert tuple(map(len,q['S']))==LENS and tuple(map(len,q['pt']))==LENS and len(q['trace'])==9
 assert sha(q['pt'])==q['source_hash'] and sha(q['key'])==q['key_hash'];assert all(type(c)==int and 0<=c<83 for body in q['S'] for c in body)
 assert sorted(q['key']['deck'])==list(range(83));assert len(set(q['key']['read']))==len(q['key']['read']);assert all(sorted(a)==list(range(83)) for a in q['key']['actions'])
def main():
 print(tests())
if __name__=='__main__':main()
