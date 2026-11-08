"""Only owned direct children; libproc resource supervision."""
from jf1190_common import *

def child(command,cap,tag,native=False):
 clock('child_before',tag=tag,cap=cap)
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+15
 rp=G/f'logs/{tag}.monitor.json';lp=G/f'logs/{tag}.log';assert not rp.exists(),tag
 with lp.open('w')as f:
  p=subprocess.run([PY,str(ROOT/'scripts/jf1190_limit.py'),'--mode','libproc','--cap',str(cap),'--memory',str(6*1024**3),'--receipt',str(rp),*(['--native']if native else[]),'--',*map(str,command)],stdout=f,stderr=subprocess.STDOUT)
 m=read(rp);m.update(tag=tag,supervisor_exit=p.returncode,log=pin(lp))
 with (R/'CHILDREN1190.jsonl').open('a')as f:f.write(json.dumps(m)+'\n')
 return m
if __name__=='__main__':
 native=sys.argv[3]=='--native';m=child(sys.argv[4:]if native else sys.argv[3:],float(sys.argv[1]),sys.argv[2],native);print(m['reason']);sys.exit(m['reason']!='EXIT')

def call(spec,cap,tag):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists();write(ip,spec|dict(seconds=cap));m=child(['scripts/jf1190_driver.py',ip,op],cap+5,tag)
 write(R/f'SEAL_{tag}.json',dict(input=pin(ip),output=pin(op)if op.exists()else None,monitor=m,outputs_sealed_before_grading=True))
 return (read(op)if op.exists()and m['reason']=='EXIT'else dict(status='CAPPED',external_reason=m['reason']))|dict(output=pin(op)if op.exists()else None,monitor=pin(G/f'logs/{tag}.monitor.json'))
