"""Checkpoint this task's owned files only; retry concurrent-origin pushes."""
from tc1157_common import *

def main():
    label=' '.join(sys.argv[1:]);assert label
    clock('checkpoint_before',label=label)
    for command in ([sys.executable,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs']):subprocess.run(command,cwd=ROOT,check=True)
    files=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('tc1157_*') if p.is_file()]
    files += ['results/tcdec2_1157_20261107','notes/TCDEC2_20261107.md','notes/IDEAS.md','research-map.html']
    subprocess.run(['git','add','--',*files],cwd=ROOT,check=True)
    subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],cwd=ROOT,check=True)
    subprocess.run(['git','-c','pack.threads=1','commit','-m','TCDEC2 step1157: '+label],cwd=ROOT,check=True)
    for attempt in range(5):
        r=subprocess.run(['git','-c','pack.threads=1','push','origin','main'],cwd=ROOT)
        if r.returncode==0:break
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],cwd=ROOT,check=True)
    else:raise RuntimeError('CONCURRENT_PUSH_NOT_COMPLETED')

if __name__=='__main__':main()
