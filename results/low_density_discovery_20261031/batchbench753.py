print('CHILD_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
import signal
faulthandler.cancel_dump_traceback_later()
faulthandler.register(signal.SIGALRM,all_threads=True)
signal.setitimer(signal.ITIMER_REAL,45,45)
import importlib,json,sys,time
from runtime749 import *
def main():
 spec=read(sys.argv[1]);method=spec['method'];whole=time.monotonic();worker=importlib.import_module('cubebenchchild753' if method=='M4' else 'benchchild753');rows=[]
 for b in spec['rows']:
  remaining=spec['cap']-(time.monotonic()-whole)
  if remaining<121:break
  before=calibration();stem=f'completion_{method}_{b["tag"]}';started=time.monotonic();cpu=time.process_time();save('generated/bench_batch.active.json',dict(method=method,tag=b['tag'],started=started,stem=stem))
  sys.argv=[worker.__file__,str(b['tag']),stem,'119.5','bench',method];worker.BOOT_W=started;worker.BOOT_C=cpu
  try:worker.main()
  except Exception as e:
   rows.append(dict(tag=b['tag'],status='BENCH_ERROR',error=repr(e)));save('generated/bench_batch.summary.json',rows);break
  save('generated/bench_batch.active.json',dict(method=method,tag=b['tag'],started=None,stem=stem))
  name=f'generated/solver/{stem}.output.json';out=read(name);first=out['classes'][0] if out['classes'] else None
  row=dict(tag=b['tag'],method=method,stem=stem,status='COMPLETE' if out['complete'] else 'UNKNOWN',complete=out['complete'],classes=len(out['classes']),wall=time.monotonic()-started,cpu=time.process_time()-cpu,first_class=first['found_seconds'] if first else None,first_class_cpu=first['found_cpu'] if first else None,first_conflicts=first.get('found_conflicts') if first else None,conflicts=out.get('stats',{}).get('conflicts'),output=name,output_sha256=digest(ROOT/name),batch=True,calibration_before=before)
  row['calibration_after']=calibration()
  save(f'generated/solver/{stem}.seal.json',dict(sealed=True,output=name,sha256=row['output_sha256']));rows.append(row);save('generated/bench_batch.summary.json',rows)
  if not out['complete'] or out.get('bench_witness_unsat'):break
 save('generated/bench_batch.summary.json',rows)
if __name__=='__main__':main()
