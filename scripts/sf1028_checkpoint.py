"""Commit only this task's allowed files; rebase a rejected concurrent push."""
import subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def gitargs(args):return ['git','-c','pack.threads=1','-c','index.threads=1',*args[1:]]if args[0]=='git'else args
def call(args):return subprocess.run(gitargs(args),cwd=root,check=True)
paths=[str(p.relative_to(root))for p in (root/'scripts').glob('sf1028_*')]+['results/skeleton_fields_1028_20261104','notes/SKELETON_FIELDS2_20261104.md']
p=root/'notes/pending/step1028_IDEAS_ROWS.md'
if p.exists():paths.append(str(p.relative_to(root)))
call(['git','add','--',*paths]);call([sys.executable,'scripts/check_artifact_budget.py']);call(['git','commit','-m',sys.argv[1]])
for attempt in range(8):
 if subprocess.run(gitargs(['git','push','origin','main']),cwd=root).returncode==0:break
 call(['git','pull','--rebase','origin','main'])
else:raise RuntimeError('concurrent push remained rejected after eight attempts')
print(subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip())
