import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
import sys,json,hashlib,collections,statistics,math,subprocess,time,datetime,pathlib
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; M=G/'mirror'; START=1793346435; END=START+10800
O=[24,24,24,5,9,5,20,20,20]; L=[0,5,10,20,40]; TARGET=[0,52,104,206,410]
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def clock(stage):
 t=time.time();v={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':round(t-START,3),'remaining_seconds':round(END-t,3)}
 print(v,flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v,sort_keys=True)+'\n')
 if t>END-1200:raise TimeoutError('20-minute delivery reserve')
def pin(p):return {'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def truth(p):
 locations=collections.defaultdict(list)
 for i,s in enumerate(p):
  for t in range(len(s)-3):locations[tuple(s[t:t+4])].append((i,t))
 masks=[set() for s in p]
 for v in locations.values():
  if len(v)>1:
   for i,t in v:masks[i].update(range(t,t+4))
 return masks,locations
def counts(m):return [sum(map(len,m)),sum(sum(t>O[i] for t in s) for i,s in enumerate(m))]
def raw(p,h):
 masks=[set() for s in p];false=[set() for s in p];pairs=0
 for w in h:
  if w['length']*w['strength']<97:continue
  i,j=w['i'],w['j'];a,b=w['start'],w['other_start'];n=w['length']
  masks[i].update(range(a,a+n));masks[j].update(range(b,b+n))
  for k in range(n):
   if p[i][a+k]!=p[j][b+k]:pairs+=1;false[i].add(a+k);false[j].add(b+k)
 return counts(masks),pairs,counts(false)
def row(p):
 erased,loc=truth(p['erased']);assert all(all(t+3<=O[i] for i,t in v) for v in loc.values() if len(v)>1)
 total,_=truth(p['pt']);r,fp,fe=raw(p['pt'],p['H']);pl=[set() for _ in p['pt']]
 for e in p['events']:
  i,t,n=e['body'],e['at'],e['length'];assert p['pt'][i][t:t+n]==e['tokens'];assert not pl[i].intersection(range(t,t+n));pl[i].update(range(t,t+n))
 assert counts(pl)==[TARGET[L.index(p['level'])]]*2
 return dict(trial=p['trial'],level=p['level'],language=p['language'],book=p['book'],raw=r,total=counts(total),planted=counts(pl),inherited=counts(erased),false_aligned=fp,false_endpoints=fe,physical=p['chars'])
def jobs(base,n):
 ids=[];j=base
 for lang in ['en','fi']:
  k=0
  while k<n//2:
   if (j%9<3)==(lang=='en'):ids.append(j);k+=1
   j+=1
 return [dict(trial=t+1008*i,level=l) for i,l in enumerate(L) for t in ids]
def summarize(rows,q):
 z=[r for r in rows if r['level']==0];q95=[sorted(max(0,r['raw'][d]-q[d]) for r in z)[math.ceil(.95*len(z))-1] for d in range(2)];out={}
 for lev in L:
  a=[r for r in rows if r['level']==lev];c=[[max(0,r['raw'][d]-q[d]) for d in range(2)] for r in a];med=lambda vals:[statistics.median(v[d] for v in vals) for d in range(2)]
  out[str(lev)]={'n':len(a),'raw_valid':[sum(r['raw'][d]<=r['total'][d] for r in a) for d in range(2)],'corrected_valid':[sum(v[d]<=r['total'][d] for r,v in zip(a,c)) for d in range(2)],'joint_valid':sum(all(v[d]<=r['total'][d] for d in range(2)) for r,v in zip(a,c)),'raw_median':med([r['raw'] for r in a]),'corrected_median':med(c),'total_median':med([r['total'] for r in a]),'planted':a[0]['planted'],'false_aligned':sum(r['false_aligned'] for r in a),'false_endpoints_sum':[sum(r['false_endpoints'][d] for r in a) for d in range(2)],'by_language':{lang:{'n':len(x:=[r for r in a if r['language']==lang]),'raw_median':med([r['raw'] for r in x]),'total_median':med([r['total'] for r in x])} for lang in ('en','fi')},'books':dict(collections.Counter(str(r['book']['id']) for r in a))}
 valid=all(v['joint_valid']>=math.ceil(.95*v['n']) for v in out.values());power=all(out[str(l)]['corrected_median'][d]>q95[d] for l in (10,20) for d in range(2))
 return {'levels':out,'zero_q95':q95,'validity':valid,'power':power,'verdict':'ESTIMATOR_INVALID' if not valid else 'UNPOWERED' if not power else 'PASS'}
def run(name,J):
 g=G/name;g.mkdir(exist_ok=False);dump(g/'jobs.json',J);env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(M),EDIT_NAMESPACE='579000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G));subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'produce579.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(END-1200)],env=env,check=True);return [json.loads(s) for s in (g/'packets.jsonl').read_text().splitlines()]
def load(name):return [json.loads(s) for s in (G/name/'packets.jsonl').read_text().splitlines()]
if __name__=='__main__':
 mode=sys.argv[1];clock(mode+'_before')
 if mode=='development':
  t=time.monotonic();pack=run(mode,[{'trial':579900000+i,'level':0 if i<8 else 20} for i in range(16)]);rows=[row(p) for p in pack];elapsed=time.monotonic()-t;z=[r['raw'] for r in rows[:8]];p=[r['raw'] for r in rows[8:]];sensitive=all(statistics.median(x[d] for x in p)>sorted(x[d] for x in z)[7] for d in range(2));forecast=2*(1999+40+160)*elapsed/16
  dump(P/'DEVELOPMENT.json',{'rows':rows,'seconds':elapsed,'doubled_forecast_including_rebuild':forecast,'sensitivity':sensitive,'runtime_pass':forecast+1200<END-time.time()});print('sensitivity',sensitive,'forecast',forecast,flush=True)
 elif mode=='calibration':
  rows=[row(p) for p in run(mode,[dict(trial=579100000+i,level=0) for i in range(1999)])];xs=[sorted(max(0,r['raw'][d]-r['total'][d]) for r in rows) for d in range(2)];q=[x[1979] for x in xs];dump(G/mode/'table.json',{'n':len(rows),'rank':1980,'q':q,'quantiles':{str(k):[x[math.ceil(k*len(x))-1] for x in xs] for k in [.5,.9,.95,.99,1]},'rows':rows,'packets_pin':pin(G/mode/'packets.jsonl')});dump(P/'CALIBRATION.json',{k:v for k,v in json.loads((G/mode/'table.json').read_text()).items() if k!='rows'})
 elif mode in ('pilot','main'):
  q=json.loads((P/'CALIBRATION.json').read_text())['q'];n=8 if mode=='pilot' else 32
  if mode=='main':assert json.loads((P/'PILOT.json').read_text())['summary']['verdict']=='PASS'
  rows=[row(p) for p in run(mode,jobs(579110000 if mode=='pilot' else 579120000,n))];dump(P/(mode.upper()+'.json'),{'q':q,'rows':rows,'summary':summarize(rows,q),'original_q_diagnostic':summarize(rows,[0,48]),'packets_pin':pin(G/mode/'packets.jsonl')})
 elif mode=='rebuild':
  dest=G/'rebuild';dest.mkdir(exist_ok=False);checks={}
  for name in ('calibration','pilot','main'):
   if not (G/name/'packets.jsonl').exists():continue
   original=G/name/'table.json' if name=='calibration' else P/(name.upper()+'.json');old=json.loads(original.read_text());rs=[row(p) for p in load(name)];assert rs==old['rows']
   if name=='calibration':assert [sorted(max(0,r['raw'][d]-r['total'][d]) for r in rs)[1979] for d in range(2)]==old['q']
   else:assert summarize(rs,old['q'])==old['summary'] and summarize(rs,[0,48])==old['original_q_diagnostic']
   dump(dest/(name+'.json'),old);checks[name]=pin(dest/(name+'.json'))==pin(original)
  dump(P/'REBUILD.json',{'canonical_json_equality':checks})
 clock(mode+'_checkpoint')
