import os,sys,json,math,hashlib,collections,itertools,datetime,time,pathlib,statistics
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; ROOT=pathlib.Path('/Users/vycdev/code'); START=datetime.datetime.fromisoformat('2026-10-29T15:36:21+00:00')
import independent_runtime as independent,card_runtime as card,reference155 as ref,onset_reference as onset
OPEN=[24,24,24,5,9,5,20,20,20]; EDGES=[0,4,8,16,32,64]; EYE=[4/66,34/66,0.0104731083936,0.495888678052]; REGION=7.814727903251179
SOURCES=[(2,'tc_late_onset','confirm'),(4,'tc_be3_redteam','confirm'),(14,'tc_leak_m_screen','screen'),(2,'marathon13','screen'),(2,'marathon13','confirm')]
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); assert elapsed<10800
 with open(P/'CLOCK.jsonl','a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),awake_upper_bound_seconds=elapsed))+'\n')
def write(p,obj):p.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):
 with open(p) as f:
  for line in f:yield json.loads(line)
def base(lane,name):return ROOT/f'NoitaEyePuzzle-lane{lane}'/'results'/f'{name}_20261029'
def identity(x):return (x['id'],x['trial'],x.get('control'))
def path(l,n,s,t):return base(l,n)/'generated'/f'{s}_{t}.jsonl'
def authenticate():
 inventory=[];files=[]
 for l,n,s in SOURCES:
  b=base(l,n);manifest=json.loads((b/'GENERATED_MANIFEST.json').read_text())['files']
  for t in ('packets','scores'):
   p=path(l,n,s,t); entry=next(e for e in manifest if pathlib.Path(e['path']).name==p.name); h=sha(p);assert h==entry['sha256'] and p.stat().st_size==entry['bytes'],str(p)
   files.append(dict(path=str(p),bytes=p.stat().st_size,sha256=h))
  pk={};sk={}
  for row in lines(path(l,n,s,'packets')):
   k=identity(row);assert k not in pk;pk[k]=(row.get('m'),row.get('level'),row.get('stage'))
  for row in lines(path(l,n,s,'scores')):
   k=identity(row);assert k not in sk;sk[k]=1
  assert pk.keys()==sk.keys(),(n,s,len(pk),len(sk))
  groups=collections.Counter((k[0],k[2],v[0],v[1],v[2]) for k,v in pk.items())
  for (arm,ctrl,m,level,stage),count in sorted(groups.items(),key=str):
   expected=128 if s=='screen' else 256;assert count==expected,(n,arm,count)
   keys=sorted(k[1] for k in pk if k[0]==arm and k[2]==ctrl)
   inventory.append(dict(source=n,stage=stage,arm=arm,control=ctrl,m=m if m is not None else (16 if n=='tc_be3_redteam' else None),level=level if level is not None else (3 if n=='tc_be3_redteam' else None),n=count,trials=keys))
 # step140 score data needed for independent TB3 comparison
 b=base(2,'tc_lag_profile');p=b/'generated/saved_shape_scores.jsonl';entry=next(e for e in json.loads((b/'GENERATED_MANIFEST.json').read_text())['files'] if pathlib.Path(e['path']).name==p.name);assert sha(p)==entry['sha256'] and p.stat().st_size==entry['bytes'];files.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
 return inventory,files

def counts(bodies):
 h=[0]*64;o=[0]*64
 for a,b in itertools.combinations(bodies,2):
  stop=min(len(a),len(b));d=next((i for i in range(stop) if a[i]!=b[i]),stop)
  if d==0 or d==stop:continue
  for j in range(64):
   pos=d+j+1
   if pos<stop:o[j]+=1;h[j]+=int(a[pos]==b[pos])
 return h,o

def bins(v):return [sum(v[a:b]) for a,b in zip(EDGES,EDGES[1:])]
def marginal(c,o):
 t=sum(c[:4]);
 if not t or any(v==0 for v in o[:4]):return [None]*4
 x=(2.5,6.5,12.5,24.5);w=o[:4];y=[math.log((c[i]+.5)/w[i]) for i in range(4)];xm=sum(w[i]*x[i] for i in range(4))/sum(w);ym=sum(w[i]*y[i] for i in range(4))/sum(w);s=sum(w[i]*(x[i]-xm)*(y[i]-ym) for i in range(4))/sum(w[i]*(x[i]-xm)**2 for i in range(4))
 plateau=sum(c[1:4])/sum(o[1:4]);near=sum(c[1:3])/sum(o[1:3]);early=(c[0]/o[0])/plateau if plateau else None;flat=(c[3]/o[3])/near if near else None
 ratio=early/flat if early is not None and flat else (math.inf if early and flat==0 else None)
 return [c[0]/t,c[3]/t,s,ratio]
EYE=marginal([4,11,17,34,17],[144,144,288,576,1152])
def dev(c,o):
 t=sum(c[:4]);weights=[o[0]*14/31,*o[1:4]]
 if not t:return 1000000.
 if not all(weights):return math.inf
 return max(0,132*sum(v/t*math.log((v/t)/(w/sum(weights))) for v,w in zip(c,weights) if v))
def eq(a,b):
 if a is None or b is None:return a is b
 if isinstance(a,(int,float)) and isinstance(b,(int,float)):return a==b or abs(a-b)<=1e-9
 return a==b
def quant(v,p):
 z=sorted(x for x in v if x is not None);return z[math.ceil(p*len(z))-1] if z else None
def interval(v,target):
 lo,hi=quant(v,.025),quant(v,.975);return dict(n=sum(x is not None for x in v),undefined=sum(x is None for x in v),lo=lo,hi=hi,contains=(lo is not None and lo<=target<=hi))
def safe(x):
 if isinstance(x,float) and math.isinf(x):return '+inf'
 if isinstance(x,dict):return {k:safe(v) for k,v in x.items()}
 if isinstance(x,list):return [safe(v) for v in x]
 return x
def rows():
 for l,n,s in SOURCES:
  scores={identity(x):x for x in lines(path(l,n,s,'scores'))}
  for q in lines(path(l,n,s,'packets')):yield n,s,q,scores[identity(q)]
def hand():
 c=[3,7,8,12,2];o=[10,20,25,80,99];v=marginal(c,o);assert abs(v[2]-ref.stats(c,o)[2])<1e-12
 assert marginal([0]*5,[4,4,8,16,32])==[None]*4
 assert marginal([1,0,0,0,0],[4,4,8,16,32])[3] is None
 assert math.isinf(marginal([1,1,1,0,0],[4,4,8,16,32])[3])
 assert marginal([0,1,1,0,0],[4,4,8,16,32])[3] is None
 assert quant([1,1,2,3],.025)==1 and quant([1,1,2,3],.975)==3 and interval([1,1,2,3],1)['contains']
 assert not (15/66<=.227) and 15/66<=15/66
 h,o2=counts([[1,2,3,4,5],[1,9,3,8,5]]);assert h[:4]==[1,0,1,0] and o2[:4]==[1,1,1,0]
 return 'PASS'
def check_row(q,s,full=False):
 h,o=counts(q['S']);c=bins(h);ob=bins(o); assert sum(c)==sum(h) and sum(ob)==sum(o)
 v=independent.measure(q,OPEN);v.update({k:z for k,z in onset.recount(q['S']).items() if k!='pairs'}); assert v['lag_counts']==h and v['opportunities']==o;v['lag_counts']=h;v['opportunities']=o;v['bins']=c
 for k,val in v.items():
  if k in s:assert eq(val,s[k]),(q['id'],q['trial'],k,val,s[k])
 if full:
  out=card.score(q)[0]
  for k,val in out.items():
   if k in s:assert eq(val,s[k]),(q['id'],q['trial'],k,val,s[k])
 new=marginal(c,ob);old=ref.stats(c,ob)
 assert all(eq(a,b) for a,b in zip(new,old)),(new,old)
 return v

def precheck():
 hand();selected=[]
 for n,s,q,score in rows():
  if n=='tc_late_onset' and q['id']=='TB3' and len([z for z in selected if z[0]=='121'])<8:selected.append(('121',q,score))
  if n=='tc_be3_redteam' and len([z for z in selected if z[0]=='141'])<8:selected.append(('141',q,score))
  if len(selected)==16:break
 for _,q,s in selected:check_row(q,s,True)
 q,s=selected[0][1:];broken=dict(s);broken['S2']+=1
 try:check_row(q,broken)
 except AssertionError:pass
 else:raise AssertionError('count corruption undetected')
 a=interval([1,2,3],2);b=dict(a,contains=not a['contains']);
 def verify_containment(item,target):assert item['contains']==(item['lo']<=target<=item['hi'])
 try:verify_containment(b,2)
 except AssertionError:pass
 else:raise AssertionError('containment corruption undetected')
 return dict(status='PASS',fixture=hand(),rows=[dict(source=n,id=q['id'],trial=q['trial']) for n,q,s in selected],corrupted_count_detected=True,corrupted_containment_detected=True,joins='PASS',reference='155 counter source inspected and used solely as reference')

def cohort_id(n,s,q):return f"{n}/{s}/{q['id']}/"+('control' if q.get('control') else 'original')
def run_census():
 groups=collections.defaultdict(list);direct=[];nrows=0
 inv=json.loads((P/'INVENTORY.json').read_text()); chosen=set()
 for z in sorted(inv,key=lambda z:(z['source'],z['stage'],z['arm'],str(z['control'])))[:16]:
  key=f"{z['source']}/{z['stage']}/{z['arm']}/"+('control' if z['control'] else 'original')
  for trial in z['trials'][:2]:chosen.add((key,trial))
 assert len(chosen)==32
 for n,s,q,score in rows():
  h,o=counts(q['S']);c=bins(h);ob=bins(o);v=independent.measure(q,OPEN)
  for k in ('b','C6','S2','E8'):assert eq(v[k],score[k]),(n,q['id'],q['trial'],k,v[k],score[k])
  for k,z in [('lag_counts',h),('opportunities',o),('bins',c)]:
   if k in score:assert score[k]==z,(n,q['trial'],k)
  assert sum(c)==sum(h) and sum(ob)==sum(o) and all(0<=a<=b for a,b in zip(h,o))
  key=cohort_id(n,s,q);i=len(groups[key]);
  if (key,q['trial']) in chosen:check_row(q,score,True);direct.append([key,q['trial']])
  d=dev(c,ob)
  if 'shape' in score:assert eq(d,score['shape'])
  z={k:score[k] for k in ['flatness','b','bc','T_b','T_bc','EW_b','doubles','hits','joint']};z.update(id=q['id'],trial=q['trial'],control=q.get('control'),S2=v['S2'],C6=v['C6'],E8=v['E8'],D66=d,marginal=marginal(c,ob),bins=c,bin_opportunities=ob,lag_counts=h,lag_opportunities=o)
  groups[key].append(z);nrows+=1
 # fixed exactly 32: first 2 from 16 cohorts; if 18 cohorts select first 16 deterministically
 assert len(direct)==32 and set(map(tuple,direct))==chosen
 summaries={}; membership=[]
 for key,rs in sorted(groups.items()):
  N=len(rs);scalar={k:interval([r[k] for r in rs],eye) for k,eye in card.SCALARS.items()};s2=interval([r['S2'] for r in rs],66);e8=interval([r['E8'] for r in rs],15/66)
  structures={k:sum(r['hits'][k] is True for r in rs) for k in card.THRESHOLDS}; st=all(v>=math.ceil(.1*N) for v in structures.values());cardpass=all(v['contains'] for v in scalar.values()) and st and not sum(r['doubles'] for r in rs);joint=cardpass and s2['contains'];v3=joint and e8['contains']
  intervals=[interval([r['marginal'][i] for r in rs],EYE[i]) for i in range(4)];v5=v3 and all(x['contains'] for x in intervals)
  onset_ids=[];sensitive=[];v4ids=[];boxids=[]; patterns=collections.Counter()
  for r in rs:
   corner=r['b']>=110.904 and r['S2']<=66;on=corner and r['E8'] is not None and r['E8']<=.227;sens=corner and r['E8'] is not None and r['E8']<=15/66
   bits=''.join('1' if r['marginal'][i] is not None and intervals[i]['lo']<=r['marginal'][i]<=intervals[i]['hi'] else '0' for i in range(4))
   patterns[(bits,int(corner),int(on))]+=1
   if on:onset_ids.append(r['trial'])
   if sens:sensitive.append(r['trial'])
   if on and r['D66']<=REGION:v4ids.append(r['trial'])
   if on and bits=='1111':boxids.append(r['trial'])
  for bits in (''.join(x) for x in itertools.product('01',repeat=4)):
   for corner in (0,1):
    for on in (0,1):membership.append(dict(cohort=key,pattern=bits,corner=corner,onset=on,count=patterns[(bits,corner,on)]))
  accepted=onset_ids if v5 else [];summaries[key]=dict(n=N,scalar_intervals=scalar,S2=s2,E8=e8,structure_hits=structures,structure_pass=st,card_v2=cardpass,joint=joint,v3=v3,marginals=intervals,v5_cohort=v5,corner=sum(r['b']>=110.904 and r['S2']<=66 for r in rs),onset_ids=onset_ids,sensitivity_15_66_ids=sensitive,v4_ids=v4ids,v5_cohort_onset_ids=accepted,empirical_box_onset_ids=boxids,gained_vs_v4=sorted(set(accepted)-set(v4ids)),lost_vs_v4=sorted(set(v4ids)-set(accepted)),box_gained_vs_v4=sorted(set(boxids)-set(v4ids)),box_lost_vs_v4=sorted(set(v4ids)-set(boxids)),candidate_256=bool(N==256 and v5 and len(onset_ids)>=5))
  assert sum(patterns.values())==N
 write(G/'rows.json',safe(groups));write(P/'COHORTS.json',safe(summaries));write(P/'MEMBERSHIP.json',membership);write(P/'VALIDATION.json',dict(status='PASS',rows=nrows,independent_direct_rescoring=direct,conservation='all rows',saved_lags='all available rows',join='all rows'))

if __name__=='__main__':
 mode=sys.argv[1];clock(mode+' start')
 if mode=='inventory':
  a,b=authenticate();write(P/'INVENTORY.json',a);write(P/'INPUT_HASHES.json',b)
 elif mode=='precheck':write(P/'PRECHECK.json',precheck())
 elif mode=='census':
  assert json.loads((P/'PRECHECK.json').read_text())['status']=='PASS';run_census()
 clock(mode+' checkpoint')
