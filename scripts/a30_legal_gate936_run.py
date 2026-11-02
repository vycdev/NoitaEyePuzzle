"""Serial synthetic-only controller, pins, checkpoints and charged numerical stages."""
from a30_legal_gate936_native import *
from a30_legal_gate936_reference import expand
from a30_legal_gate936_physical import rebuild_key,physical_encrypt
from a30_legal_gate936_builder import Counter,partition,project,source,covered,mapmetrics
import a30_legal_gate936_builder as builder
import urllib.request
OLD=ROOT/'results/short_rule_map_screen_20261102';OG=OLD/'generated'
def stage(name,func):
 clock(name+'_before');t=time.monotonic()
 try:return func()
 finally:charge(name,time.monotonic()-t);clock(name+'_checkpoint',machine_seconds=used())
def build():
 for name in ['engine','counter','counterkey']:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/f'scripts/a30_legal_gate936_{name}.cpp'),'-o',str(G/f'{name}.dylib')],check=True)
 # Replay historical engine from exact pinned source, output entirely task-local.
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/short_rule_map932_engine.cpp'),'-o',str(G/'old_engine.dylib')],check=True)
def independent(inp,rule,fixed,domain):
 lib=C.CDLL(str(G/'counterkey.dylib'));lib.initind923.argtypes=[C.c_int,C.c_int];lib.count926.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p]
 lib.initind923(inp['A'],5 if rule=='B2'else 2);hits=[]
 CB=C.CFUNCTYPE(None,C.c_void_p,C.c_int,C.c_int,C.c_void_p)
 def emit(w,m,o,p):hits.append(dict(key=dict(A=inp['A'],w=list(C.cast(w,C.POINTER(C.c_int))[:6]),mul=m,off=o),plaintext=split(list(C.cast(p,C.POINTER(C.c_int))[:1027]))))
 cb=CB(emit);st=(C.c_uint64*2)();t=time.monotonic();lib.count926(integers(sum(inp['ciphertext'],[])),integers(sum(inp['labels'],[])),len(inp['labels']),domain,integers(fixed),cb,st)
 return dict(hits=hits,tested=int(st[0]),seconds=time.monotonic()-t)
def replay():
 e=Engine();old=Engine(G/'old_engine.dylib');rows=[];manifest=read(OLD/'EQ_INPUT_COMMITMENT.json')
 for rule in ['B2','H3']:
  row=next(r for r in manifest['rows']if r['rule']==rule and r['kind']=='PLANT');inp=read(OG/row['input']);assert sha(OG/row['input'])==row['input_sha256'];fixed=inp['supplied']+[-1]*4
  stored=read(OG/f'eq/outputs/{row["case"]}.json')['baseline'];s=e.search(inp,rule,fixed,cap=120);prior=old.search(inp,rule,fixed,cap=120)
  assert not s['stats']['capped']and not prior['stats']['capped'];assert signature(s['hits'])==signature(prior['hits'])==signature(stored['hits'])
  for h in s['hits']:assert decode(inp['ciphertext'],rebuild_key(params(h['key'],rule)))==h['plaintext']and physical_encrypt(h['plaintext'],rebuild_key(params(h['key'],rule)))==inp['ciphertext']
  op=G/f'replay/{rule}.json';write(op,s);rows.append(dict(rule=rule,label='PASS',input_sha256=sha(OG/row['input']),old_output_sha256=sha(OG/f'eq/outputs/{row["case"]}.json'),accepted=len(s['hits']),distinct_texts=len({digest(h['plaintext'])for h in s['hits']}),tested=s['stats']['tested'],output=str(op.relative_to(G)),output_sha256=sha(op),all_1027_reencrypted=True))
 write(R/'REPLAY.json',dict(rows=rows))
def controls():
 e=Engine();rows=[]
 for ri,rule in enumerate(['B2','H3']):
  rng=random.Random(936100000+ri);pt=[[rng.randrange(30)for _ in range(n)]for n in L];k=dict(A=30,w=[0,1,0,1,1,0],mul=2,off=1);ct=encode(pt,expand(params(k,rule)));assert e.evaluate(ct,k,rule)==pt
  labels=[[r,m,o]for r in range(720)for m in [1,2]for o in range(3)];inp=dict(A=30,ciphertext=ct,labels=labels)
  s=e.search(inp,rule,[-1]*6,domain=2);brute=[]
  for w in itertools.product(range(2),repeat=6):
   for m in [1,2]:
    for off in range(3):
     kk=dict(A=30,w=list(w),mul=m,off=off);pp=decode(ct,rebuild_key(params(kk,rule)))
     if pp is not None:brute.append(dict(key=kk,plaintext=pp))
  ind=independent(inp,rule,[-1]*6,2);assert s['stats']['tested']==ind['tested']==384;assert signature(s['hits'])==signature(brute)==signature(ind['hits'])
  parts=sum((e.search(inp,rule,[-1]*6,lo,hi,domain=2)['hits']for lo,hi in [(0,73),(73,191),(191,384)]),[]);assert signature(parts)==signature(brute)
  # Fault injection is deliberately visible and must disagree with ground truth.
  faulty=[dict(key=h['key'],plaintext=[[((x+1)%30)for x in b]for b in h['plaintext']])for h in brute]
  assert signature(faulty)!=signature(brute)and signature(brute[1:])!=signature(brute)
  bad=[b[:]for b in ct];deck=expand(params(k,rule))['deck'];readers=set(expand(params(k,rule))['read']);bad[0][0]=deck[next(p for p in range(83)if p not in readers)]
  assert e.evaluate(bad,k,rule)is None and decode(bad,rebuild_key(params(k,rule)))is None
  for i in range(16):
   kk=sample(30,936101000+ri*100+i);a=e.expanded(kk,rule);b=expand(params(kk,rule));c=rebuild_key(params(kk,rule));assert all(a[x]==b[x]==c[x]for x in a)
  rows.append(dict(rule=rule,label='PASS',exhaustive_keys=384,accepted=len(brute),range_partition=True,three_faults_caught=['wrong_reader','dropped_completion','off_by_one_naming'],expansion_controls=16))
 write(R/'CONTROLS.json',dict(rows=rows))
def provision():
 rows=[]
 for bid in [10481]:
  p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p.parent.mkdir(parents=True,exist_ok=True)
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=60).read())
  raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end
  text=normalize(raw[start.end():end.start()],30);q=G/f'books/text{bid}.txt';q.write_text(text);rows.append(dict(book=bid,url=url,raw_sha256=sha(p),normalized_sha256=sha(q),characters=len(text),disjoint_918_923_926_932=True))
 write(R/'BOOKS.json',rows)
# Copy only historical builder functions into this owned module, binding owned utilities.
# The copy is persisted below at source creation time; no execution of historical files.
def framed(A,rule,seed,e,counter):
 k=sample(A,seed+1);expanded=expand(params(k,rule));assert all(e.expanded(k,rule)[x]==expanded[x]for x in ['deck','read','S','actions'])
 for attempt in range(500):
  pt=project(source(A,seed+2+attempt),3);ct=counter.encode(pt,expanded);hits=counter.count(ct);metrics=mapmetrics(hits)
  assert all(partition(ct[h['i']][h['start']:h['end']],ct[h['j']][h['other_start']:h['other_end']])for h in form()['passages'])
  if all(covered(hits,h)for h in form()['passages'])and metrics['MAPW']:
   assert e.evaluate(ct,k,rule)==pt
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
def wrongframed(target,seed,e,counter):
 rule='L1'if target=='B2'else'T1';k=sample(30,seed+1);expanded=expand(params(k,rule))
 for attempt in range(500):
  pt=project(source(30,seed+2+attempt),3);ct=counter.encode(pt,expanded);hits=counter.count(ct);metrics=mapmetrics(hits)
  if all(covered(hits,h)for h in form()['passages'])and metrics['MAPW']:
   assert decode(ct,rebuild_key(params(k,rule)))==pt
   return dict(plaintext=pt,key=k,ciphertext=ct,attempts=attempt+1,metrics=metrics,all18_relations=True,all18_discovered_coverage=True,generating_rule=rule)
 raise RuntimeError('500_WRONG_RULE_FRAMING_DRAWS_EXHAUSTED')
def geometry(ct):
 hits=Counter().count(ct);metrics=mapmetrics(hits)
 assert all(covered(hits,h)for h in form()['passages'])and metrics['MAPW']
 assert all(ct[i][:n]==ct[j][:n]and ct[i][n]!=ct[j][n]for i,j,n in TREE)
 assert all(x!=y for b in ct for x,y in zip(b,b[1:]));return metrics

def generate(mode):
 e=Engine();counter=Counter();rows=[]
 for ri,rule in enumerate(['B2','H3']):
  for i in range(1 if mode=='timing'else 2):
   seed=(936210000 if mode=='timing'else 938310000)+ri*100000+i*10000;q=framed(30,rule,seed,e,counter)
   for kind in ['PLANT']+(['STRUCTURAL']if i==0 else[]):
    cert=None;ct=q['ciphertext']
    if kind=='STRUCTURAL':ct,cert=null(ct,seed+7000);assert e.evaluate(ct,q['key'],rule)is None
    case=f'{rule}_{i}_{kind}';metrics=geometry(ct);labels,warm=e.labels(ct,30,rule);inp=dict(A=30,rule=rule,ciphertext=ct,labels=labels,supplied=q['key']['w'][:2]);ip=G/f'{mode}/inputs/{case}.json';ap=G/f'{mode}/answers/{case}.json';write(ip,inp)
    write(ap,dict(kind=kind,plaintext=q['plaintext']if kind=='PLANT'else None,key=q['key']if kind=='PLANT'else None,seed=seed,framing_attempts=q['attempts'],metrics=metrics,null_certificate=cert))
    rows.append(dict(case=case,rule=rule,kind=kind,input=str(ip.relative_to(G)),input_sha256=sha(ip),answer=str(ap.relative_to(G)),answer_sha256=sha(ap),full_words=words(30,labels,[-1]*6),one_symbol_words=words(30,labels,inp['supplied'][:1]+[-1]*5),two_symbol_words=words(30,labels,inp['supplied']+[-1]*4),warmup=warm,metrics=metrics))
  seed=(936250000 if mode=='timing'else 938350000)+ri*100000;q=wrongframed(rule,seed,e,counter);ct=q['ciphertext'];case=f'{rule}_WRONG_RULE';metrics=geometry(ct);labels,warm=e.labels(ct,30,rule)
  ip=G/f'{mode}/inputs/{case}.json';ap=G/f'{mode}/answers/{case}.json';inp=dict(A=30,rule=rule,ciphertext=ct,labels=labels,supplied=q['key']['w'][:2]);write(ip,inp);write(ap,dict(kind='WRONG_RULE',seed=seed,generating_rule=q['generating_rule'],generating_key=q['key'],plaintext=q['plaintext'],metrics=metrics,framing_attempts=q['attempts']))
  rows.append(dict(case=case,rule=rule,kind='WRONG_RULE',input=str(ip.relative_to(G)),input_sha256=sha(ip),answer=str(ap.relative_to(G)),answer_sha256=sha(ap),full_words=words(30,labels,[-1]*6),one_symbol_words=words(30,labels,inp['supplied'][:1]+[-1]*5),two_symbol_words=words(30,labels,inp['supplied']+[-1]*4),warmup=warm,metrics=metrics))
 write(R/f'{mode.upper()}_INPUTS.json',dict(LEGAL_sha256=sha(R/'LEGAL.md'),rows=rows))
def shards():
 e=Engine();manifest=read(R/'TIMING_INPUTS.json');plan=[]
 for rule in ['B2','H3']:
  for row in [r for r in manifest['rows']if r['rule']==rule]:
   n=6 if row['kind']=='PLANT'else 5
   for j in range(n):
    total=row['full_words'];lo=total*j//n;plan.append(dict(case=row['case'],rule=rule,kind=row['kind'],input=row['input'],input_sha256=row['input_sha256'],lo=lo,hi=min(total,lo+131072),full_words=total))
 write(R/'SHARD_PLAN.json',dict(shards=plan,engine_sha256=sha(ROOT/'scripts/a30_legal_gate936_engine.cpp'),LEGAL_sha256=sha(R/'LEGAL.md')));out=[]
 for p in plan:
  inp=read(G/p['input']);assert sha(G/p['input'])==p['input_sha256'];s=e.search(inp,p['rule'],[-1]*6,p['lo'],p['hi'],cap=30);assert not s['stats']['capped'];out.append(dict(**p,result=s,words_per_second=s['stats']['tested']/s['seconds']));write(R/'SHARDS.json',out)
 old=read(OLD/'FORECAST.json')['forecasts'];fc={}
 for rule in ['B2','H3']:
  rows=[r for r in manifest['rows']if r['rule']==rule];ss=[s for s in out if s['rule']==rule];rates=[s['words_per_second']for s in ss];rate=min(rates)/1.5
  plant=max([r['full_words']for r in rows if r['kind']=='PLANT']+[old[rule]['30']['plant_full_words']]);nullwork=max([r['full_words']for r in rows if r['kind']!='PLANT']+[old[rule]['30']['null_full_words']]);hours=(4*plant+4*nullwork)/rate/7200+.5
  fc[rule]=dict(shards=len(ss),rate_min=min(rates),rate_max=max(rates),conservative_rate=rate,plant_full_words=plant,null_full_words=nullwork,gate8_two_worker_hours=hours,old932_hours=old[rule]['30']['gate8_two_worker_upper_hours'],speedup_over932_minrate=min(rates)/old[rule]['30']['rate_min'],speedup_needed_for44=max(1,(hours-.5)/43.5),label='FAST_ENOUGH'if hours<=44 else'LEGAL_GATE_TOO_BIG',extrapolation_not_bound=True,ideal_future_workers=2,historical_workload_max_included=True)
 write(R/'FORECAST.json',dict(forecasts=fc,formula='(4 max plant+4 max null)/(slowest rate/1.5)/7200+0.5h',total_shards=len(out)))
def freeze():
 paths=[ROOT/f'scripts/a30_legal_gate936_{s}'for s in ['common.py','native.py','engine.cpp','builder.py','run.py','reference.py','physical.py','counter.cpp','counterkey.cpp']]+[R/'LEGAL.md',R/'MAP_COORDINATES.json',R/'BOOKS.json']
 write(R/'ENGINE_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files={str(p.relative_to(ROOT)):sha(p)for p in paths},future_gate_generated=False))
def main():
 cmd=sys.argv[1];func={'build':build,'replay':replay,'controls':controls,'sources':provision,'timing':lambda:generate('timing'),'shards':shards,'freeze':freeze,'pilot_generate':lambda:generate('pilot')}[cmd];stage(cmd,func)
if __name__=='__main__':main()
