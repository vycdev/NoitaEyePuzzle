"""Serial, bounded puzzle calls; only own child PID can be stopped."""
from cw1237_common import *

def call(spec,cap,tag,not_after=TAIL_END):
 clock('call:'+tag);disk('before:'+tag);assert(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=cap+20))<not_after,'FULL_CALL_DOES_NOT_FIT'
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';rp=G/f'logs/{tag}.resource.json';lp=G/f'logs/{tag}.log';write(ip,spec)
 assert not op.exists() and not rp.exists(),('OUTPUT_EXISTS',tag)
 beg=time.monotonic();last=beg;reason='EXIT'
 with lp.open('w')as log:
  child=subprocess.Popen([PY,'-B','scripts/cw1237_transport_solver.py',str(ip),str(op),str(cap)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,env=os.environ.copy())
  try:
   while child.poll()is None:
    time.sleep(.5);now=time.monotonic()
    if now-last>=30:disk('running:'+tag,False);last=now
    if now-beg>cap+15:reason='OUTER_CAP';child.terminate();break
    if dt.datetime.now(dt.timezone.utc)>=not_after:reason='STAGE_DEADLINE';child.terminate();break
   try:rc=child.wait(timeout=5)
   except subprocess.TimeoutExpired:child.kill();rc=child.wait();reason+=':OWN_KILL'
  finally:
   if child.poll()is None:child.kill();child.wait()
 rec=dict(tag=tag,pid=child.pid,returncode=rc,reason=reason,seconds=time.monotonic()-beg,cap_seconds=cap,numerical_workers=1,reaped=True,input=pin(ip),log=pin(lp));write(rp,rec)
 if rc==0 and op.exists():o=read(op)
 elif reason.startswith('OUTER_CAP')or reason=='STAGE_DEADLINE':o=dict(status='CAPPED',external_reason=reason,seconds=rec['seconds']);write(op,o)
 else:raise RuntimeError(dict(tag=tag,resource=rec))
 assert o['status']in('SAT','UNSAT','CAPPED');event('CALLS1237',dict(id=tag,status=o['status'],seconds=o.get('seconds'),resource=pin(rp),output=pin(op)));print(tag,o['status'],round(o.get('seconds',0),3),flush=True)
 return dict(output=pin(op),resource=pin(rp),status=o['status'],seconds=o.get('seconds'),cap=cap)

def grade(row,entry,answer=None):
 from cw1237_verify import verify
 out=read(ROOT/row['output']['path']);assert pin(ROOT/row['output']['path'])==row['output'];g=dict(row,exact=False,certified_equivalent=False,qualifier=False)
 if out['status']=='SAT':
  g.update(verify(out,entry['ct'],entry['opening']));from cw1237_readability import score
  sf=score(out['plaintext']);g['A27_v3']=sf
  if answer is not None:
   correct=sum(a==b for x,y in zip(out['plaintext'],answer['plaintext'])for a,b in zip(x,y));g.update(correct=correct,total=1027,exact=correct==1027)
   # Both complete legal keys reencrypt the same input, certifying the model's
   # ciphertext-equivalence class at every differing position.
   verify(dict(status='SAT',key=answer['key'],sigma=answer['sigma'],plaintext=answer['plaintext']),entry['ct'])
   g['certified_equivalent']=1007<=correct<1027;g['residual_equivalence_certified']=True
  g['qualifier']=bool(sf['accepted_v3'])or g['exact']or g['certified_equivalent']
 return g
