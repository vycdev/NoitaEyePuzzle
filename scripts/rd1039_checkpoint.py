from rd1039_common import *
stage=sys.argv[1];clock('checkpoint_before',checkpoint=stage)
paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('rd1039_*') if p.is_file()]
paths+=['results/root_domain_1039_20261105']
for p in ['notes/ROOT_DOMAIN_EYE_20261105.md','notes/pending/step1039_IDEAS_ROWS.md']:
    if (ROOT/p).exists():paths.append(p)
subprocess.run(['git','add','--',*paths],check=True)
subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
subprocess.run(['git','diff','--cached','--check'],check=True)
subprocess.run(['git','commit','-m','step1039 '+stage],check=True)
for i in range(12):
    p=subprocess.run(['git','push','origin','main'],capture_output=True,text=True)
    print(p.stdout+p.stderr,flush=True)
    if p.returncode==0:break
    assert any(v in p.stderr for v in ['rejected','fetch first','non-fast-forward']),p.stderr
    subprocess.run(['git','pull','--rebase','origin','main'],check=True)
else:raise RuntimeError('push retry limit')
row=dict(stage=stage,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),utc=dt.datetime.now(dt.timezone.utc).isoformat())
if stage!='final-closeout':append(G/'CHECKPOINTS1039.jsonl',row)
print(canon(row),flush=True)
