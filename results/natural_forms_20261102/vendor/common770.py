print('770_COMMON_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,pathlib,json,hashlib,time,datetime,collections,itertools,statistics,math,ctypes as C
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
P768=ROOT/'results/restart_anatomy_20261031';P759=ROOT/'results/map_corner_redteam_20261031'
sys.path[:0]=[str(D),str(P768),str(P759)]
import io768 as IO
import kernel768 as K
import cohort768 as W
import run759 as P
import numpy as np
from scipy.stats import beta,binom,rankdata
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='770000000')
START=datetime.datetime(2026,10,31,10,11,37,tzinfo=datetime.timezone.utc)
L=IO.L;OFF=IO.OFF;TRIO=K.TRIO;MACHINES=['K0','R_6_3'];HYP=['H0','S1','S2','S3','S4','ISLAND','I1','FM2']
PRIMARY=['R_6_3_W2','K0_W2','K0_W1','K0_F1']
NULLS=['R_6_3_W2_NULL','K0_W1_NULL','K0_F1_NULL']
REPORT=['TWIN41_W2','R_6_3_W1','R_6_3_F1']
SAVED=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main')
canon=IO.canon;digest=IO.digest;read=IO.read;sha=IO.sha;rows=IO.rows
def save(n,x):
 p=D/n;p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),own_cpu_seconds=time.process_time(),**kw)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(r)+'\n')
 print(canon(r),flush=True);assert r['awake_seconds']<12600;return r
def state():
 assert sha(D/'CONTROL_LEDGER.json')==(D/'CONTROL_LEDGER.sha256').read_text().strip()
 return read(D/'CONTROL_LEDGER.json')
def seal(st):
 save('CONTROL_LEDGER.json',st);(D/'CONTROL_LEDGER.sha256').write_text(sha(D/'CONTROL_LEDGER.json')+'\n')
WALK=None
def init():
 global WALK
 IO.native();P.native()
 if WALK is None:
  WALK=C.CDLL(str(G/'walk770.dylib'));WALK.closures770.argtypes=[C.c_void_p,C.c_int,C.c_int64,C.c_void_p]
def closures(hs,limit=10**7):
 init();v=[h[k] for h in hs for k in ['i','j','start','end','offset']];out=(C.c_int64*3)();WALK.closures770(IO.ints(v),len(hs),limit,out)
 return dict(value=None if out[2] else int(out[0]),lower_bound=int(out[0]) if out[2] else None,status='LOWER_BOUND' if out[2] else 'EXACT',nodes=int(out[1]))
def slow_merge(hs):
 unseen=set(range(len(hs)));out=[]
 while unseen:
  r=min(unseen);unseen.remove(r);stack=[r];ids=[r]
  while stack:
   a=hs[stack.pop()]
   for j in list(unseen):
    b=hs[j]
    if (a['i'],a['j'],a['offset'])==(b['i'],b['j'],b['offset']) and max(a['start'],b['start'])<min(a['end'],b['end']):unseen.remove(j);ids.append(j);stack.append(j)
  v=[hs[j] for j in sorted(ids)];a=v[0];out.append(dict(i=a['i'],j=a['j'],offset=a['offset'],start=min(h['start'] for h in v),end=max(h['end'] for h in v),windows=v))
 return sorted(out,key=lambda h:(h['i'],h['j'],h['offset'],h['start']))
def slow_closures(hs):
 # Independent explicit path enumeration and reversal-canonical cycle signatures.
 adj=collections.defaultdict(list)
 for z,h in enumerate(hs):
  i,j,s,t,d=[h[k] for k in ['i','j','start','end','offset']]
  adj[i].append((j,s,t,d,2*z));adj[j].append((i,s+d,t+d,-d,2*z+1))
 seen=set()
 for root in range(9):
  stack=[(root,(root,),(),0,-10**6,10**6)]
  while stack:
   at,bodies,codes,d,lo,hi=stack.pop()
   for b,s,t,dd,code in adj[at]:
    if codes and code==(codes[-1]^1):continue
    left,right=max(lo,s-d),min(hi,t-d)
    if left>=right:continue
    seq=codes+(code,)
    if b==root and len(seq)<=8 and d+dd==0:
     reverse=tuple(c^1 for c in reversed(seq));seen.add(min(seq,reverse))
    elif b>root and b not in bodies and len(seq)<8:stack.append((b,bodies+(b,),seq,d+dd,left,right))
 return len(seen)
def overhang(hs):
 ms=K.merge(hs);vv=[dict(i=w['i'],j=w['j'],offset=w['offset'],start=w['start'],end=w['end'],n=len(w['windows']),Lm=w['end']-w['start'],Ll=max(h['end']-h['start'] for h in w['windows'])) for w in ms if len(w['windows'])>=2]
 for w in vv:w['O']=w['Lm']-w['Ll']
 O=sum(w['O'] for w in vv);lm=sum(w['Lm'] for w in vv)
 return dict(M=len(ms),X=len(hs)-len(ms),sumO=O,sumLm=lm,maxO=max([w['O'] for w in vv],default=None),OS=O/lm if lm else None,overhang_windows=vv)
def metrics(hs):
 z=overhang(hs);u=closures(hs);m=closures(K.merge(hs));z.update(closures_u=u['value'],closures_m=m['value'],closure_u=u,closure_m=m,multiplicity=u['value']/m['value'] if u['value'] is not None and m['value'] else None)
 return z
def graph(hs):
 uf=P.UF()
 for h in hs:
  for p in range(h['start'],h['end']):uf.union(OFF[h['i']]+p,OFF[h['j']]+p+h['offset'])
 sizes=sorted(len(c) for c in uf.components() if len(c)>1)
 return dict(R=sum(sizes),J=len(sizes),class_histogram={str(k):n for k,n in sorted(collections.Counter(sizes).items())},largest=max(sizes,default=1),component_sizes=sizes)
def selected(r):return r['doubles']==0 and 45<=r['S2']<=95 and 327<=r['R']<=399 and 100<=r['J']<=122
def gates(r):
 floor=dict(merged_windows=r.get('M_merged',0)>=12,merged_closures=(r.get('closures_m') is not None and r['closures_m']>=7),triangle_agreements=r['triangle_agreements']>=25 and r['triangle_failures']==0,noncommuting=r['noncommuting']>=119)
 nf=dict(no_doubles=r['doubles']==0,S2_band=45<=r['S2']<=95,bin1=r['bins'][0]<=6,bin2=r['bins'][1]>=8,R_band=327<=r['R']<=399,J_band=100<=r['J']<=122)
 mf=all(floor.values());cm=mf and all(nf.values());nb=mf and all(v for k,v in nf.items() if k not in ['bin1','bin2']);sizes=r['component_sizes'];largest=max(sizes,default=1);n5=sizes.count(5)
 return dict(merged_gates=floor,nonfloor_gates=nf,MF=mf,CMm=cm,NOBINm=nb,CM5=r['CM'] and largest<=5,CMm5=cm and largest<=5,CMm5F=cm and largest<=5 and n5>=12,largest=largest,n5=n5,first_failed_merged=next((k for k,v in {**floor,**nf}.items() if not v),'PASS'))
def augment(r,hs=None):
 z=dict(r);z['selected']=selected(r);z['redetected']=hs is not None
 if hs is not None:
  v=metrics(hs);z.update({k:v[k] for k in ['X','closures_u','closures_m','closure_u','closure_m','multiplicity','sumO','sumLm','maxO','OS']});z['M_merged']=v['M'];z['passages_recount']=len(hs)
  assert len(hs)==r['passages'];assert r['closures']==min(69,v['closures_u']) if v['closures_u'] is not None else True
  z.update(gates(z))
 else:
  assert not selected(r);z.update(MF=None,CMm=False,NOBINm=False,CMm5=False,CMm5F=False,CM5=r['CM'] and max(r['component_sizes'],default=1)<=5,largest=max(r['component_sizes'],default=1),n5=r['component_sizes'].count(5))
 return z
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def event(v):n=len(v);k=sum(v);return dict(n=n,k=k,rate=k/n if n else None,exact95=interval(k,n) if n else [None,None])
def desc(v):
 v=sorted(x for x in v if x is not None);n=len(v)
 if not n:return dict(n=0,median=None,central95=[None,None],median_exact95=[None,None])
 q=int(binom.ppf(.025,n,.5));return dict(n=n,median=statistics.median(v),central95=[v[max(0,math.ceil(.025*n)-1)],v[min(n-1,math.ceil(.975*n)-1)]],median_exact95=[v[max(0,q-1)],v[min(n-1,n-q)]],mean=statistics.mean(v))
def paired(a,b,endpoint):
 assert len(a)==len({r['trial'] for r in a});assert len(b)==len({r['trial'] for r in b});am={r['trial']:r for r in a};bm={r['trial']:r for r in b};ts=sorted(am.keys()&bm.keys());ct=[0]*4
 for t in ts:ct[2*bool(am[t][endpoint])+bool(bm[t][endpoint])]+=1
 w,l=ct[2],ct[1];p=float(binom.sf(w-1,w+l,.5)) if w+l else 1.
 return dict(n=len(ts),table00_01_10_11=ct,a_only=w,b_only=l,p_a_above_b=p,p_b_above_a=float(binom.sf(l-1,w+l,.5)) if w+l else 1.,a_count=ct[2]+ct[3],b_count=ct[1]+ct[3])
def merged_finalizer(dec,st=None):
 st=state() if st is None else st
 if not st['controls_done'] or st['failed_control'] or st['logic_repairs']>2:return 'FAILED_CONTROL'
 if not st['complete']:return 'INCOMPLETE'
 if not st['powered']:return 'UNPOWERED'
 if any(p['p_b_above_a']<.01 for p in dec['CMm_pairs'].values()):return 'MERGED_K0'
 if all(p['p_a_above_b']<.01 for p in dec['CMm_pairs'].values()) and dec['own_null']['p_a_above_b']<.01 and dec['CMm5F']['R_6_3_W2']>=max(dec['CMm5F'][a] for a in PRIMARY[1:]):return 'MERGED_CONTEXT'
 return 'MERGED_UNRESOLVED'
def over_finalizer(active,co):
 if not active:return 'OVERHANG_WEAK'
 cs=[co[m]['classes'] for m in active]
 if any(c['DIFF'] and not c['EXACT'] for c in cs):return 'OVER_DIFFERENCE'
 if all(c['EXACT'] and not c['DIFF'] for c in cs):return 'OVER_EDGE'
 if not any(any(c.values()) for c in cs):return 'OVER_NONE'
 return 'OVER_AMBIGUOUS'
def over_compatibility(tab,active):
 co={}
 for m in MACHINES:
  if m not in active:co[m]=dict(status='NOT_RUN');continue
  hc={}
  for h in HYP:
   z=tab[m+'/'+h+'/all']['OS'];hc[h]='UNDEFINED' if z['n']<64 else z['central95'][0]<=18/118<=z['central95'][1]
  co[m]=dict(status='RUN',hypotheses=hc,classes={cl:any(hc[h] is True for h in hs) for cl,hs in dict(EXACT=['H0'],DIFF=['S1','S2','S3','S4'],BOUNDARY=['ISLAND'],WHOLESALE=['FM2']).items()})
 return co
def render_labels(merged,over,floor):return f'Merged: {merged}\nOverhang: {over}\nFloor: {floor}\n'
