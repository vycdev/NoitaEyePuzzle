"""Timed foreground-owned puzzle children; corrected wait4-only supervisor."""
from m6e1202_common import *
def child(command,cap,tag,native=False,memory=6*1024**3):
 clock('child_before',tag=tag,cap=cap)
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+15
 rp=G/f'logs/{tag}.monitor.json';lp=G/f'logs/{tag}.log';assert not rp.exists(),tag
 with lp.open('w')as f:
  p=subprocess.run([PY,str(ROOT/'scripts/m6e1202_limit.py'),'--mode','libproc','--cap',str(cap),'--memory',str(memory),'--receipt',str(rp),*(['--native']if native else[]),'--',*map(str,command)],stdout=f,stderr=subprocess.STDOUT)
 m=read(rp);m.update(tag=tag,supervisor_exit=p.returncode,log=pin(lp))
 with (R/'CHILDREN1202.jsonl').open('a')as f:f.write(json.dumps(m)+'\n')
 assert m['reason']!='MONITOR_FAULT',m
 return m

def call(spec,cap,tag):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists(),tag
 write(ip,spec|dict(seconds=max(.01,cap-5)));m=child(['scripts/m6e1202_driver.py',ip,op],cap,tag)
 seal=dict(input=pin(ip),output=pin(op)if op.exists()else None,monitor=m,outputs_sealed_before_grading=True)
 write(R/f'SEAL_{tag}.json',seal)
 o=read(op)if op.exists()and m['reason']=='EXIT'else dict(status='CAPPED',external_reason=m['reason'])
 o.setdefault('seconds',m['seconds']);return o|dict(output=seal['output'],monitor=pin(G/f'logs/{tag}.monitor.json'))

def batch(jobs):
 from concurrent.futures import ThreadPoolExecutor
 with ThreadPoolExecutor(max_workers=worker_allowance('wave'))as pool:return list(pool.map(lambda x:call(*x),jobs))
