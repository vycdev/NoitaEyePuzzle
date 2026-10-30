"""One-worker subprocess caps around unchanged349; retain partial-seed receipts."""
import json
import os
import signal
import subprocess
import sys
import time
import common425 as c
c.install()

def run_case(tag,stem,seed,cap,whole):
    c.clock(stem+'_before')
    before=time.monotonic()
    cmd=[sys.executable,'-B',str(c.ROOT/'worker425.py'),'solver349.py',f'generated/solver/packet{tag}.input.json',stem,'--cap',str(cap),'--seed',str(seed)]
    child=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    try:
        out,err=child.communicate(timeout=whole)
        if child.returncode:
            raise RuntimeError(err)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid,signal.SIGTERM)
        out,err=child.communicate(timeout=5)
        stems=[f'{stem}_r{i}' for i in range(4) if (c.ROOT/f'generated/solver/{stem}_r{i}.output.json').exists()]
        c.save(f'generated/solver/{stem}.output.json',dict(tag=tag,classes=[],selected_text=None,selected_key=None,accepted=False,stats={},seconds=time.monotonic()-before,return_status='WHOLE_CASE_TIMEOUT',replicate_stems=stems,replicate_seals={s:c.digest(c.ROOT/f'generated/solver/{s}.output.json') for s in stems}))
    result=json.loads((c.ROOT/f'generated/solver/{stem}.output.json').read_text())
    c.save(f'generated/solver/{stem}.process.json',dict(command=cmd,stdout=out,stderr=err,returncode=child.returncode,whole_cap=whole,elapsed=time.monotonic()-before))
    print(json.dumps(dict(stem=stem,classes=len(result['classes']),accepted=result['accepted'],seconds=result['seconds'],replicates=len(result.get('replicate_stems',[])),status=result.get('return_status','COMPLETE'))),flush=True)
    return result
