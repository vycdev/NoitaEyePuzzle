import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,json,datetime,time,hashlib,collections,statistics,math,itertools,copy
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated';START=datetime.datetime.fromisoformat('2026-10-30T21:36:33+00:00')
sys.path.insert(0,str(P));import instrument748 as I
L=I.L;OPEN=I.OPEN;FLOORS=I.FLOORS
SHAPES=('SHUFFLE_LEAK','READER_SPREAD','SWAP_CROSS')
DOSES={'SHUFFLE_LEAK':[.10,.20,.35,.50,1.0],'READER_SPREAD':[.10,.25,.50,.75,1.0],'SWAP_CROSS':[.10,.25,.50,.75,1.0]}
def name(s,d):return s+'_'+str(round(d*100)).zfill(3)
CELLS=[name(s,d) for s in SHAPES for d in DOSES[s]]
ORDER=['K0','R_6_3',*CELLS]
canonical=I.canonical;load=I.load;stream=I.stream
def save(n,x,base=P):I.save(n,x,base)
def sha(p):return I.digest(p)['sha256']
def pin(p):return I.digest(p)
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();z=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,remaining_seconds=14400-elapsed)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(canonical(z)+'\n')
 print(canonical(z),flush=True)
 if elapsed>14400-(0 if delivery else 1500):raise TimeoutError('delivery reserve')
 return time.monotonic()
def env():
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='748000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));return e
def balanced(base,n):
 en=[t for t in range(base,base+3*n+30) if t%9<3];fi=[t for t in range(base,base+3*n+30) if t%9>=3]
 return [t for pair in zip(en[:n//2],fi[:n//2]) for t in pair]
def event(k,n):return I.event(int(k),n)
def dist(v):
 from scipy.stats import binom
 xs=sorted(x for x in v if x is not None);n=len(xs);z=I.dist(xs);z['undefined']=len(v)-n;z['median']=statistics.median(xs) if xs else None
 if n:
  k=int(binom.ppf(.025,n,.5));z['median_exact95']=[xs[max(0,k-1)] if k else None,xs[min(n-1,n-k)] if k else None]
 else:z['median_exact95']=None
 return z
def rank(v,t):return dict(n=len(v),target=t,lower=(1+sum(x<=t for x in v))/(len(v)+1),upper=(1+sum(x>=t for x in v))/(len(v)+1))
def gaps(S):
 z=[0]*63
 for s in S:
  pos=collections.defaultdict(list)
  for j,x in enumerate(s):pos[x].append(j)
  for pp in pos.values():
   for j,a in enumerate(pp):
    for b in pp[j+1:]:
     if b-a>64:break
     if b-a>=2:z[b-a-2]+=1
 return z
def literal(S):return [sum(s[i]==s[i+g] for s in S for i in range(max(0,len(s)-g))) for g in range(2,65)]
def removed(S):
 ids={};multi=collections.Counter();nodes=[]
 for s in S:
  parent=0;v=[]
  for x in s:
   key=parent,x
   if key not in ids:ids[key]=len(ids)+1
   parent=ids[key];multi[parent]+=1;v.append(parent)
  nodes.append(v)
 return [sum(s[i]==s[i+g] for s,ns in zip(S,nodes) for i in range(max(0,len(s)-g)) if multi[ns[i+g]]==1) for g in range(2,65)]
def runs(S):
 out=[]
 for a,b in itertools.combinations(S,2):
  d=next((j for j,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)));n=0
  for g in range(1,66):
   hit=g<=64 and 0<d<min(len(a),len(b)) and d+g<min(len(a),len(b)) and a[d+g]==b[d+g]
   if hit:n+=1
   elif n:out.append(n);n=0
 return out
def score(p):
 z=I.score(p);z['C5']=z['group_corner'];z['sizes']=sorted(int(k) for k,v in z['component_histogram'].items() for _ in range(v) if int(k)>1)
 z['raw']=gaps(p['S']);z['removed']=removed(p['S']);rr=runs(p['S']);z['runs13']=sum(x>=13 for x in rr);z['Lmax']=max(rr,default=0)
 z['total']=sum(z['raw'][:11]);z['total64']=sum(z['raw']);z['removed_total']=sum(z['removed'][:11]);z['removed_total64']=sum(z['removed']);z['O']=sum(x for g,x in zip(range(2,13),z['raw']) if g%2);z['V']=z['total']-z['O'];z['Omega']=z['O']/z['total'] if z['total'] else None
 z['occupancy']=[sum(z['lag_counts'][a:b])/sum(z['opportunities'][a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 z['C5_b']=z['C5'] and z['b']>=110.904;z['dose']=p.get('dose',dict(shape=None,sigma=0,realized=0));return z
def validate(rows,allocation=None,arms=None):
 I.adapter(rows);seen={(r['trial'],r['id']) for r in rows};assert len(seen)==len(rows)
 for r in rows:
  assert r['C5']==r['group_corner'] and r['E']==(r['C5'] and r['point']) and r['C5_b']==(r['C5'] and r['b']>=110.904)
  assert r['J']==len(r['sizes']) and r['R']==sum(r['sizes']) and r['M']==r['R']-r['J']
  assert r['total']==sum(r['raw'][:11]) and r['total64']==sum(r['raw']) and r['removed_total']==sum(r['removed'][:11]) and r['removed_total64']==sum(r['removed'])
  assert len(r['raw'])==len(r['removed'])==63 and all(a>=b>=0 for a,b in zip(r['raw'],r['removed']))
  assert r['dose']['realized']==r['dose'].get('measured',r['dose']['realized']),'nominal dose substituted for realized'
  assert r['dose']['realized']==r['dose']['numerator']/r['dose']['denominator'],'wrong realized dose'
 for t in {r['trial'] for r in rows}:
  assert len({r['source_hash'] for r in rows if r['trial']==t})==1,'arm swapped within source block'
 if allocation is not None:
  expected={(q['trial'],a) for q in allocation for a in q['arms']}|{(q['trial'],a+'_NULL') for q in allocation if q['null'] for a in q['arms']};assert seen==expected
 return dict(status='PASS',rows=len(rows),allocation_checked=allocation is not None)
def pairs(rows,a,b,lang='all'):return I.by_pair(rows,a,b,lang)
def paired(rows,a,b,field='C5',lang='all'):return I.test_pairs(pairs(rows,a,b,lang),field)
def delta(rows,a,b,f='J',lang='all'):
 v=[x[f]-y[f] for x,y in pairs(rows,a,b,lang)];z=dist(v);z['mean']=statistics.mean(v) if v else None;z['p_above']=I.paired([x>0 for x in v if x],[x<0 for x in v if x])['p'];return z
def omega(v):
 vv=[r for r in v if r['total']];n=len(vv);lo=sum(r['O']*132<=60*r['total'] for r in vv);hi=sum(r['O']*132>=60*r['total'] for r in vv);p=min(1,2*(1+min(lo,hi))/(n+1));return dict(n=n,undefined=len(v)-n,lower=lo,upper=hi,doubled_tail=p,OUT=n>=1024 and p<=.002)
def summarize(rows,arms):
 out={}
 for lang in ('all','en','fi'):
  for a in arms+[a+'_NULL' for a in arms]:
   v=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)];n=len(v)
   if not n:continue
   z=dict(n=n,**{f:dist([r[f] for r in v]) for f in ('total','total64','removed_total','removed_total64','Omega','S2','E8','R','J','M','b')})
   for f in ('total','total64','removed_total','removed_total64'):z[f]['mean']=statistics.mean(r[f] for r in v)
   for f in ('C5','C5_b','E','joint','point'):z[f]=event(sum(r[f] for r in v),n)
   z['floors']={f:dict(values=dist([r[f] for r in v]),hit=event(sum(r['hits'][f] for r in v),n)) for f in FLOORS}
   z['occupancy']=[dist([r['occupancy'][i] for r in v]) for i in range(5)];z['mean_class']=dist([r['R']/r['J'] for r in v if r['J']]);z['classes_above5']=dist([sum(x>5 for x in r['sizes']) for r in v]);z['Omega_band']=omega(v)
   eye=load(ROOT/'results/gap_parity_signature_20261030/EYE_RECEIPT.json');z['placements']={f:rank([r[f] for r in v],sum(eye[mode][:limit])) for f,mode,limit in [('total','raw',11),('total64','raw',63),('removed_total','removed',11),('removed_total64','removed',63)]}
   z['runs13']=event(sum(r['runs13']>0 for r in v),n);z['runs13']['total_runs']=sum(r['runs13'] for r in v)
   z['within_corner']={f:dist([r[f] for r in v if r['C5']]) for f in ('R','J','M')};z['overshoot_within_corner']={f:event(sum(r['C5'] and r[f]>t for r in v),sum(r['C5'] for r in v)) for f,t in I.T.items()}
   z['realized_dose']=dist([r['dose']['realized'] for r in v]);z['doubles']=sum(r['doubles'] for r in v)
   if a!='K0':z['paired_J']=delta(rows,a,'K0',lang=lang)
   out[a+'/'+lang]=z
 return out
def flat(s):return s['total']['mean']<=150 and s['placements']['total']['lower']>=.10 and .30<=s['Omega']['median']<=.60
def select(rows):
 groups=summarize(rows,ORDER);candidates=[];per={}
 for s in SHAPES:
  hit=[name(s,d) for d in DOSES[s] if flat(groups[name(s,d)+'/all'])];per[s]=hit[0] if hit else None
  if hit:candidates.append(hit[0])
 candidates.sort(key=lambda a:(-groups[a+'/all']['paired_J']['median'],-groups[a+'/all']['C5']['count'],int(a.rsplit('_',1)[1])))
 return dict(groups=groups,flat_by_shape=per,selected=candidates[:2],references={a:dict(flat=flat(groups[a+'/all']),mean=groups[a+'/all']['total']['mean'],placement=groups[a+'/all']['placements']['total']['lower'],Omega=groups[a+'/all']['Omega']['median']) for a in ('K0','R_6_3')})
