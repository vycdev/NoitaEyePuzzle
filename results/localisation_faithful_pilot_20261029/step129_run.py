import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']: os.environ[k]='1'
import collections,datetime,hashlib,importlib.util,json,math,random,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]; O=Path(__file__).resolve().parent; G=O/'generated'; L3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/corner_localisation_20261029'); L2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); L10=Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/localisation_calibration_20261029'); L1=Path('/Users/vycdev/code/NoitaEyePuzzle')
START=datetime.datetime.fromisoformat('2026-10-29T14:12:55+00:00'); anchor=time.monotonic(); initial=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def clock(s):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=max((now-START).total_seconds(),initial+time.monotonic()-anchor); z=dict(stage=s,utc=now.isoformat(),awake_seconds=elapsed,remaining_seconds=9000-elapsed); print(json.dumps(z),flush=True)
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 assert elapsed<9000; return elapsed
def read(f):return json.loads(Path(f).read_text())
def save(f,x): (O/f).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def pin(f):
 f=Path(f);return dict(path=str(f),bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest())
def imp(name,f):
 sp=importlib.util.spec_from_file_location(name,f);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def rows(f):
 with open(f) as h:
  for s in h:yield json.loads(s)
def node(script,mode,src,dst):
 env=dict(os.environ,TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(L1)); remain=9000-clock('before '+mode)-1200; assert remain>0
 args=['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1',str(O/script),mode,str(src),str(dst)]
 if mode=='batch':args.append(str(time.time()+remain))
 subprocess.run(args,cwd=ROOT,env=env,check=True,timeout=remain)
def prod(p,packets,label):
 src=G/(label+'_spec.json');dst=G/(label+'.json');src.write_text(json.dumps({**p,'packets':packets}));node('step129_scorer.cjs','edited',src,dst);return read(dst)
def ranking(g,test,cuts):
 out=[]
 for order,c in enumerate(cuts[1:]):
  counts={k:(sum(z['cuts'][c['id']]['b']>=test['cuts'][c['id']]['b'] and z['cuts'][c['id']]['S2']<=test['cuts'][c['id']]['S2'] for z in v),sum(z['cuts']['UNCUT']['b']>=test['cuts']['UNCUT']['b'] and z['cuts']['UNCUT']['S2']<=test['cuts']['UNCUT']['S2'] for z in v),len(v)) for k,v in g.items()}
  out.append(dict(cut=c['id'],remove=c['remove'],max_increase=max((a-b)/n for a,b,n in counts.values()),max_corner_fraction=max(a/n for a,b,n in counts.values()),order=order))
 return sorted(out,key=lambda x:(-x['max_increase'],-x['max_corner_fraction'],x['order']))
def main():
 clock('before authentication'); p=read(L3/'PROTOCOL.json'); assert pin(L3/'PROTOCOL.json')['sha256']==(L3/'PROTOCOL.sha256').read_text().strip()
 for x in p['pins']:
  assert pin(x['path'])==x,x['path']
 bulk=L3/'generated/cohort_cuts.jsonl'; assert pin(bulk)['sha256']==read(L3/'COHORTS.json')['bulk']['sha256']
 eligible=['s92-m8','s92-m16','s94-m12','s94-m16','s94-m20']; allg=collections.defaultdict(list)
 for z in rows(bulk):
  if z['cohort'] in eligible:allg[z['cohort']].append(z)
 assert all(len(allg[k])==256 for k in eligible)
 ix=list(range(256));random.Random(202610291020).shuffle(ix); ref=set(ix[:128]);g={k:([z for i,z in enumerate(sorted(allg[k],key=lambda z:z['trial'])) if i in ref] if k in ['s94-m12','s94-m16'] else allg[k]) for k in eligible}
 assert [len(g[k]) for k in eligible]==[256,256,128,128,256]
 unique=[];seen=set()
 for c in p['cuts']:
  t=tuple(c['remove'])
  if t not in seen: unique.append(c);seen.add(t)
 assert len(unique)==13
 # Full source and historical receipt pins, plus actual original factory dependencies.
 sources=[L3/x for x in ['PROTOCOL.json','PROTOCOL.sha256','COHORTS.json','ORACLES.json','PILOT.json','PILOT_SELECTION.json','GENERATED_MANIFEST.json','REPRODUCE.md','run.py','correction.py','independent.py']]+[L10/x for x in ['PROTOCOL.json','ALLOCATIONS.json','PILOT.json','IDENTITIES.json','DEPENDENCIES.json','step115_worker.cjs','step115_independent.py']]+[L2/'results/finite_m_refine_20261029'/x for x in ['PROTOCOL.json','GENERATED_MANIFEST.json','REPRODUCE.md','worker.cjs']]+[bulk]+[O/x for x in ['step129_run.py','step129_factory.cjs','step129_scorer.cjs','step129_independent.py']]
 p94=read(L2/'results/finite_m_refine_20261029/PROTOCOL.json')
 for x in p94['pins']:
  f=Path(x['path']);f=f if f.is_absolute() else L2/f
  if not f.exists(): f=L1/x['path']
  assert f.is_file() and f.stat().st_size==x['bytes'] and pin(f)['sha256']==x['sha256'],str(f)
  sources.append(f)
 # Freeze every decision before precheck or generation.
 start=129000000; en=[];fi=[]; t=start
 while len(en)<8 or len(fi)<8:
  a=en if t%9<3 else fi
  if len(a)<8:a.append(t)
  t+=1
 trials=[v for pair in zip(en,fi) for v in pair];jobs=[dict(law=law,trial=t,key_trial=t,arm='A',stage='step129') for t in trials for law in ['m12','m16']]
 protocol=dict(namespace=start,start_utc=START.isoformat(),cap_seconds=9000,delivery_reserve_seconds=1200,reference_trials={k:[z['trial'] for z in g[k]] for k in eligible},eligible=eligible,denominators={k:len(g[k]) for k in eligible},nominal_nonuncut=13,distinct_nonuncut=12,cut_order=unique,job_pool=jobs,selection='per law four lowest abs(rb-.5)+abs(rs-.5), tie trial; inclusive UNCUT ranks in corresponding step94 128-reference; no replacement',intervention_seed=129000021,precheck_seed=129000032,intervention=p['pilot']['edit'].replace('202610291021','129000021'),ranking=p['pilot']['top_cut'],balance='16 candidates per law, eight EN/eight FI; require selected four per law balanced EN/FI or INCOMPLETE',success='at least 6/8 exact singleton or exact target cluster, with all invariants and independent scores/rankings; otherwise TOO WEAK',pins=[pin(f) for f in dict.fromkeys(sources)])
 save('PROTOCOL.json',protocol); (O/'PROTOCOL.sha256').write_text(pin(O/'PROTOCOL.json')['sha256']+'\n'); clock('authentication and freeze checkpoint')
 # Precheck saved synthetic packets without invoking historical stages.
 rng=random.Random(129000032); sample=rng.sample([(k,z['trial']) for k in eligible for z in allg[k]],32); wanted=set(sample); pk={}
 for inp in p['inputs']:
  if not any(inp['prefix']+v in eligible for v in inp['laws']):continue
  for q in rows(inp['packets']):
   key=(inp['prefix']+q['law'],q['trial'])
   if key in wanted:pk[key]=q['S']
 assert len(pk)==32
 by={(k,z['trial']):z for k in eligible for z in allg[k]}; controls=prod(p,[{'S':pk[k]} for k in sample],'precheck');ind=imp('step129_independent',O/'step129_independent.py');old=imp('historical102',L3/'run.py'); maxerr=0
 for key,z in zip(sample,controls):
  v=ind.measure(pk[key],p); expected=by[key]
  for c in p['cuts']:
   a=z['values']['cuts'][c['id']];b=expected['cuts'][c['id']];d=v['cuts'][c['id']]
   for n in ['b','C6']:maxerr=max(maxerr,abs(a[n]-b[n]),abs(d[n]-b[n]));assert abs(a[n]-b[n])<=1e-9 and abs(d[n]-b[n])<=1e-9
   for n in ['S2','opportunities','N']:assert a[n]==b[n]==d[n]
  # Original includes duplicate E3; remove only the second occurrence after original ranking.
  oldrank=old.top(g,z['values'],p);oldrank=[x for x in oldrank if x['cut']!='LC-E3']; desired=ranking(g,z['values'],p['cuts']);desired=[x for x in desired if x['cut']!='LC-E3']; assert desired==oldrank
 # Explicit hand cases exercise both secondary and cross-cohort differences.
 h=[{'cut':'a','max_increase':.25,'max_corner_fraction':.5,'order':0},{'cut':'b','max_increase':.25,'max_corner_fraction':.75,'order':1}];assert sorted(h,key=lambda z:(-z['max_increase'],-z['max_corner_fraction'],z['order']))[0]['cut']=='b'
 assert max((a-b)/n for a,b,n in [(16,0,128),(64,0,256)])==.25
 save('PRECHECK.json',dict(passed=True,cases=32,cases_ids=sample,scalar_max_error=maxerr,integer_exact=True,entire_ranking_matches_original=True,original_nominal=13,distinct=12,secondary_tie_hand=True,cross_cohort_hand=True));clock('precheck PASS checkpoint')
 assert 9000-clock('before fresh generation')>=1200+300
 (G/'jobs.json').write_text(json.dumps(jobs));node('step129_factory.cjs','batch',G/'jobs.json',G/'packets.jsonl');plants=list(rows(G/'packets.jsonl'));assert len(plants)==32
 # Only uncut base scores are used for selection.
 base=prod(p,[{'S':q['S']} for q in plants],'base_scores'); selection=[]
 for law in ['m12','m16']:
  ref=g['s94-'+law];pool=[]
  for q,z in zip(plants,base):
   if q['law']!=law:continue
   u=z['values']['cuts']['UNCUT'];rb=sum(x['cuts']['UNCUT']['b']<=u['b'] for x in ref)/128;rs=sum(x['cuts']['UNCUT']['S2']<=u['S2'] for x in ref)/128
   pool.append((abs(rb-.5)+abs(rs-.5),q['trial'],rb,rs,q))
  for dist,t,rb,rs,q in sorted(pool,key=lambda x:(x[0],x[1]))[:4]:selection.append(dict(law=law,trial=t,language=q['language'],rb=rb,rs=rs,distance=dist))
 # Preserve requested balance rather than silently modify midpoint selection.
 if any(collections.Counter(x['language'] for x in selection if x['law']==law)!=collections.Counter({'en':2,'fi':2}) for law in ['m12','m16']):
  save('SELECTION.json',dict(selection=selection,reason='midpoint first four do not meet requested language balance; no intervention or scores run'));raise RuntimeError('INCOMPLETE: selected bases not balanced')
 rng=random.Random(129000021);lookup={(q['law'],q['trial']):q for q in plants};edits=[]
 for x in selection:
  target=rng.randrange(9);cluster=next(c for c in p['clusters'] if target in c);donors=[i for i in cluster if i!=target] or [i for i in range(9) if i!=target and p['opening_pair_matrix'][target][i]==max(p['opening_pair_matrix'][target])]; donor=rng.choice(donors);S=[s[:] for s in lookup[x['law'],x['trial']]['S']];tail=S[donor][p['open'][donor]+1:];rng.shuffle(tail);length=len(S[target])-p['open'][target]-1;tail=(tail*math.ceil(length/len(tail)))[:length];prev=S[target][p['open'][target]];repairs=0
  for i,v in enumerate(tail):
   if v==prev:v=(v+1)%83;repairs+=1
   tail[i]=v;prev=v
  S[target][p['open'][target]+1:]=tail
  assert list(map(len,S))==p['lengths'] and all(a!=b for s in S for a,b in zip(s,s[1:]))
  for i in range(9):
   for j in range(i+1,9):assert next((t for t,(a,b) in enumerate(zip(S[i],S[j])) if a!=b),min(len(S[i]),len(S[j])))==p['opening_pair_matrix'][i][j]
  edits.append({**x,'target':target,'donor':donor,'cluster':cluster,'repairs':repairs,'S':S})
 save('SELECTION.json',dict(selection=[{k:v for k,v in z.items() if k!='S'} for z in edits],edited_packet_sha256=hashlib.sha256(json.dumps(edits,sort_keys=True).encode()).hexdigest(),sealed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));clock('base and intervention selection sealed checkpoint')
 results=prod(p,edits,'edited'); out=[]
 for z in results:
  rank=ranking(g,z['values'],p['cuts']);rank=[x for x in rank if x['cut']!='LC-E3'];original=[x for x in old.top(g,z['values'],p) if x['cut']!='LC-E3'];assert rank==original
  best=rank[0];out.append(dict(law=z['law'],trial=z['trial'],language=z['language'],target=p['names'][z['target']],donor=p['names'][z['donor']],repairs=z['repairs'],ranking=rank,success=best['remove'] in ([z['target']],z['cluster'])))
 save('PILOT_SEALED.json',dict(cases=out,sealed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));clock('pilot scores sealed checkpoint')
 maximum=0
 for z in results:
  alt=ind.measure(z['S'],p)
  for c in p['cuts']:
   for n in ['b','C6']:maximum=max(maximum,abs(alt['cuts'][c['id']][n]-z['values']['cuts'][c['id']][n]));assert abs(alt['cuts'][c['id']][n]-z['values']['cuts'][c['id']][n])<1e-9
   for n in ['S2','opportunities','N']:assert alt['cuts'][c['id']][n]==z['values']['cuts'][c['id']][n]
  rank=ranking(g,alt,p['cuts']);rank=[x for x in rank if x['cut']!='LC-E3'];match=next(a for a in out if a['law']==z['law'] and a['trial']==z['trial']);assert rank==match['ranking']
 n=sum(x['success'] for x in out);save('INDEPENDENT.json',dict(passed=True,packets=8,scalar_max_error=maximum,integer_exact=True,complete_rankings_match=True,successes=n,reading='FEASIBILITY PASS' if n>=6 else 'TOO WEAK'));clock('independent validation checkpoint')
if __name__=='__main__':
 try:main()
 except Exception as e:
  save('STOP.json',dict(status='IMPLEMENTATION INCOMPLETE',error=repr(e)));clock('STOP checkpoint');raise
