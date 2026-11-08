"""One-worker supervised exact puzzle calls; durable seal precedes grading."""
from m106_1204_common import *
from m106_1204_supervisor import run
ENGINE=G/'m106_1204_solver'
def modeltext(cfg):
 def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
 def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
 return ' '.join(map(str,[cfg['S'],cfg['contexts'],cfg['r'],cfg['initial'],int(cfg['copy_start_reset'])]))+'\n'+vec(cfg['steps'])+vec(cfg['reset'])+vec(cfg['context'])+vec(cfg['resets'])+rows(cfg['trans_early'])+rows(cfg['trans_late'])
def build():
 worker_policy('build_exact_engine')
 for target in ['m106_1204_solver','m106_1204_selftest']:
  with (G/f'logs/build_{target}.log').open('w')as f:m=run(['/usr/bin/clang++','-O3','-std=c++17',str(ROOT/'scripts'/(target+'.cpp')),'-o',str(G/target)],120,R/f'RESOURCE_build_{target}.json',stdout=f)
  assert m['reason']=='EXIT',(m,(G/f'logs/build_{target}.log').read_text()[-3000:])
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

def call(spec,cap,tag):
 clock('solver_before_'+tag);worker_policy(tag)
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+120,'Full frozen call cannot fit task deadline and closeout'
 op=G/f'outputs/{tag}.json';ip=G/f'inputs/{tag}.json';np=G/f'tmp/{tag}.txt';rp=G/f'logs/{tag}.resource.json';seal=R/f'SEAL_{tag}.json'
 digest=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()
 if seal.exists():
  s=read(seal);assert s['input_digest']==digest and s['cap']==cap;assert s['output']is None or pin(ROOT/s['output']['path'])==s['output'];return read(op)if s['output']else dict(status='CAPPED',seconds=s['resource']['seconds'],external_reason=s['resource']['reason'])
 assert not op.exists(),'No unsealed output overwrite'
 write(ip,spec);np.write_text(serialize(spec,cap))
 def heartbeat():write(R/'PROGRESS1204.json',dict(utc=utc(),active=tag,cap=cap,input=pin(ip),Eye_bytes_read=(R/'EYE_ACCESS1204.json').exists()))
 with (G/f'logs/{tag}.log').open('w')as f:m=run([str(ENGINE),str(np),str(op)],cap+5,rp,stdout=f,heartbeat=heartbeat)
 assert m['reason']!='MONITOR_FAULT',m
 o=read(op)if op.exists()and m['reason']=='EXIT'else dict(status='CAPPED',seconds=m['seconds'],external_reason=m['reason'])
 write(seal,dict(utc=utc(),input_digest=digest,input=pin(ip),output=pin(op)if op.exists()else None,resource=m,cap=cap,sealed_before_answers=True));return o
if __name__=='__main__':build()
