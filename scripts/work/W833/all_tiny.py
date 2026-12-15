"""Exact count of words of length 10 with k different letters."""
import json
from math import comb
from pathlib import Path
import resource
import subprocess
import time

assert __debug__
start=time.perf_counter()
out=subprocess.check_output(['generated/work_W833/all_tiny']).decode().splitlines()
base,widths,forced,keys=([int(i) for i in line.split()] for line in out)
assert sum(base)==6**8 and sum(widths)==6**10
ways=288*6**6
for k in range(7):
    number=comb(6,k)*sum((-1)**i*comb(k,i)*(k-i)**10 for i in range(k+1))
    assert keys[k]==ways*number
d=dict(before_endpoints=base,minimum=widths,raised_to=forced,key_counts=keys,
       legal_per_packet=ways,wall_s=time.perf_counter()-start,
       cpu_s=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime+
             resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime)
print(d)
Path('results/work/W833/all_tiny.json').write_text(json.dumps(d,indent=1)+'\n')
