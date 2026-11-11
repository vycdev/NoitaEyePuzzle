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
   match=re.search(r'READER_DIAGNOSTICS attempts (\d+) legal (\d+) accepted (\d+)',(G/'outputs'/(tag+'.log')).read_text())
   if match:row['reader_proposals']=dict(zip(('attempted','legal','accepted'),map(int,match.groups())))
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
def extension_checks():
 clock('stage0_extension_checks_before',solver=True)
 subprocess.run(['clang++','-O3','-std=c++17','scripts/tr1313_search.cpp','-o',str(G/'search_readers')],check=True,timeout=120)
 tiny=json.loads(subprocess.check_output([str(G/'search_readers'),'--selftest'],text=True,timeout=90));assert tiny['status']=='PASS'
 proposals=json.loads(subprocess.check_output([str(G/'search_readers'),'--reader-selftest'],text=True,timeout=90));assert proposals['status']=='PASS'
 rows=[]
 for n in (43,59):
  rng=random.Random(131303000+n);rs=layout(131303000+n,n);key,_=keygen(131304000+n,n,rs=rs);pt=[[rng.randrange(27) for _ in range(m)] for m in L]
  p=dict(n=n,a=27,readers=rs,ciphertext=encrypt(pt,key,n),crib=[[None]*m for m in L],language='en')
  old=evalkey(p,key,f'extold{n}');new=evalkey(p,key,f'extnew{n}',extended=True)
  assert old['plaintext']==new['plaintext']==pt and old['objective']==new['objective'] and certificate(p,new['key'],pt)
  Q=np.full((n,n),1e-12);T=np.full((27,n,n),1e-12)
  for r,g in enumerate(key['q']):Q[g,r]=1
  for j,t in enumerate(key['T']):T[j,np.arange(n),t]=1
  ip=G/'tmp'/f'current_round{n}.txt';op=ip.with_suffix('.warm');ip.write_text(' '.join(map(str,[n,27,*rs,*Q.ravel(),*T.ravel()])))
  subprocess.run([str(G/'search_readers'),'--round',str(ip),str(op)],check=True,timeout=90)
  vals=list(map(int,op.read_text().split()));rounded=dict(readers=rs,q=vals[:n],T=[vals[n+j*n:n+(j+1)*n] for j in range(27)])
  assert rounded==key and certificate(p,rounded,pt)
  bad=copy.deepcopy(key);bad['readers'][1]=bad['readers'][0];assert not certificate(p,bad,pt)
  rows.append(dict(n=n,physical_characters=sum(L),exact_current_layout_rounding=True,duplicate_reader_rejected=True,status='PASS'))
 dump('EXTENSION_CHECKS',dict(status='PASS',binary=pin(G/'search_readers'),native_source=pin(ROOT/'scripts/tr1313_search.cpp'),tiny=tiny,reader_mutations=proposals,current_layout_controls=rows,clamped_search='Original proposal RNG path and scores preserved. Whole-text extension calls stop at first complete legal decode; all such texts have identical supplied LM scores.'))
 clock('stage0_extension_checks_after');checkpoint('reader-variable implementation controls')
def clamped():
 clock('stage0_clamped_before');assert read(R/'BASELINE.json')['status']=='PASS'
 tags=baseline_packets(mode='clamped');rows=grade(tags,batch(tags));status='PASS' if all(r['success'] for r in rows) else 'FAIL_STOP'
 dump('STAGE0',dict(status=status,clamped_rows=rows,baseline=pin(R/'BASELINE.json'),correctness=pin(R/'CORRECTNESS.json'),extension=pin(R/'EXTENSION_CHECKS.json')))
 clock('stage0_clamped_after');checkpoint('true-readers-clamped '+status);return status
def make(tag,lang,index,seed,fraction,kind='plant',fresh=False,wrong_text=False):
 b=next(b for b in read(R/'RESERVATIONS1313.json')['books'] if b['language']==lang and b['index']==index);assert pin(ROOT/b['body']['path'])==b['body']
 pt,draws=source((ROOT/b['body']['path']).read_text(),seed);rs=layout(seed+10**12,43);key,tries=keygen(seed+10**13,43,rs=rs);ct=encrypt(pt,key,43)
 assert decrypt(ct,key,43)==pt and all(x!=y for row in ct for x,y in zip(row,row[1:]))
 crib=[[x if t<int(len(row)*fraction) else None for t,x in enumerate(row)] for row in pt]
 ans=dict(key=key,plaintext=pt,seed=seed,book=b['id'],draw_offsets=draws,rejection_attempts=tries,kind=kind)
 if wrong_text:
  wb=next(b for b in read(R/'RESERVATIONS1313.json')['books'] if b['language']==lang and b['index']==4);assert pin(ROOT/wb['body']['path'])==wb['body']
  wrong,offsets=source((ROOT/wb['body']['path']).read_text(),seed+9*10**12)
  crib=[[x if t<int(len(row)*fraction) else None for t,x in enumerate(row)] for row in wrong];ans.update(wrong_book=wb['id'],wrong_draw_offsets=offsets)
 tags=[]
 for mode in (('unknown',) if fresh else ('supplied','unknown')):
  t=tag+'_'+mode;p=dict(n=43,a=27,readers=rs if mode=='supplied' else readers(43),ciphertext=ct,crib=crib,language=lang,solver_mode='clamped' if mode=='supplied' else 'unknown',solver_seed=1283)
  write(G/'inputs'/(t+'.json'),p);write(G/'answers'/(t+'.json'),ans);tags.append(t)
  event('INPUTS',dict(tag=t,seed=seed,language=lang,index=index,fraction=fraction,input=pin(G/'inputs'/(t+'.json')),answer=pin(G/'answers'/(t+'.json'))))
 return tags
def protocol():
 clock('stage1_protocol_before')
 pins=[pin(p) for p in sorted((ROOT/'scripts').glob('tr1313*'))]
 inherited=[pin(ROOT/s) for s in ('scripts/tq1283_common.py','scripts/tq1283_child.py','scripts/tq1283_model.py','scripts/rw1264_sources.py','results/eyegeom_1279_20261110/EYE_GEOMETRY.json')]
 dump('INHERITED_PINS',dict(pins=inherited,LM=read(R/'START.json')['lm_pins'],compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]))
 dump('PROTOCOL',dict(frozen_utc=utc(),pins=pins,baseline_source=pin(ROOT/'scripts/tq1283_search.cpp'),sources=pin(R/'RESERVATIONS1313.json'),case_cap=CAP,workers=2,n=43,a=27,names='unknown',advance=1,reader_law='27 distinct positions uniformly rejection-sampled until reader0-1 is outside bank; T0 identity; nonzero moves uniformly defect2, conditioned on all729 no-double constraints',source_law='Unchanged1283 A27 folding, nine reset lengths/opening tree, publicS3 copy projection and2 edits; one unused work per plant',unknown_initial_layout=readers(43),reader_proposals='30% reader proposals, equal free-position relocation and two-letter swap; reject unless every move row remains no-double legal. Remaining70% original name/move proposals; original Hungarian/reheating settings.',rounding='All prefix smoother banks and exhaustive legal rounder use packet current readers; unknown arm receives evenly spaced readers only.',whole_text_stop='Extension may finish on first complete legal whole-text decode; original baseline always uses full1200s.',success='>=1007/1027 correct, independent all9 exact re-encryption and physical decode under a legal key; certificate covers every remaining plaintext difference',pilot_seed='1313100000000+i (i0,1EN;2,3FI)',known_grid=[1,.75],stage1='All4 supplied must pass; unknown>=3/4 to advance. Any supplied failure means layout-conditioned search is harder and stops. Unknown failure reports reader count up to rotation.',stage2='Same plants at75%; unknown must pass every supplied pass and>=2/4.',stage3='At lowest completed passing rung, refreeze pins/settings before4 new seeds plus2 wrong-text nulls; all6 selections sealed before grading. No model tuning.',fresh_seed='1313300000000+i (i0,1EN;2,3FI;10,11null)',null_rule='Matched plant ciphertext with supplied letters replaced by independent wrong prose from separately reserved null work; no certified readable text permitted.',time_rule='Before each batch require1200s plus180s closeout; stop at hard3h. A time-limited stage is incomplete, never a pass.',blindness='Procedural input/output sealing; no OS-isolation claim. Solver packets omit source, seed and answer key.',scope='Synthetic only; zero Eye or83-card or owner-gate credit.'))
 clock('stage1_protocol_after');checkpoint('pilot settings frozen before fresh layouts')
def pilot():
 clock('stage1_before');assert read(R/'STAGE0.json')['status']=='PASS';rows=[]
 tags=[]
 for i,lang in enumerate(('en','en','fi','fi')):tags.append(make(f's1_{i}_{lang}',lang,i%2,1313100000000+i,1))
 # Compare both arms of each plant at the same time and seal before its grade.
 for pair in tags:rows+=grade(pair,batch(pair))
 supplied=[r for r in rows if r['mode']=='clamped'];unknown=[r for r in rows if r['mode']=='unknown'];s=sum(r['success'] for r in supplied);u=sum(r['success'] for r in unknown)
 status='PASS' if s==4 and u>=3 else 'STOP_SUPPLIED_LAYOUT_FAILURE' if s<4 else 'STOP_UNKNOWN_READERS_FAILURE'
 dump('STAGE1',dict(status=status,supplied_passes=s,unknown_passes=u,total=4,rows=rows));clock('stage1_after');checkpoint('whole-text random-reader pilot '+status);return status
def partial():
 clock('stage2_before');rows=[]
 for i,lang in enumerate(('en','en','fi','fi')):
  pair=make(f's2_{i}_{lang}',lang,i%2,1313100000000+i,.75);rows+=grade(pair,batch(pair))
 supplied={r['tag'].replace('_supplied',''):r for r in rows if r['mode']=='clamped'};unknown={r['tag'].replace('_unknown',''):r for r in rows if r['mode']=='unknown'}
 s=sum(r['success'] for r in supplied.values());u=sum(r['success'] for r in unknown.values());status='PASS' if u>=2 and all(unknown[t]['success'] for t,r in supplied.items() if r['success']) else 'FAIL'
 dump('STAGE2',dict(status=status,supplied_passes=s,unknown_passes=u,total=4,rows=rows));clock('stage2_after');checkpoint('75-percent random-reader pilot '+status);return status
def fresh():
 clock('stage3_before');assert read(R/'STAGE1.json')['status']=='PASS'
 fraction=.75 if read(R/'STAGE2.json')['status']=='PASS' else 1
 assert all(sum(b['language']==lang for b in read(R/'RESERVATIONS1313.json')['books'])>=5 for lang in ('en','fi')),'FRESH_SOURCE_TIME_LIMIT'
 dump('FRESH_FREEZE',dict(frozen_utc=utc(),fraction=fraction,case_cap=CAP,protocol=pin(R/'PROTOCOL.json'),sources=pin(R/'RESERVATIONS1313.json'),code=[pin(p) for p in sorted((ROOT/'scripts').glob('tr1313*'))],seeds=[1313300000000+i for i in (0,1,2,3,10,11)],success='>=3/4>=98percent plus exact legal certificate; both wrong-text nulls without any certified decode (conservative readability rule)',sealing='All6 outputs selected and sealed before any answer grading',gate_credit='This known-letter43-card version only; no Eye run authorized or performed.'))
 checkpoint('fresh settings sealed before generation')
 tags=[]
 for i,lang in enumerate(('en','en','fi','fi')):tags+=make(f's3_{i}_{lang}',lang,2+i%2,1313300000000+i,fraction,fresh=True)
 for i,lang in zip((10,11),('en','fi')):tags+=make(f's3_{i}_{lang}_null',lang,2,1313300000000+i,fraction,kind='wrong_text_null',fresh=True,wrong_text=True)
 seals=[]
 for i in range(0,6,2):seals.append(batch(tags[i:i+2]))
 dump('FRESH_ALL_SEALED',dict(sealed_utc=utc(),seals=[pin(R/(s+'.json')) for s in seals],outputs=[pin(G/'outputs'/(t+'.json')) for t in tags]))
 rows=[]
 for i,seal in zip(range(0,6,2),seals):rows+=grade(tags[i:i+2],seal)
 plants=[r for r in rows if r['kind']=='plant'];nulls=[r for r in rows if r['kind']=='wrong_text_null'];passes=sum(r['success'] for r in plants);legal_nulls=sum(r['certified'] for r in nulls)
 dump('STAGE3',dict(status='PASS' if passes>=3 and legal_nulls==0 else 'FAIL',known_fraction=fraction,plant_passes=passes,plant_total=4,certified_nulls=legal_nulls,null_total=2,rows=rows))
 clock('stage3_after');checkpoint('fresh reader-layout validation')
def follow():
 assert read(R/'BASELINE.json')['status']=='PASS';extension_checks()
 if clamped()!='PASS':return
 from tr1313_sources import reserve
 reserve();protocol()
 if pilot()!='PASS':return
 partial()
 fresh()
if __name__=='__main__':
 action=sys.argv[1]
 if action=='start':setup();controls();baseline()
 elif action=='baseline':baseline()
 elif action=='follow':follow()
