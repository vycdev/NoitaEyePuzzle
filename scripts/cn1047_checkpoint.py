from cn1047_common import *
stage=sys.argv[1];paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('cn1047_*')if p.is_file()]
paths+=['results/cl_naming_1047_20261105','notes/CL_NAMING_20261105.md']
if stage.startswith('stage0'):
 paths=['scripts/cn1047_common.py','scripts/cn1047_stage0.py','scripts/cn1047_checkpoint.py','notes/CL_NAMING_20261105.md',*[str(R.relative_to(ROOT)/x)for x in ('PINS1047.json','RESERVATIONS1047.json','CLOCK1047.jsonl')]]
if stage.startswith('closeout'):paths+=['notes/IDEAS.md','notes/pending','README.md','research-map.html','data/research-map.json']
paths=[p for p in paths if(ROOT/p).exists()]
subprocess.run(['git','add','--',*paths],check=True)
if stage.startswith('closeout') and subprocess.check_output(['git','ls-files','notes/pending']):subprocess.run(['git','add','-u','--','notes/pending'],check=True)
subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
subprocess.run(['git','commit','-m','step1047 '+stage],check=True)
for i in range(8):
 p=subprocess.run(['git','push','origin','main'],text=True,capture_output=True);print(p.stdout+p.stderr,flush=True)
 if not p.returncode:break
 assert any(s in p.stderr for s in ('rejected','fetch first','non-fast-forward')),p.stderr
 subprocess.run(['git','pull','--rebase','origin','main'],check=True)
else:raise RuntimeError('push retry limit')
print('CHECKPOINT',stage,subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
