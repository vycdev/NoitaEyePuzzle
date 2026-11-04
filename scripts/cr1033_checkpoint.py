from cr1033_common import *
stage=sys.argv[1];clock('checkpoint_before',checkpoint=stage)
paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('cr1033_*')if p.is_file()]
paths+=['results/changed_rules_1033_20261105','notes/CHANGED_RULES_EYE_20261105.md']
if stage=='close':paths+=['notes/IDEAS.md','notes/pending','data/research-map.json','research-map.html','README.md']
paths=[p for p in paths if(ROOT/p).exists()or p=='notes/pending']
subprocess.run(['git','add','--',*paths],check=True)
subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
subprocess.run(['git','commit','-m','step1033 '+stage],check=True)
for i in range(8):
 r=subprocess.run(['git','push','origin','main'],capture_output=True,text=True);print(r.stdout+r.stderr,flush=True)
 if r.returncode==0:break
 assert any(v in r.stderr for v in['rejected','fetch first','non-fast-forward']),r.stderr
 subprocess.run(['git','pull','--rebase','origin','main'],check=True)
else:raise RuntimeError('push retry limit')
print('CHECKPOINT',stage,subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
