print('778_WORKER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,time,traceback,importlib,json,os
D=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(D));G=D/'generated'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='778000000')
slot=int(sys.argv[1]);done=set()
while True:
 p=G/f'JOB{slot}.json'
 if not p.exists():time.sleep(1);continue
 try:job=json.loads(p.read_text())
 except(ValueError,OSError):time.sleep(1);continue
 jid=job['job']
 if jid in done:time.sleep(1);continue
 if job['function']=='stop':break
 try:
  module=importlib.import_module(job['module']);out=getattr(module,job['function'])(**job.get('args',{}))
  (G/f'{jid}.DONE.json').write_text(json.dumps(dict(status='DONE',result=out),sort_keys=True)+'\n')
 except BaseException as e:
  traceback.print_exc();(G/f'{jid}.DONE.json').write_text(json.dumps(dict(status='ERROR',error=repr(e)))+'\n')
 done.add(jid)
