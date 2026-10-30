import os
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[n]='1'
import json, pathlib, hashlib, itertools, collections, datetime, sys, time
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; ROOT=D.parents[1]
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/generated/confirmation')
ARMS=('R_6_3','R_6_3_NULL','K0','LF4_TC6','QT_TC6_3'); TS=(23,25,27)
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def save(name,x): (D/name).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-datetime.datetime.fromisoformat(os.environ.get('CENSUS_START','2026-10-30T10:14:29+00:00'))).total_seconds()
 assert elapsed<9600, 'delivery reserve reached'
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed})+'\n')
def physical(k,seq,decode=False):
 deck=k['deck'][:];queue=[-1]*k['d'];hist=[];last=None;out=[]
 for v in seq:
  kind=k['kind']; shift=0 if kind=='K0' else sum(hist) if kind=='LF4' else sum(x+1 for x in queue if x>=0)
  n=len(k['read']); sites=[2*((i+shift)%(len(deck)//2)) if kind=='RAIL' else k['read'][(shift-i if kind=='LF4' else i+shift)%n] for i in range(n)]
  faces=[deck[i] for i in sites]
  if k['guard'] and last in faces: faces[faces.index(last)]=deck[k['spare']]
  a=faces.index(v) if decode else v;c=faces[a];out.append(a if decode else c)
  old=a if not queue else queue.pop(0)
  if k['d']:queue.append(a)
  deck=[deck[i] for i in (k['S'] if old<0 else k['actions'][old])];hist=(hist+[a])[-3:] if kind=='LF4' else [];last=c
 return out

def edges_of(q):
 out=[];off=collections.defaultdict(set)
 for h in q['H']:
  i,j,a,b,c,d=(h[x] for x in ('i','j','start','end','other_start','other_end'));m=dict(h['arrows']);delta=c-a
  assert i<j and b-a==d-c==h['length'] and delta==h['offset'] and len(m)==len(set(q['S'][i][a:b]))==len(set(m.values()))==h['distinct']
  assert all(m[x]==y for x,y in zip(q['S'][i][a:b],q['S'][j][c:d]))
  off[i,j].add(delta);out.extend([(i,j,a,b,delta,m),(j,i,c,d,-delta,{v:k for k,v in m.items()})])
 return out,off

def triangle(q):
 es,off=edges_of(q); adj=collections.defaultdict(list)
 for e in es:adj[e[0]].append(e)
 best=bad=paths=0; hist=collections.Counter()
 for a in es:
  for b in adj[a[1]]:
   if b[1]==a[0]:continue
   for c in adj[b[1]]:
    if c[1]!=a[0] or a[4]+b[4]+c[4]:continue
    lo=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]);hi=min(a[3],b[3]-a[4],c[3]-a[4]-b[4])
    if lo>=hi:continue
    vals=set(q['S'][a[0]][lo:hi]);errors=sum(c[5][b[5][a[5][x]]]!=x for x in vals);bad+=errors;paths+=1
    if not errors:best=max(best,len(vals));hist[len(vals)]+=1
 return best,bad,paths,dict(sorted(hist.items()))

def closure(es):
 adj=collections.defaultdict(list)
 for i,e in enumerate(es):adj[e[0]].append((i,e))
 count=nodes=0;unknown=False
 def walk(root,at,visited,shift,lo,hi,first,prev,depth):
  nonlocal count,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for ix,e in adj[at]:
   if ix==(prev^1):continue
   l=max(lo,e[2]-shift);h=min(hi,e[3]-shift)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(ix^1):count+=1
   elif depth+1<8 and e[1]>root and e[1] not in visited:walk(root,e[1],visited|{e[1]},shift+e[4],l,h,first,ix,depth+1)
   if count>=69 or unknown:return
 for root in range(9):
  for ix,e in adj[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],ix,ix,1)
   if count>=69 or unknown:break
  if count>=69 or unknown:break
 return count,'UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT'

def measure(q):
 S,H=q['S'],q['H']; es,offs=edges_of(q);sup,bad,paths,hist=triangle(q);cl,status=closure(es)
 extra=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHORS
 nc=0
 for a,b in itertools.combinations(H,2):
  if not(extra(a) or extra(b)):continue
  x,y=dict(a['arrows']),dict(b['arrows']);nc+=sum(x[y[z]]!=y[x[z]] for z in x.keys()&y.keys() if y[z] in x and x[z] in y)
 hits=[0]*64;opp=[0]*64
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b));first=next((i for i in range(n) if a[i]!=b[i]),n)
  if not 0<first<n:continue
  for lag in range(1,min(65,n-first)):
   opp[lag-1]+=1;hits[lag-1]+=a[first+lag]==b[first+lag]
 return dict(id=q['id'],trial=q['trial'],language=q['language'],book=q['book'],passages=len(H),extras=sum(map(extra,H)),offset=max(map(len,offs.values()),default=0),closures=cl,closure_status=status,noncommuting=nc,support=sup,conflicts=bad,paths=paths,hist=hist,lag=hits,opportunities=opp,S2=sum(hits[:32]))

def decide(r,t):
 floors={'P':r['passages']>=18,'X':r['extras']>=13,'closure':r['closure_status']!='UNKNOWN' and r['closures']>=69,'NC':r['noncommuting']>=119,'triangle':r['support']>=t and r['conflicts']==0,'offset':r['offset']>=4}
 other=all(floors[k] for k in ('P','X','closure','NC'));j=other and floors['triangle'];a=sum(r['opportunities'][:4]);b=sum(r['opportunities'][4:8]);ret=45<=r['S2']<=95 and a>0 and b>0 and sum(r['lag'][:4])*144<=6*a and sum(r['lag'][4:8])*144>=8*b
 return {'floors':floors,'other':other,'J':j,'C':j and ret,'J6':j and floors['offset'],'C6':j and ret and floors['offset']}

def load():
 rows=[]
 for line in (SRC/'packets.jsonl').open():
  q=json.loads(line)
  if q['id'] in ARMS:rows.append(q)
 return rows
if __name__=='__main__':
 clock('authentication_start');manifest=json.loads((ROOT/'results/action_strength_dose_v2_20261030/GENERATED_MANIFEST.json').read_text());auth={}
 for name in ('jobs.json','packets.jsonl','scores.jsonl'):
  p=SRC/name;expected=next(x for x in manifest['files'] if x['path'].endswith('/confirmation/'+name)); h=hashlib.sha256(p.read_bytes()).hexdigest();auth[name]={'bytes':p.stat().st_size,'sha256':h,'match':h==expected['sha256'] and p.stat().st_size==expected['bytes']};assert auth[name]['match']
 save('AUTHENTICATION.json',auth);clock('authentication_complete')
 qs=load();assert len(qs)==2560
 for q in qs:
  assert q['stage']=='confirmation' and q['control']==q['id'].endswith('_NULL') and len(q['S'])==9 and sum(map(len,q['S']))==1027
 candidates=[q for q in qs if q['id']=='K0' and q['trial']==632300004];q=candidates[0]
 assert all(physical(q['key'],p)==c and physical(q['key'],c,True)==p for p,c in zip(q['pt'],q['S']))
 r=measure(q);assert r['support']==24 and r['conflicts']==0 and [decide(r,t)['J'] for t in TS]==[True,False,False]
 save('PHYSICAL_CERTIFICATE.json',{'trial':q['trial'],'id':q['id'],'physical_characters':1027,'measurement':r,'decisions':{str(t):decide(r,t) for t in TS}});clock('physical_certificate_complete');print(json.dumps({'certificate':r,'decisions':[decide(r,t) for t in TS]}))
