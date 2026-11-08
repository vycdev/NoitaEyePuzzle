"""Owned timed native R calls, output seal precedes answer access."""
from m105_1200_common import *
from m105_1200_supervisor import run
ENGINE=G/'m105_1200_solver'
def build():
 for src,target in [('m105_1200_solver.cpp','m105_1200_solver'),('m105_1200_selftest.cpp','m105_1200_selftest')]:
  with (G/f'logs/build_{target}.log').open('w')as f:m=run(['/usr/bin/clang++','-O3','-std=c++17','-pthread',str(ROOT/'scripts'/src),'-o',str(G/target)],120,R/f'RESOURCE_build_{target}.json',stdout=f)
  assert m['reason']=='EXIT',m
def serialize(spec,seconds):
 cfg=spec['config'];key=spec.get('supplied');tau=spec.get('tau')
 def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
 def rows(v):return str(len(v))+'\n'+''.join(vec(r)for r in v)
 s=f'{seconds} 0 {cfg["r"]}\n'+' '.join(map(str,cfg['groups']+cfg['steps']+[cfg['reset_interval'],int(cfg['reset49'])]))+'\n'
 s+=''.join(vec(cfg[n])for n in ['periods','ranks','multipliers','powers','shifts'])+''.join(vec(r)for r in cfg['body_offsets'])+rows(spec['ct'])+rows(spec.get('crib',[]))+vec(spec.get('sigma',[]))+str(int(key is not None))+'\n'
 if key:s+=' '.join(map(str,[key['period'],key['rank'],key['multiplier'],key['power'],key['shift'],*key['offsets']]))+'\n'
 s+=str(int(tau is not None))+'\n'
 if tau is not None:s+=' '.join(map(str,tau))+'\n'
 return s
def call(spec,cap,tag,heartbeat=None):
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+25,'Task time limit: a full frozen call cannot fit'
 op=G/f'outputs/{tag}.json';ip=G/f'inputs/{tag}.json';np=G/f'tmp/{tag}.txt';rp=G/f'logs/{tag}.resource.json';seal=G/f'outputs/{tag}.seal.json'
 if seal.exists():
  s=read(seal);assert s['input_digest']==hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()
  assert not s['output']or pin(ROOT/s['output']['path'])==s['output'];return read(op)if s['output']else dict(status='CAPPED',external_reason=s['resource']['reason'])
 # A complete native output from an interrupted controller is reusable. The
 # immutable input is checked before adoption; a truncated output is retained.
 if op.exists():
  assert read(ip)==spec
  try:
   o=read(op);assert o['status']in('SAT','UNSAT','CAPPED');adopt=True
  except (ValueError,KeyError,AssertionError):op.rename(op.with_suffix('.interrupted.json'));adopt=False
 else:adopt=False
 write(ip,spec);np.write_text(serialize(spec,cap))
 if not adopt:
  with (G/f'logs/{tag}.log').open('w')as f:m=run([str(ENGINE),str(np),str(op)],cap+5,rp,stdout=f,heartbeat=heartbeat)
  if m['reason']=='INTERRUPTED':raise InterruptedError(tag)
  o=read(op)if op.exists()and m['reason']=='EXIT'else dict(status='CAPPED',external_reason=m['reason'])
 else:m=dict(reason='ADOPTED',seconds=o.get('seconds'),reaped_by_previous_supervisor=True)
 s=dict(utc=utc(),input_digest=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest(),input=pin(ip),output=pin(op)if op.exists()else None,resource=m,sealed_before_answers=True,adopted=adopt)
 write(seal,s);return o
if __name__=='__main__':build()
