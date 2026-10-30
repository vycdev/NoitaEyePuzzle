import json,random,time,datetime,collections,math,sys
from pathlib import Path
P=Path(__file__).resolve().parent
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main')
T={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def dump(name,x): (P/name).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def norm(x):return json.dumps(json.loads(json.dumps(x,allow_nan=False)),sort_keys=True,separators=(',',':'))
def lcp(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def detect(S,minimum=24,cut='independent',quality_first=False):
 cuts=[max((lcp(s,t) for t in S[:i]),default=0) for i,s in enumerate(S)]; hits=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]; ci,cj=(cuts[i],cuts[j]) if cut=='independent' else (lcp(a,b),)*2
   for d in range(1-len(a),len(b)):
    lo=max(ci,cj-d,0,-d);hi=min(len(a),len(b)-d)
    if hi-lo<minimum:continue
    # Incremental right endpoint and reversible multisets for each diagonal.
    end=lo; prev=lo-1; f={};r={};freq={};same=0; candidates=[]
    for start in range(lo,hi):
     while end<hi:
      x,y=a[end],b[end+d]
      if (x in f and f[x]!=y) or (y in r and r[y]!=x):break
      f[x]=y;r[y]=x;freq[x]=freq.get(x,0)+1;same+=x==y;end+=1
     n=end-start
     if not quality_first:
      if end>prev and n>=minimum and 4*same<=n and n-len(f)>=3:
       hits.append(dict(i=i,j=j,start=start,end=end,other_start=start+d,other_end=end+d,offset=d,length=n,strength=n-len(f),distinct=len(f),literal_equalities=same,arrows=[list(t) for t in sorted(f.items())]))
      prev=end
     else:
      # Longest quality-passing prefix for this start, even if maximal fails quality.
      if n>=minimum:
       eq=0; seen=set();best=None
       for z in range(start,end):
        eq+=a[z]==b[z+d];seen.add(a[z]);length=z-start+1
        if length>=minimum and eq*4<=length and length-len(seen)>=3:best=z+1
       if best is not None:candidates.append((start,best))
     if start<end:
      x,y=a[start],b[start+d];freq[x]-=1;same-=x==y
      if not freq[x]:del freq[x];del f[x];del r[y]
     else:end=start+1
    if quality_first:
     furthest=-1
     for start,end in candidates:
      if end<=furthest:continue
      furthest=end; pairs=sorted(set(zip(a[start:end],b[start+d:end+d]))); n=end-start;eq=sum(x==y for x,y in zip(a[start:end],b[start+d:end+d]))
      hits.append(dict(i=i,j=j,start=start,end=end,other_start=start+d,other_end=end+d,offset=d,length=n,strength=n-len(pairs),distinct=len(pairs),literal_equalities=eq,arrows=[list(t) for t in pairs]))
 return sorted(hits,key=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']))
def canon(H):return sorted(H,key=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']))
def eye():
 m=json.loads(Path('data/derived/messages.json').read_text())['messages'];return [m[f'{side}{n}']['values'][1:] for n in range(1,6) for side in (('east','west') if n<5 else ('east',))]
def fixture(k,n=24):
 rng=random.Random(565+k*100+n);S=[]
 for z in range(k):
  a=[z]+rng.sample([x for x in range(40) if x!=z],n-4);a+=a[:3]; b=[x+40 for x in a];S.extend([a,b])
 return S

# Independent graph recount from step 559; discovery above is newly written.
def decide(g,threshold=T):
 out={}
 for name,minimum in threshold.items():
  if name=='closures' and (g['closure_status']=='UNKNOWN' or (g['closure_status']=='AT_LEAST' and g[name]<minimum)):out[name]=None
  else:out[name]=g[name]>=minimum and (name!='triangle_agreements' or g['triangle_failures']==0)
 joint=False if False in out.values() else None if None in out.values() else True
 return {'hits':out,'joint':joint}
def truth():
 rows=[]; base=dict(T,closure_status='EXACT',triangle_failures=0)
 for name,t in T.items():
  for d in (-1,0,1):
   g=dict(base);g[name]=t+d; expected={n:(False if n==name and d==-1 else True) for n in T}
   rows.append({'case':f'{name} {d:+}', 'input':g,'expected':{'hits':expected,'joint':d>=0}})
 for name,updates,expect in [('unknown',{'closure_status':'UNKNOWN'},None),('lower_bound',{'closure_status':'AT_LEAST','closures':68},None),('conflict',{'triangle_failures':1},False)]:
  g=dict(base,**updates); e={n:True for n in T};e['closures' if name!='conflict' else 'triangle_agreements']=expect
  rows.append({'case':name,'input':g,'expected':{'hits':e,'joint':expect}})
 for row in rows:
  row['actual']=decide(row['input']);assert eq(row['actual'],row['expected']),row
 mutations=[]
 for a,b in itertools.combinations(T,2):
  mutated=dict(T);mutated[a],mutated[b]=T[b],T[a]
  detected=any(not eq(decide(r['input'],mutated),r['expected']) for r in rows)
  mutations.append({'swap':[a,b],'expected':True,'actual':detected});assert eq(detected,True)
 return {'rows':rows,'mutations':mutations,'expected_rows':21,'expected_mutations_detected':15}
def count(S,H):
 maps=[dict(h['arrows']) for h in H]; offsets=collections.defaultdict(set); adj=collections.defaultdict(list); directed=[]
 extra=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHORS for h in H]
 for i,(h,m) in enumerate(zip(H,maps)):
  offsets[h['i'],h['j']].add(h['offset'])
  f=(h['i'],h['j'],h['start'],h['end'],h['offset'],m,2*i)
  b=(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in m.items()},2*i+1)
  for edge in (f,b):adj[edge[0]].append(edge);directed.append(edge)
 nc=0
 for i,f in enumerate(maps):
  for j in range(i):
   g=maps[j]
   if not (extra[i] or extra[j]):continue
   for x in f.keys() & g.keys():
    if g[x] in f and f[x] in g: nc+=f[g[x]]!=g[f[x]]
 best=bad=0
 for e in directed:
  a,b,lo,hi,d,f,_=e
  for v in adj[b]:
   if v[1]==a:continue
   for w in adj[v[1]]:
    if w[1]!=a or d+v[4]+w[4]!=0:continue
    l=max(lo,v[2]-d,w[2]-d-v[4]);h=min(hi,v[3]-d,w[3]-d-v[4])
    if l>=h:continue
    values=[w[5][v[5][f[x]]]==x for x in set(S[a][l:h])]
    bad+=sum(not x for x in values)
    if all(values):best=max(best,len(values))
 # Enumerate simple cycles once, with root as smallest vertex and directed-edge reversal deduplication.
 found=0; nodes=0; unknown=False
 def visit(root,vertex,seen,shift,low,high,first,previous,depth):
  nonlocal found,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for e in adj[vertex]:
   if e[6]==(previous^1):continue
   l=max(low,e[2]-shift); h=min(high,e[3]-shift)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):found+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:
    visit(root,e[1],seen|{e[1]},shift+e[4],l,h,first,e[6],depth+1)
   if unknown or found>=70:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or found>=70:break
  if unknown or found>=70:break
 return {'passages':len(H),'extras':sum(extra),'max_offsets':max(map(len,offsets.values()),default=0),'closures':found,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT','noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad}
def controls():
 expected={'eye_passages':18,'eye_anchors':5,'k0':0,'k3':3,'k10':10,'shuffle':0,'short':0}; dump('CONTROL_EXPECTED.json',expected)
 H=detect(eye()); anch=sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) in ANCHORS for h in H)
 actual={'eye_passages':len(H),'eye_anchors':anch}
 for k in (0,3,10):actual['k'+str(k)]=len(detect(fixture(k)))
 S=fixture(10); rng=random.Random(56599)
 for s in S:rng.shuffle(s)
 actual['shuffle']=len(detect(S));actual['short']=len(detect(fixture(1,23)))
 dump('CONTROLS.json',{'expected':expected,'actual':actual,'pass':norm(expected)==norm(actual)})
 print(actual,flush=True);return actual==expected
if __name__=='__main__':
 clock('stage1_start');ok=controls();clock('stage1_pass' if ok else 'FAILED_CONTROL');sys.exit(0 if ok else 2)
