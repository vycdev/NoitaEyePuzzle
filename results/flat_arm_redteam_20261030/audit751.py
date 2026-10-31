"""Step751 specification-built instrument. No producer imports."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[name]='1'
import ctypes as C, json, pathlib, hashlib, datetime, collections, math, itertools, statistics, time
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; ROOT=D.parents[1]
START=datetime.datetime(2026,10,30,23,14,56,tzinfo=datetime.timezone.utc)
L=[98,102,117,101,136,123,118,119,113]; OPEN=[24,24,24,5,9,5,20,20,20]; OFF=[0,98,200,317,418,554,677,795,914]
ARMS=['K0','SWAP_CROSS_025','SHUFFLE_LEAK_020','K0_LOW','R_6_3']
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(v):return hashlib.sha256(canon(v).encode()).hexdigest()
def save(name,v):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=stage,utc=now.isoformat(),charged_seconds=(now-START).total_seconds());
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(v)+'\n')
 assert v['charged_seconds']<14400,'hard deadline';return v
class Hit(C.Structure):_fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
lib=C.CDLL(str(G/'core751.dylib'))
I=C.POINTER(C.c_int);lib.discover.argtypes=[I,C.POINTER(Hit),C.c_int];lib.algebra.argtypes=[I,C.POINTER(Hit),C.c_int,C.POINTER(C.c_int64)]
lib.encode751.argtypes=[I,C.c_int,I,I,I,I,C.c_int,C.c_int,C.c_int,C.c_int,I]
lib.physical751.argtypes=[I,C.c_int,I,I,I,I,C.c_int,C.c_int,C.c_int,I]
def ints(xs):return (C.c_int*len(xs))(*xs)
def detect(S):
 data=ints(sum(S,[]));hs=(Hit*4096)();n=lib.discover(data,hs,4096);assert n>=0
 return [dict(i=h.i,j=h.j,start=h.s,end=h.t,other_start=h.u,other_end=h.v,offset=h.d,length=h.n,strength=h.rich,distinct=h.n-h.rich,literal_equalities=h.literal,arrows=[[x,h.f[x]] for x in range(83) if h.f[x]>=0]) for h in hs[:n]]
def hit(h):
 a=Hit();
 for k,v in zip(['i','j','s','t','u','v','d','n','rich','literal'],[h['i'],h['j'],h['start'],h['end'],h['other_start'],h['other_end'],h['offset'],h['length'],h['strength'],h['literal_equalities']]):setattr(a,k,v)
 for x in range(83):a.f[x]=-1
 for x,y in h['arrows']:a.f[x]=y
 return a
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def graph(H,bfs=False):
 if bfs:
  adj=[set() for _ in range(1027)]
  for h in H:
   for t in range(h['length']):
    a=OFF[h['i']]+h['start']+t;b=OFF[h['j']]+h['other_start']+t;adj[a].add(b);adj[b].add(a)
  seen=set();sizes=[]
  for a in range(1027):
   if a in seen:continue
   seen.add(a);q=[a]
   for b in q:
    for c in adj[b]:
     if c not in seen:seen.add(c);q.append(c)
   sizes.append(len(q))
 else:
  p=list(range(1027));sz=[1]*1027
  def root(a):
   while p[a]!=a:p[a]=p[p[a]];a=p[a]
   return a
  for h in H:
   for t in range(h['length']):
    a=root(OFF[h['i']]+h['start']+t);b=root(OFF[h['j']]+h['other_start']+t)
    if a!=b:
     if sz[a]<sz[b]:a,b=b,a
     p[b]=a;sz[a]+=sz[b]
  sizes=[sz[a] for a in range(1027) if p[a]==a]
 non=sorted(x for x in sizes if x>1);R=sum(non);J=len(non)
 return dict(R=R,J=J,M=R-J,sizes=non,component_histogram={str(k):v for k,v in sorted(collections.Counter(sizes).items())})
def events(r):
 band=45<=r['S2']<=95;v=r['joint'] and band and r['occupancy'][0]<=6/144 and r['occupancy'][1]>=8/144
 return dict(band=band,C5=v,C5_b=v and r['b']>=110.904,C5B15=v and abs(r['b']-110.904)<=15,TRIPLE=v and abs(r['b']-110.904)<=15 and r['total']<=150,point=r['R']>=363 and r['J']>=111 and r['M']>=252,E=v and r['R']>=363 and r['J']>=111 and r['M']>=252)
def score(q,rediscover=True):
 S=q['S'];assert list(map(len,S))==L and all(0<=x<83 for s in S for x in s)
 H=detect(S) if rediscover else q['H'];r=graph(H);data=ints(sum(S,[]));hs=(Hit*len(H))(*(hit(h) for h in H));out=(C.c_int64*8)();lib.algebra(data,hs,len(H),out)
 r.update(dict(zip(['passages','extras','closures','closure_code','noncommuting','triangle_agreements','triangle_failures','closure_nodes'],map(int,out))))
 r['closure_status']=['EXACT','AT_LEAST','UNKNOWN'][r.pop('closure_code')]
 r['hits']={k:r[k]>=v and not(k=='closures' and r['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and r['triangle_failures']) for k,v in FLOORS.items()};r['joint']=all(r['hits'].values())
 counts=[0]*64;opp=[0]*64;runs=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=S[i],S[j];d=lcp(a,b);run=0
  if not 0<d<min(len(a),len(b)):continue
  for g in range(1,65):
   t=d+g
   if t>=min(len(a),len(b)):break
   opp[g-1]+=1;eq=a[t]==b[t];counts[g-1]+=eq
   if eq:run+=1
   elif run:runs.append(run);run=0
  if run:runs.append(run)
 r['lag_counts']=counts;r['opportunities']=opp;r['S2']=sum(counts[:32]);r['E8']=sum(counts[:8])/r['S2'] if r['S2'] else None
 r['occupancy']=[sum(counts[a:b])/sum(opp[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 r['Lmax']=max(runs,default=0);r['runs13']=int(r['Lmax']>=13)
 raw=[0]*63;removed=[0]*63;trie={};uid=0;nodes=[]
 for s in S:
  prev=-1;ids=[]
  for x in s:
   key=prev,x
   if key not in trie:trie[key]=uid;uid+=1
   prev=trie[key];ids.append(prev)
  nodes.append(ids)
 multiplicity=collections.Counter(x for ids in nodes for x in ids)
 for g in range(2,65):
  seen=set();retained=0
  for i,s in enumerate(S):
   for t in range(len(s)-g):
    if s[t]==s[t+g]:
     raw[g-2]+=1;seen.add((nodes[i][t],nodes[i][t+g]));retained+=multiplicity[nodes[i][t+g]]==1
  removed[g-2]=retained
 r.update(raw=raw,removed=removed,total=sum(raw[:11]),total64=sum(raw),removed_total=sum(removed[:11]),removed_total64=sum(removed))
 labels=collections.Counter(x for s,o in zip(S,OPEN) for x in s[o:]);n=sum(labels.values());r['b']=(83*sum(v*v for v in labels.values())-n*n)/n
 r['doubles']=sum(x==y for s in S for x,y in zip(s,s[1:]));r['mean_class']=r['R']/r['J'] if r['J'] else None;r['classes_above5']=sum(x>5 for x in r['sizes'])
 r.update(events(r));r.update({k:q[k] for k in ['trial','id','language','control']});r['source_hash']=q.get('source_hash');r['key_hash']=q.get('key_hash');r['dose']=q.get('dose')
 r['passage_histogram']={str(k):v for k,v in sorted(collections.Counter(h['length'] for h in H).items())}
 return r,H

def codec(k,seq,decode=False,physical=False,deck=None):
 a=ints(seq);d=ints(deck or k['deck']);read=ints(k['read']);U=ints(sum(k['actions'],[]));s=ints(k['S']);out=(C.c_int*len(seq))();args=[a,len(seq),d,read,U,s,len(k['read']),k.get('d',0),int(k.get('kind')=='RAIL')]
 if physical:lib.physical751(*args,out)
 else:lib.encode751(*args,int(decode),out)
 z=list(out);assert -999 not in z;return z

def interval(k,n):
 from scipy.stats import beta
 return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def event(xs):return dict(count=sum(xs),n=len(xs),exact95=interval(sum(xs),len(xs)))
def paired(a,b):
 from scipy.stats import binom
 w=sum(bool(x) and not y for x,y in zip(a,b));l=sum(bool(y) and not x for x,y in zip(a,b));return dict(wins=w,losses=l,n=len(a),p=float(binom.sf(w-1,w+l,.5)) if w+l else 1.)
def hold(a,b):
 # Constrained score inversion for paired difference; nuisance is discordance.
 from scipy.optimize import minimize_scalar,brentq
 n=len(a);w=sum(bool(x) and not y for x,y in zip(a,b));l=sum(bool(y) and not x for x,y in zip(a,b));obs=(w-l)/n
 def z(d):
  def ll(s):
   ps=[(s+d)/2,(s-d)/2,1-s];cs=[w,l,n-w-l]
   return -sum(c*math.log(max(p,1e-300)) for c,p in zip(cs,ps) if c)
  fit=minimize_scalar(ll,bounds=(abs(d)+1e-12,1-1e-12),method='bounded',options={'xatol':1e-12});v=max(fit.x-d*d,1e-15)
  return (obs-d)*math.sqrt(n/v)-1.6448536269514722
 return brentq(z,-.999999,min(obs,.999999)-1e-12)

def audit():
 clock('stage0_start');base=ROOT/'results/sticky_class_dose_20261030/generated/main';rows={(r['trial'],r['id']):r for r in map(json.loads,open(base/'rows.jsonl'))};diff=[];n=0;outpath=G/'saved_recount.jsonl';start=time.monotonic();coverage=collections.Counter();detectdiff=[]
 fields=['total','removed_total','total64','removed_total64','raw','removed','S2','E8','b','occupancy','lag_counts','opportunities','R','J','M','sizes','component_histogram','hits','joint','C5','C5_b','closures','closure_status','passages','extras','noncommuting','triangle_agreements','triangle_failures','runs13','Lmax','passage_histogram']
 with outpath.open('w') as out:
  for q in map(json.loads,open(base/'packets.jsonl')):
   r,H=score(q);old=rows[q['trial'],q['id']]
   if canon(sorted(H,key=canon))!=canon(sorted(q['H'],key=canon)):detectdiff.append([q['trial'],q['id']])
   for f in fields:
    if f in old and canon(r[f])!=canon(old[f]):diff.append(dict(trial=q['trial'],arm=q['id'],field=f,ours=r[f],saved=old[f]))
   out.write(canon(r)+'\n');coverage[q['id']]+=1;n+=1
   if n%128==0:print('recount',n,'seconds',round(time.monotonic()-start,2),flush=True)
 save('generated/FINAL_DISCREPANCIES.json',diff);save('SAVED_DISCREPANCIES.json',dict(n=n,coverage=dict(coverage),fields=fields,discrepancy_count=len(diff),field_counts=dict(collections.Counter(d['field'] for d in diff)),examples=diff[:12],all_discrepancies='generated/FINAL_DISCREPANCIES.json',detector_discrepancies=detectdiff,seconds=time.monotonic()-start,full_comparison_complete_utc=clock('stage0_recount_complete')['utc']))
 print('COMPLETE',n,'field discrepancies',len(diff),'detector',len(detectdiff),flush=True)
if __name__=='__main__':audit()
