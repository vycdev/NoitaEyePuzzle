import os,sys,json,hashlib,random,statistics,itertools,time,datetime,subprocess,collections,copy
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
O=Path(__file__).resolve().parent;G=O/'generated';ROOT=O.parents[1]
os.environ.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle-lane10',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='305000000');sys.dont_write_bytecode=True
from instrument import gather,scatter
from detector_audit import fast,prefix
from block_null import make,audit
ARMS=('K0','LF4','TB3'); EDGES=((0,4),(4,8),(8,16),(16,32),(32,64)); START=1793317611
# UTC charged conservatively because this Mac does not sleep.
def clock(stage,reserve=0):
 now=time.time();v={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':now-START};print(json.dumps(v),flush=True)
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
 if now-START+reserve>=10800:raise RuntimeError('three-hour awake cap or closeout reserve')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def write(p,x):Path(p).write_bytes(canon(x)+b'\n')
def hashobj(x):return hashlib.sha256(canon(x)).hexdigest()
def select(start,n):
 quota={r:n//2//(3 if r<3 else 6)+int(r%(3 if r<3 else 6)<n//2%(3 if r<3 else 6)) for r in range(9)};ids=[]
 while any(quota.values()):
  r=start%9
  if quota[r]:ids.append(start);quota[r]-=1
  start+=1
 return ids
def factory(t):
 return json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'factory.cjs'),str(t)],env=os.environ,check=True,capture_output=True,timeout=180).stdout)
def physical(x):
 for k in ('deck','read','S','regionF','regionN','favorites'):assert x['key8'][k]==x['key16'][k]
 out={}
 for arm,key,mode in [('K0',x['key8'],'K0'),('LF4',x['key8'],'LF4'),('TB3',x['key16'],'K0')]:
  assert all(len(p)==(16 if arm=='TB3' else 8) for p in key['pairs' if arm=='TB3' else 'core_pairs'])
  out[arm]=[]
  for p in x['pt']:
   c,g=gather(key,p,mode);d,h=scatter(key,p,mode)
   assert c==d and g==h and scatter(key,c,mode,True)[0]==p and gather(key,c,mode,True)[0]==p and all(a!=b for a,b in zip(c,c[1:]))
   out[arm].append(c)
  assert list(map(len,out[arm]))==[98,102,117,101,136,123,118,119,113]
  assert [prefix(a,b) for a,b in itertools.combinations(out[arm],2)]==[prefix(a,b) for a,b in itertools.combinations(x['pt'],2)]
 assert x['structural_attempts']-1==len(x['rejected_plans'])==x['rejections']['opening_tree']
 return out
def count(S):
 h=[0]*64;o=[0]*64;status=collections.Counter()
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b));d=0
  while d<n and a[d]==b[d]:d+=1
  if d==n:status['identical' if len(a)==len(b) else 'prefix_only']+=1;continue
  if d==0:status['zero_prefix']+=1;continue
  status['eligible']+=1
  for k in range(1,min(65,n-d)):
   o[k-1]+=1;h[k-1]+=int(a[d+k]==b[d+k])
 return {'h':h,'o':o,'status':dict(sorted(status.items()))}
def recount(S):
 h=[];o=[];st=collections.Counter()
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];n=min(len(a),len(b));d=next((t for t in range(n) if a[t]!=b[t]),n)
   st['identical' if len(a)==len(b) else 'prefix_only' if d==n else 'eligible']+=0 # classification below
   if d==n:st['identical' if len(a)==len(b) else 'prefix_only']+=1
   elif not d:st['zero_prefix']+=1
   else:st['eligible']+=1
 for k in range(1,65):
  v=[]
  for i in range(len(S)):
   for j in range(i+1,len(S)):
    a,b=S[i],S[j];n=min(len(a),len(b));d=next((t for t in range(n) if a[t]!=b[t]),n)
    if 0<d<n and d+k<n:v.append(int(a[d+k]==b[d+k]))
  h.append(sum(v));o.append(len(v))
 return {'h':h,'o':o,'status':dict(sorted((k,v) for k,v in st.items() if v))}
def packet(x):
 a=physical(x);out=[]
 for arm in ARMS:
  S=a[arm];H=fast([S])[0];T,info=make(S,H,x['trial'],arm);audit(S,T,H,info['permutation']);NH=fast([T])[0]
  for z in H:
   xs=S[z['i']][z['start']:z['end']];ys=S[z['j']][z['other_start']:z['other_end']];xt=T[z['i']][z['start']:z['end']];yt=T[z['j']][z['other_start']:z['other_end']]
   assert xt==[info['permutation'][v] for v in xs] and yt==[info['permutation'][v] for v in ys] and len(xs)>=24 and len(xs)-len(set(xs))>=3 and 4*sum(a==b for a,b in zip(xs,ys))<=len(xs)
  for control,seq in ((False,S),(True,T)):
   v=count(seq);assert v==recount(seq)
   q={'trial':x['trial'],'language':x['language'],'book':x['book'],'arm':arm,'null':control,'S':seq,'lag':v}
   if control:q.update(protected_spans=H,redetected_spans=NH,null_info=info)
   out.append({'row':q,'sha256':hashobj(q)})
 return out
def verify(rows,groups,ids,physical_check=True):
 assert len(rows)==len(ids)*6 and len(groups)==len(ids);d={}
 for z in rows:
  q=z['row'];k=(q['trial'],q['arm'],q['null']);assert k not in d and z['sha256']==hashobj(q);d[k]=q
 assert set(d)=={(t,a,c) for t in ids for a in ARMS for c in (False,True)}
 for x,t in zip(groups,ids):
  assert x['trial']==t and x['language']==('en' if t%9<3 else 'fi');orig=physical(x) if physical_check else x['arms']
  for a in ARMS:
   for c in (False,True):
    q=d[t,a,c];assert q['language']==x['language'] and q['book']==x['book'] and q['lag']==count(q['S'])==recount(q['S'])
    if not c:assert q['S']==orig[a]
    else:
     z=d[t,a,False];H=q['protected_spans'];assert H==fast([z['S']])[0];audit(z['S'],q['S'],H,q['null_info']['permutation']);assert q['redetected_spans']==fast([q['S']])[0]
     assert q['null_info']['changed_sites']==[[i,j] for i,(u,v) in enumerate(zip(z['S'],q['S'])) for j,(m,n) in enumerate(zip(u,v)) if m!=n]
 return list(d.values())
def vectors(q):
 h=q['lag']['h'];o=q['lag']['o'];return [sum(h[a:b]) for a,b in EDGES],[sum(o[a:b]) for a,b in EDGES]
def draws(groups):
 r=random.Random(375200000);by={l:[g['trial'] for g in groups if g['language']==l] for l in ('en','fi')}
 return [[r.choice(by[l]) for l in ('en','fi') for _ in by[l]] for _ in range(2000)]
def quant(v):
 v=sorted(x for x in v if x is not None)
 return [v[49],v[1949]] if len(v)==2000 else ([v[int(.025*(len(v)-1))],v[int(.975*(len(v)-1))]] if v else None)
def mean(v):
 v=[x for x in v if x is not None];return statistics.mean(v) if v else None
def report(rows,groups,ds):
 by={(q['trial'],q['arm'],q['null']):vectors(q) for q in rows};result={'cells':{},'differences':{}}
 for arm in ARMS:
  for control in (False,True):
   for lang in ('pooled','en','fi'):
    ids=[g['trial'] for g in groups if lang=='pooled' or g['language']==lang];cell=[]
    for w in range(5):
     def calc(ts):
      vs=[by[t,arm,control] for t in ts];cs=[v[0][w] for v in vs];op=[v[1][w] for v in vs];rates=[c/o if o else None for c,o in zip(cs,op)];shares=[v[0][w]/sum(v[0]) if sum(v[0]) else None for v in vs]
      return {'packet_count':len(ts),'count':sum(cs),'opportunities':sum(op),'pooled_rate':sum(cs)/sum(op) if sum(op) else None,'mean_packet_rate':mean(rates),'return_share':sum(cs)/sum(sum(v[0]) for v in vs) if sum(sum(v[0]) for v in vs) else None,'mean_packet_share':mean(shares),'n_valid':sum(x is not None for x in rates),'missing':sum(x is None for x in rates),'share_valid':sum(x is not None for x in shares),'share_missing':sum(x is None for x in shares)}
     z=calc(ids); bs=[calc([t for t in draw if t in ids]) for draw in ds]
     z['bootstrap95']={k:quant([b[k] for b in bs]) for k in ('pooled_rate','mean_packet_rate','return_share','mean_packet_share')};cell.append(z)
    s2=[sum(by[t,arm,control][0][:4]) for t in ids];result['cells'][f'{arm}/{"null" if control else "original"}/{lang}']={'windows':cell,'S2':{'values':s2,'median':statistics.median(s2),'min':min(s2),'max':max(s2),'n_valid':len(s2),'missing':0}}
 for a,b in itertools.combinations(ARMS,2):
  for control in (False,True):
   for lang in ('pooled','en','fi'):
    ids=[g['trial'] for g in groups if lang=='pooled' or g['language']==lang];out=[]
    for w in range(5):
     def calc(ts):
      p=[by[t,a,control] for t in ts];q=[by[t,b,control] for t in ts];x=[u[0][w]/u[1][w] if u[1][w] else None for u in p];y=[u[0][w]/u[1][w] if u[1][w] else None for u in q];d=[u-v for u,v in zip(x,y) if u is not None and v is not None];oa=sum(u[1][w] for u in p);ob=sum(u[1][w] for u in q)
      return {'mean_paired_packet_rate_difference':mean(d),'pooled_ratio_difference':sum(u[0][w] for u in p)/oa-sum(u[0][w] for u in q)/ob if oa and ob else None,'n_valid':len(d),'missing':len(ts)-len(d)}
     z=calc(ids);bs=[calc([t for t in draw if t in ids]) for draw in ds];z['bootstrap95']={k:quant([v[k] for v in bs]) for k in ('mean_paired_packet_rate_difference','pooled_ratio_difference')};out.append(z)
    result['differences'][f'{a}-{b}/{"null" if control else "original"}/{lang}']=out
 return result
def finalizer(path,groups,ids):
 rows=json.loads(Path(path).read_text());qs=verify(rows,groups,ids)
 for x in groups:
  assert factory(x['trial'])==x
  for a in ARMS:
   q=next(z for z in qs if z['trial']==x['trial'] and z['arm']==a and z['null']);orig=next(z for z in qs if z['trial']==x['trial'] and z['arm']==a and not z['null'])
   t,info=make(orig['S'],q['protected_spans'],x['trial'],a);assert t==q['S'] and info==q['null_info']
 return qs
def draw_and_write(dest,ids):
 dest.mkdir(parents=True,exist_ok=False);groups=[];rows=[]
 for t in ids:
  x=factory(t);groups.append(x);rows.extend(packet(x));print('group',t,flush=True)
 write(dest/'groups.json',groups);write(dest/'rows.json',rows)
 return groups,rows
def seal(dest):
 return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.iterdir()) if p.is_file()}
def analyse(dest,groups,rows):
 ds=draws(groups);write(dest/'draws.json',ds);result=report([z['row'] for z in rows],groups,ds);write(dest/'report.json',result);return result
def prepare():
 clock('before preparation',1200)
 from instrument import test
 assert test()['cases']>0
 for k in (1,4,8,16,32,64):
  a=[0,1]+[3]*k;b=[0,2]+[3]*k;v=count([a,b]);assert v==recount([a,b]) and v['h']==[int(i<k) for i in range(64)] and v['o']==v['h']
 for S,expected in [([[0],[0]],'identical'),([[0],[0,1]],'prefix_only'),([[0],[1]],'zero_prefix'),([[0,1],[0,2]],'eligible')]:assert count(S)==recount(S) and count(S)['status'][expected]==1
 # Physical full-sized development record; exercise the same serialized finalizer used later.
 dest=G/'preparation';groups,rows=draw_and_write(dest,[375000001]);q=finalizer(dest/'rows.json',groups,[375000001]);assert len(q)==6
 def rejects(bad,gs=groups,ids=[375000001]):
  write(dest/'bad.json',bad)
  try:finalizer(dest/'bad.json',gs,ids)
  except (AssertionError,ValueError,KeyError):return
  raise AssertionError('corruption accepted')
 bad=copy.deepcopy(rows);bad[0]['row']['lag']['h'][0]+=1;bad[0]['sha256']=hashobj(bad[0]['row']);rejects(bad)
 bad=copy.deepcopy(rows);bad[0]['row']['lag']['o'][0]+=1;bad[0]['sha256']=hashobj(bad[0]['row']);rejects(bad)
 rejects(rows[:-1]);rejects(rows+[rows[0]])
 bad=copy.deepcopy(rows);bad[0]['row']['language']='en';bad[0]['sha256']=hashobj(bad[0]['row']);rejects(bad)
 bad=copy.deepcopy(groups);bad[0]['source_hash']='0'*64;rejects(rows,bad)
 # Full-shaped analysis fixture, with missing denominators, ties and paired duplicate indices.
 gs=[{'trial':i,'language':'en' if i<16 else 'fi'} for i in range(32)];base=[]
 for g in gs:
  for a in ARMS:
   for null in (False,True):
    h=[1]*64;o=[10]*64
    if g['trial']==0:h[:4]=[0]*4;o[:4]=[0]*4
    base.append({'trial':g['trial'],'language':g['language'],'arm':a,'null':null,'lag':{'h':h,'o':o}})
 ds=draws(gs);assert any(len(set(d))<len(d) for d in ds);z=report(base,gs,ds);assert z['cells']['K0/original/pooled']['windows'][0]['missing']==1
 assert all(x['mean_paired_packet_rate_difference']==0 and x['bootstrap95']['mean_paired_packet_rate_difference']==[0,0] for x in z['differences']['K0-LF4/original/pooled'])
 write(dest/'fixture_report.json',z);write(dest/'fixture_draws.json',ds)
 shifted=copy.deepcopy(base)
 for row in shifted:
  if row['arm']=='K0':row['lag']['h'][0:4]=[2]*4;row['lag']['o'][0:4]=[10]*4;row['lag']['h'][32:64]=[0]*32
 zz=report(shifted,gs,ds);assert zz['differences']['K0-LF4/original/pooled'][0]['bootstrap95']['mean_paired_packet_rate_difference'][0]>0 and zz['differences']['K0-LF4/original/pooled'][4]['bootstrap95']['mean_paired_packet_rate_difference'][1]<0
 write(dest/'fixture_shift_report.json',zz)
 write(O/'PREPARATION.json',{'counter_boundaries':[1,4,8,16,32,64],'physical':True,'null':True,'finalizer_rejections':['rehashed_count','rehashed_opportunity','missing','duplicate','wrong_language','source_substitution'],'full_shape_fixture':32,'mixed_missing_ties':True,'paired_multiplicity':True,'sensitivity':'fixed early increase and late decrease; not a power claim','artifacts':seal(dest)})
 clock('after preparation',1200)
def freeze():
 import pathlib
 files=['study_375.py','factory.cjs','source.cjs','tc109.cjs','encoders.cjs','detector_audit.py','detect.cjs','instrument.py','block_null.py','INPUTS.json','PREPARATION.json']
 write(O/'FREEZE.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{p:hashlib.sha256((O/p).read_bytes()).hexdigest() for p in files},'pilot':select(375010000,8),'main':select(375100000,32),'bootstrap_seed':375200000,'bootstrap_samples':2000,'windows':EDGES,'rules':'prescribed sample; no outcome selection; stop on validation or doubled-runtime forecast failure; null exhaustion aborts; pair eligibility requires nonzero shared prefix and observed mismatch; five windows all reported; all scientific data sealed before inference'})
 clock('sealed preparation and code',1200)
def phase(stage,ids):
 clock('before '+stage,1200);start=time.time();dest=G/stage;groups,rows=draw_and_write(dest,ids)
 write(O/(stage.upper()+'_SEAL.json'),{'scientific_hashes':seal(dest),'inference_started':False,'ids':ids,'packets':len(rows)})
 qs=finalizer(dest/'rows.json',groups,ids);assert len(qs)==len(rows);result=analyse(dest,groups,rows);elapsed=time.time()-start
 clock('after '+stage,1200);return groups,rows,result,elapsed
def replay(stage,ids,groups,rows):
 clock('before '+stage+' replay',1200);t=time.time();dest=G/(stage+'_replay');g,r=draw_and_write(dest,ids);assert canon(g)==canon(groups) and canon(r)==canon(rows);finalizer(dest/'rows.json',g,ids);analyse(dest,g,r)
 assert seal(dest)==seal(G/stage);elapsed=time.time()-t;clock('after '+stage+' replay',1200);return elapsed
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='prepare':prepare();freeze()
 elif mode=='pilot':
  ids=select(375010000,8);g,r,z,t=phase('pilot',ids);u=replay('pilot',ids,g,r);remaining=10800-(time.time()-START);forecast=2*4*(t+u)+1200
  write(O/'PILOT.json',{'groups':8,'en':4,'fi':4,'packets_original':24,'packets_null':24,'generation_report_seconds':t,'regeneration_report_seconds':u,'forecast_with_reserve_seconds':forecast,'remaining_seconds':remaining,'pass':forecast<remaining})
  assert forecast<remaining
 elif mode=='main':
  assert json.loads((O/'PILOT.json').read_text())['pass'];ids=select(375100000,32);g,r,z,t=phase('main',ids);u=replay('main',ids,g,r);write(O/'VALIDATION.json',{'groups':len(g),'originals':96,'nulls':96,'all_independent_lag_and_physical':True,'null_regeneration_and_invariants':True,'fresh_regeneration':True,'bootstrap_and_report_identical':True,'generation_seconds':t,'reconstruction_seconds':u})
 else:raise ValueError(mode)
