"""Only owned paths are staged; no shared research ledger or map changes."""
from tc1177_common import *
def checkpoint(label):
 paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('tc1177_*')]+[str(R.relative_to(ROOT)),'generated/tc1177/.gitignore','notes/TOFFREE_20261107.md','notes/pending/step1177_IDEAS_ROWS.md'];paths=[p for p in paths if(ROOT/p).exists()];subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','TOFFREE step1177: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('push delivery exhausted')
if __name__=='__main__':checkpoint(sys.argv[1])
