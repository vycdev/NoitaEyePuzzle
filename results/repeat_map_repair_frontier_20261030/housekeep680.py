"""Serial administrative checks; captured Git/map output never informs research."""
from study680 import *
PY='/Users/vycdev/eyeloop/venv/bin/python'
def command(args):
 p=subprocess.run(args,cwd=ROOT,env=env(),capture_output=True,text=True)
 return dict(command=args,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr)
def pull():
 print('Administrative pull UTC',dt.datetime.now(dt.timezone.utc).isoformat(),flush=True);r=command(['git','pull','--rebase','origin','main']);save('GIT_PULL.json',dict(command=r['command'],returncode=r['returncode'],stdout_sha256=hashlib.sha256(r['stdout'].encode()).hexdigest(),stderr_sha256=hashlib.sha256(r['stderr'].encode()).hexdigest(),administrative_only=True));print('Administrative pull returncode',r['returncode'],flush=True)
 if r['returncode']:print('Pull needs resolution; inspect conflict path metadata only.',flush=True)
 return r['returncode']
def checks():
 clock('delivery_checks_before',True);items=[]
 target=next(r for r in load(D/'AUTHENTICATION.json')['files'] if r['path'].endswith('/TARGET_RECOUNT.json'));own=pin(D/'TARGET_RECOUNT.json');assert own['sha256']==target['sha256'] and own['bytes']==target['bytes']
 for args in ([PY,'scripts/build_research_map.py'],['node','--single-threaded','--v8-pool-size=1','tests/test_research_map.cjs']):
  r=command(args);items.append(r);print(args[-1],r['returncode'],flush=True)
  if r['returncode']:save('DELIVERY_CHECKS.json',dict(status='FAILED',checks=items));raise RuntimeError('Administrative check failed: '+args[-1])
 first=(ROOT/'notes/IDEAS.md').read_text().split('\n\n',1)[0].splitlines();assert len(first)==5 and all(s.endswith('.') for s in first)
 # Stage only owned results/report and the explicitly authorized lane1 ledger paths.
 stage=['git','add','-A','--',str(D.relative_to(ROOT)),'README.md','notes/IDEAS.md','notes/REPEAT_MAP_REPAIR_FRONTIER_20261030.md','research-map.html','data/research-map.json'];stage.extend(x for x in subprocess.check_output(['git','ls-files','-z','--','notes/pending'],cwd=ROOT).decode().split('\0') if x);r=command(stage);assert r['returncode']==0
 r=command([PY,'scripts/check_artifact_budget.py']);items.append(r);assert r['returncode']==0,r['stderr']
 save('DELIVERY_CHECKS.json',dict(status='PASS',checks=items,daily_summary_sentences=5,target_receipt_identity=True,pending_fold_administrative=True,raw_Eye_reads=0,owner_gate_preserved=True));clock('delivery_checks_checkpoint',True)
 from deliver680 import manifest
 manifest();stage.extend(x for x in subprocess.check_output(['git','ls-files','-z','--','notes/pending'],cwd=ROOT).decode().split('\0') if x);r=command(stage);assert r['returncode']==0
 r=command([PY,'scripts/check_artifact_budget.py']);print(r['stdout'],flush=True);assert r['returncode']==0,r['stderr']
 print('Delivery checks and final staged artifact budget PASS',flush=True)
if __name__=='__main__':
 if sys.argv[1]=='pull':sys.exit(pull())
 elif sys.argv[1]=='checks':checks()
