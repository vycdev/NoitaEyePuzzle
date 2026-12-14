"""One capped side of D, followed by its independent registry pass."""
import resource
import subprocess
import sys
from common import TMP

mode = sys.argv[1]
registry_mode={'boundary':'forward','hits':'replay'}[mode]
for args,stem in [([TMP/('edit_'+mode)],mode),
                  ([TMP/'rotsearch',registry_mode,TMP/'edited.bin'],registry_mode)]:
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    left=int(1498-usage.ru_utime-usage.ru_stime)
    assert left>0
    def limit():
        resource.setrlimit(resource.RLIMIT_CPU,(left,left))
    with (TMP/'packet.txt').open() as inp, (TMP/f'edit_{stem}.jsonl').open('x') as out:
        subprocess.run(args,check=True,stdin=inp,stdout=out,preexec_fn=limit)
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    print(mode,stem,usage.ru_utime+usage.ru_stime,flush=True)
