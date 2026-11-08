"""Timed, memory-monitored foreground children for this puzzle experiment."""
from fd1194_common import *

def child(command,cap,tag,native=False):
 clock('child_before',tag=tag,cap=cap)
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+15
 rp=G/f'logs/{tag}.monitor.json';lp=G/f'logs/{tag}.log';assert not rp.exists(),tag
 with lp.open('w')as f:
  p=subprocess.run([PY,str(ROOT/'scripts/fd1194_limit_v2.py'),'--mode','libproc','--cap',str(cap),'--memory',str(6*1024**3),'--receipt',str(rp),*(['--native']if native else[]),'--',*map(str,command)],stdout=f,stderr=subprocess.STDOUT)
 m=read(rp);m.update(tag=tag,supervisor_exit=p.returncode,log=pin(lp))
 with (R/'CHILDREN1194.jsonl').open('a')as f:f.write(json.dumps(m)+'\n')
 assert m['reason']!='MONITOR_FAULT',m
 return m

if __name__=='__main__':
 native=sys.argv[3]=='--native';m=child(sys.argv[4:]if native else sys.argv[3:],float(sys.argv[1]),sys.argv[2],native);print(m['reason']);sys.exit(m['reason']!='EXIT')
