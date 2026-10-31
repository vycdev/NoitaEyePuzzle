print('CONTROLLER_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
import importlib.metadata,subprocess
from bench753 import *
from methods753 import BACKENDS

def aux(script,cap):
 # Single owned auxiliary child, same 90-second startup test and two retries.
 for attempt in range(3):
  log=ROOT/f'generated/{script}_attempt{attempt}.log';w=time.monotonic();c0=resource.getrusage(resource.RUSAGE_CHILDREN);stall=False;timeout=False
  with log.open('w') as f:
   proc=subprocess.Popen([PYTHON,'-B',str(ROOT/script)],stdout=f,stderr=subprocess.STDOUT)
   while proc.poll() is None:
    elapsed=time.monotonic()-w
    if elapsed>=90 and stall_state(elapsed,live_cpu(proc.pid)):stall=True;break
    if elapsed>=cap:timeout=True;break
    try:proc.wait(timeout=min(5,cap-elapsed))
    except subprocess.TimeoutExpired:pass
   if proc.poll() is None:
    proc.terminate()
    try:proc.wait(timeout=1)
    except subprocess.TimeoutExpired:proc.kill();proc.wait()
  c1=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=c1.ru_utime+c1.ru_stime-c0.ru_utime-c0.ru_stime
  if stall:
   text=log.read_text();trace=next((s.strip() for s in reversed(text.splitlines()) if 'File ' in s),'no marker' if 'ENTRY_753' not in text else 'no traceback')
   with (ROOT/'STARTUP_STALLS.jsonl').open('a') as f:f.write(json.dumps(dict(stem=script,attempt=attempt,status='STARTUP_STALL',wall=time.monotonic()-w,cpu=cpu,traceback_line=trace,log=str(log.relative_to(ROOT))))+'\n')
   continue
  return dict(script=script,status='DONE' if proc.returncode==0 else 'TIME_LIMIT' if timeout else 'ERROR',wall=time.monotonic()-w,cpu=cpu,log=str(log.relative_to(ROOT)),log_sha256=digest(log))
 return dict(script=script,status='NOT_RUN',blocker='Three STARTUP_STALL attempts')

def main():
 start=clock('stage3_before');deadline=set_stage_deadline(3900);setup();methods=[];admission={};save('METHOD_ADMISSION.json',admission)
 env=dict(python=sys.version,packages={n:importlib.metadata.version(n) for n in ['python-sat','ortools','numpy','scipy']});save('ENVIRONMENT.json',env)
 from pysat.solvers import Solver
 # M1 construction and exact catalogue audit, frozen backend order.
 m1end=min(deadline,time.monotonic()+1350)
 save('M1_BASE_CNF.json',run(749200100,'baseline_cnf_bytes',120,'build','M1_g4'))
 for bi,name in enumerate(BACKENDS+['cpsat']):
  clock('M1_'+name+'_before');method='M1_'+name;loaded=True
  try:
   if name!='cpsat':
    s=Solver(name=name);s.add_clause([1]);assert s.solve() and 1 in s.get_model();s.delete()
  except Exception as e:loaded=False;methods.append(dict(name=method,family='M1',bench='NOT_BUILT',reason=str(e)))
  if not loaded:continue
  remaining=max(0,m1end-time.monotonic());share=min(remaining,[420,120,240,120,240,120][bi]);result,rs=verify(method,min(m1end,time.monotonic()+max(60,share)))
  admission[method]='PASS' if result=='PASS' else result;save('METHOD_ADMISSION.json',admission)
  methods.append(dict(name=method,family='M1',bench=result,packets_checked=len(rs),bench_seconds=sum(r.get('wall',0) for r in rs)));save('METHODS.json',methods)
 clock('M1_checkpoint')
 # M5 comes second. The landscape is report-only and has no production outputs.
 from landscape753 import landscape
 label=landscape();m5=dict(name='M5',family='M5',bench='NOT_BUILT',landscape=label)
 if label=='GRADIENT':
  rs=[]
  for tag in [749200100,749200101]:
   now=clock('M5_bench_before');remaining=deadline-time.monotonic()-1700
   if remaining<5:break
   try:rs.append(run(tag,f'bench_M5_{tag}',min(240,remaining),'bench','M5'))
   except Exception as e:rs.append(dict(tag=tag,status='BENCH_ERROR',error=str(e)))
  m5.update(bench='PASS' if len(rs)==2 and all(r.get('first_class') is not None for r in rs) else 'FAIL_RETURN_CLASS',rows=rs)
 admission['M5']=m5['bench'];methods.append(m5);save('METHOD_ADMISSION.json',admission);save('METHODS.json',methods);clock('M5_checkpoint')
 # M2 necessary constraints; assertion controls and exact projection identity.
 remaining=deadline-time.monotonic();result,rs=verify('M2',min(deadline-1250,time.monotonic()+min(420,max(0,remaining-1600))))
 admission['M2']=result;methods.append(dict(name='M2',family='M2',bench=result,packets_checked=len(rs)));save('METHOD_ADMISSION.json',admission);save('METHODS.json',methods);clock('M2_checkpoint')
 # M3 explicit swaps and report-only hoisting, independently admitted.
 result,rs=verify('M3',min(deadline-1200,time.monotonic()+360));admission['M3']=result;methods.append(dict(name='M3',family='M3',bench=result,packets_checked=len(rs)));save('METHOD_ADMISSION.json',admission);save('METHODS.json',methods)
 # Count-only builds have an inclusive cap and preserve partial receipts on time cap.
 counts=aux('count753.py',min(180,max(1,deadline-time.monotonic()-1140)));save('M3_COUNT_RUN.json',counts)
 result,rs=verify('M3_hoist',min(deadline-1140,time.monotonic()+240));admission['M3_hoist']=result;save('METHOD_ADMISSION.json',admission);save('HOIST_BENCH.json',dict(status=result,packets_checked=len(rs),report_only=True))
 # Saved N13 uses scale4 exactly as749. Its optimized build does not solve.
 old=ROOT.parents[1]/'results/first_class_ladder_20261030/generated/solver/packet749300000.input.json';dest=ROOT/'generated/solver/packet749300000.input.json';shutil.copyfile(old,dest)
 try:r=run(749300000,'N13_hoist_build',min(90,max(1,deadline-time.monotonic()-1000)),'build','M3_hoist');save('N13_HOIST.json',r)
 except Exception as e:save('N13_HOIST.json',dict(status='ERROR',error=str(e)))
 clock('M3_checkpoint')
 # M4 dial type only; every cube uses input-independent full-domain values.
 from cubes753 import choose,controls
 choose();controls();result,rs=verify('M4',min(deadline-1020,time.monotonic()+240));admission['M4']=result;methods.append(dict(name='M4',family='M4',bench=result,packets_checked=len(rs)));save('METHOD_ADMISSION.json',admission);save('METHODS.json',methods)
 if result!='PASS':
  save('M4_FORECAST.json',dict(status='NOT_BUILT',blocker='M4 did not pass exact catalogue BENCH: '+result,forecast_only=True,sampled=None))
  clock('M4_checkpoint');save('STAGE3.json',dict(methods=methods,checkpoint=clock('stage3_checkpoint')));return
 remaining=deadline-time.monotonic()
 try:
  r=run(749200000,'M4_cube_sample',min(1015,max(1,remaining-2)),'sample','M4');out=read(r['output']);cubes=out.get('cubes',[])
  observed=[x['seconds'] for x in cubes];total=out.get('total_cubes');complete=sum(x['complete'] for x in cubes)
  # Distribution-free bounded-mean Hoeffding interval for uniformly sampled
  # cube ranks. Persistent learning means this is a conditional planning
  # interval, not an independent full-run runtime confidence interval.
  n=len(cubes);mean=statistics.mean(observed) if observed else None;rad=30*__import__('math').sqrt(__import__('math').log(40)/(2*n)) if n else None
  forecast=dict(sampled=n,required=32,complete=complete,total_cubes=total,per_cube_cap=30,total_seconds=mean*total if n else None,interval=[max(0,mean-rad)*total,min(30,mean+rad)*total] if n else [0,None],censored_cubes=n-complete,uncensored_total_interval=[max(0,mean-rad)*total,None if n>complete else min(30,mean+rad)*total] if n else [0,None],forecast_only=True,interpretation='Bounded 30s-truncated cube work; persistent learning and capped residual work prevent an exact uncensored full-run forecast. Interval is a conditional planning envelope, not a result.',sample=r,checkpoint=clock('M4_forecast_before_screen'))
  save('M4_FORECAST.json',forecast)
 except Exception as e:save('M4_FORECAST.json',dict(status='ERROR',error=str(e)))
 clock('M4_checkpoint');save('METHODS.json',methods);save('STAGE3.json',dict(methods=methods,checkpoint=clock('stage3_checkpoint')))
if __name__=='__main__':main()
