from hv1201_harness import *
def main():
 clock('supervisor_standins');rows=[]
 for mode,cap,memory,expected in [('early',3,6*1024**3,'EXIT'),('time',.5,6*1024**3,'TIME'),('memory',3,32*1024**2,'MEMORY')]:
  m=child(['scripts/hv1201_supertest.py',mode],cap,'supervisor_'+mode,memory=memory);assert m['reason']==expected and m['reaped'];rows.append(m)
 rp=G/'logs/esrch.monitor.json';lp=G/'logs/esrch.log'
 with lp.open('w')as f:subprocess.run([PY,'scripts/hv1201_limit.py','--mode','libproc','--race-esrch','--cap','3','--memory',str(6*1024**3),'--receipt',str(rp),'--','scripts/hv1201_supertest.py','early'],stdout=f,stderr=subprocess.STDOUT)
 m=read(rp);assert m['reason']=='EXIT'and m['reaped']and not m['max_consecutive_faults'];m.update(tag='esrch_standin',log=pin(lp));rows.append(m)
 with(R/'CHILDREN1201.jsonl').open('a')as f:f.write(json.dumps(m)+'\n')
 write(R/'SUPERVISOR_SELFTEST1201.json',dict(status='PASS',rows=rows,ESRCH_is_exit_not_monitor_fault=True))
if __name__=='__main__':main()
