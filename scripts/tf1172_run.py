"""Serial, durable, own-child-supervised puzzle calls."""
from tf1172_common import *
def call(spec,tag,cap=None):
 cap=cap or spec.get('seconds',600);ip=G/'inputs'/f'{tag}.json';op=G/'outputs'/f'{tag}.json';rp=G/'logs'/f'{tag}.monitor.json';lp=G/'logs'/f'{tag}.log'
 if op.exists() and rp.exists():return read(op)
 clock('child_call_before',tag=tag,cap=cap)
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+10,'TIME_LIMIT_BEFORE_REACHABLE_CHILD_CAP'
 write(ip,spec)
 cmd=[PY,'-B',str(ROOT/'scripts/tf1172_limit.py'),'--cap',str(cap),'--memory',str(6*1024**3),'--mode','libproc','--receipt',str(rp),'--',str(ROOT/'scripts/tf1172_named.py'),str(ip),str(op)]
 with lp.open('w')as f:z=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
 monitor=read(rp)
 with (R/'CHILDREN1172.jsonl').open('a')as f:f.write(canon(dict(tag=tag,monitor=monitor,log=pin(lp)))+'\n')
 if op.exists():out=read(op)
 elif monitor['reason']in ('TIME','MEMORY'):out=dict(status='CAPPED',reason=monitor['reason'])
 else:raise RuntimeError(f'Child error {tag}: {monitor}; see {lp}')
 out['monitor']=pin(rp);write(op,out);return out

def control(spec,tag,cap=600,raised=900):
 out=call(spec|dict(seconds=cap-10 if cap>=300 else cap),tag,cap)
 primary_status=out['status'];effective=G/'outputs'/f'{tag}.json'
 if out['status']=='CAPPED':
  out=call(spec|dict(seconds=raised-10 if raised>=300 else raised),tag+'_raised',raised);effective=G/'outputs'/f'{tag}_raised.json'
 return out|dict(effective_output=pin(effective),primary_status=primary_status,primary_output=pin(G/'outputs'/f'{tag}.json'))
