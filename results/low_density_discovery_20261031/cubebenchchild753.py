print('CHILD_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable()
faulthandler.dump_traceback_later(45,repeat=True)
import signal
faulthandler.cancel_dump_traceback_later()
faulthandler.register(signal.SIGALRM,all_threads=True)
signal.setitimer(signal.ITIMER_REAL,45,45)
import sys,time
BOOT_W=time.monotonic();BOOT_C=time.process_time()
from runtime749 import *
from adapter749 import install,module

def main():
 tag,stem,cap,mode,method,*extra=sys.argv[1:];tag=int(tag);cap=float(cap)
 if method!='baseline' and mode not in ['bench','build','sample']:
  from admission753 import admit
  admit(method,mode,read('METHOD_ADMISSION.json'))
 if method=="M5":
  from anneal753 import search
  search(tag,stem,cap,mode,BOOT_W,BOOT_C);return

 meter=Meter();classes=[];complete=False;calls=0;refinements=[];stop_reason='CAP';C=None;initial_cnf_sha256=None;bench_witness_unsat=None
 def snapshot(active=None):
  meter.tick();x=dict(tag=tag,method=method,classes=classes,complete=complete,seconds=time.monotonic()-BOOT_W,cpu=time.process_time()-BOOT_C,layers=meter.layers,active=active,calls=calls,refinements=refinements,bench_witness_unsat=bench_witness_unsat,initial_cnf_sha256=initial_cnf_sha256,cnf_sha256=C.solver.digest.hexdigest() if C and hasattr(C.solver,'digest') else None,stats=C.solver.accum_stats() if C else {},sat_variables=C.next if C else None,clauses=C.clauses if C else None,final_status='INFEASIBLE' if complete else 'UNKNOWN')
  save(f'generated/solver/{stem}.progress.json',x);return x
 with meter.layer('interpreter_imports'):
  c=install();sat=module('sat753_production',ROOT/'generated/code/sat555.py')
  import direct749;direct749.install(sat)
  if method!='baseline':
   from methods753 import configure
   configure(sat,method)
  from source_probability import probability
 packet=read(f'generated/solver/packet{tag}.input.json');norm,labels,h=sat.normalized(packet)
 snapshot('direct_model_construction')
 with meter.layer('direct_model_construction'):
  E=sat.Encoding(norm)
  for b,row in enumerate(norm['ciphertext']):
   for t in range(min(2*packet['params']['n']+1,len(row))):E.add_emission(b,t)
  M=E.model;a=packet['params']['a'];M.add(E.R[0]==norm['ciphertext'][0][0])
  last=next(i for i,v in enumerate(M.proto.variables) if v.name==f'max{len(E.flat)-1}');high=M.get_int_var_from_proto_index(last)
  for j in range(1,a-1):
   unused=M.new_bool_var(f'unused{j}');M.add(high<j).only_enforce_if(unused);M.add(high>=j).only_enforce_if(unused.Not());M.add(E.R[j]<E.R[j+1]).only_enforce_if(unused)
 C=sat.CNF(M)
 class Values:
  def __init__(self,truth):self.truth=truth
  def value(self,v):return C.value(self.truth,v)
 snapshot('cnf_translation')
 with meter.layer('cnf_translation'):C.sync()
 if hasattr(C.solver,'digest'):initial_cnf_sha256=C.solver.digest.hexdigest()
 assumptions=[]
 if extra:
  assert Path(extra[0]).resolve().is_relative_to(ROOT/"generated/cubes")

  spec=json.loads(Path(extra[0]).read_text())
  for name,value in spec.get('assign',[]):
   ix=next(i for i,v in enumerate(M.proto.variables) if v.name==name);assumptions.append(C.lit(ix,value))
 if mode=='build':
  out=snapshot();out['model_size']=E.size();out['stop_reason']='BUILD_ONLY';save(f'generated/solver/{stem}.output.json',out);C.solver.delete();return
 from cubes753 import plan
 cubes,total_cubes=plan(norm,mode=='sample');cube_index=0;cube_started=time.monotonic();cube_conflicts=C.solver.accum_stats().get('conflicts');cube_rows=[]
 def end_cube(exhausted):
  nonlocal cube_index,cube_started,cube_conflicts
  stats=C.solver.accum_stats();cube_rows.append(dict(rank=cubes[cube_index]['rank'],complete=exhausted,seconds=time.monotonic()-cube_started,conflicts=stats['conflicts']-cube_conflicts,classes=len(classes)))
  cube_index+=1;cube_started=time.monotonic();cube_conflicts=stats['conflicts']
  save(f'generated/solver/{stem}.cubes.json',dict(rows=cube_rows,total_cubes=total_cubes,sampled=mode=='sample'))
 # BENCH-ONLY witness feasibility followed by complement exhaustion.
 reference=read(f'generated/references/witness{tag}.json')
 for witness in reference['classes']:
  if time.monotonic()-BOOT_W>=cap:break
  kk=witness['key'];assert kk['deck']==list(range(packet['params']['n']))
  ss=[h[kk['S'][x]] for x in labels];rr=[h[x] for x in kk['read']];uu=[[h[u[x]] for x in labels] for u in kk['actions']]
  fixed={f'S{x}':v for x,v in enumerate(ss)};fixed.update({f'R{j}':v for j,v in enumerate(rr)})
  fixed.update({f'U{j}_{x}':v for j,row in enumerate(uu) for x,v in enumerate(row)})
  flat=witness['plaintext'];fixed.update({var.name:v for var,v in zip(E.flat,flat)})
  inv=[ss.index(x) for x in range(len(ss))];fixed.update({f'T{j}_{x}':inv[v] for j,row in enumerate(uu) for x,v in enumerate(row)})
  if method=='M2':
   assert all(sum(x!=y for x,y in zip(u,v))<=4*packet['params']['m'] for u in kk['actions'] for v in kk['actions'])
  names={v.name:i for i,v in enumerate(M.proto.variables)};pins=[C.lit(names[k],v) for k,v in fixed.items() if k in names];status=None
  while status is None and time.monotonic()-BOOT_W<cap:
   snapshot('bench_witness');C.solver.conf_budget(1000);status=C.solver.solve_limited(assumptions=pins);calls+=1
  if status is not True:
   if status is False:bench_witness_unsat=dict(plaintext=flat,key=kk)
   break
  values=Values(set(x for x in C.solver.get_model() if x>0));actual=tuple(values.value(v) for v in E.flat);assert actual==tuple(flat)
  key=E.witness(values);text=c.history().split(flat,packet['params']['lengths']);assert physical(key,text)==norm['ciphertext'];key=sat.unnormalize(key,labels,h);assert legal_key(key,packet['params']) and physical(key,text)==packet['ciphertext']
  likelihood=probability(packet['params'],text);assert likelihood>0 and str(likelihood)==str(Fraction(witness['source']))
  done=time.monotonic()-BOOT_W;classes.append(dict(plaintext=flat,key=key,source=str(likelihood),found_seconds=done,found_cpu=time.process_time()-BOOT_C,replay_done=done,found_conflicts=C.solver.accum_stats()['conflicts']))
  E.block_class(flat);C.sync();snapshot('bench_known_blocked')
 cube_started=time.monotonic();cube_conflicts=C.solver.accum_stats()['conflicts']
 try:
  while len(classes)>=len(reference['classes']) and time.monotonic()-BOOT_W<cap:
   root_ok,_=C.solver.propagate(assumptions=[])
   if not root_ok:
    if mode=='sample' and cube_index<cubes.count:end_cube(True);continue
    complete=True;stop_reason='GLOBAL_ROOT_UNSAT';break
   if cube_index>=cubes.count:
    complete=mode!='sample' and all(r['complete'] for r in cube_rows);stop_reason='CUBES_ENDED';break
   if time.monotonic()-cube_started>=30:end_cube(False);continue
   assumptions=[]
   for name,value in cubes[cube_index]['assign']:
    ix=next(i for i,v in enumerate(M.proto.variables) if v.name==name);assumptions.append(C.lit(ix,value))
   snapshot('solving');C.solver.conf_budget(1000)
   with meter.layer('solving'):status=C.solver.solve_limited(assumptions=assumptions)
   calls+=1
   if status is False:end_cube(True);continue
   if status is None:continue
   snapshot('replay')
   with meter.layer('replay'):
    values=Values(set(x for x in C.solver.get_model() if x>0));flat=tuple(values.value(x) for x in E.flat);assert flat==canon(flat)
    key=E.witness(values);text=c.history().split(flat,packet['params']['lengths']);observed=physical(key,text)
   if observed!=norm['ciphertext']:
    with meter.layer('direct_model_construction'):refinements.append(E.refine(text,observed))
    with meter.layer('cnf_translation'):C.sync()
    continue
   with meter.layer('replay'):
    key=sat.unnormalize(key,labels,h);assert legal_key(key,packet['params']) and physical(key,text)==packet['ciphertext']
    assert c.history().old.encode(key,text)==packet['ciphertext'];assert c.history().old.decode(key,packet['ciphertext'])==text
    likelihood=probability(packet['params'],text);assert likelihood>0
   replay_done=time.monotonic()-BOOT_W
   classes.append(dict(plaintext=flat,key=key,source=str(likelihood),found_seconds=time.monotonic()-BOOT_W,found_cpu=time.process_time()-BOOT_C,replay_done=replay_done,found_conflicts=C.solver.accum_stats()['conflicts']))
   snapshot('accepted')
   if mode=='first':stop_reason='FIRST_CLASS';break
   with meter.layer('class_blocks'):E.block_class(flat)
   with meter.layer('cnf_translation'):C.sync()
  out=snapshot();out['cubes']=cube_rows;out['total_cubes']=total_cubes;out.update(stop_reason=stop_reason,peak_memory_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  save(f'generated/solver/{stem}.output.json',out)
  print(json.dumps(dict(tag=tag,method=method,complete=complete,classes=len(classes),seconds=out['seconds'],cpu=out['cpu'],conflicts=out['stats'].get('conflicts'))),flush=True)
 finally:C.solver.delete()
if __name__=='__main__':main()
