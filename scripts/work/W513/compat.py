"""Simultaneous compatibility for broad palettes."""
import json
import subprocess
import time
from screen import data, books, forward, LENGTHS, A, OUT
from bounds import PALETTES

start = time.perf_counter()
stream = [8+4+83]


def feed(d,f,palette,actual,rows):
    stream.extend([d,f,len(palette),actual])
    stream.extend(map(A.index,palette))
    for row in rows:
        stream.extend([len(row)]+row)


for book in books():
    for arm in range(4):
        rows = []
        off = 0
        for n in LENGTHS:
            rows.append(forward(book[off:off+n-1],arm))
            off += n-1
        feed((64,80)[arm//2],arm%2,PALETTES[2],0,rows)
packet = data()[2]
for d in (64,80):
    for f in (0,1):
        feed(d,f,PALETTES[2],1,packet)
for d in range(83):
    feed(d,0,PALETTES[1],1,packet)
proc = subprocess.Popen(['generated/work_W513/compat'],stdin=subprocess.PIPE,
                        stdout=subprocess.PIPE,text=True)
proc.stdin.write(' '.join(map(str,stream)))
proc.stdin.close()
rows = []
for line in proc.stdout:
    row = list(map(int,line.split()))
    rows.append(row)
    if row[0]==56 or row[1]%10==0 or row[3]:
        print(row,time.perf_counter()-start,flush=True)
assert proc.wait()==0 and len(rows)==87
(OUT/'compat.json').write_text(json.dumps(rows)+'\n')
print(time.perf_counter()-start)
