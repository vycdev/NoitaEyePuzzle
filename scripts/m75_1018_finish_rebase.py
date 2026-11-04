"""Finish the paused own-commit rebase only after every pilot child is reaped.

Snapshots preserve the live-study journal and all task-owned modifications.
No historical input/output or other lane's work is edited.
"""
import os,sys
sys.dont_write_bytecode=True
from m75_1018_common import *
def main():
    assert(R/'PILOT_OUTPUT_SEAL1018.json').exists(),'Wait for pilot to finish'
    live=set()
    for line in(G/'OWN_CHILD_LIFECYCLE1018.jsonl').read_text().splitlines():
        x=json.loads(line)
        if x['event']=='start':live.add(x['pid'])
        else:live.remove(x['pid'])
    assert not live,'A task-owned native child is still running'
    paths=['scripts/m75_1018_*','results/marathon75_1018_20261104','notes/MARATHON75_CRIB_CUTS_20261104.md','notes/pending/step1018_IDEAS_ROWS.md']
    tracked=subprocess.check_output(['git','diff','--name-only','--',*paths],text=True).splitlines()
    untracked=subprocess.check_output(['git','ls-files','--others','--exclude-standard','--',*paths],text=True).splitlines()
    names=sorted(set(tracked+untracked));saved=[];scope=G/'tmp/rebase_snapshot1018'
    assert names
    for n in names:
        assert n.startswith(('scripts/m75_1018_','results/marathon75_1018_20261104/','notes/MARATHON75_CRIB_CUTS_20261104.md','notes/pending/step1018_IDEAS_ROWS.md')),n
        src=ROOT/n;dst=scope/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(src.read_bytes());saved.append(dict(path=n,sha256=sha(src)))
    receipt=dict(snapshot=saved,before_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),main_before=subprocess.check_output(['git','rev-parse','main'],text=True).strip(),all_native_children_reaped=True,untouched_solver_artifacts=True)
    write(R/'GIT_REBASE_SNAPSHOT1018.json',receipt)
    if tracked:subprocess.run(['git','stash','push','-m','step1018 preserve completed pilot before finishing paused rebase','--',*tracked],check=True)
    result=subprocess.run(['git','-c','core.editor=true','rebase','--continue'],text=True,capture_output=True)
    print(result.stdout,result.stderr,flush=True)
    receipt.update(rebase_returncode=result.returncode,stdout=result.stdout,stderr=result.stderr)
    write(R/'GIT_REBASE_SNAPSHOT1018.json',receipt)
    assert result.returncode==0,'Resolve only task-owned rebase state using the preserved snapshot'
    for row in saved:
        src=scope/row['path'];assert sha(src)==row['sha256'];dst=ROOT/row['path'];dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(src.read_bytes());assert sha(dst)==row['sha256']
    receipt.update(restored_every_owned_snapshot=True,after_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),after_status=subprocess.check_output(['git','status','--short'],text=True))
    write(R/'GIT_REBASE_SNAPSHOT1018.json',receipt);print('Paused rebase completed; every latest task-owned file restored.',flush=True)
if __name__=='__main__':main()
