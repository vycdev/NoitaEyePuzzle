"""TCREADERS stage gates, synthetic controls, calls and sealed grading."""
from tr1313_common import *
from tr1313_child import native_input,parse,parse_extended
import numpy as np,copy
defs(ROOT/'scripts/tq1283_model.py',{'lm_score','source','Union'},globals())
def setup():
 clock('stage0_setup_before')
 assert pin(ROOT/'scripts/tq1283_search.cpp')['sha256']=='8fd09d62e49d4934210e5d363d8876055b9b4b498285114e49ee756fe15b7925'
 for model in read(ROOT/'results/tcdeck_1292_20261111/LM.json')['models']:
  for field in ('native_table','tables'):
   old=ROOT/model[field]['path'];assert pin(old)==model[field];shutil.copyfile(old,G/old.name)
 subprocess.run(['clang++','-O3','-std=c++17','scripts/tq1283_search.cpp','-o',str(G/'search_baseline')],check=True,timeout=120)
 dump('START',dict(start_utc=START.isoformat(),limit_seconds=LIMIT,case_cap=CAP,workers=2,synthetic_only=True,baseline_source=pin(ROOT/'scripts/tq1283_search.cpp'),baseline_binary=pin(G/'search_baseline'),lm_pins=[pin(G/f'lm_{lang}.bin') for lang in ('en','fi')]))
 clock('stage0_setup_after')
def evalkey(p,key,tag,extended=False):
 stem=G/'tmp'/('eval_'+tag);p=dict(p,readers=key.get('readers',p['readers']));native_input(p,str(stem)+'.in')
 Path(str(stem)+'.warm').write_text(' '.join(map(str,key['q']+sum(key['T'],[]))))
 args=[str(G/('search_readers' if extended else 'search_baseline')),str(stem)+'.in',str(G/f'lm_{p["language"]}.bin'),str(stem)+'.out','0','1283',str(stem)+'.warm']
 if extended:args+=['0']
 subprocess.run(args,check=True,timeout=20,stdout=subprocess.DEVNULL)
 out=(parse_extended if extended else parse)(str(stem)+'.out');out['key'].setdefault('readers',p['readers']);return out
def controls():
 clock('stage0_correctness_before');roundtrips=[];equivalences=[];rotations=[]
 for n in (43,59):
  for i in range(3):
   seed=1313000000+100*n+i;rng=random.Random(seed);rs=layout(seed,n);key,_=keygen(seed+10**9,n,rs=rs)
   pt=[[rng.randrange(27) for _ in range(m)] for m in L];ct=encrypt(pt,key,n)
   p=dict(n=n,a=27,readers=rs,ciphertext=ct,crib=[[None]*m for m in L],language='en')
   assert decrypt(ct,key,n)==pt and certificate(p,key,pt);out=evalkey(p,key,f'random{n}_{i}')
   assert out['plaintext']==pt and certificate(p,out['key'],out['plaintext'])
   assert all(x!=y for row in ct for x,y in zip(row,row[1:]));roundtrips.append(dict(n=n,seed=seed,messages=9,characters=sum(L),status='PASS'))
   h=rng.randrange(n);rk=rotate_key(key,n,h);assert legal(rk,n) and encrypt(pt,rk,n)==ct;rotations.append(dict(n=n,shift=h,status='PASS'))
   # Pull convention: D_next[r]=D[T_x(r)+c]. Coordinates u=c^-1*r
   # give Q'[u]=Q[c*u], T'_x[u]=c^-1*T_x[c*u], R'=c^-1*R.
   bank=readers(n);c=rng.choice([v for v in range(1,n) if (-v)%n not in bank]);kc,_=keygen(seed+2*10**9,n,rs=bank,c=c);ci=pow(c,-1,n)
   kp=dict(readers=[ci*r%n for r in bank],q=[kc['q'][c*u%n] for u in range(n)],T=[[ci*t[c*u%n]%n for u in range(n)] for t in kc['T']])
   old=encrypt(pt,kc,n,c=c);new=encrypt(pt,kp,n)
   assert legal(kp,n) and old==new and decrypt(new,kp,n)==pt
   assert all(defect(t)==defect(v) for t,v in zip(kc['T'],kp['T']))
   equivalences.append(dict(n=n,seed=seed,advance=c,inverse=ci,messages=9,characters=sum(L),mismatches=0,status='PASS'))
 dump('CORRECTNESS',dict(status='PASS',random_layout_roundtrips=roundtrips,advance_equivalences=equivalences,rotation_checks=rotations,identity_layout_condition='(reader[0]-advance) mod n is outside reader bank; random layouts rejection-sampled under that necessary law condition',proof='Set phi(u)=c*u. Dprime[u]=D[phi(u)], Rprime=c^-1*R, Tprime=phi^-1*T*phi. Then Dprime_next[u]=Dprime[Tprime(u)+1]. Conjugacy preserves cycle type and the no-double constraints. Nonzero c is a unit at prime n; c=0 is outside this claim. Card-position names, not emitted glyph labels, are changed.'))
 clock('stage0_correctness_after');checkpoint('physical correctness and advance equivalence')
def baseline_packets(mode='baseline',seed=1283,suffix=''):
 tags=[]
 for lang in ('en','fi'):
  tag=f's0_{mode}_{lang}{suffix}';src=ROOT/f'generated/td1292/inputs/p43_{lang}_100.json';p=read(src);p.update(solver_mode=mode,solver_seed=seed)
  write(G/'inputs'/(tag+'.json'),p);shutil.copyfile(ROOT/f'generated/td1292/answers/p43_{lang}_100.json',G/'answers'/(tag+'.json'));tags.append(tag)
  event('INPUTS',dict(tag=tag,role='1292_requested_whole_text_replay',input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')),source_input=pin(src)))
 return tags
def batch(tags):
 assert len(tags)<=2;children=[]
 for tag in tags:
  elapsed=clock('launch_'+tag,solver=True);assert LIMIT-elapsed>CAP+180,'CLOSEOUT_RESERVE'
  ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists()
  fd=op.with_suffix('.log').open('w');start=time.monotonic();env=os.environ.copy();env['TR1313_STARTED_MONO']=str(start)
  ch=subprocess.Popen([PY,'-B','scripts/tr1313_child.py',str(ip),str(op),str(CAP)],stdout=fd,stderr=subprocess.STDOUT,env=env)
  children.append(dict(tag=tag,ch=ch,fd=fd,start=start,op=op,reason=None));event('CHILDREN',dict(event='launch',tag=tag,pid=ch.pid,cap=CAP))
 try:
  last=0
  while any(c['ch'].poll() is None for c in children):
   for c in children:
    if c['ch'].poll() is None and time.monotonic()-c['start']>=CAP and not c['reason']:c['reason']='STRICT_INCLUSIVE_CAP';c['ch'].terminate()
   now=time.monotonic()
   if now-last>=45:
    print('RUNNING',','.join(tags),round(now-children[0]['start'],1),flush=True);last=now
   time.sleep(1)
  seals=[]
  for c in children:
   rc=c['ch'].wait();c['fd'].close();op=c['op']
   if rc or not op.exists() or c['reason']:
    if op.exists():op.rename(op.with_suffix('.uncredited.json'))
    write(op,dict(status='CAPPED',reason=c['reason'] or 'CHILD_ERROR',returncode=rc,seconds=time.monotonic()-c['start'],certificate=False))
   row=dict(tag=c['tag'],pid=c['ch'].pid,returncode=rc,reason=c['reason'],output=pin(op),log=pin(op.with_suffix('.log')));seals.append(row);event('CHILDREN',dict(event='reap',**row))
 finally:
  for c in children:
   if c['ch'].poll() is None:
    c['ch'].terminate()
    try:c['ch'].wait(timeout=3)
    except subprocess.TimeoutExpired:
     c['ch'].terminate()
     try:c['ch'].wait(timeout=30)
     except subprocess.TimeoutExpired:c['ch'].kill();c['ch'].wait()
   c['fd'].close()
 name='SEAL_'+'_'.join(tags);dump(name,dict(sealed_utc=utc(),rows=seals));return name
def grade(tags,seal):
 seals=read(R/(seal+'.json'));assert [s['tag'] for s in seals['rows']]==tags;rows=[]
 for tag,s in zip(tags,seals['rows']):
  assert pin(G/'outputs'/(tag+'.json'))==s['output'];p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'))
  row=dict(tag=tag,n=p['n'],language=p['language'],known_letters=sum(x is not None for r in p['crib'] for x in r),seconds=out['seconds'],success=False,certified=False,kind=ans.get('kind','replay'),mode=p.get('solver_mode','baseline'),seal=seal)
  if 'key' in out:
   physical=certificate(p,out['key'],out['plaintext']);assert physical==out['certificate'];correct=sum(x==y for r,t in zip(ans['plaintext'],out['plaintext']) for x,y in zip(r,t));rs=out['key']['readers'];truth=ans['key'].get('readers',p['readers'])
   recovered=max(sum((x+h)%p['n']==y for x,y in zip(rs,truth)) for h in range(p['n']));shift=max(range(p['n']),key=lambda h:sum((x+h)%p['n']==y for x,y in zip(rs,truth)))
   oracle=evalkey(p,ans['key'],tag+'_true');assert oracle['plaintext']==ans['plaintext'] and certificate(dict(p,readers=truth),oracle['key'],oracle['plaintext'])
   observed=evalkey(p,out['key'],tag+'_selected');assert observed['plaintext']==out['plaintext'] and abs(observed['objective']-out['objective'])<1e-7
   assert abs(lm_score(out['plaintext'],p['language'])-out['lm'])<1e-7
   row.update(characters_correct=correct,certified=physical,success=physical and correct>=1007,residual_equivalence_certified=physical,legal_key=legal(out['key'],p['n']),readers_recovered_up_to_rotation=recovered,best_rotation=shift,reader_hits=out['reader_hits'],crib_hits=out['crib_hits'],proposals=out['proposals'],selected_objective=out['objective'],true_objective=oracle['objective'],selected_LM=out['lm'],true_LM=oracle['lm'],selected_at_seconds=out['selected_at_native_seconds'],diagnosis='PASS' if physical and correct>=1007 else 'INVALID_PROJECTION' if not physical else 'VALID_BELOW_98_PERCENT')
  rows.append(row);print('GRADE',json.dumps(row),flush=True)
 old=read(R/'SUMMARY.json') if (R/'SUMMARY.json').exists() else dict(rows=[]);old['rows']+=rows;dump('SUMMARY',old);return rows
def baseline():
 clock('stage0_baseline_before');tags=baseline_packets();rows=grade(tags,batch(tags))
 failed=[r for r in rows if not r['success']]
 if failed:
  tags=baseline_packets(seed=1313,suffix='_seed2');tags=[t for t in tags if any('_'+r['language']+'_' in t for r in failed)];rows+=grade(tags,batch(tags))
 passed={r['language'] for r in rows if r['success']};status='PASS' if len(passed)==2 else 'FAIL_STOP'
 dump('BASELINE',dict(status=status,rows=rows,replay_seed=1283,retry_seed=1313,rule='Both language plants must certify; retain every first and retry outcome.'))
 clock('stage0_baseline_after');checkpoint('unchanged 43-card baseline '+status);return status
if __name__=='__main__':
 action=sys.argv[1]
 if action=='start':setup();controls();baseline()
 elif action=='baseline':baseline()
