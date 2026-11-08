"""One controller, at most two timed/reaped single-thread puzzle children."""
from pfx1209_common import *
import signal
def serialize(spec,seconds):
 cfg=spec['config'];key=spec.get('supplied');tau=spec.get('tau',cfg.get('tau_fixed'))
 def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
 def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
 s=f'{seconds} {spec.get("frontier",0)}\n'+modeltext(cfg)
 s+=''.join(vec(cfg[n])for n in ['periods','ranks','multipliers','powers','shifts'])+''.join(vec(r)for r in cfg['body_offsets'])+rows(spec['ct'])+rows(spec.get('crib',[]))+vec(spec.get('sigma',[]))+str(int(key is not None))+'\n'
 if key:s+=' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],*key['offsets']]))+'\n'
 s+=str(int(tau is not None))+'\n'
 if tau is not None:s+=vec(tau)
 return s
def modeltext(cfg):
 def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
 def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
 return ' '.join(map(str,[cfg['S'],cfg['contexts'],cfg['r'],cfg['initial'],int(cfg['copy_start_reset'])]))+'\n'+vec(cfg['steps'])+vec(cfg['reset'])+vec(cfg['context'])+vec(cfg['resets'])+rows(cfg['trans_early'])+rows(cfg['trans_late'])
def wave(jobs,label):
 """jobs=(tag,command,cap); direct Popen children only; no helper threads."""
 clock(label);limit=worker_policy(label);pending=list(jobs);active={};done={};lastbeat=time.monotonic()
 try:
  while pending or active:
   while pending and len(active)<limit:
    tag,command,cap=pending.pop(0);disk('before_'+tag)
    assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+90,'TASK_TIME_LIMIT'
    log=(G/f'logs/{tag}.log').open('w');p=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=os.environ.copy());active[p.pid]=(tag,p,cap,time.monotonic(),log,command)
   for pid,(tag,p,cap,start,log,command)in list(active.items()):
    rc=p.poll();elapsed=time.monotonic()-start;reason='EXIT'
    if rc is None and elapsed>cap:
     p.kill();rc=p.wait();reason='TIME'
    if rc is not None:
     p.wait();log.close();m=dict(tag=tag,seconds=elapsed,cap=cap,returncode=rc,reason=reason if rc==0 or reason=='TIME'else'CHILD_ERROR',reaped=True,command=command);write(G/f'logs/{tag}.resource.json',m);event('CHILDREN1209',m);done[tag]=m;del active[pid]
   if time.monotonic()-lastbeat>=30:
    disk('heartbeat_'+label);write(R/'PROGRESS1209.json',dict(utc=utc(),wave=label,active=[dict(tag=x[0],seconds=time.monotonic()-x[3])for x in active.values()],pending=len(pending)));print(label,[(x[0],round(time.monotonic()-x[3]))for x in active.values()],flush=True);lastbeat=time.monotonic()
   if pending or active:time.sleep(.25)
 except BaseException:
  for tag,p,cap,start,log,command in active.values():
   if p.poll()is None:p.kill()
   p.wait();log.close()
  raise
 return done
def build(names):
 jobs=[]
 for n in names:jobs.append(('build_'+n,['/usr/bin/clang++','-O3','-std=c++17',str(ROOT/'scripts'/('pfx1209_'+n+'.cpp')),'-o',str(G/('pfx1209_'+n))],120))
 out=wave(jobs,'build');assert all(m['returncode']==0 for m in out.values()),out
def calls(entries,label,engine='solver'):
 jobs=[]
 for tag,spec,cap in entries:
  assert not(R/f'SEAL_{tag}.json').exists(),tag
  write(G/f'inputs/{tag}.json',spec);(G/f'tmp/{tag}.txt').write_text(serialize(spec,cap))
  jobs.append((tag,[str(G/('pfx1209_'+engine)),str(G/f'tmp/{tag}.txt'),str(G/f'outputs/{tag}.json')],cap+5))
 resources=wave(jobs,label);outs=[]
 for tag,spec,cap in entries:
  p=G/f'outputs/{tag}.json';m=resources[tag];o=read(p)if p.exists()and m['returncode']==0 else dict(status='CAPPED'if m['reason']=='TIME'else'CHILD_ERROR',seconds=m['seconds']);write(R/f'SEAL_{tag}.json',dict(utc=utc(),input=pin(G/f'inputs/{tag}.json'),output=pin(p)if p.exists()else None,cap=cap,resource=m,sealed_before_grading=True));outs.append(o);(G/f'tmp/{tag}.txt').unlink()
 return outs
if __name__=='__main__':build(sys.argv[1:])
