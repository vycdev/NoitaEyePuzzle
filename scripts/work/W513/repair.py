"""Check supplied legal paths. Run two DP routes for every window."""
import subprocess
import time
import json
from screen import forward, data, OUT, A, INVERSE, ARMS
from bounds import PALETTES

start = time.perf_counter()
raw,chart,packet = data()
head = chart.index(66)
stream = [head]+INVERSE
for row in packet:
    stream += [len(row)]+row
for palette in PALETTES:
    stream += [int(c in palette) for c in A]
    for arm in range(6):
        text = ''
        prev = head
        for t in range(32):
            for d in range(len(palette)):
                x = palette[(d+t)%len(palette)]
                y = forward(text+x,arm)[-1]
                if y!=prev:
                    text += x
                    prev = y
                    break
        stream += [len(text)]+forward(text,arm)
s = subprocess.check_output(['generated/work_W513/repair'],input=' '.join(map(str,stream)),text=True)
lines = iter(s.splitlines())
output = {}
for palette in PALETTES:
    for arm in range(6):
        results = []
        for width in (24,40,64,'full'):
            row = list(map(int,next(lines).split()))
            assert len(row)==9
            a,b,c = sorted(row)[:3]
            results.append([a,a+b,a+b+c,c])
            output[f'{len(palette)}/{arm}/{width}'] = row
        print(len(palette),arm,results)
assert next(lines,None) is None
(OUT/'repair.json').write_text(json.dumps(output)+'\n')
print(18*sum(len(c)-w+1 if w else 1 for c in packet for w in [24,40,64,0]),
      time.perf_counter()-start)
