"""Foreground timed children, strict output deadline, sealing then grading."""
from rx1254_puzzle import *

def launch(tag,p,mode='hybrid'):
 clock('call_'+tag);cap=p['cap'];assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+900,'CLOSEOUT_RESERVE_15_MINUTES'
 ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists();write(ip,p);log=op.with_suffix('.log');tick=time.monotonic();env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick);env['TC1245_ROOT']=str(ROOT)
 with log.open('w') as fd:
  child=subprocess.Popen([PY,'-B','scripts/rx1254_hybrid.py',mode,str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env);event('CHILDREN1254',dict(event='launch',tag=tag,pid=child.pid,cap=cap,mode=mode));killed=False
  try:
   while True:
    left=cap-(time.monotonic()-tick)
    if left<=0:raise subprocess.TimeoutExpired(child.args,cap)
    try:rc=child.wait(timeout=min(25,left));break
    except subprocess.TimeoutExpired:
     if cap-(time.monotonic()-tick)<=0:raise
     print('RUNNING',tag,round(time.monotonic()-tick,1),flush=True)
  except subprocess.TimeoutExpired:
   child.terminate()
   try:rc=child.wait(timeout=3)
   except subprocess.TimeoutExpired:child.kill();rc=child.wait(timeout=3)
   killed=True
   if op.exists():op.rename(op.with_suffix('.late_uncredited.json'))
   prog=Path(str(op)+'.progress.json');write(op,dict(status='CAPPED',reason='STRICT_FOREGROUND_CALL_LIMIT',keys=[],complete=False,seconds=time.monotonic()-tick,progress=read(prog) if prog.exists() else {}))
 event('CHILDREN1254',dict(event='reap',tag=tag,pid=child.pid,returncode=rc,killed=killed,seconds=time.monotonic()-tick));assert (rc==0 or killed) and op.exists(),(tag,rc,log.read_text()[-5000:])
 out=read(op)
 for key in out['keys']:model.verify(p,key)
 row=dict(tag=tag,status=out['status'],keys=len(out['keys']),seconds=out['seconds'],input=pin(ip),output=pin(op),log=pin(log));print('DONE',tag,out['status'],round(out['seconds'],3),flush=True);return out,row

def seal(name,rows):
 outs=[]
 for r in rows:
  rr=dict(r);op=ROOT/r['output']['path'];mp=Path(str(op)+'.marginals.npy');sp=Path(str(op)+'.soft.json')
  if mp.exists():rr['marginals']=pin(mp)
  if sp.exists():rr['soft']=pin(sp)
  outs.append(rr)
 dump('SEAL_'+name,dict(utc=utc(),before_answer_reveal=True,procedural_not_OS_blinded=True,rows=outs));return outs

def grade(name,cases,rows):
 # Same supplied-text grading/certification and conservative null rule as1249.
 assert (R/('SEAL_'+name+'.json')).exists();outrows=[]
 for c,r in zip(cases,rows):
  assert pin(ROOT/r['output']['path'])==r['output'];p=read(ROOT/r['input']['path']);out=read(ROOT/r['output']['path']);good=out['keys'];x=dict(tag=r['tag'],status=out['status'],type=c['type'],owner=False,strict=False,readable=False)
  for key in good:model.verify(p,key)
  if c['type']=='plant':
   a=read(ROOT/c['answer']['path']);assert pin(ROOT/c['answer']['path'])==c['answer']
   if good:
    correct=sum(x==y for rr,zz in zip(good[0]['plaintext'],a['plaintext']) for x,y in zip(rr,zz));x.update(correct=correct,total=1027,owner=correct>=math.ceil(.98*1027),strict=correct==1027,exact_legal_reencryption=True,certified_equivalence=True)
  else:x['readable']=bool(good)
  outrows.append(x)
 plants=[x for x in outrows if x['type']=='plant'];nulls=[x for x in outrows if x['type']=='null'];d=dict(utc=utc(),rows=outrows,owner=sum(x['owner'] for x in plants),strict=sum(x['strict'] for x in plants),plants=len(plants),nulls=len(nulls),null_legal=sum(x['readable'] for x in nulls));d['POWERED']=len(plants)==4 and d['owner']>=3 and len(nulls)==2 and d['null_legal']==0;dump('GRADE_'+name,d);return d
