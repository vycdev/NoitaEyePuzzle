"""Stage only step1034 work; synchronize concurrent owner-requested pushes."""
from sc1034_common import *
def git(args,**kw):return subprocess.run(['git','-c','pack.threads=1','-c','index.threads=1',*args],cwd=ROOT,**kw)
paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('sc1034_*')]+['results/skeleton_census_1034_20261105','notes/SKELETON_CENSUS_EYE_20261105.md']
p=ROOT/'notes/pending/step1034_IDEAS_ROWS.md'
if p.exists():paths.append(str(p.relative_to(ROOT)))
git(['add','--',*paths],check=True);subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True)
git(['commit','-m',sys.argv[1]],check=True)
for attempt in range(12):
 if git(['push','origin','main']).returncode==0:break
 git(['pull','--rebase','origin','main'],check=True)
else:raise RuntimeError('concurrent push remains rejected')
