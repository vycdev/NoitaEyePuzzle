import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[x]='1'
import json,hashlib,collections,statistics,math,subprocess,sys,time,datetime,pathlib
P=pathlib.Path(__file__).resolve().parent; D=P/'rerun'; G=P/'generated/rerun'; M=P/'generated/mirror'; F=M/'results/repeat_erased_total_coverage_calibration_20261030/factory498.cjs'
OPEN=[24,24,24,5,9,5,20,20,20]; LEVELS=[0,5,10,20,40]; START=1793336236; END=START+10800

def dump(p,x): pathlib.Path(p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(p):
 b=pathlib.Path(p).read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def clock(s):
 n=time.time();z={'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'charged_seconds':n-START,'remaining_seconds':END-n};print(z,flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 if END-n<1200:raise TimeoutError('delivery reserve')
def oracle(p):
 # Every occurrence of a repeated four-gram contributes all four endpoints;
 # overlapping same-body occurrences are distinct occurrences and are included.
 words=collections.defaultdict(list)
 for i,s in enumerate(p):
  for t in range(len(s)-3):words[tuple(s[t:t+4])].append((i,t))
 mask=[set() for s in p]
 for loc in words.values():
  if len(loc)>1:
   for i,t in loc:mask[i].update(range(t,t+4))
 return mask,words

def counts(mask):return [sum(map(len,mask)),sum(len([t for t in m if t>OPEN[i]]) for i,m in enumerate(mask))]
def intervals(p,H,threshold=97):
 # Independent difference-array interval union.
 diff=[[0]*(len(s)+1) for s in p]; false=0; endpoints=[set() for s in p]
 for h in H:
  if h['length']*h['strength']<threshold:continue
  for i,a,b in [(h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])]:diff[i][a]+=1;diff[i][b]-=1
  for t in range(h['length']):
   i,j=h['i'],h['j'];a,b=h['start']+t,h['other_start']+t
   if p[i][a]!=p[j][b]:false+=1;endpoints[i].add(a);endpoints[j].add(b)
 mask=[]
 for ds in diff:
  n=0;m=set()
  for t,v in enumerate(ds[:-1]):
   n+=v
   if n:m.add(t)
  mask.append(m)
 return mask,false,counts(endpoints)
def counter2(p,H):
 m=[set() for s in p]
 for h in H:
  if h['length']*h['strength']>=97:
   for i,a,b in [(h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])]:m[i].update(range(a,b))
 return m

def row(q):
 erased,words=oracle(q['erased'])
 for loc in words.values():
  if len(loc)>1:assert all(t+3<=OPEN[i] for i,t in loc)
 truth,_=oracle(q['pt']); mask,false,ep=intervals(q['pt'],q['H']);assert mask==counter2(q['pt'],q['H'])
 planted=[set() for s in q['pt']]
 for e in q['events']:
  assert q['pt'][e['body']][e['at']:e['at']+e['length']]==e['tokens']
  planted[e['body']].update(range(e['at'],e['at']+e['length']))
 assert counts(planted)==[{0:0,5:52,10:104,20:206,40:410}[q['level']]]*2
 return dict(trial=q['trial'],level=q['level'],book=q['book'],language=q['language'],raw=counts(mask),total=counts(truth),planted=counts(planted),inherited=counts(erased),incidental=counts([truth[i]-planted[i]-erased[i] for i in range(9)]),false_aligned=false,false_endpoints=ep,physical=q['chars'])
def run(name,jobs):
 g=G/name;g.mkdir(exist_ok=False);dump(g/'jobs.json',jobs)
 env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(M),EDIT_NAMESPACE='489000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(F),str(g/'jobs.json'),str(g/'packets.jsonl'),str(END-1200)],env=env,check=True)
 return [json.loads(x) for x in (g/'packets.jsonl').read_text().splitlines()]
def jobs(base,n):
 j=base; groups=[]
 for lang in ['en','fi']:
  k=0
  while k<n//2:
   if (j%9<3)==(lang=='en'):groups.append(j);k+=1
   j+=1
 return [dict(trial=t+1008*i,level=lev) for i,lev in enumerate(LEVELS) for t in groups]
def summarize(rs,q):
 out={};z=[r for r in rs if r['level']==0];q95=[sorted(max(0,r['raw'][d]-q[d]) for r in z)[math.ceil(.95*len(z))-1] for d in range(2)]
 for l in LEVELS:
  a=[r for r in rs if r['level']==l]; corr=[[max(0,r['raw'][d]-q[d]) for d in range(2)] for r in a]
  out[str(l)]={'n':len(a),'raw_valid':[sum(r['raw'][d]<=r['total'][d] for r in a) for d in range(2)],'corrected_valid':[sum(c[d]<=r['total'][d] for r,c in zip(a,corr)) for d in range(2)],'joint_valid':sum(all(c[d]<=r['total'][d] for d in range(2)) for r,c in zip(a,corr)),'raw_median':[statistics.median(r['raw'][d] for r in a) for d in range(2)],'corrected_median':[statistics.median(c[d] for c in corr) for d in range(2)],'total_median':[statistics.median(r['total'][d] for r in a) for d in range(2)],'planted':a[0]['planted'],'false_aligned':sum(r['false_aligned'] for r in a),'false_endpoints_sum':[sum(r['false_endpoints'][d] for r in a) for d in range(2)]}
 valid=all(v['joint_valid']>=math.ceil(.95*v['n']) for v in out.values());power=all(out[str(l)]['corrected_median'][d]>q95[d] for l in [10,20] for d in range(2))
 return {'levels':out,'zero_q95':q95,'validity':valid,'power':power,'verdict':'ESTIMATOR_INVALID' if not valid else 'UNPOWERED' if not power else 'PASS'}
if __name__=='__main__':
 mode=sys.argv[1];clock(mode+'_before')
 if mode=='runtime':
  t=time.monotonic();packets=run('runtime',[dict(trial=498910000+i,level=[0,5,10,20,40][i%5]) for i in range(10)]);rs=[row(q) for q in packets];sec=time.monotonic()-t
  dump(D/'RUNTIME.json',{'packets':10,'seconds':sec,'forecast_doubled_seconds':2*(1999+40+160)*sec/10,'reserve_seconds':1200,'remaining':END-time.time(),'rows':rs})
  print('forecast',2*(1999+40+160)*sec/10,flush=True)
  assert 2*(1999+40+160)*sec/10+1200<END-time.time()
 elif mode=='calibration':
  packets=run('calibration',[dict(trial=498100000+i,level=0) for i in range(1999)]);rs=[row(x) for x in packets];q=[sorted(max(0,r['raw'][d]-r['total'][d]) for r in rs)[1979] for d in range(2)]
  dump(D/'CALIBRATION.json',{'n':len(rs),'rank':1980,'q':q,'rows':rs,'packets_pin':sha(G/'calibration/packets.jsonl')})
 elif mode in ('pilot','main'):
  q=json.loads((D/'CALIBRATION.json').read_text())['q'];n=8 if mode=='pilot' else 32
  if mode=='main':assert json.loads((D/'PILOT.json').read_text())['summary']['verdict']=='PASS'
  packets=run(mode,jobs(498110000 if mode=='pilot' else 498120000,n));rs=[row(x) for x in packets];dump(D/(mode.upper()+'.json'),{'q':q,'rows':rs,'summary':summarize(rs,q),'packets_pin':sha(G/mode/'packets.jsonl')})
 elif mode=='rebuild':
  target=G/'rebuild';target.mkdir(exist_ok=False)
  for name in ['calibration','pilot','main']:
   file=G/name/'packets.jsonl'
   if not file.exists():continue
   rs=[row(json.loads(x)) for x in file.read_text().splitlines()];orig=json.loads((D/(name.upper()+'.json')).read_text());assert rs==orig['rows']
   if name=='calibration':assert [sorted(max(0,r['raw'][d]-r['total'][d]) for r in rs)[1979] for d in range(2)]==orig['q']
   else:assert summarize(rs,orig['q'])==orig['summary']
   dump(target/(name+'.json'),orig)
  dump(D/'REBUILD.json',{'result':'PASS','scope':'saved rows, correction quantiles and verdicts independently reconstructed from serialized packets','files':sorted(x.name for x in target.iterdir())})
 clock(mode+'_checkpoint')
