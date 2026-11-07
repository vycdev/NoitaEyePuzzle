"""Only step1165 owned files are staged; concurrent pushes are rebased."""
from tp1168_common import *
def main():
    label=' '.join(sys.argv[1:]);clock('checkpoint_before',label=label)
    files=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('tp1168_*') if p.is_file()]
    files+=['results/tcpath_1168_20261107','notes/TCPATH_20261107.md']
    pending=ROOT/'notes/pending/step1168_IDEAS_ROWS.md'
    if pending.exists():files.append(str(pending.relative_to(ROOT)))
    subprocess.run(['git','add','--',*files],check=True)
    subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    subprocess.run(['git','-c','pack.threads=1','commit','-m','TCPATH step1168: '+label],check=True)
    for attempt in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main']).returncode==0:break
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
    else:raise RuntimeError('PUSH_NOT_COMPLETED_AFTER12CONCURRENT_RETRIES')
if __name__=='__main__':main()
