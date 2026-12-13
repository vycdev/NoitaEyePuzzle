"""Build and run the two implementations of the shared support census."""
import json
import os
from pathlib import Path
import subprocess
import time
from deal import OUT,BULK,inputs,audit_books,LENS
from replay603 import from_csv

start = time.monotonic()
tmp = BULK/'tmp'
tmp.mkdir(exist_ok=True,parents=True)
binary = BULK/'support'
subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17',
                '-O3',str(Path(__file__).with_suffix('.cpp')),'-o',str(binary)],
               env=dict(os.environ,TMPDIR=str(tmp),CLANG_MODULE_CACHE_PATH=str(tmp)),check=True)
rows = inputs()[2]
assert rows==from_csv()
plants = [[list(book[j+1][:n]) for j,n in enumerate(LENS)] for book in audit_books().values()]
s = ''.join(' '.join(map(str,[len(row)]+row))+'\n' for p in plants+[rows] for row in p)
lines = subprocess.check_output([binary],input=s,text=True).splitlines()
hist = {}
sprite = []
for line in lines:
    f,*numbers=line.split()
    d,a,b,c=map(int,numbers)
    if f=='D':
        sprite.append([d,a,b,c])
    else:
        hist.setdefault(f+str(d),[]).append([a,b,c])
summary={}
for k,n in zip(('F1','I1','I2','I3','I4'),(120,120,14400,1728000,3456000)):
    h=hist[k]
    assert sum(x[-1] for x in h)==n
    summary[k] = [n,min(a for a,b,c in h),min(b for a,b,c in h)]
report=dict(summary=summary,sprite=sprite,seconds=time.monotonic()-start)
print(report)
report['hist']=hist
(OUT/'support.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
