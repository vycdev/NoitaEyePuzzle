"""Recompute C and compare shared translation counts for G."""
import json
import os
from pathlib import Path
import subprocess
import time
from deal import OUT,BULK,inputs,audit_books,LENS
from replay603 import from_csv
from prose import PROSE

start=time.monotonic()
tmp=BULK/'tmp'
tmp.mkdir(exist_ok=True,parents=True)
binary=BULK/'coverage'
subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17',
                '-O3',str(Path(__file__).with_suffix('.cpp')),'-o',str(binary)],
               env=dict(os.environ,TMPDIR=str(tmp),CLANG_MODULE_CACHE_PATH=str(tmp)),check=True)
rows=inputs()[2]
assert rows==from_csv()
plants=[[list(book[j+1][:n]) for j,n in enumerate(LENS)] for book in audit_books().values()]
s=' '.join(map(str,PROSE))+'\n'
s+=''.join(' '.join(map(str,[len(row)]+row))+'\n' for p in plants+[rows] for row in p)
lines=subprocess.check_output([binary],input=s,text=True).splitlines()
prior=json.loads((OUT/'paired.json').read_text())['panels']
report={}
for line in lines:
    k,*nums=line.split()
    values=list(map(int,nums))
    if k=='R':
        assert values==[v for p in prior for v in p['inv_relaxed']]
    else:
        test=[p['forward'] if k=='F' else p['inv_depth'][int(k[1])-1] for p in prior]
        assert values[2:]==test
    report[k]=values
assert len(report)==6
report['seconds']=time.monotonic()-start
print(report)
(OUT/'coverage.json').write_text(json.dumps(report,indent=1)+'\n')
