import os,sys,json,hashlib,subprocess,time,datetime,pathlib,random,math,statistics
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
O=pathlib.Path(__file__).resolve().parent;G=O/'generated'; OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/tc_leak_m_screen_20261029');sys.path[:0]=[str(O),'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts']
import independent as V,onset,shape,counter,marathon8b_card_20261029 as C
from scipy.stats import beta,binom
START=datetime.datetime.fromisoformat('2026-10-29T15:49:02+00:00');OPEN=[24,24,24,5,9,5,20,20,20]
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def clock(stage):
 t=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(); z={'stage':stage,'utc':now(),'elapsed':t,'remaining':10800-t,'basis':'UTC elapsed, Mac does not sleep'}
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 if t>9600:raise RuntimeError('delivery reserve reached')
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def record(p):p=pathlib.Path(p);return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def save(name,obj):(O/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def rows(p):return [json.loads(x) for x in pathlib.Path(p).open()]
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def runjobs(name,jobs,namespace):
 src=G/(name+'_jobs.json');dst=G/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 remaining=9600-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),str(src),str(dst),str(namespace),str(time.time()+remaining)],env=env,check=True,timeout=remaining);return rows(dst)
def score(q):
 s=C.score(q)[0];s.update({k:q[k] for k in ['id','trial','m','level','c','language','book']});r=onset.recount(q['S']);assert r['S2']==q['values']['S2'];sh=shape.from_lags(r['lag_counts'],r['opportunities']);s.update(S2=r['S2'],C6=q['values']['C6'],E8=r['E8'],lag_counts=r['lag_counts'],opportunities=r['opportunities'],D66=sh['shape'],D66_inside=sh['inside'],guards=sum(x['guards'] for x in q['trace']));return s
def validate(q,s):
 assert V.decode(q)==q['pt'];v=V.measure(q,OPEN)
 for k,a in v.items():
  b=s[k];assert (a is None)==(b is None),(k,a,b)
  if a is not None:assert abs(a-b)<=1e-9,(k,a,b)
 k=q['key'];assert sorted(k['deck'])==list(range(83)) and len(set(k['read']))==len(k['read'])
 for i,a in enumerate(k['actions']):assert sorted(a)==list(range(83)) and all(a[p]!=k['read'][i] for p in k['read'])
 a=counter.count_packet(q['S']);hits=[sum(z['lag_counts'][i] for z in a) for i in range(64)];opp=[sum(z['lag_opportunities'][i] for z in a) for i in range(64)];assert hits==s['lag_counts'] and opp==s['opportunities'];b=counter.pool(a);assert abs(counter.deviance(*b)-s['D66'])<1e-9
 assert len(k['regionF'])==41 and len(k['regionN'])==42 and set(k['read'])<=set(k['regionF']);return True
def ci(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def dist(vals,target):
 v=sorted(x for x in vals if x is not None and math.isfinite(x));n=len(v)
 if not n:return {'n':0,'missing':len(vals),'inside':False}
 lo=v[math.ceil(.025*n)-1];hi=v[math.ceil(.975*n)-1];return {'n':n,'missing':len(vals)-n,'median':statistics.median(v),'central95':[lo,hi],'inside':lo<=target<=hi}
def structure(a):return {k:sum(x['hits'][k] is True for x in a) for k in C.THRESHOLDS}
def summary(a):
 n=len(a);cor=lambda x:x['b']>=110.904 and x['S2']<=66;tri=lambda x:cor(x) and x['C6']>=32.5091324;ons=lambda x:cor(x) and x['E8'] is not None and x['E8']<=.227; exact=lambda x:cor(x) and x['E8'] is not None and x['E8']<=15/66
 counts={k:sum(f(x) for x in a) for k,f in [('corner',cor),('triple',tri),('onset',ons),('onset_exact_15_66',exact),('onset_D66',lambda x:ons(x) and x['D66_inside'])]};card=C.summarize(a);s2=dist([x['S2'] for x in a],66);e8=dist([x['E8'] for x in a],.227);st=structure(a);ordinary=counts['corner']>=64 and counts['triple']>=40 and card['pass'] and s2['inside'] and min(st.values())>=26 and sum(x['doubles']+x['guards'] for x in a)==0
 lag=[sum(x['lag_counts'][i] for x in a) for i in range(64)];opp=[sum(x['opportunities'][i] for x in a) for i in range(64)];bins=[(0,4),(4,8),(8,16),(16,32),(32,64)];rates=[sum(lag[i:j])/sum(opp[i:j]) for i,j in bins]
 vals=[counter.stats(*counter.pool(counter.count_packet([]))) ] if False else []
 for x in a:
  c=[sum(x['lag_counts'][i:j]) for i,j in bins];o=[sum(x['opportunities'][i:j]) for i,j in bins];vals.append(counter.stats(c,o))
 target=counter.stats([4,11,17,34,17],[144,144,288,576,1152]);v5=[dist([v[i] for v in vals],target[i]) for i in range(4)]
 return {'n':n,'counts':counts,'intervals_95':{k:ci(v,n) for k,v in counts.items()},'card':card,'S2':s2,'E8':e8,'C6':dist([x['C6'] for x in a],32.5091324),'D66':dist([x['D66'] for x in a],shape.REGION),'structure':st,'guards':sum(x['guards'] for x in a),'ordinary_core':ordinary,'v3':ordinary and e8['inside'],'v4_reachable':ordinary and e8['inside'] and counts['onset_D66']>=5,'v5_cohort_marginals':v5,'v5_constants':target,'pooled_lag_rates':rates,'onset_flip_trials':[x['trial'] for x in a if ons(x)!=exact(x)]}
def precheck():
 clock('precheck start');assert sha(OLD/'PROTOCOL.json')==(OLD/'PROTOCOL.sha256').read_text().strip();deps=json.loads((OLD/'DEPENDENCIES.json').read_text())['authenticated_records'];
 for x in deps:assert record(x['path'])==x,x['path']
 manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text())['files']
 for x in manifest:
  p=OLD.parents[1]/x['path']; assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],str(p)
 saved=json.loads((G/'saved.json').read_text());replay=rows(G/'replay.jsonl');assert saved==replay and len(saved)==16
 oldscores={(x['id'],x['trial']):x for x in rows(OLD/'generated/pilot_scores.jsonl')};checks=[];counter.fixtures();shape.fixtures()
 for q in replay:
  s=score(q);old=oldscores[q['id'],q['trial']];validate(q,s)
  for k in ['flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8']:
   a,b=s[k],old[k];assert (a is None)==(b is None) and (a is None or abs(a-b)<=1e-9),(k,a,b)
  for k in ['doubles','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint']:assert s[k]==old[k],k
  for k in ['lag_counts','opportunities']:
   if k in old:assert s[k]==old[k],k
  checks.append({'id':q['id'],'trial':q['trial'],'packet_scores_scatter_recount':'PASS'})
 # Rehearse aggregation and complete validation on the saved-only packets.
 for ident in ['TC-m24-L3','UNIFORM-m24']:summary([score(q) for q in replay if q['id']==ident])
 cap={'corner_P_at_least_64':float(binom.sf(63,256,55/128)),'triple_P_at_least_40':float(binom.sf(39,256,40/128))};cap['joint_conservative_union_bound']=max(0,cap['corner_P_at_least_64']+cap['triple_P_at_least_40']-1);assert cap['joint_conservative_union_bound']>=.8
 # Rehearse the actual generator and paired replay on saved-only trial IDs.
 jobs=[{k:q[k] for k in ['stage','id','m','level','c','trial']} for q in replay]
 assert runjobs('saved_rehearsal',jobs,134000000)==replay
 # Exercise the fixed-sign pilot and a manifest/finalizer on saved values.
 r=random.Random(175290002); vectors=[[1 if r.getrandbits(1) else -1 for _ in range(8)] for _ in range(9999)]
 ss=[score(q) for q in replay];dif=[ss[i]['b']-ss[i+8]['b'] for i in range(8)];assert 1<=1+sum(sum(x*y for x,y in zip(dif,z))>=sum(dif)-1e-12 for z in vectors)<=10000
 (G/'rehearsal_manifest.json').write_text(json.dumps([record(G/'saved_rehearsal_packets.jsonl')])+'\n')
 # Freeze actual node reads and imported code/protocol before any fresh draw.
 files=set(json.loads((G/'replay.jsonl.IO.json').read_text()));files.discard(str((G/'jobs.json').resolve()));files.update(str(pathlib.Path(m.__file__).resolve()) for m in list(sys.modules.values()) if getattr(m,'__file__',None) and pathlib.Path(m.__file__).is_file());files.add('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon8b_20261029/FINGERPRINT_CARD_V2.json');files.update(str(p.resolve()) for p in [O/'factory.cjs',O/'worker.cjs',O/'run.py',O/'FACTORY_SPEC.md',OLD/'PROTOCOL.json',OLD/'PROTOCOL.sha256',OLD/'DEPENDENCIES.json',OLD/'GENERATED_MANIFEST.json']);pins=[record(p) for p in sorted(files) if pathlib.Path(p).is_file()];save('RUNTIME_PINS.json',{'utc':now(),'files':pins});
 protocol={'utc':now(),'namespace':175000000,'pilot':balanced(175020000,64),'main':balanced(175200000,256),'m':24,'c':.015673386,'pair':'TC L3 and unchanged uniform L0','source':'arm A','pilot_rule':'paired upward sign-permutation b and C6 p<.01, 9999 fixed signs, add-one; each structure >=7 per arm; zero guard/doubles','main_rule':'ordinary core corner>=64 triple>=40, six scalar and S2 central95, six structure>=26, zero guards/doubles; v3 E8 containment; v4 onset+D66>=5 plus full cohort gates; v5 cohort marginal containment only','capability':cap,'capability_note':'selected-screen planning rates, not unbiased population estimates; joint lower bound uses union bound','pilot_min_p':.0001,'sign_seed':175290002,'independence':'informed source inspection; shared RNG, source, detector/card; independent factory and physical scatter validation','runtime_pins_sha256':sha(O/'RUNTIME_PINS.json')};save('PROTOCOL.json',protocol);save('PRECHECK.json',{'status':'PRECHECK_PASS','utc':now(),'authenticated_dependency_records':len(deps),'authenticated_bulk_files':len(manifest),'saved_checks':checks,'rehearsed':'packet generation, scoring, aggregate, scatter and 64-lag/D66 validator on saved inputs','protocol_sha256':sha(O/'PROTOCOL.json')});clock('PRECHECK_PASS')
def generate(stage,base,n):
 clock(stage+' generation start');cs=[dict(id='TC-m24-L3',m=24,level=3,c=.015673386),dict(id='UNIFORM-m24',m=24,level=0,c='uniform')];jobs=[dict(stage=stage,**c,trial=t) for t in balanced(base,n) for c in cs];p=runjobs(stage,jobs,175000000);clock(stage+' generation complete');return p
def scoring(stage,p):
 clock(stage+' scoring start');s=[]
 with (G/(stage+'_scores.jsonl')).open('w') as f:
  for q in p:
   x=score(q);s.append(x);f.write(json.dumps(x,allow_nan=False)+'\n')
 clock(stage+' scores complete');return s
def pilot():
 clock('pilot start');t=time.monotonic();p=generate('pilot',175020000,64);s=scoring('pilot',p);a=s[::2];b=s[1::2];assert len(a)==len(b)==64 and all(x['trial']==y['trial'] for x,y in zip(a,b));rng=random.Random(175290002);vectors=[[1 if rng.getrandbits(1) else -1 for _ in a] for _ in range(9999)];pv={}
 for k in ['b','C6']:
  dif=[x[k]-y[k] for x,y in zip(a,b)];obs=sum(dif);pv[k]=(1+sum(sum(u*v for u,v in zip(dif,z))>=obs-1e-12 for z in vectors))/10000
 sa=structure(a);sb=structure(b);guards=sum(x['doubles']+x['guards'] for x in s);good=all(x<.01 for x in pv.values()) and min([*sa.values(),*sb.values()])>=7 and guards==0
 for q,x in zip(p,s):validate(q,x)
 elapsed=time.monotonic()-t;remaining=9600-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();forecast=elapsed*4+600;good=good and forecast<remaining
 save('PILOT.json',{'utc':now(),'paired_p':pv,'TC_structure':sa,'uniform_structure':sb,'doubles_guards':guards,'seconds':elapsed,'remaining_seconds_to_delivery_reserve':remaining,'main_validation_forecast_seconds':forecast,'status':'PASS' if good else 'PILOT STOP / TOO WEAK'});clock('pilot checkpoint');return good
def main():
 clock('main start');p=generate('main',175200000,256);s=scoring('main',p);save('SEAL.json',{'utc':now(),'before_aggregation':True,'files':[record(G/'main_packets.jsonl'),record(G/'main_scores.jsonl')]});clock('main sealed');a=s[::2];b=s[1::2];out={}
 for name,group in [('TC',a),('uniform',b)]:
  out[name]=summary(group);out[name]['language']={lang:summary([x for x in group if x['language']==lang]) for lang in ['en','fi']}
 save('CONFIRM.json',{'utc':now(),'cohorts':out});clock('main aggregation checkpoint');clock('validation start')
 checked=[]
 for i in list(range(0,32,2))+list(range(1,32,2)):
  validate(p[i],s[i]);checked.append({'id':p[i]['id'],'trial':p[i]['trial']})
 jobs=[{k:q[k] for k in ['stage','id','m','level','c','trial']} for q in p[:16]];replay=runjobs('validation_replay',jobs,175000000);assert replay==p[:16]
 pins=json.loads((O/'RUNTIME_PINS.json').read_text())['files'];changed=[x['path'] for x in pins if record(x['path'])!=x];assert not changed,changed
 save('VALIDATION.json',{'utc':now(),'status':'PASS','independent_records':checked,'paired_seed_replays':8,'postrun_runtime_hashes':'PASS','worker_wiring':'worker imports task-owned factory and physical codec'});clock('validation PASS')
if __name__=='__main__':
 if sys.argv[1]=='precheck':precheck()
 elif sys.argv[1]=='run':
  assert json.loads((O/'PRECHECK.json').read_text())['status']=='PRECHECK_PASS'
  if pilot():main()
