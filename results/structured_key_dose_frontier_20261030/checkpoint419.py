"""Stage checkpoint; stage only this executor's explicitly owned paths."""
from common419 import *
def checkpoint(label):
    clock('checkpoint '+label)
    paths=[str(OUT.relative_to(ROOT)),'notes/STRUCTURED_KEY_DOSE_FRONTIER_20261030.md','notes/pending/step419_IDEAS_ROWS.md']
    def run(args):return subprocess.run(args,cwd=ROOT,env=env(),check=True,text=True)
    run(['git','add','--',*paths]);run(['/Users/vycdev/eyeloop/venv/bin/python','scripts/check_artifact_budget.py'])
    run(['git','commit','-m','Step419 '+label+': structured-key dose frontier'])
    for i in range(8):
        p=subprocess.run(['git','push','origin','main'],cwd=ROOT,env=env())
        if p.returncode==0:break
        run(['git','pull','--rebase','origin','main'])
    else:raise RuntimeError('push rejected after eight serialized rebase attempts')
if __name__=='__main__':checkpoint(sys.argv[1])
