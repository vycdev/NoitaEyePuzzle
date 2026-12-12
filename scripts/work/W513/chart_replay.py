import json
import subprocess
import time
from audit import carrier, OUT

start = time.perf_counter()
rows,chart = carrier()
stream = []
for r in rows:
    stream += [len(r)-2]+[chart.index(v) for v in r[2:]]
values = subprocess.check_output(['generated/work_W513/chart_check'],
                                 input=' '.join(map(str,stream)),text=True)
expected = json.loads((OUT/'chart.json').read_text())
assert list(map(int,values.split()))==[v for a in expected for p in a for b in p for v in b]
print('108 values confirmed',time.perf_counter()-start)
