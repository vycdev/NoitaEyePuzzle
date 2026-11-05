from m78_1038_common import *
stage=sys.argv[1];clock('checkpoint_before',checkpoint=stage)
paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('m78_1038_*')if p.is_file()]+['results/marathon78_1038_20261105']
if stage.startswith('close'):paths+=['notes/MARATHON78_20261105.md','notes/IDEAS.md','data/research-map.json','research-map.html','README.md','notes/pending']
paths=[p for p in paths if(ROOT/p).exists()or p=='notes/pending']
subprocess.run(['git','add','--',*paths],check=True)
subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
subprocess.run(['git','diff','--cached','--check'],check=True)
subprocess.run(['git','commit','-m','step1038 '+stage],check=True)
for i in range(12):
    r=subprocess.run(['git','push','origin','main'],capture_output=True,text=True);print(r.stdout+r.stderr,flush=True)
    if r.returncode==0:break
    assert any(v in r.stderr for v in['rejected','fetch first','non-fast-forward']),r.stderr
    subprocess.run(['git','-c','rebase.autoStash=true','pull','--rebase','origin','main'],check=True)
else:raise RuntimeError('push retry limit')
print('CHECKPOINT',stage,subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
