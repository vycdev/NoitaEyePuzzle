"""Count only. The ordered offsets and coefficients are never exported."""
from collections import Counter
import json
from math import prod
import subprocess
from time import perf_counter
from mix import inputs,t

start = perf_counter()
assert t.L==[*range(30),*range(68,83)]
data = '\n'.join(' '.join(map(str,row)) for row in inputs())+'\n'
out = subprocess.check_output(['generated/work_W564/relax'],input=data,text=True)
v = list(map(int,out.split()))
assert len(v)==110
report = dict(translation_hist=Counter(v[:69]),combinations=prod(v[:69]),punct=v[69],
              outside_upper=v[70],style=v[71:74],periods=v[74:],seconds=perf_counter()-start)
print(report)
(t.DEST/'relax.json').write_text(json.dumps(report)+'\n')
