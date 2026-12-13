"""Use the two independent window passes on the full phase-pair partition."""
import json
import os
from pathlib import Path
import subprocess
import time
from deal import OUT,BULK,inputs,audit_books,route
from replay603 import from_csv
from prose import PROSE

start=time.monotonic()
tmp=BULK/'tmp'
tmp.mkdir(exist_ok=True,parents=True)
binary=BULK/'paired_windows'
subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17',
                '-DPAIRED','-O3',str(Path(__file__).with_name('prose_native.cpp')),'-o',str(binary)],
               env=dict(os.environ,TMPDIR=str(tmp),CLANG_MODULE_CACHE_PATH=str(tmp)),check=True)
rows=inputs()[2]
assert rows==from_csv()
packets=[]
books=audit_books()
for width in (30,41):
    for book in books.values():
        for d in range(1,4):
            for inv in (False,True):
                wires=[]
                for j in range(3):
                    source=list(book[j+1][:25])
                    if width==41:
                        source[::2]=PROSE[30:]+PROSE[30:32]
                    wires.append([(source[i]+(3+i%5)*(1+t%5))%83
                                  for t,i in enumerate(route(25,d,inv))])
                packets.append(wires)
s=' '.join(map(str,PROSE))+'\n'
for p in packets+[rows]:
    s+=str(len(p))+'\n'+''.join(' '.join(map(str,[len(row)]+row))+'\n' for row in p)
lines=subprocess.check_output([binary],input=s,text=True).splitlines()
summary=[list(map(int,r.split())) for r in lines]
assert len(summary)==12
report=dict(controls=len(packets),rows=summary,seconds=time.monotonic()-start)
print(report)
(OUT/'paired_windows.json').write_text(json.dumps(report,indent=1)+'\n')
