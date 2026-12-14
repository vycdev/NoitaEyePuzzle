"""Reconcile the ambiguous shell wait. Check physical inversion before accepting an exit receipt."""
import json
import resource
import subprocess
from common import TMP,save


def run():
    def limit():
        # Leave room for the original 518.95 CPU seconds in the same 1,500 s allowance.
        resource.setrlimit(resource.RLIMIT_CPU,(975,975))
    with (TMP/'packet.txt').open() as f, (TMP/'physical.jsonl').open('w') as out:
        status=subprocess.run([TMP/'physical'],stdin=f,stdout=out,preexec_fn=limit,check=True)
    physical=[json.loads(line) for line in (TMP/'physical.jsonl').read_text().splitlines()]
    checked,cpu=physical.pop()
    assert len(physical)==80 and checked>0 and cpu<975
    for name in ('segments','events'):
        rows=[json.loads(line) for line in (TMP/(name+'.jsonl')).read_text().splitlines()]
        assert [x[:-1] for x in rows]==[x[:-1] for x in physical]
    info=dict(exit_code=status.returncode,rows=len(physical),physical_glyphs=checked,cpu=cpu)
    print(info)
    save('physical',info)


if __name__=='__main__':run()
