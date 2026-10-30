import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import json, hashlib, time, datetime, pathlib, itertools, collections, random, statistics, subprocess, sys
from physical641 import verify
from inverse641 import codec
P=pathlib.Path(__file__).resolve().parent; R=P.parent.parent; G=P/'generated'; START=1793354702
A=R/'results/dice24_five_six_floor_fresh_20261030'; B=R/'results/qt_locked_cells_independent_replication_20261030'; BG=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/qt_locked_cells_independent_replication_20261030/generated/main')
ROLES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; PAIRS=list(itertools.combinations(range(9),2)); FIX=[PAIRS.index((0,1)),PAIRS.index((6,8))]
ARMS={'dice':['K0','DICE24','K0_NULL','DICE24_NULL'],'qt':['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3']}
def clock(stage):
 t=time.time(); assert t-START<7200, 'hard time cap'; x={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':round(t-START,3)}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(x,flush=True)
def save(path,x):path.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def readl(p):
 with p.open() as f:return [json.loads(s) for s in f if s.strip()]
def raw1(bodies):
 assert len(bodies)==9
 out=[]
 for i,j in PAIRS:
  a,b=bodies[i],bodies[j]; n=min(len(a),len(b)); m=0
  while m<n and a[m]==b[m]:m+=1
  indexes=range(m+1,min(n,m+33)) if 0<m<n else ()
  z=list(indexes);out.append([sum(a[k]==b[k] for k in z),len(z)])
 return out
def raw2(bodies):
 out=[]
 for i in range(9):
  for j in range(i+1,9):
   eq=[a==b for a,b in zip(bodies[i],bodies[j])]; mis=next((k for k,v in enumerate(eq) if not v),len(eq))
   v=eq[mis+1:mis+33] if mis>0 and mis<len(eq) else []
   out.append([v.count(True),len(v)])
 return out
def reduce(v):
 c=[x[0] for x in v];s=sum(c);order=sorted(range(36),key=lambda i:(-c[i],i)); cutoff=c[order[1]]
 return {'S2':s,'opportunities':sum(x[1] for x in v),'T2':sum(c[i] for i in order[:2])/s if s else None,'D2':sum(c[i] for i in FIX)/s if s else None,'selected':order[:2] if s else [],'ties_at_second':[i for i in order if c[i]==cutoff] if s else [],'pairs':v}
def check(expected, fn, b):
 actual=fn(b); assert actual==expected,(actual,expected)
def parse(q):
 if q.get('FAIL') or q.get('status')=='FAILED_CONTROL':return None
 b=q['S'];assert len(b)==9 and all(isinstance(x,list) for x in b);return b
def nullcheck(q,p):
 r=q['null_receipt']; perm=r['P'];assert sorted(perm)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=x<=100000 for x in r['attempts'])
 for i,(a,b) in enumerate(zip(p['S'],q['S'])):
  assert collections.Counter(a)==collections.Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
  opening=max(next((k for k,(x,y) in enumerate(zip(a,s)) if x!=y),min(len(a),len(s))) for j,s in enumerate(p['S']) if j!=i)
  assert a[:opening+1]==b[:opening+1]
 for h in p['H']:
  for i,x in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][x:x+h['length']]==[perm[v] for v in p['S'][i][x:x+h['length']]]
def physical(q,by,study):
 if q.get('FAIL'):return
 if study=='dice':
  if q['control']:nullcheck(q,by[q['trial'],q['parent_id']])
  else:verify(q)
 else:
  assert all(codec(q['key'],p)[0]==s and codec(q['key'],s,True)[0]==p for p,s in zip(q['pt'],q['S']))
  assert all(a!=b for s in q['S'] for a,b in zip(s,s[1:]))
def auth():
 files=[(A/'generated/main.jobs.json',A,'generated/main.jobs.json'),(A/'generated/main.jsonl',A,'generated/main.jsonl'),(BG/'jobs.json',B,'generated/main/jobs.json'),(BG/'packets.jsonl',B,'generated/main/packets.jsonl'),(BG/'scores.json',B,'generated/main/scores.json')]; out=[]
 for path,base,key in files:
  entry=next(x for x in json.loads((base/'GENERATED_MANIFEST.json').read_text())['files'] if x['path']==key); data=path.read_bytes();h=hashlib.sha256(data).hexdigest();assert (len(data),h)==(entry['bytes'],entry['sha256']);out.append({'path':str(path),'bytes':len(data),'sha256':h})
 js=json.loads(files[0][0].read_text()); qt=json.loads(files[2][0].read_text()); populations={}
 for study,path,trials in [('dice',files[1][0],sorted({x['trial'] for x in js})),('qt',files[3][0],qt['trials'])]:
  qs=readl(path); by={(q['trial'],q['id']):q for q in qs};assert len(qs)==len(by);assert len(trials)==(128 if study=='dice' else 64)
  exp={(t,a) for t in trials for a in ARMS[study]};missing=sorted(exp-set(by));extra=sorted(set(by)-exp);assert not extra
  populations[study]={'trials':trials,'packets':qs,'by':by,'missing':missing}
  out.append({'study':study,'planned':len(exp),'present':len(qs),'missing':missing,'fail':[(q['trial'],q['id']) for q in qs if q.get('FAIL')], 'identities':[{'trial':t,'language':next((q['language'] for q in qs if q['trial']==t),None),'book':next((q.get('book') for q in qs if q['trial']==t and q.get('book')),None)} for t in trials]})
 save(P/'AUTHENTICATION.json',out);return populations
def summaries(rows,planned,seed=6412026,Bn=2000):
 groups={}; pairs={};rng=random.Random(seed)
 for study,arms in ARMS.items():
  sr=[r for r in rows if r['study']==study]; trials=planned[study];
  for arm in arms:
   for lang in ('all','en','fi'):
    subset=[r for r in sr if r['id']==arm and (lang=='all' or r['language']==lang)]; good=[r for r in subset if r['status']=='OK']; defined=[r for r in good if r['S2']]; n=len(subset); g={'planned':n,'failed_or_missing':n-len(good),'undefined':len(good)-len(defined),'pooled_counts':[sum(r['pairs'][i][0] for r in good) for i in range(36)],'pooled_opportunities':[sum(r['pairs'][i][1] for r in good) for i in range(36)],'fixed_opportunities':[[r['trial']]+[r['pairs'][i][1] for i in FIX] for r in good]}
    def quant(x):
     x=sorted(x);return [x[max(0,__import__('math').ceil(len(x)*p)-1)] for p in (.025,.5,.975)] if x else None
    g['T2_quantiles']=quant([r['T2'] for r in defined]);g['D2_quantiles']=quant([r['D2'] for r in defined]);g['strata']={}
    for label,lo,hi in [('0',0,0),('1-44',1,44),('45-95',45,95),('>95',96,10**9)]:
     z=[r for r in good if lo<=r['S2']<=hi];g['strata'][label]={'n':len(z),'T2_quantiles':quant([r['T2'] for r in z if r['T2'] is not None]),'D2_quantiles':quant([r['D2'] for r in z if r['D2'] is not None])}
    groups[study+'/'+arm+'/'+lang]=g
  for a,b in itertools.combinations(arms,2):
   data=[]; by={(r['trial'],r['id']):r for r in sr}
   for t in trials:
    x,y=by[t,a],by[t,b]
    if x['status']=='OK' and y['status']=='OK' and x['S2'] and y['S2']:data.append((x,y))
   for stat in ('T2','D2'):
    strata=collections.defaultdict(list)
    for x,y in data:strata[(x['language'],str(x['book']['id']))].append(x[stat]-y[stat])
    samples=[]
    if data:
     for _ in range(Bn):
      vals=[rng.choice(v) for v in strata.values() for i in range(len(v))];samples.append(sum(vals)/len(vals))
     samples.sort(); result={'n_complete_defined':len(data),'planned':len(trials),'mean':sum(x[stat]-y[stat] for x,y in data)/len(data),'ci95':[samples[max(0,__import__('math').ceil(Bn*.025)-1)],samples[max(0,__import__('math').ceil(Bn*.975)-1)]]}
    else:result={'n_complete_defined':0,'planned':len(trials),'mean':None,'ci95':None}
    pairs[study+'/'+a+'-'+b+'/'+stat]=result
 return {'groups':groups,'paired':pairs,'bootstrap_draws':Bn,'seed':seed}
def controls():
 v=[[0,32] for _ in PAIRS];v[FIX[0]][0]=18;v[FIX[1]][0]=11;other=next(i for i in range(36) if i not in FIX);v[other][0]=37;z=reduce(v);assert z['S2']==66 and z['T2']==55/66 and z['D2']==29/66
 w=[[0,32] for _ in PAIRS];w[FIX[0]][0]=18;w[FIX[1]][0]=11
 for k,i in enumerate(i for i in range(36) if i not in FIX):w[i][0]=2 if k<3 else 1
 assert reduce(w)['T2']==reduce(w)['D2']==29/66
 assert reduce([[0,0]]*36)['T2'] is None;one=[[0,1] for _ in PAIRS];one[0][0]=1;assert reduce(one)['T2']==1
 # Complete nine-body fixtures with explicitly hand-derived equality vectors.
 a=[1,2]+list(range(100,135)); b=[1,3]+list(range(200,235));b[2]=a[2];b[33]=a[33];b[34]=a[34]
 bodies=[a,b]+[[1000+i]*37 for i in range(7)];expected=[[0,0] for _ in PAIRS];expected[0]=[2,32]
 for fn in (raw1,raw2):check(expected,fn,parse({'S':bodies})); check([[0,0] for _ in PAIRS],fn,parse({'S':[[i]*3 for i in range(9)]}))
 short=[[1,2,7],[1,3,7]]+[[20+i]*3 for i in range(7)];e=[[0,0] for _ in PAIRS];e[0]=[1,1];check(e,raw1,short);check(e,raw2,short)
 same=[[1,2],[1,2]]+[[20+i]*2 for i in range(7)];check([[0,0] for _ in PAIRS],raw1,same);check([[0,0] for _ in PAIRS],raw2,same)
 swapped=bodies[:];swapped[1],swapped[8]=swapped[8],swapped[1];e2=[[0,0] for _ in PAIRS];e2[PAIRS.index((0,8))]=[2,32];check(e2,raw1,swapped);check(e2,raw2,swapped)
 # Actual faulty implementations rejected by identical fixture assertions.
 mutants={'wrong_denominator':lambda v:dict(reduce(v),T2=sum(sorted((x[0] for x in v),reverse=True)[:2])/sum(x[1] for x in v)), 'selected_for_fixed':lambda v:dict(reduce(v),D2=reduce(v)['T2']), 'wrong_role':lambda v:dict(reduce(v),D2=(v[0][0]+v[1][0])/sum(x[0] for x in v))}
 rejected=[]
 for name,fn in mutants.items():
  try:
   got=fn(v);assert (got['S2'],got['T2'],got['D2'])==(66,55/66,29/66)
  except AssertionError:rejected.append(name)
 assert len(rejected)==3
 # Real serialized report and bootstrap consumers: undefined, failed, missing, empty.
 dummy=[]; planned={'dice':[],'qt':[]}; empty=summaries(dummy,planned,Bn=3);save(G/'empty.json',empty);report(empty,G/'empty.md')
 for status in ('MISSING','FAIL','FAILED_CONTROL'):
  rows=[{'study':'dice','id':a,'trial':1,'language':'en','book':{'id':1},'status':status} for a in ARMS['dice']];x=summaries(rows,{'dice':[1],'qt':[]},Bn=3);save(G/(status+'.json'),x);report(x,G/(status+'.md'));assert x['groups']['dice/K0/all']['failed_or_missing']==1
 # Population-sized same-S2 calibration through actual summaries and Markdown.
 def planted(vec):
  z=reduce(vec);return [{'study':'dice','id':a,'trial':t,'language':'en','book':{'id':1},'status':'OK',**z} for t in range(128) for a in ARMS['dice']]
 x=summaries(planted(v),{'dice':list(range(128)),'qt':[]},Bn=10);y=summaries(planted(w),{'dice':list(range(128)),'qt':[]},Bn=10);report(x,G/'concentrated.md');report(y,G/'spread.md');assert x['groups']['dice/K0/all']['T2_quantiles'][1]==55/66 and y['groups']['dice/K0/all']['T2_quantiles'][1]==29/66
 save(P/'CONTROLS.json',{'status':'PASS','count_vectors':'18,11,37 and spread 3x2+31x1','mutants_rejected':rejected,'nine_body':'lag32 included, lag33 excluded, zero/positive opening, identical, truncation, role permutation','ties_and_zero_one':True,'real_consumers':'empty/missing/FAIL/FAILED_CONTROL and fixed-total 128-block shift','population_fixture':'sensitivity only'})
def report(x,path):
 lines=['| Study / arm / language | planned | unavailable | undefined | T2 median | D2 median |','|---|---:|---:|---:|---:|---:|']
 for k,g in x['groups'].items():
  def fmt(z):return 'undefined' if z is None else f'{z[1]:.6f}'
  lines.append(f"| {k} | {g['planned']} | {g['failed_or_missing']} | {g['undefined']} | {fmt(g['T2_quantiles'])} | {fmt(g['D2_quantiles'])} |")
 path.write_text('\n'.join(lines)+'\n')
def rows_for(pop):
 rows=[]
 for study,d in pop.items():
  by=d['by']; scores=json.loads((A/'ROWS.json' if study=='dice' else BG/'scores.json').read_text());sc={(x['trial'],x['id']):x for x in scores}
  for t in d['trials']:
   exemplar=next((by[t,a] for a in ARMS[study] if (t,a) in by),None)
   for a in ARMS[study]:
    q=by.get((t,a)); meta={'study':study,'trial':t,'id':a,'language':(q or exemplar or {}).get('language'),'book':(q or exemplar or {}).get('book')}
    if q is None or q.get('FAIL'):
     rows.append(meta|{'status':'MISSING' if q is None else 'FAIL'});continue
    b=parse(q); x=raw1(b);y=raw2(b);assert x==y;z=reduce(x);old=sc[t,a]; assert z['S2']==old['S2']
    opp=sum(old['opportunities'][:4]) if study=='dice' else sum(old['opportunities'][:32]);assert z['opportunities']==opp,(study,t,a,z['opportunities'],opp)
    rows.append(meta|{'status':'OK'}|z)
 return rows
def regenerate(study,pop,trials,label):
 out=G/(label+'_'+study);out.mkdir(exist_ok=False);env=os.environ.copy();env.update(EDIT_NAMESPACE='523000000' if study=='dice' else '597000000',NOITA_DATA_ROOT=str(R),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 if study=='dice':
  alljobs=json.loads((A/'generated/main.jobs.json').read_text()); jobs=[x for x in alljobs if x['trial'] in trials];save(out/'jobs.json',jobs);cmd=['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(out/'jobs.json'),str(out/'packets.jsonl'),str(START+7100)]
 else:
  save(out/'jobs.json',{'trials':trials,'stage':'main'});cmd=['node','--single-threaded','--v8-pool-size=1',str(B/'generate597.cjs'),str(out/'jobs.json'),str(out/'packets.jsonl')]
 with (out/'log').open('w') as f:subprocess.run(cmd,cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT,check=True)
 qs=readl(out/'packets.jsonl');by={(q['trial'],q['id']):q for q in qs};assert len(qs)==len(trials)*len(ARMS[study]);
 for q in qs:
  assert q==pop['by'][q['trial'],q['id']];physical(q,by,study);assert raw1(parse(q))==raw2(parse(q))==raw1(parse(pop['by'][q['trial'],q['id']]))
 return {'study':study,'trials':trials,'packets':len(qs),'command':cmd,'exact_packets_physical_and_rows':True}
def balanced(d,n):
 return [t for language in ('en','fi') for t in d['trials'] if (t%9<3)==(language=='en')][:0] if False else sum(([t for t in d['trials'] if (t%9<3)==(lang=='en')][:n//2] for lang in ('en','fi')),[])
def main():
 clock('authentication');pop=auth();clock('controls');controls();clock('controls_pass')
 t0=time.monotonic(); pilot=[]
 for study,d in pop.items():
  ts=balanced(d,4); qs=[d['by'][t,a] for t in ts for a in ARMS[study] if (t,a) in d['by']];by=d['by']
  for q in qs:physical(q,by,study); assert raw1(parse(q))==raw2(parse(q))
  pilot.append({'study':study,'trials':ts,'carriers':len(qs)})
 # Time actual full summary/bootstrap on the pilot, and a genuine one-block regeneration sample.
 small={s:dict(d,trials=balanced(d,4)) for s,d in pop.items()};pr=rows_for(small);summaries(pr,{s:d['trials'] for s,d in small.items()}); regen=[]
 for study,d in pop.items():regen.append(regenerate(study,d,balanced(d,2),'pilot_retry'))
 elapsed=time.monotonic()-t0;forecast=2*(elapsed*32)+4*sum([elapsed])+1200; remaining=7200-(time.time()-START)
 gate={'pilot':pilot,'regeneration_sample':regen,'elapsed_seconds':elapsed,'conservative_forecast_seconds':forecast,'remaining_seconds':remaining,'rule':'twice scaled complete pipeline plus eight-block-per-study validation and 1200 seconds reserve','pass':forecast<5400 and forecast<remaining};save(P/'PILOT.json',gate);clock('pilot_gate');assert gate['pass']
 rows=rows_for(pop);save(G/'rows.json',rows);summary=summaries(rows,{s:d['trials'] for s,d in pop.items()});save(P/'TABLES.json',summary);report(summary,P/'TABLE.md');clock('census_synthetic_sealed')
 # Reference placement only after synthetic tables were sealed.
 for gname,g in summary['groups'].items():
  study,arm,lang=gname.split('/');subset=[r for r in rows if r['study']==study and r['id']==arm and (lang=='all' or r['language']==lang)];good=[r for r in subset if r['status']=='OK' and r['S2']];
  for field,indices in [('T2',None),('D2',FIX)]:
   hits=0
   for r in good:
    c=[p[0] for p in r['pairs']];num=sum(sorted(c,reverse=True)[:2]) if indices is None else sum(c[i] for i in indices);hits+=66*num>=29*r['S2']
   unavailable=len(subset)-len(good);g[field+'_ge_29_66']={'hits':hits,'defined':len(good),'planned':len(subset),'worst_case_event_rate_bounds':[hits/len(subset),(hits+unavailable)/len(subset)] if subset else [None,None]}
 save(P/'REFERENCE.json',summary);clock('reference_placement')
 # Fully rebuild from rows and independently recount the whole archive.
 rebuilt=rows_for(pop);assert rows==rebuilt;second=summaries(rebuilt,{s:d['trials'] for s,d in pop.items()});assert second==json.loads((P/'TABLES.json').read_text());out=G/'rebuild';out.mkdir(exist_ok=False);save(out/'tables.json',second);report(second,out/'table.md');assert (out/'table.md').read_bytes()==(P/'TABLE.md').read_bytes()
 checks=[]
 for study,d in pop.items():checks.append(regenerate(study,d,balanced(d,8),'validation'))
 save(P/'VALIDATION.json',{'status':'PASS','all_36_pairs_twice':len(rows),'archived_S2_and_opportunities':'PASS','summary_empty_rebuild':'PASS','regeneration':checks});clock('validation_complete')
if __name__=='__main__':main()
