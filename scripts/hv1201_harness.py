from hv1201_common import *
def child(command,cap,tag,native=False,memory=6*1024**3):
 clock('child_before',tag=tag,cap=cap);assert remaining()>cap+10
 rp=G/f'logs/{tag}.monitor.json';lp=G/f'logs/{tag}.log';assert not rp.exists(),tag
 with lp.open('w')as f:subprocess.run([PY,str(ROOT/'scripts/hv1201_limit.py'),'--mode','libproc','--cap',str(cap),'--memory',str(memory),'--receipt',str(rp),*(['--native']if native else[]),'--',*map(str,command)],stdout=f,stderr=subprocess.STDOUT)
 m=read(rp);m.update(tag=tag,log=pin(lp))
 with(R/'CHILDREN1201.jsonl').open('a')as f:f.write(json.dumps(m)+'\n')
 assert m['reason']!='MONITOR_FAULT',m
 return m
def call(spec,cap,tag,engine='independent'):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists(),tag;write(ip,spec|dict(seconds=max(.01,cap-5)))
 m=child([f'scripts/hv1201_{engine}.py',ip,op],cap,tag)
 seal=dict(input=pin(ip),output=pin(op)if op.exists()else None,monitor=m,outputs_sealed_before_grading=True);write(R/f'SEAL_{tag}.json',seal)
 o=read(op)if op.exists()and m['reason']=='EXIT'else dict(status='CAPPED',external_reason=m['reason']);
 if engine=='driver'and o['status']=='SAT':
  o['tau']=o['tau'][:spec['config']['alphabet']]
  if spec['config']['reverse']:o['plaintext']=[r[::-1]for r in o['plaintext']]
 o.setdefault('seconds',m['seconds']);return o|dict(output=seal['output'],monitor=pin(G/f'logs/{tag}.monitor.json'))
def batch(jobs):
 from concurrent.futures import ThreadPoolExecutor
 with ThreadPoolExecutor(max_workers=2)as pool:return list(pool.map(lambda x:call(*x),jobs))
