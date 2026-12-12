"""Count injectivity obstructions on the three grids left open."""
import subprocess
import json
import time
from screen import data, A, B, OUT, books, forward, LENGTHS
from bounds import PALETTES

start = time.perf_counter()
packet = data()[2]
stream = []
for d,p in [(80,2),(2,1),(81,1)]:
    stream += [d,len(PALETTES[p])]+list(map(A.index,PALETTES[p]))
    for c in packet:
        stream += [len(c)]+c
stream += [4]
for book in books():
    for arm in (0,2):
        domains = [set(range(83)) for _ in A]
        offset = 0
        for n in LENGTHS:
            text = book[offset:offset+n-1]
            for x,ch in zip(forward(text,arm),text):
                h = B.index(A[x])-A.index(ch)
                domains[x].intersection_update((h+j)%83 for j in range(30))
            offset += n-1
        for group in domains:
            stream += [len(group)]+sorted(group)
s = subprocess.check_output(['generated/work_W513/cover'],input=' '.join(map(str,stream)),text=True)
report = [list(map(int,r.split())) for r in s.splitlines()]
assert [r[0] for r in report]==[2,90672,90672]
print(report,time.perf_counter()-start)
(OUT/'cover.json').write_text(json.dumps(report)+'\n')
