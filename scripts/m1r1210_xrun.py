"""I/O and controls for the independent inverse-glyph puzzle engine."""
from m1r1210_verify import *
from m1r1210_supervisor import run
ENGINE=G/'m1r1210_x'
def config():return read(ROOT/'results/rgate_1199_20261108/DECODER_FREEZE1199.json')['model']
def serialize(cfg,ct,cap,base=0,rtl=False,enumerate=False,alphabet=None,sigma=None,tau=None):
 assert base in (0,1,2),'X supports PROUHET13,BEATTY17,STERN17 only'
 assert cfg.get('base_name','PROUHET13')==('PROUHET13','BEATTY17','STERN17')[base],'Base adapter mismatch'
 def v(a):return str(len(a))+' '+' '.join(map(str,a))+'\n'
 return f'{cap} {base} {int(rtl)} {int(enumerate)} 1000\n'+''.join(v(cfg[k])for k in ['periods','ranks','multipliers','powers','shifts'])+''.join(v(o)for o in cfg['body_offsets'])+''.join(v(rr)for rr in ct)+v(list(range(27))if alphabet is None else alphabet)+v(sigma or [])+v(tau or [])+v([])
def call(cfg,ct,cap,tag,**kw):
 assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+25,'NOT_RUN_TIME'
 op=G/f'outputs/{tag}.json';ip=G/f'inputs/{tag}.txt';rp=G/f'logs/{tag}.resource.json';sp=R/f'SEAL_{tag}.json'
 assert not op.exists(),'No unregistered repeat calls'
 ip.write_text(serialize(cfg,ct,cap,**kw))
 with(G/f'logs/{tag}.log').open('w')as f:m=run([str(ENGINE),str(ip),str(op)],cap+2,rp,stdout=f)
 dump('SEAL_'+tag,dict(utc=utc(),input=pin(ip),output=pin(op)if op.exists()else None,resource=pin(rp),sealed_before_answers=True))
 o=read(op)if op.exists()and m['reason']=='EXIT'else dict(status='CAPPED',seconds=m['seconds'],external_reason=m['reason'])
 if o['status']=='UNSAT':
  expected=math.prod(len(cfg[n])for n in ['periods','ranks','multipliers','powers','shifts'])
  assert o['complete']and o['outer_entered']==expected,('INCOMPLETE_NEGATIVE',o.get('outer_entered'),expected)
 if o['status']=='SAT':
  for s in o['solutions']:verify(s,cfg,ct,kw.get('rtl',False))
 return o|dict(resource=m,output_pin=pin(op)if op.exists()else None)
def fixed(cfg,k):
 c=json.loads(json.dumps(cfg))
 for x,y in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:c[y]=[k[x]]
 c['body_offsets']=[[o]for o in k['offsets']];return c
def draw(seed,cfg):
 r=random.Random(seed);k={x:r.choice(cfg[y])for x,y in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]};k['offsets']=[r.choice(o)for o in cfg['body_offsets']];k['tau']=[r.randrange(3)for _ in range(27)];s=r.sample(range(83),83);return k,s
def main():
 clock('stage2_build');assert disk('stage2_build')
 dump('PROVENANCE1210',dict(utc=utc(),formulation='Global inverse shared glyph rank variables R[g] in0..82, AllDifferent; local source letters A[i], outgoing phase states Z[i]=tau[A[i]], body offset variables; extensional AC fixed point and global minimum-domain branching. Outer menu exhausted literally.',source_basis=['RGATE note model/framing','HOSTVAR note model','DECODER_FREEZE1199 mathematical model','literal rank/chart definitions in rg1199_model.py and m105_1200_models.py'],no_1186_1196_1199_1201_solver_source_read_or_imported=True,engine_source=pin(ROOT/'scripts/m1r1210_x.cpp'),independent_of_DFS_and_CP_SAT=True,Eye_bytes_opened=0))
 with(G/'logs/build_x.log').open('w')as f:m=run(['/usr/bin/clang++','-O3','-std=c++17',str(ROOT/'scripts/m1r1210_x.cpp'),'-o',str(ENGINE)],120,G/'logs/build_x.resource.json',stdout=f)
 assert m['reason']=='EXIT',(m,(G/'logs/build_x.log').read_text());dump('BUILD1210',dict(status='PASS',source=pin(ROOT/'scripts/m1r1210_x.cpp'),binary=pin(ENGINE),resource=m))
 print('X built',flush=True)
if __name__=='__main__':main()
