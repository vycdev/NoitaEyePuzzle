"""Commit only owned files, check budget, rebase concurrent pushes as needed."""
from dnam961_common import *
def main():
 paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('dnam961_*')if p.is_file()]+[str(R.relative_to(ROOT)),'notes/DECK_NAMING_CELLS_20261103.md']
 if(ROOT/'notes/pending/step961_IDEAS_ROWS.md').exists():paths+=['notes/pending/step961_IDEAS_ROWS.md']
 subprocess.run(['git','add','--']+paths,check=True)
 subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True)
 subprocess.run(['git','diff','--cached','--check'],check=True)
 subprocess.run(['git','commit','--quiet','-m',sys.argv[1]],check=True)
 for attempt in range(6):
  pushed=subprocess.run(['git','push','origin','main'])
  if pushed.returncode==0:
   print('PUSHED '+subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True);return
  subprocess.run(['git','-c','rebase.autoStash=true','pull','--rebase','origin','main'],check=True)
 raise RuntimeError('PUSH_CONCURRENT_RETRY_CAP')
if __name__=='__main__':main()
