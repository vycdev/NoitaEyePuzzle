"""Frozen direct-move puzzle trials; synthetic cohorts sealed before grading."""
from sa1060_common import *
from sa1060_sources import definitions
from sa1060_physical import encrypt,decode,maps
from sa1060_controls import canonical
from sa1060_run import call
from concurrent.futures import ThreadPoolExecutor
CAPS=dict(reach=60,sanity=120,R48=300,R0=600,gate=600,null=60,Eye=600)

def budget(stage):
 awake=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();extra=0
 for p in R.glob('*_OUTPUT_SEAL1060.json'):
  x=read(p);extra+=sum(r['wall_seconds']for r in x.get('outputs',[]))/2
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=awake,second_worker_overlap_upper_seconds=extra,conservative_machine_seconds=awake+extra,closeout_reserved_seconds=1200,workers=2,threads_per_worker=1,rule='Every elapsed second plus half of all parallel-call wall durations, including administration and Git.')
 write(R/'BUDGET1060.json',row);assert awake<12600 and awake+extra<12000;return row

def checkpins():
 f=read(R/'FREEZE1060.json')
 for p in f['implementation']:assert sha(p['path'])==p['sha256'],p['path']
 return f

def freeze():
 clock('stage1_freeze_before');assert read(R/'CONTROLS1060.json')['status']=='PASS';res=read(R/'RESERVATIONS1060.json');assert res['plant_count']==0
 files=[ROOT/'scripts'/f'sa1060_{n}'for n in ['engine.cpp','rules.cpp','campaign.py','run.py','controls.py','common.py','physical.py','sources.py','nulls.py']]+[G/'anneal',G/'models/A27_order4.bin']
 write(R/'FREEZE1060.json',dict(status='FROZEN_BEFORE_ANY_PLANT',implementation=[pin(p)for p in files],rules=['L1','T1'],body_lengths=L,alphabet=ABC[27],source_pools=res['pool_roles'],source_law='Pinned corrected1040 natural forks, at most one disclosed word-boundary join per body. Development pool for power/sanity/shorter; disjoint held-out gate pool.',canonical_domains={r:canonical(r)for r in ['L1','T1']},caps=CAPS,moves='20% one different canonical mechanism digit; 80% swap two distinct naming destinations. All83 labels movable, regardless of crib. No exact-root setup. Eight time slices: first random state (or supplied perturbed state only for reachability); odd restarts shake global best by two moves, even restarts fully random.',temperature='1052 endpoints 8 to .4 geometrically; one full cycle per cap/8 timed slice, replacing throughput-dependent 20000-proposal cycles. Eight restarts even after first emission; only first legal key selected.',fitness='Unchanged1055: whole-text order4 logp +12 legal positions +6 consecutive legal prefixes. Crib/shared-opening inconsistencies are exact-legality penalties. Nearest cyclic reader projections are fitness only, never emitted.',emitter='Unchanged1055 physical full-body exact reencryption, permutation, range, crib and opening checks; independent physical oracle grades all emissions.',seeds=dict(source='1060100000+10000*stage+100*ruleindex+case',key='1060200000+10000*stage+100*ruleindex+case',search='1060300000+10000*stage+100*ruleindex+case+1000*k for reach only',perturb='1060500000+100*ruleindex+case+1000*k',null='1060400000+10000*stage+100*ruleindex+case+1000*nullindex'),controls='Identical1055 reduced/full-key/fault inputs replay original1055 seeds; every new source/key/search/null/perturb stream1060xxxxxx.',reach='4 fresh supplied-key natural plants per rule, each at k2/4/8/16 legal random direct moves; 60seconds/call. k8 >=3/4 owner passes required perrule, elseMOVES_WEAK; no sanity for failed rules.',rungs='Fresh151letter sanity2plants: >=1/2owner passes; freshR48[24,24,0,...]2plants then freshR0[0,...]2plants, each2nulls/plant;2/2ownerpasses and zero nullkeys. Stop rule at first failure. A failed shorter rung permits gate only at shortest previously passing rung.',owner='>=98% characters plus both full legal key/plaintext witnesses reencrypt to exactly the same ciphertext. Unique plaintext models require exact. No uniqueness claimed; use exact on all actually credited cases if needed. Every cohort outputs sealed before evaluator answer reveal. Procedural separation within executor, not OS-enforced.',gate='Four fresh plants/four matched nulls on reserved independent gate books. Before planting freeze selected shortest passing rung and its same cap; >=3/4ownerpasses and0nullkeys. No readable null output allowed; zero keys stronger.',Eye='Only gatepassingrule: freeze one Eye run and four Eyeparentnulls first. If selected rung needs unknown actual plaintext cribs, prepare unsubmittedREQUEST_DRAFT_1060 instead. Never read/hash Eye inputs beforeStage5. No Eye call after195awake minutes or if >180chargednumerical minutes forecast.',deadlines_minutes=dict(stage0=15,stage1=60,stage2=105,stage3=150,stage4=180,stage5=195,hard=210),budget='200conservativemachine minutes including administration,20reservedcloseout; atmost2numericalworkers1thread each. Forecast each cohort before calls.'))
 clock('stage1_frozen');budget('freeze')

def build(stage,rules,shape=None):
 clock(stage+'_build_before');f=checkpins();index={'reach':1,'sanity':2,'R48':3,'R0':4,'gate':5}[stage];count=4 if stage in ['reach','gate']else 2
 res=read(R/'RESERVATIONS1060.json');ids=f['source_pools']['gate'if stage=='gate'else'development'];books=[b for b in res['books']if b['book']in ids];choose=definitions()['choose_text'];cases=[]
 if shape is None:shape=OPEN if stage in ['reach','sanity']else[24,24]+[0]*7 if stage=='R48'else[0]*9
 for rule in rules:
  ri=RULES.index(rule)
  for i in range(count):
   text,source=choose(books,27,1060100000+10000*index+100*ri+i);assert text is not None,source
   rng=random.Random(1060200000+10000*index+100*ri+i);w=[rng.randrange(d)for d in canonical(rule)];q=list(range(83));rng.shuffle(q);ct=encrypt(text,w,q,rule,27)
   assert decode(ct,w,q,rule,27)==text;assert all(lcp(ct[j],ct[k])==target_lcp(j,k)for j,k in itertools.combinations(range(9),2))
   name=f'{stage}_{rule}_{i}';p=dict(rule=rule,ct=ct,cr=[r[:n]for r,n in zip(text,shape)],cap=CAPS[stage],seed=1060300000+10000*index+100*ri+i,domain=canonical(rule));ip=G/f'inputs/{name}.json';ap=G/f'answers/{name}.json';write(ip,p);write(ap,dict(w=w,q=q,text=text,source=source));c=dict(name=name,rule=rule,case=i,input=pin(ip),answer=pin(ap))
   if stage=='reach':
    c['perturbed']=[]
    for k in [2,4,8,16]:
     prng=random.Random(1060500000+100*ri+i+1000*k);pw=w[:];pq=q[:];moves=[]
     for step in range(k):
      if prng.randrange(5)==0:
       at=prng.randrange(6);v=prng.randrange(canonical(rule)[at]-1);v+=v>=pw[at];moves.append(dict(digit=at,before=pw[at],after=v));pw[at]=v
      else:
       a,b=prng.sample(range(83),2);pq[a],pq[b]=pq[b],pq[a];moves.append(dict(swap=[a,b]))
     pp=dict(p,mode=4,q=pq,initial_w=pw,seed=p['seed']+1000*k);path=G/f'inputs/{name}_k{k}.json';write(path,pp)
     c['perturbed'].append(dict(k=k,input=pin(path),moves=moves,initial_names_correct=sum(a==b for a,b in zip(pq,q)),initial_digits_correct=sum(a==b for a,b in zip(pw,w)),initial_actions_correct=maps(rule,27,pw)==maps(rule,27,w)))
   elif stage!='sanity':
    from sa1060_nulls import make_null
    c['nulls']=[]
    for ni in range(1 if stage=='gate'else 2):
     child,cert=make_null(ct,1060400000+10000*index+100*ri+i+1000*ni);np=G/f'inputs/{name}_null{ni}.json';cp=G/f'inputs/{name}_null{ni}_certificate.json';write(np,dict(p,ct=child,cap=CAPS['null']));write(cp,cert);c['nulls'].append(dict(input=pin(np),certificate=pin(cp)))
   cases.append(c)
 write(R/f'{stage.upper()}_INPUT_SEAL1060.json',dict(stage=stage,status='SEALED_BEFORE_SEARCH',shape=shape,cases=cases,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),separation='Separate solverinputs/evaluatoranswers; procedural within same executor. Reachability explicitly supplied a perturbed key, never unknown-key credit.'))
 res.update(status='PLANTED',used_ids=sorted(set(res['used_ids'])|set(ids)),plant_count=res['plant_count']+len(cases));write(R/'RESERVATIONS1060.json',res);clock(stage+'_build_complete',cases=len(cases));budget(stage+'_build')

def grade(c,r,ww,best,p):
 ans=read(c['answer']['path']);n=sum(map(len,ans['text']));assert encrypt(ans['text'],ans['w'],ans['q'],p['rule'],27)==p['ct'];correct=0;equivalent=False
 if ww:
  z=ww[0];assert sorted(z['q'])==list(range(83));assert all(0<=v<d for v,d in zip(z['w'],canonical(p['rule'])));assert decode(p['ct'],z['w'],z['q'],p['rule'],27)==z['text'];assert encrypt(z['text'],z['w'],z['q'],p['rule'],27)==p['ct'];assert all(row[:len(cr)]==cr for row,cr in zip(z['text'],p['cr']));correct=sum(a==b for x,y in zip(z['text'],ans['text'])for a,b in zip(x,y));equivalent=True
 truthp=dict(p,mode=2,q=ans['q'],domain=[v+1 for v in ans['w']],cap=10);truthp.pop('initial_w',None)
 truthr,truthww,_=call(c['name']+'_truthscore_'+str(p['seed']),truthp);assert len(truthww)==1 and truthww[0]['text']==ans['text']
 anatomy=dict(truth_logp=truthww[0]['logp'],truth_fitness=truthww[0]['fitness'],truth_call=truthr)
 if best:anatomy.update(names_correct=sum(a==b for a,b in zip(best['q'],ans['q'])),mechanism_digits_correct=sum(a==b for a,b in zip(best['w'],ans['w'])),mechanism_actions_correct=maps(p['rule'],27,best['w'])==maps(p['rule'],27,ans['w']),projected_correct=sum(a==b for x,y in zip(best['text'],ans['text'])for a,b in zip(x,y)),best_logp=best['logp'],best_fitness=best['fitness'],best_legal=best['legal'],best_prefix=best['prefix'])
 return dict(r,rule=c['rule'],case=c['case'],correct=correct,total=n,exact=correct==n,certified_equivalence=equivalent,owner_pass=correct/n>=.98 and equivalent,anatomy=anatomy)

def run(stage):
 clock(stage+'_run_before');checkpins();seal=read(R/f'{stage.upper()}_INPUT_SEAL1060.json');jobs=[]
 for c in seal['cases']:
  if stage=='reach':
   for x in c['perturbed']:jobs.append((c,'positive',read(x['input']['path']),x['k']))
  else:
   jobs.append((c,'positive',read(c['input']['path']),None))
   for ni,x in enumerate(c.get('nulls',[])):jobs.append((c,'null',read(x['input']['path']),ni))
 b=budget(stage+'_forecast');native=sum(p['cap']for _,_,p,_ in jobs);assert b['conservative_machine_seconds']+native+180<10800,'Numerical allowance exhausted; time-limit blocker'
 deadline={'reach':60,'sanity':105,'R48':150,'R0':150,'gate':180}[stage];assert b['awake_seconds']+native/2+180<deadline*60,'Stage deadline would be exceeded'
 def work(job):
  c,kind,p,k=job;return call(c['name']+'_'+kind+(f'_k{k}'if stage=='reach'else f'_{k}'),p)
 with ThreadPoolExecutor(max_workers=2)as pool:outputs=list(pool.map(work,jobs))
 write(R/f'{stage.upper()}_OUTPUT_SEAL1060.json',dict(outputs=[o[0]for o in outputs],before_evaluator_answer_reveal=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 rows=[]
 for (c,kind,p,k),(r,ww,best)in zip(jobs,outputs):
  assert r['summary']['restarts']==8 and r['summary']['root_nodes']==0 and r['summary']['proposals']>0
  if kind=='positive':row=grade(c,r,ww,best,p)
  else:
   for z in ww:assert encrypt(z['text'],z['w'],z['q'],p['rule'],27)==p['ct']
   row=dict(r,rule=c['rule'],case=c['case'])
  rows.append(dict(row,kind=kind,k=k))
 summary={}
 for rule in sorted({r['rule']for r in rows}):
  rr=[r for r in rows if r['rule']==rule];pos=[r for r in rr if r['kind']=='positive'];neg=[r for r in rr if r['kind']=='null'];byk={str(k):dict(owner=sum(r['owner_pass']for r in pos if r['k']==k),exact=sum(r['exact']for r in pos if r['k']==k),total=sum(r['k']==k for r in pos))for k in [2,4,8,16]}if stage=='reach'else{}
  owner=sum(r['owner_pass']for r in pos);emissions=sum(r['emissions']for r in neg);passed=byk['8']['owner']>=3 if stage=='reach'else owner>=(1 if stage=='sanity'else 3 if stage=='gate'else 2)and emissions==0
  verdict=('REACH_PASS'if passed else'MOVES_WEAK')if stage=='reach'else('SANITY_PASS'if passed else'ANNEAL_WEAK')if stage=='sanity'else stage+('_PASS'if passed else'_FAIL')
  summary[rule]=dict(owner=owner,exact=sum(r['exact']for r in pos),positives=len(pos),nulls=len(neg),null_keys=emissions,by_k=byk,passed=passed,verdict=verdict)
 write(R/f'{stage.upper()}1060.json',dict(stage=stage,summary=summary,rows=rows,sealed_before_reveal=True));clock(stage+'_complete',summary=summary);budget(stage+'_complete');return summary
if __name__=='__main__':
 action=sys.argv[1]
 if action=='freeze':freeze()
 elif action=='build':build(sys.argv[2],sys.argv[3:])
 elif action=='run':run(sys.argv[2])
