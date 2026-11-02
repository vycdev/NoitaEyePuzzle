"""Language-free candidate test and exhaustive finite pilots; no Eye loader."""
from short_rule_map932_common import *
from short_rule_map932_reference import expand
from short_rule_map932_physical import rebuild_key,physical_encrypt
from short_rule_map932_screen import Counter,partition,project,source,covered,mapmetrics

def classes():
 parent=list(range(1027))
 def find(x):
  while x!=parent[x]:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for h in form()['passages']:
  for z in range(h['length']):
   a,b=find(OFF[h['i']]+h['start']+z),find(OFF[h['j']]+h['other_start']+z);parent[b]=a
 return [find(x)for x in range(1027)]
CLS=classes()
def equal_plain(pt):return all(pt[h['i']][h['start']:h['end']]==pt[h['j']][h['other_start']:h['other_end']]for h in form()['passages'])
@functools.lru_cache(None)
def routecount(A,r,fixed):
 route=ROUTES[r]
 @functools.lru_cache(None)
 def count(d,lo):
  if d==6:return 1
  j=route[d];low=lo+(d>0 and route[d-1]>j)
  if fixed[j]>=0:return count(d+1,fixed[j])if low<=fixed[j]<A else 0
  return sum(count(d+1,x)for x in range(low,A))
 return count(0,0)
def words(A,labels,fixed):return sum(routecount(A,int(r),tuple(fixed))for r,m,o in labels)
def integers(x):return (C.c_int*len(x))(*x)
CALLBACK=C.CFUNCTYPE(None,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int)
class Engine:
 def __init__(self):
  self.lib=C.CDLL(str(G/'engine.dylib'));self.current=None;P=C.c_void_p
  self.lib.init932.argtypes=[C.c_int,C.c_int];self.lib.expand932.argtypes=[P,C.c_int,C.c_int,P,P];self.lib.labels898.argtypes=[P,P,P,P]
  self.lib.eval932.argtypes=[P,P,C.c_int,C.c_int,P,C.c_int,P]
  self.lib.search932.argtypes=[P,P,C.c_int,P,C.c_int,P,C.c_int,C.c_uint64,C.c_uint64,C.c_double,CALLBACK,P]
 def init(self,A,rule):
  if self.current!=(A,rule):self.lib.init932(A,int(rule=='H3'));self.current=(A,rule)
 def expanded(self,k,rule):
  self.init(k['A'],rule);w=integers(k['w']);d=(C.c_int*83)();a=(C.c_int*(k['A']*83))();self.lib.expand932(w,k['mul'],k['off'],d,a)
  return dict(deck=list(d),read=[83*j//k['A']for j in range(k['A'])],S=list(range(1,83))+[0],actions=[list(a[j*83:(j+1)*83])for j in range(k['A'])])
 def labels(self,ct,A,rule):
  self.init(A,rule);c=integers(sum(ct,[]));out=(C.c_int*(720*6806*3))();st=(C.c_uint64*3)();t=time.monotonic();n=self.lib.labels898(c,None,out,st)
  return [list(out[3*i:3*i+3])for i in range(n)],dict(seconds=time.monotonic()-t,checks=int(st[0]),probes=int(st[1]),unique_warmup_tests=int(st[2]))
 def evaluate(self,ct,k,rule,eq=True):
  self.init(k['A'],rule);c=integers(sum(ct,[]));w=integers(k['w']);cl=integers(CLS)if eq else None;out=(C.c_int*1027)();ok=self.lib.eval932(c,w,k['mul'],k['off'],cl,1,out)
  return split(list(out))if ok else None
 def search(self,inp,rule,fixed,early,lo=0,hi=None,domain=None,cap=120):
  A=inp['A'];self.init(A,rule);domain=A if domain is None else domain;labels=inp['labels'];total=words(domain,labels,fixed);hi=total if hi is None else min(hi,total)
  c=integers(sum(inp['ciphertext'],[]));ls=integers(sum(labels,[]));fx=integers(fixed);cl=integers(CLS);st=(C.c_uint64*10)();hits=[]
  def emit(w,m,o,p,eq):
   word=list(C.cast(w,C.POINTER(C.c_int))[:6]);pt=split(list(C.cast(p,C.POINTER(C.c_int))[:1027]));hits.append(dict(key=dict(A=A,w=word,mul=m,off=o),plaintext=pt,equal_plaintext=bool(eq)))
  cb=CALLBACK(emit);t=time.monotonic();self.lib.search932(c,ls,len(labels),fx,domain,cl,int(early),lo,hi,cap,cb,st);elapsed=time.monotonic()-t
  stats=dict(zip(['tested','bank_reject','eq_reject','complete_legal','complete_eq','decoded_letters','eq_comparisons','capped','reserved8','reserved9'],map(int,st)))
  assert stats['capped']or stats['tested']==hi-lo,('ENUMERATION_COUNT',stats,lo,hi,total)
  return dict(seconds=elapsed,expected_words=total,lo=lo,hi=hi,stats=stats,hits=hits)

def build():
 clock('stage3_build_before');t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/short_rule_map932_engine.cpp'),'-o',str(G/'engine.dylib')],check=True);charge('stage3_build',time.monotonic()-t);clock('stage3_build_complete')
def controls():
 clock('stage3_controls_before');t=time.monotonic();e=Engine();counter=Counter();rows=[]
 for ri,rule in enumerate(['B2','H3']):
  for A in [27,30]:
   rng=random.Random(932300000+ri*100+A);expansions=0
   for i in range(16):
    k=sample(A,932301000+ri*10000+A*100+i);a=e.expanded(k,rule);b=expand(params(k,rule));c=rebuild_key(params(k,rule));assert all(a[x]==b[x]==c[x]for x in a);expansions+=1
   pt=project([[rng.randrange(A)for _ in range(n)]for n in L],3);k=dict(A=A,w=[0,1,0,1,1,0],mul=2,off=1);ct=counter.encode(pt,expand(params(k,rule)));assert ct==physical_encrypt(pt,rebuild_key(params(k,rule)))and equal_plain(pt)
   assert e.evaluate(ct,k,rule)==pt
   labels=[[r,m,o]for r in range(720)for m in [1,2]for o in range(3)];inp=dict(A=A,ciphertext=ct,labels=labels);base=e.search(inp,rule,[-1]*6,False,domain=2);eq=e.search(inp,rule,[-1]*6,True,domain=2);brute=[]
   for w in itertools.product(range(2),repeat=6):
    for m in [1,2]:
     for o in range(3):
      kk=dict(A=A,w=list(w),mul=m,off=o);pp=decode(ct,rebuild_key(params(kk,rule)))
      if pp is not None:brute.append(dict(key=kk,plaintext=pp,equal_plaintext=equal_plain(pp)))
   sort=lambda hs:sorted(hs,key=lambda h:(h['key']['w'],h['key']['mul'],h['key']['off']))
   assert sort(base['hits'])==sort(brute)and sort(eq['hits'])==sort([h for h in brute if h['equal_plaintext']])
   # Rank ranges must partition the same exhaustive list without loss/duplicates.
   chunks=[]
   for lo,hi in [(0,73),(73,191),(191,384)]:chunks+=e.search(inp,rule,[-1]*6,True,lo,hi,domain=2)['hits']
   assert sort(chunks)==sort(eq['hits'])
   rows.append(dict(rule=rule,A=A,expansions=expansions,reduced_keys=384,three_way_survivor_match=True,range_partition_match=True,true_key_exact=True))
 write(R/'EQ_CONTROLS.json',dict(label='PASS',rows=rows));charge('stage3_controls',time.monotonic()-t);clock('stage3_controls_complete')

def freeze():
 clock('stage3_freeze_before');screen=read(R/'SCREEN.json');assert all(screen['labels'][r]=='MAP_COMPATIBLE'for r in ['B2','H3']);assert read(R/'EQ_CONTROLS.json')['label']=='PASS'
 files=[ROOT/f'scripts/short_rule_map932_{n}'for n in ['eq.py','engine.cpp','common.py','screen.py','reference.py','physical.py']]+[G/'engine.dylib',R/'EQ.md',R/'SCREEN.json',R/'MAP_COORDINATES.json']
 write(R/'EQ_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={str(p.relative_to(ROOT)):sha(p)for p in files},fresh_gate_cases_generated=False,request=False));clock('stage3_freeze_complete')
def verify_freeze():
 for p,h in read(R/'EQ_FREEZE.json')['files'].items():assert sha(ROOT/p)==h,('EQ_PIN',p)

def framed(A,rule,seed,e,counter):
 k=sample(A,seed+1);expanded=expand(params(k,rule));assert all(e.expanded(k,rule)[x]==expanded[x]for x in ['deck','read','S','actions'])
 for attempt in range(500):
  pt=project(source(A,seed+2+attempt),3);ct=counter.encode(pt,expanded);hits=counter.count(ct);metrics=mapmetrics(hits)
  assert all(partition(ct[h['i']][h['start']:h['end']],ct[h['j']][h['other_start']:h['other_end']])for h in form()['passages'])
  if all(covered(hits,h)for h in form()['passages'])and metrics['MAPW']:
   assert equal_plain(pt)and e.evaluate(ct,k,rule)==pt
   return dict(plaintext=pt,key=k,ciphertext=ct,attempts=attempt+1,metrics=metrics,all18_relations=True,all18_discovered_coverage=True)
 raise RuntimeError('500_FRAMING_DRAWS_EXHAUSTED')
def null(ct,seed):
 protected=[set()for _ in L];counter=Counter()
 for i,j,n in TREE:
  for b in [i,j]:protected[b].update(range(n+1))
 for h in form()['passages']:
  protected[h['i']].update(range(h['start'],h['end']));protected[h['j']].update(range(h['other_start'],h['other_end']))
 # Preserve maximal charts and their boundary pairs as well as local blocks.
 for h in counter.count(ct):
  for b,s,t in [(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])]:protected[b].update(range(max(0,s-1),min(L[b],t+1)))
 free=[[j for j in range(n)if j not in protected[b]]for b,n in enumerate(L)]
 available=[b for b in range(9)if len(free[b])>=2]
 for trial in range(64):
  rng=random.Random(seed+1000000*trial);out=[b[:]for b in ct];accepted=0
  for _ in range(4000):
   b=rng.choice(available);u,v=rng.sample(free[b],2);out[b][u],out[b][v]=out[b][v],out[b][u]
   if any(x==y for x,y in zip(out[b],out[b][1:])):out[b][u],out[b][v]=out[b][v],out[b][u]
   else:accepted+=1
  assert all(out[b][j]==ct[b][j]for b in range(9)for j in protected[b]);assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(out,ct))
  assert all(out[i][:n]==out[j][:n]and out[i][n]!=out[j][n]for i,j,n in TREE)
  changes=sum(a!=b for a,b in zip(sum(out,[]),sum(ct,[])));hits=counter.count(out)
  if changes>=30 and all(covered(hits,h)for h in form()['passages'])and mapmetrics(hits)['MAPW']:
   return out,dict(trial=trial+1,accepted_transpositions=accepted,changed_positions=changes,protected_positions=sum(map(len,protected)),preserves_body_histograms=True,preserves_openings_and_all18_blocks=True,preserves_full_MAPW=True)
 raise RuntimeError('64_NULL_FRAMING_TRIALS_EXHAUSTED')
def generate():
 clock('stage3_generate_before');t=time.monotonic();verify_freeze();e=Engine();counter=Counter();rows=[];timing=[];diagnostics=[]
 for ri,rule in enumerate(['B2','H3']):
  for i in range(2):
   seed=932710000+ri*100000+i*10000;q=framed(30,rule,seed,e,counter);ct=q['ciphertext'];labels,warm=e.labels(ct,30,rule)
   for kind in ['PLANT','NULL']:
    case=f'{rule}_{i}_{kind}';ncert=None;body=ct
    if kind=='NULL':body,ncert=null(ct,seed+7000);assert e.evaluate(body,q['key'],rule,False)is None
    assert all(covered(counter.count(body),h)for h in form()['passages'])and mapmetrics(counter.count(body))['MAPW']
    inp=dict(A=30,rule=rule,ciphertext=body,labels=labels,supplied=q['key']['w'][:2]);p=G/f'eq/inputs/{case}.json';ap=G/f'eq/answers/{case}.json';write(p,inp)
    write(ap,dict(kind=kind,plaintext=q['plaintext']if kind=='PLANT'else None,key=q['key']if kind=='PLANT'else None,framing={x:q[x]for x in ['attempts','metrics','all18_relations','all18_discovered_coverage']},null_certificate=ncert))
    rows.append(dict(case=case,rule=rule,kind=kind,input=str(p.relative_to(G)),input_sha256=sha(p),answer=str(ap.relative_to(G)),answer_sha256=sha(ap),warmup=warm,reduced_words=words(30,labels,inp['supplied']+[-1]*4),full_words=words(30,labels,[-1]*6)))
  # Timing-only A27 packet plus structure-preserving null, never graded as recovery.
  q=framed(27,rule,932750000+ri*100000,e,counter);labels,warm=e.labels(q['ciphertext'],27,rule);nn,cert=null(q['ciphertext'],932750777+ri*100000)
  for kind,ct in [('PLANT',q['ciphertext']),('NULL',nn)]:
   case=f'{rule}_27_TIMING_{kind}';p=G/f'eq/timing/{case}.json';inp=dict(A=27,rule=rule,ciphertext=ct,labels=labels);write(p,inp);timing.append(dict(case=case,rule=rule,kind=kind,A=27,input=str(p.relative_to(G)),input_sha256=sha(p),full_words=words(27,labels,[-1]*6)))
  # Source-law counterexample: random letters respecting EQ also pass the test.
  rng=random.Random(932760000+ri);pt=project([[rng.randrange(30)for _ in range(n)]for n in L],3);k=sample(30,932760001+ri);ct=counter.encode(pt,expand(params(k,rule)));assert equal_plain(pt)and e.evaluate(ct,k,rule)==pt
  p=G/f'eq/random_equal_{rule}.json';write(p,dict(rule=rule,key=k,plaintext=pt,ciphertext=ct));diagnostics.append(dict(rule=rule,random_source_EQ_passes=True,characters=1027,path=str(p.relative_to(G)),sha256=sha(p)))
 write(R/'EQ_INPUT_COMMITMENT.json',dict(freeze_sha256=sha(R/'EQ_FREEZE.json'),rows=rows,timing=timing,diagnostics=diagnostics,blinding='Same-executor procedural separation; solve mode reads input paths only; all eight pilot outputs sealed before grade mode opens answers.'))
 charge('stage3_generation',time.monotonic()-t);clock('stage3_generate_complete',packets=len(rows))
def solve():
 clock('stage3_solve_before');t=time.monotonic();verify_freeze();e=Engine();manifest=read(R/'EQ_INPUT_COMMITMENT.json');seals=[]
 for row in manifest['rows']:
  assert used()+time.monotonic()-t<1800,'600_SECONDS_RECOUNT_RESERVE'
  inp=read(G/row['input']);assert sha(G/row['input'])==row['input_sha256'];fixed=inp['supplied']+[-1]*4
  clock('stage3_solve_'+row['case']+'_before',expected=row['reduced_words'])
  baseline=e.search(inp,row['rule'],fixed,False,cap=120);early=e.search(inp,row['rule'],fixed,True,cap=120)
  op=G/f'eq/outputs/{row["case"]}.json';write(op,dict(case=row['case'],baseline=baseline,early=early));seals.append(dict(case=row['case'],sha256=sha(op),output=str(op.relative_to(G)),input_sha256=row['input_sha256']))
  write(R/'EQ_PROGRESS.json',seals);clock('stage3_solve_'+row['case']+'_complete',tested=early['stats']['tested'],early_eq_keys=early['stats']['complete_eq'],capped=early['stats']['capped'])
 write(R/'EQ_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),all_outputs_sealed_before_answers=True,outputs=seals));charge('stage3_solving',time.monotonic()-t);clock('stage3_solve_complete')
def grade():
 clock('stage3_grade_before');t=time.monotonic();manifest=read(R/'EQ_INPUT_COMMITMENT.json');seal=read(R/'EQ_SEAL.json');assert len(seal['outputs'])==8;rows=[]
 for row in manifest['rows']:
  sr=next(s for s in seal['outputs']if s['case']==row['case']);assert sha(G/sr['output'])==sr['sha256']and sha(G/row['answer'])==row['answer_sha256'];a=read(G/row['answer']);inp=read(G/row['input']);z=read(G/sr['output']);base=z['baseline'];early=z['early']
  sig=lambda hs:sorted((digest(h['key']),digest(h['plaintext']))for h in hs)
  assert sig(early['hits'])==sig([h for h in base['hits']if h['equal_plaintext']])
  for h in base['hits']:
   assert physical_encrypt(h['plaintext'],rebuild_key(params(h['key'],row['rule'])))==inp['ciphertext'];assert h['equal_plaintext']==equal_plain(h['plaintext'])
  exact=a['kind']=='PLANT'and bool(early['hits'])and all(h['plaintext']==a['plaintext']for h in early['hits']);truth=any(h['key']==a['key']for h in early['hits'])if a['kind']=='PLANT'else None
  b,e=len(base['hits']),len(early['hits']);bits=math.log2(b/e)if b and e else None
  rows.append(dict(case=row['case'],rule=row['rule'],kind=a['kind'],exact=exact,true_key_present=truth,baseline_keys=b,EQ_keys=e,final_legal_key_bits_pruned=bits,early_EQ_rejections=early['stats']['eq_reject'],baseline_seconds=base['seconds'],EQ_seconds=early['seconds'],capped=bool(base['stats']['capped']or early['stats']['capped']),all_survivors_physical=True))
 write(R/'EQ_PILOT.json',dict(rows=rows,owner_gate_credit=False,actual_input_authorization=False,all_outputs_sealed=True));charge('stage3_grade',time.monotonic()-t);clock('stage3_grade_complete')
def shards():
 clock('stage3_shards_before');t=time.monotonic();verify_freeze();e=Engine();manifest=read(R/'EQ_INPUT_COMMITMENT.json');plan=[]
 for rule in ['B2','H3']:
  for A in [27,30]:
   rr=[r for r in(manifest['timing']if A==27 else manifest['rows'])if r['rule']==rule];nq=8 if A==27 else 4
   for row in rr:
    for j in range(nq):
     total=row['full_words'];lo=total*j//nq;plan.append(dict(rule=rule,A=A,case=row['case'],input=row['input'],input_sha256=row['input_sha256'],lo=lo,hi=min(total,lo+131072),full_words=total))
 write(R/'SHARD_PLAN.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),shards=plan,mode='all six symbols unknown;16 spaced deterministic candidate ranges per rule/alphabet; no language score',extrapolation='min/max measured rates; conservative minimum rate/1.5; ideal future two-worker scaling; gate workload4 max plant +4 max matched null; add0.5hour'))
 rows=[]
 for p in plan:
  inp=read(G/p['input']);assert sha(G/p['input'])==p['input_sha256'];baseline=e.search(inp,p['rule'],[-1]*6,False,p['lo'],p['hi'],cap=30);early=e.search(inp,p['rule'],[-1]*6,True,p['lo'],p['hi'],cap=30)
  rows.append(dict(**p,baseline={k:v for k,v in baseline.items()if k!='hits'},early={k:v for k,v in early.items()if k!='hits'},baseline_hits=baseline['hits'],EQ_hits=early['hits']))
  write(G/'eq/shards.json',rows)
 forecasts={}
 for rule in ['B2','H3']:
  forecasts[rule]={}
  for A in [27,30]:
   rs=[r for r in rows if r['rule']==rule and r['A']==A];rates=[r['early']['stats']['tested']/r['early']['seconds']for r in rs];base=[r['baseline']['stats']['tested']/r['baseline']['seconds']for r in rs]
   rr=[r for r in(manifest['timing']if A==27 else manifest['rows'])if r['rule']==rule];plant=max(r['full_words']for r in rr if r['kind']=='PLANT');nullwork=max(r['full_words']for r in rr if r['kind']=='NULL');rate=min(rates)/1.5
   forecasts[rule][str(A)]=dict(shards=len(rs),complete=all(not r['early']['stats']['capped']and not r['baseline']['stats']['capped']for r in rs),candidate_words=sum(r['early']['stats']['tested']for r in rs),rate_min=min(rates),rate_max=max(rates),baseline_rate_min=min(base),conservative_rate=rate,plant_full_words=plant,null_full_words=nullwork,per_case_two_worker_upper_hours=max(plant,nullwork)/rate/7200,gate8_two_worker_upper_hours=(4*plant+4*nullwork)/rate/7200+.5,baseline_gate8_two_worker_upper_hours=(4*plant+4*nullwork)/(min(base)/1.5)/7200+.5,nominal_keys=A**6*6806,all_nominal_gate8_hours=8*(A**6*6806)/rate/7200+.5,extrapolation_not_bound=True)
 write(R/'FORECAST.json',dict(forecasts=forecasts,shards=64,total_candidate_words=sum(r['early']['stats']['tested']for r in rows),timing_includes_no_language_score=True,future_workers=2,future_gate_cases_not_generated=True));charge('stage3_shards',time.monotonic()-t);clock('stage3_shards_complete')
if __name__=='__main__':
 {'build':build,'controls':controls,'freeze':freeze,'generate':generate,'solve':solve,'grade':grade,'shards':shards}[sys.argv[1]]()
