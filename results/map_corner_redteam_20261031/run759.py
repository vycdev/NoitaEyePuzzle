print('759_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,json,hashlib,pathlib,time,datetime,collections,itertools,statistics,ctypes as C,math
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='759000000')
L=[98,102,117,101,136,123,118,119,113];OFF=[0,98,200,317,418,554,677,795,914];OPEN=[24,24,24,5,9,5,20,20,20]
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
LANE1=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle');LANE3=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
START=datetime.datetime(2026,10,31,3,54,14,tzinfo=datetime.timezone.utc)
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def save(n,x):
 p=D/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(pathlib.Path(p).read_text())
def rows(p):
 with open(p) as f:
  for s in f:yield json.loads(s)
def checkpoint(s,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);v=dict(stage=s,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),**kw)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(v)+'\n')
 print(canon(v),flush=True);assert v['charged_awake_seconds']<14400;return v
class Hit(C.Structure):_fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def native():
 global lib
 lib=C.CDLL(str(G/'core751.dylib'));I=C.POINTER(C.c_int);lib.discover.argtypes=[I,C.POINTER(Hit),C.c_int];lib.algebra.argtypes=[I,C.POINTER(Hit),C.c_int,C.POINTER(C.c_int64)]
def ints(v):return (C.c_int*len(v))(*v)
def detect(S):
 a=ints(sum(S,[]));hs=(Hit*4096)();n=lib.discover(a,hs,4096);assert n>=0;return a,hs,n
class UF:
 def __init__(self,n=1027):self.p=list(range(n))
 def root(self,a):
  while self.p[a]!=a:self.p[a]=self.p[self.p[a]];a=self.p[a]
  return a
 def union(self,a,b):
  a=self.root(a);b=self.root(b)
  if a!=b:self.p[max(a,b)]=min(a,b)
 def components(self):
  c=collections.defaultdict(list)
  for a in range(len(self.p)):c[self.root(a)].append(a)
  return list(c.values())
def graph(hs,n):
 u=UF()
 for h in hs[:n]:
  for t in range(h.n):u.union(OFF[h.i]+h.s+t,OFF[h.j]+h.u+t)
 sizes=sorted(len(x) for x in u.components() if len(x)>1);R=sum(sizes);J=len(sizes)
 return dict(R=R,J=J,M=R-J,component_sizes=sizes,class_histogram={str(k):v for k,v in sorted(collections.Counter(sizes).items())})
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def returns(S):
 lag=[0]*64;opp=[0]*64;eventsets=[set() for _ in range(5)];nodeids={};ns=[]
 for s in S:
  ids=[];prev=-1
  for x in s:
   key=(prev,x)
   if key not in nodeids:nodeids[key]=len(nodeids)
   prev=nodeids[key];ids.append(prev)
  ns.append(ids)
 for i,j in itertools.combinations(range(9),2):
  d=lcp(S[i],S[j]);assert d<min(L[i],L[j])
  for g in range(1,65):
   t=d+g
   if t>=min(L[i],L[j]):break
   opp[g-1]+=1
   if S[i][t]==S[j][t]:
    lag[g-1]+=1;b=0 if g<=4 else 1 if g<=8 else 2 if g<=16 else 3 if g<=32 else 4;eventsets[b].add(tuple(sorted((ns[i][t],ns[j][t]))))
 bins=[sum(lag[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];s=sum(lag[:32])
 return dict(lag=lag,opportunities=opp,S2=s,E8=sum(lag[:8])/s if s else None,bins=bins,event_bins=list(map(len,eventsets)))
def gates(r):
 hits={k:r[k]>=v and (k!='closures' or r['closure_status']!='UNKNOWN') and (k!='triangle_agreements' or r['triangle_failures']==0) for k,v in FLOORS.items()}
 g={**hits,'no_doubles':r['doubles']==0,'S2_band':45<=r['S2']<=95,'bin1':r['bins'][0]<=6,'bin2':r['bins'][1]>=8,'R_band':327<=r['R']<=399,'J_band':100<=r['J']<=122};nonbin=all(v for k,v in g.items() if k not in ('bin1','bin2'))
 return dict(hits=hits,joint=all(hits.values()),gates=g,CM=all(g.values()),NOBIN=nonbin,CM_E=nonbin and r['event_bins'][0]<=6 and r['event_bins'][1]>=6,first_failed=next((k for k,v in g.items() if not v),'PASS'))
def score(S):
 assert list(map(len,S))==L
 a,hs,n=detect(S);out=(C.c_int64*8)();lib.algebra(a,hs,n,out);r=dict(zip(['passages','extras','closures','closure_code','noncommuting','triangle_agreements','triangle_failures','closure_nodes'],map(int,out)))
 r['closure_status']=['EXACT','AT_LEAST','UNKNOWN'][r.pop('closure_code')];r.update(graph(hs,n));r.update(returns(S));r['doubles']=sum(x==y for s in S for x,y in zip(s,s[1:]));r.update(gates(r));return r

def inspect():
 checkpoint('stage0_start')
 for base in [LANE1/'results/map_corner_confirm_20261031/generated/main',LANE1/'results/eye_return_ties_20261030/generated/screen',LANE3/'results/flat_arm_redteam_20261030/generated/main']:
  for name in ['packets.jsonl','rows.jsonl','sources.jsonl']:
   p=base/name
   if p.exists():
    q=next(rows(p));print(str(p),{k:(str(v)[:160] if k not in ('S','pt','H','key','source') else ('KEYS '+str(list(v)) if isinstance(v,dict) else 'len '+str(len(v)))) for k,v in q.items()},flush=True)
 for p in [ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json',ROOT/'results/eye_return_ties_20261030/SITES.json']:
  q=read(p);print(p.name,'keys',list(q),flush=True)
 save('START.json',dict(start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(hours=4)).isoformat(),delivery_reserve_seconds=1500,namespace_min=759000000))
def audit():
 checkpoint('stage0_recount_start');native();base=LANE1/'results/map_corner_confirm_20261031/generated/main';old={(r['trial'],r['id']):r for r in rows(base/'rows.jsonl')};groups=collections.defaultdict(list)
 for k,r in old.items():
  if not r['CM']:groups[(r['id'],r['language'])].append(k)
 chosen={k for k,r in old.items() if r['CM']}
 for g,ks in sorted(groups.items()):chosen.update(sorted(ks,key=lambda k:digest(['759_saved_frozen',k]))[:128])
 save('RECOUNT_FREEZE.json',dict(rule='all CM true plus 128 non-CM per arm/language, SHA256 canonical [759_saved_frozen,[trial,id]] ascending',count=len(chosen),keys=sorted(chosen)))
 diff=[];checked=collections.Counter();cm=collections.Counter();fields=['passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','doubles','S2','E8','R','J','M','joint','CM','lag','opportunities','component_sizes']
 with (G/'saved_recount.jsonl').open('w') as f:
  for q in rows(base/'packets.jsonl'):
   k=q['trial'],q['id']
   if k not in chosen:continue
   r=score(q['S']);prev=old[k]
   for field in fields:
    if field in prev and canon(r[field])!=canon(prev[field]):diff.append(dict(key=k,field=field,ours=r[field],saved=prev[field]))
   expected=[sum(prev['lag'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
   if r['bins']!=expected:diff.append(dict(key=k,field='bins',ours=r['bins'],saved=expected))
   f.write(canon(dict(trial=k[0],id=k[1],**r))+'\n');checked[q['id']+'/'+q['language']]+=1;cm[q['id']]+=r['CM']
   if sum(checked.values())%128==0:print('recount',sum(checked.values()),flush=True)
 save('SAVED_DISCREPANCIES.json',dict(n=sum(checked.values()),coverage=dict(checked),CM=dict(cm),fields=fields,discrepancy_count=len(diff),discrepancies=diff,first_full_comparison_utc=checkpoint('stage0_first_full_comparison')['utc']))
 screen=list(rows(LANE1/'results/eye_return_ties_20261030/generated/screen/rows.jsonl'));out={}
 for arm in ['K0','R_6_3']:
  for w in [0,1,2,4]:
   sub=[r for r in screen if r['machine']==arm and r.get('w')==w];v=[]
   for r in sub:
    b=[sum(r['lag'][a:z]) for a,z in [(0,4),(4,8),(8,16),(16,32),(32,64)]];v.append(dict(S2=r['S2'],bins=b,map=327<=r['R']<=399 and 100<=r['J']<=122,bin12=b[0]<=6 and b[1]>=8,nonfloor=r['doubles']==0 and 45<=r['S2']<=95 and b[0]<=6 and b[1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122))
   if v:out[arm+'/'+str(w)]=dict(n=len(v),S2=statistics.median(x['S2'] for x in v),S2_band=sum(45<=x['S2']<=95 for x in v),bins=[statistics.median(x['bins'][j] for x in v) for j in range(5)],map=sum(x['map'] for x in v),bin12=sum(x['bin12'] for x in v),nonfloor=sum(x['nonfloor'] for x in v))
 from scipy.stats import binom
 save('SCREEN_READING.json',dict(selection=read(ROOT/'results/eye_return_ties_20261030/SELECTION.json'),cells=out,hand_check=dict(CM_R63=31,CM_K0=1,table=[2016,1,31,0],paired_p=float(binom.sf(30,32,.5)),null_p=2**-16)))
 checkpoint('stage0_complete',discrepancies=len(diff),rows=len(chosen))
if __name__=='__main__':globals()[sys.argv[1]]()
