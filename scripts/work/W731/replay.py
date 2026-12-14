"""Reproduce the rare fourth- and fifth-window decisions without hot layers."""
from pathlib import Path
import subprocess
import time
from collections import defaultdict

g=Path(__file__).resolve().parents[3]/'generated/work_W731'
cases=defaultdict(list)
for shard in (0,1):
    for line in (g/f'affine{shard}.txt').read_text().splitlines():
        i,j,*rest=line.split()
        cases[int(i),int(j)].append(line)
assert len(cases)==98400
start=time.monotonic()
checked=intervals=0
for (i,j),lines in sorted(cases.items()):
    if len(lines)<4:
        continue
    with (g/'affine_eyes.in').open('rb') as src:
        p=subprocess.run([g/'scalar','eyes',g,str(j%2),'10',str(i),str(j),'1'],
                         stdin=src,capture_output=True,check=True)
    assert p.stdout.decode().splitlines()==lines
    checked+=1
    intervals+=len(lines)
print('scalar',checked,intervals,round(time.monotonic()-start,3))
