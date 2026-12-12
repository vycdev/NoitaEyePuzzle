"""Supply controls for joint.cpp and save the complete D,f bound grid."""
from bounds import PALETTES
from screen import data, OUT, A, LENGTHS, books
import random
import json
import subprocess
import time

start = time.perf_counter()
rng = random.Random(513)
stream = [3+2*2*5]


def feed(palette, d0,d1,f0,f1,rows):
    stream.extend(int(c in palette) for c in A)
    stream.extend([d0,d1,f0,f1])
    for c in rows:
        stream.extend([len(c)]+c)


for book in books():
    for f in (0,1):
        for d in (0,1,64,80,82):
            chart = list(range(83))
            rng.shuffle(chart)
            shifts = rng.sample(range(83),6)
            rows = []
            offset = 0
            for n in LENGTHS:
                row = []
                for t,ch in enumerate(book[offset:offset+n-1]):
                    z = A.index(ch)+shifts[t%6]+(t//6)*d+(row[-1] if f and t else 0)
                    row.append(chart[z%83])
                rows.append(row)
                offset += n-1
            feed(A[:30],d,d,f,f,rows)
for palette in PALETTES:
    feed(palette,0,82,0,1,data()[2])
s = subprocess.check_output(['generated/work_W513/joint'],input=' '.join(map(str,stream)),text=True)
records = iter([list(map(int,line.split())) for line in s.splitlines()])
for _ in range(20):
    assert next(records)==[0]*7
out = {}
for palette in PALETTES:
    block = [next(records) for _ in range(166)]
    out[len(palette)] = block
    for f in range(2):
        def stats(row):
            a,b = sum(row[:6]),row[6]
            return a,b,max(a,b)
        rows = block[f*83:(f+1)*83]
        print(len(palette),f,stats(rows[64]),stats(rows[80]),list(map(min,zip(*map(stats,rows)))))
    print('independent columns',sum(list(map(min,zip(*block)))[:6]))
assert next(records,None) is None
(OUT/'joint.json').write_text(json.dumps(out)+'\n')
print(time.perf_counter()-start)
