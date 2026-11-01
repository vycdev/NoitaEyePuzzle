"""Serial owned-child supervisor and literal multidimensional reserve gate."""
import sys,subprocess,resource,datetime,signal,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from support import *
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'
FULL=dict(constructions=11000,labels=850000,transitions=100000,pairs=10000,graphs=10000,certificates=100000,parser=250000,bytes=4000000)
ORACLE=dict(constructions=5900,labels=100000,transitions=50000,pairs=2000,graphs=4000,certificates=40000,parser=40000,bytes=100000)
CONTROL=dict(constructions=2500,labels=500000,transitions=30000,pairs=3000,graphs=6000,certificates=50000,parser=100000,bytes=3000000)
PREP=dict(constructions=300,labels=100000,transitions=10000,pairs=1000,graphs=3000,certificates=0,parser=30000,bytes=100000)
DELIVERY=dict(constructions=0,labels=300000,transitions=0,pairs=0,graphs=0,certificates=0,parser=1000000,bytes=30000000)
MODES=['controls','oracle','cold_a','cold_b','mutant_second','mutant_inverse','main_a','main_b']
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def cpu_children():
 r=resource.getrusage(resource.RUSAGE_CHILDREN);return r.ru_utime+r.ru_stime

def state():
 p=D/'OWNED_CHILDREN.json'
 return json.loads(p.read_text()) if p.exists() else {'children':[dict(mode='prepare',utc_end='2026-11-01T20:07:41Z',returncode=0,collected=True,launch='absolute Python -I -S -B unchanged boot754; non-login pipe',conservative_cpu=1,tool_wall_seconds=0.055605)],'stalls':0,'relaunches':0}

def pending(s):return [x for x in MODES if not any(c['mode']==x and c.get('returncode')==0 for c in s['children'])]

def forecast(s):
 spent=Counter(PREP);used_cpu=120.0
 for c in s['children']:
  used_cpu+=c.get('cpu',c.get('conservative_cpu',0))
  spent.update(c.get('accounting',{}))
 todo=pending(s);remaining=Counter()
 for mode in todo:remaining.update(CONTROL if mode=='controls' else ORACLE if mode=='oracle' else FULL)
 # Both entire stream comparisons are paid independently, plus historical/delivery.
 remaining['bytes']+=8000000
 values={k:dict(spent=spent[k],remaining=remaining[k],delivery=DELIVERY[k],literal_total=spent[k]+2*remaining[k]+DELIVERY[k],cap=LIMITS[k]) for k in LIMITS}
 cpu=used_cpu+2*(10*len(todo)+4)+140
 ok=all(v['literal_total']<=v['cap'] for v in values.values()) and cpu<=600
 return dict(utc=utc(),pending=todo,dimensions=values,cpu=dict(spent=used_cpu,twice_remaining=2*(10*len(todo)+4),delivery=140,total=cpu,cap=600),eight_equivalent_constructions=8*FULL['constructions'],eight_equivalent_labels=8*FULL['labels'],pass_all_caps=ok)

def compare(which):
 left=D/'generated'/f'{which}_a';right=D/'generated'/f'{which}_b';receipt=[]
 for name in ('physical.jsonl','certificates.jsonl','decisions.jsonl','report.md','parsed.json','consumer.json'):
  a=(left/name).read_bytes();b=(right/name).read_bytes();pay('bytes',len(a)+len(b));receipt.append(dict(stream=name,equal=a==b,a_bytes=len(a),b_bytes=len(b),a_sha256=hashlib.sha256(a).hexdigest(),b_sha256=hashlib.sha256(b).hexdigest()))
 # Both independent complete seals must already exist. Never read A in B worker.
 assert (left/'SEAL.json').exists() and (right/'SEAL.json').exists()
 put(D/(which.upper()+'_COMPARISON.json'),dict(utc=utc(),streams=receipt,pass_all=all(x['equal'] for x in receipt),accounting=dict(M)))
 assert all(x['equal'] for x in receipt)

def run(mode):
 s=state();f=forecast(s);put(D/('PREFLIGHT_'+mode.upper()+'.json'),f);assert f['pass_all_caps']
 assert mode in pending(s)
 if mode=='main_a':
  for required in ('CONTROLS','ORACLE','COLD_A','COLD_B','MUTANT_SECOND','MUTANT_INVERSE'):assert json.loads((D/(required+'.json')).read_text())['status']=='PASS'
  assert json.loads((D/'COLD_COMPARISON.json').read_text())['pass_all']
  put(D/'MAIN_AUTHORIZATION.json',f)
 started=utc();before=cpu_children();dest=D/'generated'/(mode+'_stdout.log')
 command=[PY,'-I','-S','-B',str(BOOT),str(D/'worker.py'),mode]
 child=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 stalled=False
 try:out,err=child.communicate(timeout=60)
 except subprocess.TimeoutExpired:
  stalled=True;child.terminate()
  try:out,err=child.communicate(timeout=5)
  except subprocess.TimeoutExpired:child.kill();out,err=child.communicate()
 dest.write_bytes(out);dest.with_name(mode+'_stderr.log').write_bytes(err)
 cpu=cpu_children()-before;record=dict(mode=mode,utc_start=started,utc_end=utc(),pid=child.pid,returncode=child.returncode,collected=True,cpu=cpu,stalled=stalled,stdout_sha256=digest(dest),stderr_sha256=digest(dest.with_name(mode+'_stderr.log')))
 acc=D/'generated'/(mode+'_ACCOUNT.json')
 if acc.exists():record['accounting']=json.loads(acc.read_text())['accounting']
 s['children'].append(record);s['stalls']+=stalled;put(D/'OWNED_CHILDREN.json',s)
 print(js(record),flush=True)
 if child.returncode or stalled or cpu>10:raise RuntimeError('REQUIRED_WORKER_FAILURE:'+mode)
 bound=CONTROL if mode=='controls' else ORACLE if mode=='oracle' else FULL
 assert all(record['accounting'].get(k,0)<=v for k,v in bound.items()),('component-envelope',record)
 put(D/('CHECKPOINT_'+mode.upper()+'.json'),dict(utc=utc(),forecast=forecast(s),status='COMPLETE'))

def probe():
 s=state();command=[PY,'-I','-S','-B',str(BOOT),str(D/'owned_probe.py')];before=cpu_children();start=utc()
 child=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 # Blocking communicate with a short owned timeout, then terminate ONLY this handle.
 try:out,err=child.communicate(timeout=0.2);raise RuntimeError('probe returned before interruption')
 except subprocess.TimeoutExpired:child.terminate();out,err=child.communicate(timeout=5)
 rec=dict(mode='owned_interruption_probe',utc_start=start,utc_end=utc(),pid=child.pid,returncode=child.returncode,collected=True,cpu=cpu_children()-before,stdout=out.decode(),stderr=err.decode(),expected_interruption=True)
 s['children'].append(rec);put(D/'OWNED_CHILDREN.json',s);assert child.returncode==-signal.SIGTERM and b'ENTRY851 OWNED_PROBE' in out
 print(js(rec))

if __name__=='__main__':
 mode=sys.argv[1];mark('SUPERVISOR_'+mode)
 assert utc()<'2026-11-01T22:32:55'
 if mode=='probe':probe()
 elif mode=='preflight':
  f=forecast(state());put(D/'PRELAUNCH_RESERVE.json',f);assert f['pass_all_caps'];print(js(f))
 elif mode in ('compare_cold','compare_main'):compare(mode.split('_')[1])
 elif mode in MODES:run(mode)
 else:raise RuntimeError('mode')
