"""Serial compact-artifact checkpoints; never stages another lane's work."""
import subprocess
import sys
from rg1146_admin import ROOT


def checkpoint(message):
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('rg1146_*') if p.is_file()]
    paths+=['results/redgate_1146_20261106','notes/REDGATE_20261106.md']
    # Shared files only enter a checkpoint when this task actually changed them.
    changed=subprocess.check_output(['git','diff','--name-only'],cwd=ROOT,text=True).splitlines()
    for p in ('notes/IDEAS.md','data/research-map.json','research-map.html'):
        if p in changed:paths.append(p)
    subprocess.run(['git','add','-A','--',*paths],cwd=ROOT,check=True)
    subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','diff','--cached','--check'],cwd=ROOT,check=True)
    subprocess.run(['git','commit','-m','REDGATE1146: '+message],cwd=ROOT,check=True)
    for attempt in range(12):
        if subprocess.run(['git','push','origin','main'],cwd=ROOT).returncode==0:return
        subprocess.run(['git','pull','--rebase','origin','main'],cwd=ROOT,check=True)
    raise RuntimeError('Concurrent push retry limit')


if __name__=='__main__':checkpoint(' '.join(sys.argv[1:]))
