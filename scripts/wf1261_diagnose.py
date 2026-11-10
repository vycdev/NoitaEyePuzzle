"""Two foreground numerical workers; only step1259's already graded inputs."""
from wf1261_campaign import queried,accuracy
from wf1261_solver import *
import ctypes

def batch(cases):
 pending=list(cases);live=[];rows=[];lib=ctypes.CDLL('/usr/lib/libproc.dylib')
 try:
  while pending or live:
   while pending and len(live)<2:
    tag,p=pending.pop(0);clock('launch_'+tag);assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>p['cap']+900
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists();write(ip,p);log=op.with_suffix('.log');fd=log.open('w');tick=time.monotonic();env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick)
    child=subprocess.Popen([PY,'-B','scripts/wf1261_solver.py','solve',str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env)
    live.append(dict(tag=tag,p=p,ip=ip,op=op,log=log,fd=fd,tick=tick,child=child,peak=0));event('CHILDREN1261',dict(event='launch',tag=tag,pid=child.pid,cap=p['cap']))
   for d in live[:]:
    ch=d['child'];elapsed=time.monotonic()-d['tick'];rc=ch.poll();why=None
    if rc is None:
     buf=ctypes.create_string_buffer(96);got=lib.proc_pidinfo(ch.pid,4,0,buf,96)
     if got==96:
      rss=(ctypes.c_uint64*2).from_buffer(buf)[1];d['peak']=max(d['peak'],rss)
      if rss>6*1024**3:why='OWN_RSS_6_GIB'
     # A child can exit between poll and proc_pidinfo; missing exit RSS is
     # not a solver failure. The wall cap remains enforced independently.
     if elapsed>=d['p']['cap']:why='STRICT_INCLUSIVE_TIME_CAP'
     if why:ch.kill();rc=ch.wait()
    if rc is None:continue
    ch.wait();d['fd'].close();elapsed=time.monotonic()-d['tick'];op=d['op']
    if why:
     if op.exists():op.rename(op.with_suffix('.late_uncredited.json'))
     write(op,dict(status='CAPPED',reason=why,keys=[],seconds=elapsed))
    assert (rc==0 or why) and op.exists(),(d['tag'],rc,d['log'].read_text()[-3000:])
    out=read(op);r=dict(tag=d['tag'],status=out['status'],keys=len(out['keys']),seconds=elapsed,input=pin(d['ip']),output=pin(op),log=pin(d['log']),peak_rss_bytes=d['peak'])
    event('CHILDREN1261',dict(event='reap',tag=d['tag'],pid=ch.pid,returncode=rc,reason=why,seconds=elapsed,peak_rss_bytes=d['peak']));rows.append(r);live.remove(d);print('DONE',d['tag'],out['status'],round(elapsed,3),flush=True);dump('RUNNING1261',dict(rows=rows,remaining=len(pending)+len(live)))
   if live:time.sleep(.25)
 finally:
  for d in live:
   ch=d['child']
   if ch.poll() is None:ch.kill()
   ch.wait();d['fd'].close()
 return {r['tag']:r for r in rows}

def score(p,a,r):
 op=ROOT/r['output']['path'];out=read(op);probs=np.load(str(op)+'.marginals.npy');acc=accuracy(probs,a,queried(p,a));rd=read(str(op)+'.round.json');selected={x['letter']:x['pool'] for x in rd['letters']};support_correct=sum(len(set(selected[j])&{i for i,v in enumerate(a['T'][j]) if i!=v}) for j in selected)
 for key in out['keys']:model.verify(p,key)
 return dict(**r,certified=bool(out['keys']),accuracy=acc,support_selected=support_correct,support_total=sum(sum(i!=v for i,v in enumerate(a['T'][j])) for j in selected),round_stage=out.get('rounding',{}).get('stage'),best_loss=(out.get('soft') or {}).get('best_surrogate_loss'),soft_iterations=(out.get('soft') or {}).get('iterations'),soft_seconds=(out.get('soft') or {}).get('seconds'))

def main():
 clock('stage1_begin');inputs=[];answers=[];pins=[]
 for i,lang in enumerate(('EN','FI')):
  tag=f'width6_plant{i}_{lang}';p=read(ROOT/f'generated/wd1259/inputs/{tag}.json');a=read(ROOT/f'generated/wd1259/answers/{tag}.json');inputs.append(p);answers.append(a);pins.append(dict(input=pin(ROOT/f'generated/wd1259/inputs/{tag}.json'),answer=pin(ROOT/f'generated/wd1259/answers/{tag}.json')))
 cases=[]
 for variant in ('supports','tables','restart0','restart1','restart2','restart3'):
  for i,(p,a) in enumerate(zip(inputs,answers)):
   pp=dict(p,method='baseline',cap=600,soft_seed=1254)
   if variant=='supports':pp['oracle_supports']={str(j):[r for r,v in enumerate(row) if r!=v] for j,row in enumerate(a['T']) if j}
   elif variant=='tables':pp['oracle_tables']=a['T']
   else:pp['soft_seed']=1254+1000*int(variant[-1])
   cases.append((f'diag_{variant}_{i}',pp))
 dump('DIAGNOSTIC_FREEZE1261',dict(utc=utc(),before_calls=True,inputs=pins,variants=['true support mask only, values fitted','true onehot tables only to converter','unassisted seeds1254,2254,3254,4254'],soft_seconds=120,soft_iterations=240,per_call_cap=600,workers=2,baseline_commit='7890246f2',code=[pin(ROOT/f'scripts/wf1261_{v}.py')for v in ('baseline','solver','diagnose')]))
 rows=batch(cases);dump('SEAL_DIAGNOSTIC1261',dict(utc=utc(),already_graded=True,rows=list(rows.values())))
 scores=[]
 for tag,pp in cases:
  i=int(tag[-1]);scores.append(score(inputs[i],answers[i],rows[tag]))
 dump('DIAGNOSIS1261',dict(utc=utc(),rows=scores,seconds=clock('stage1_complete'),interpretation='See written diagnosis before Stage2; oracle cases are component ablations, never recovery credit.'))
 checkpoint('Stage1 supplied-support table and restart diagnosis sealed and graded')
if __name__=='__main__':main()
