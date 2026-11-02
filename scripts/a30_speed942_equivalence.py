"""Finite exact-set and already-graded engineering replays, never new gate cases."""
from a30_speed942_native import *
from a30_speed942_reference import expand
from a30_speed942_physical import rebuild_key,physical_encrypt
# Independently authored physical face-location collector, copied without solver imports.
from a30_speed942_collect import physical,countwords
class Old936(Engine):
 def init(self,A,rule):
  if self.current!=(A,rule):self.lib.init932(A,int(rule=='H3'));self.current=(A,rule)
def caught(fn):
 try:fn()
 except AssertionError:return True
 raise AssertionError('PLANTED_FAULT_NOT_CAUGHT')
def verify_hits(ct,hits,rule,expected):
 assert signature(hits)==expected,'ACCEPTED_SET_MISMATCH'
 for h in hits:assert physical(ct,h['key'],rule,True)==h['plaintext']and physical(h['plaintext'],h['key'],rule)==ct,'PHYSICAL_MISMATCH'
def finite():
 rows=[];e=Engine()
 for ri,rule in enumerate(RULES):
  clock('stage2_finite_'+rule+'_before');old=Old936(G/'baseline936.dylib')if rule in ('B2','H3')else Engine(G/'baseline939.dylib')
  rng=random.Random(942000000+ri);pt=[[rng.randrange(30)for _ in range(n)]for n in L];k=dict(A=30,w=[0,1,0,1,1,0],mul=2,off=1);ct=physical(pt,k,rule);assert e.evaluate(ct,k,rule)==pt
  labels=[[r,m,o]for r in range(720)for m in [1,2]for o in range(3)];inp=dict(A=30,ciphertext=ct,labels=labels);s=e.search(inp,rule,[-1]*6,domain=2);prior=old.search(inp,rule,[-1]*6,domain=2);brute=[]
  for w in itertools.product(range(2),repeat=6):
   for m in [1,2]:
    for off in range(3):
     kk=dict(A=30,w=list(w),mul=m,off=off);pp=physical(ct,kk,rule,True)
     if pp is not None:brute.append(dict(key=kk,plaintext=pp))
  sig=signature(brute);assert s['stats']['tested']==prior['stats']['tested']==384;assert signature(s['hits'])==signature(prior['hits'])==sig
  parts=sum((e.search(inp,rule,[-1]*6,lo,hi,domain=2)['hits']for lo,hi in [(0,73),(73,191),(191,384)]),[]);assert signature(parts)==sig
  faults={};faults['dropped_completion']=caught(lambda:verify_hits(ct,s['hits'][1:],rule,sig))
  badhits=json.loads(canon(s['hits']));badhits[0]['plaintext'][0][0]=(badhits[0]['plaintext'][0][0]+1)%30;faults['off_by_one_naming']=caught(lambda:verify_hits(ct,badhits,rule,sig))
  full=rebuild_key(params(k,rule));bad=[b[:]for b in ct];bad[0][0]=full['deck'][next(p for p in range(83)if p not in full['read'])];assert e.evaluate(bad,k,rule)is None and physical(bad,k,rule,True)is None
  faults['wrong_reader']=caught(lambda:verify_hits(bad,[dict(key=k,plaintext=pt)],rule,signature([dict(key=k,plaintext=pt)])))
  expansion=[]
  for i in range(16):
   kk=sample(30,942001000+ri*100+i);a=e.expanded(kk,rule);b=expand(params(kk,rule));c=rebuild_key(params(kk,rule));assert all(a[x]==b[x]==c[x]for x in a)
   pp=[[rng.randrange(30)for _ in range(n)]for n in L];cipher=physical(pp,kk,rule);assert cipher==encode(pp,a)==physical_encrypt(pp,c);assert e.evaluate(cipher,kk,rule)==physical(cipher,kk,rule,True)==pp;expansion.append(dict(seed=942001000+ri*100+i,key_sha256=digest(kk),cipher_sha256=digest(cipher)))
  # A changed packet must invalidate the native bridge's exact input cache.
  old_cache=e.prepare_packet(inp);changed=json.loads(canon(inp));changed['ciphertext'][0][0]=(changed['ciphertext'][0][0]+1)%83;new_cache=e.prepare_packet(changed);assert list(new_cache[0])!=list(old_cache[0])
  op=G/f'finite/{rule}.json';write(op,s);rows.append(dict(rule=rule,label='PASS',exhaustive_tuples=384,accepted=len(sig),old_and_physical_sets_identical=True,partition_ranges=[[0,73],[73,191],[191,384]],three_faults_caught=faults,random_full_width_expansions=expansion,cache_mutation_caught=True,output_sha256=sha(op)))
 write(R/'FINITE_CONTROLS.json',dict(rows=rows))
def pilots():
 e=Engine();rows=read(R/'PILOT_REPLAYS.json')['rows']if(R/'PILOT_REPLAYS.json').exists()else[]
 for rule in RULES:
  root=oldroot(rule);manifest=read(root/'PILOT_INPUTS.json');seal=read(root/'PILOT_SEAL.json');fr=read(root/'PILOT_FREEZE.json')
  for sr in seal['outputs']+seal.get('growth_outputs',[]):
   row=next(r for r in manifest['rows']if r['case']==sr['case'])
   if row['rule']!=rule:continue
   growth=sr in seal.get('growth_outputs',[]);symbols=1 if growth else (fr['supplied_symbols'][rule]if isinstance(fr['supplied_symbols'],dict)else fr['supplied_symbols']);ip=root/'generated'/row['input'];assert sha(ip)==row['input_sha256']==sr['input_sha256'];inp=read(ip);fixed=inp['supplied'][:symbols]+[-1]*(6-symbols)
   oldpath=root/'generated'/sr['output'];assert sha(oldpath)==sr['sha256'];old=read(oldpath);name=row['case']+('_growth'if growth else'');previous=next((x for x in rows if x['case']==name),None)
   if previous is not None:
    assert sha(G/previous['output'])==previous['output_sha256'];assert signature(read(G/previous['output'])['hits'])==signature(old['hits']);continue
   clock('stage2_pilot_'+row['case']+('_growth'if growth else'')+'_before')
   cap=min(1000,5500-used());assert cap>0;s=e.search(inp,rule,fixed,cap=cap);assert not s['stats']['capped'],'REPLAY_TIME_LIMIT';assert s['stats']['tested']==old['stats']['tested']==countwords(inp['labels'],tuple(fixed));verify_hits(inp['ciphertext'],s['hits'],rule,signature(old['hits']))
   name=row['case']+('_growth'if growth else'');op=G/f'replay/{name}.json';write(op,s);rows.append(dict(rule=rule,case=name,kind=row['kind'],supplied_symbols=symbols,tested_words=s['stats']['tested'],accepted_keys=len(s['hits']),distinct_texts=len({digest(h['plaintext'])for h in s['hits']}),identical_keys_and_texts=True,seconds=s['seconds'],old_seconds=old['seconds'],old_output=str(oldpath.relative_to(ROOT)),old_output_sha256=sha(oldpath),output=str(op.relative_to(G)),output_sha256=sha(op),input_sha256=sha(ip)));write(R/'PILOT_REPLAYS.json',dict(rows=rows))
 write(R/'ENGINE_EQUIVALENCE.json',dict(label='PASS',rules={r:dict(label='PASS',finite=384,random_expansions=16,pilot_replays=len([x for x in rows if x['rule']==r]),all_accepted_keys_and_texts_identical=True)for r in RULES},finite_controls_sha256=sha(R/'FINITE_CONTROLS.json'),pilot_replays_sha256=sha(R/'PILOT_REPLAYS.json'),engine_source_sha256=sha(ROOT/'scripts/a30_speed942_engine.cpp'),engine_binary_sha256=sha(G/'engine.dylib'),plan_sha256=sha(R/'SPEED_PLAN.md'),contradicted_exactness_arguments=[],gate_cases_generated=False,owner_gate_credit=False,eye_access=False))
if __name__=='__main__':stage('stage2_'+sys.argv[1],{'finite':finite,'pilots':pilots}[sys.argv[1]])
