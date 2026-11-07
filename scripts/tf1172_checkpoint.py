"""Deliver only owned TOFFCRIB1172 files; tolerate parallel main pushes."""
from tf1172_common import *
def main():
 label=' '.join(sys.argv[1:])or'checkpoint';clock('checkpoint_before',label=label)
 paths=[str(p.relative_to(ROOT))for p in (ROOT/'scripts').glob('tf1172_*')]+[str(R.relative_to(ROOT)),'notes/TOFFCRIB_20261107.md','notes/pending/step1172_IDEAS_ROWS.md'];paths=[p for p in paths if(ROOT/p).exists()]
 subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'-B','scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode==0:return
 subprocess.run(['git','-c','pack.threads=1','commit','-m','TOFFCRIB1172: '+label],check=True)
 for _ in range(20):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','-c','rebase.autoStash=true','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('Git delivery failed after20parallel push races')
if __name__=='__main__':main()
