"""One owned numerical child, libproc6GiB cap, sealed call receipts."""
from m104_1193_common import *
def child(command,cap,tag,native=False):
 clock('child_before',tag=tag,cap=cap)
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+20
 rp=G/f'logs/{tag}.monitor.json';lp=G/f'logs/{tag}.log';assert not rp.exists(),tag
 with lp.open('w')as f:
  p=subprocess.run([PY,str(ROOT/'scripts/m104_1193_limit.py'),'--mode','libproc','--cap',str(cap),'--memory',str(6*1024**3),'--receipt',str(rp),*(['--native']if native else[]),'--',*map(str,command)],stdout=f,stderr=subprocess.STDOUT)
 m=read(rp);m.update(tag=tag,supervisor_exit=p.returncode,log=pin(lp))
 with (R/'CHILDREN1193.jsonl').open('a')as f:f.write(json.dumps(m)+'\n')
 return m

def call(spec,cap,tag):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists();write(ip,spec|dict(seconds=cap));m=child(['scripts/m104_1193_driver.py',ip,op],cap+5,tag)
 write(R/f'SEAL_{tag}.json',dict(input=pin(ip),output=pin(op)if op.exists()else None,monitor=m,outputs_sealed_before_grading=True))
 o=read(op)if op.exists()and m['reason']=='EXIT'else dict(status='CAPPED',external_reason=m['reason']);return o|dict(output=pin(op)if op.exists()else None,monitor=pin(G/f'logs/{tag}.monitor.json'))
