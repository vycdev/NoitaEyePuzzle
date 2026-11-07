"""Serial owned puzzle calls, each direct child limited by libproc and wait4."""
from tc1177_common import *
def child(script,args,tag,cap=300,memory=6*1024**3,native=False):
 clock('child_before',tag=tag,cap=cap)
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+15
 rp=G/f'logs/{tag}.monitor.json';lp=G/f'logs/{tag}.log'
 cmd=[PY,'-B',str(ROOT/'scripts/tc1177_limit.py'),'--cap',str(cap),'--memory',str(memory),'--mode','libproc','--receipt',str(rp)]+(['--native']if native else [])+['--',str(script),*map(str,args)]
 with lp.open('w')as f:subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 m=read(rp)
 with(R/'CHILDREN1177.jsonl').open('a')as f:f.write(canon(dict(tag=tag,monitor=m,log=pin(lp)))+'\n')
 return m
def call(spec,tag,cap=600,engine='named'):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json'
 if op.exists():return read(op)
 write(ip,spec);m=child(ROOT/f'scripts/tc1177_{engine}.py',[ip,op],tag,cap)
 if op.exists():z=read(op)
 elif m['reason']in ('TIME','MEMORY'):z=dict(status='CAPPED',reason=m['reason'])
 else:raise RuntimeError(f'Child error {tag}: {m}; see generated/tc1177/logs')
 z['monitor']=pin(G/f'logs/{tag}.monitor.json');write(op,z);return z
