"""Recompute the aggregate lower bounds with an independent C++ enumeration."""
from audit import A, KEY, OUT, carrier
import itertools
import json
import subprocess
import time

start = time.perf_counter()
raw,chart = carrier()
stream = [KEY.index(c) for c in A]
for row in raw:
    stream += [len(row)-2]+[chart.index(v) for v in row[2:]]
for n in [30,45,56]:
    stream += [int(i<30 or n>=45 and c.islower() or n==56 and c in "!?.,();:-'\"")
               for i,c in enumerate(A)]
s = subprocess.check_output(['generated/work_W513/check'],input=' '.join(map(str,stream)),text=True)
lines = iter(s.splitlines())
ref = json.loads((OUT/'bounds.json').read_text())
for p in range(3):
    allrows = [list(map(int,next(lines).split())) for _ in range(2*83*83)]
    for name,expected in ref.items():
        if '/' in name:
            k,f,d = map(int,name.split('/'))
            rows = [allrows[k*6889+f*83+d]]
        else:
            rows = {'either':allrows,'wire':allrows[:6889],'keyed':allrows[6889:],
                    'wire0':allrows[:83],'wire1':allrows[83:166]}[name]
        assert list(map(min,zip(*rows)))==expected[p]
assert next(lines,None) is None
print('confirmed',len(ref)*3*13,time.perf_counter()-start)
