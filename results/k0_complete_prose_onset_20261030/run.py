import sys,subprocess,time,hashlib,json,os,datetime
from pathlib import Path
O=Path(__file__).resolve().parent; stage,run=sys.argv[1:];D=O/'generated'/run;D.mkdir(exist_ok=False)
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='271000000',TMPDIR=str(O/'generated'))
start=time.monotonic();packet=D/'packets.jsonl';jobs=O/(stage+'_jobs.json')
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'factory.cjs'),str(jobs),str(packet)],check=True,env=env)
b=packet.read_bytes();(D/'seal.json').write_text(json.dumps({'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)},sort_keys=True)+'\n')
subprocess.run([sys.executable,str(O/'instrument.py'),str(packet),str(D/'measured.json'),str(jobs)],check=True,env=env)
subprocess.run([sys.executable,str(O/'report.py'),str(D/'measured.json'),str(jobs),str(D/'report.md')],check=True,env=env)
print(json.dumps({'run':run,'stage':stage,'seconds':time.monotonic()-start,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}))
