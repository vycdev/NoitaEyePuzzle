"""Histogram of the J 25-cell matches by forced punctuation count."""
import json
import os
from pathlib import Path
import subprocess
import time
from deal import OUT,BULK,inputs,audit_books,route,pile
from replay603 import from_csv
from prose import PROSE

start=time.monotonic()
tmp=BULK/'tmp'
tmp.mkdir(exist_ok=True,parents=True)
binary=BULK/'punctuation'
subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17',
                '-O3',str(Path(__file__).with_suffix('.cpp')),'-o',str(binary)],
               env=dict(os.environ,TMPDIR=str(tmp),CLANG_MODULE_CACHE_PATH=str(tmp)),check=True)
rows=inputs()[2]
assert rows==from_csv()
routes=[(d,r) for d in (1,2,3) for r in (False,True)]
packets=[]
books=audit_books()
for punct in (False,True):
    for book in books.values():
        for d,inv in routes:
            wires=[]
            for j in range(3):
                source=list(book[j+1][:25])
                if punct:
                    source[::5]=PROSE[30:35]
                wires.append([(source[i]+(3+i%5)*(1+t%5))%83
                              for t,i in enumerate(route(25,d,inv))])
            packets.append((wires,d,inv))
packets.extend((rows,d,inv) for d,inv in routes)
s=' '.join(map(str,PROSE))+'\n'
for packet,d,inv in packets:
    for wire in packet:
        path=pile(list(range(len(wire))),d,not inv)
        assert path==route(len(wire),d,not inv)
        s+=str(len(path))+' '+' '.join(f'{(t%5)*5+i%5} {wire[t]}' for i,t in enumerate(path))+'\n'
lines=subprocess.check_output([binary],input=s,text=True).splitlines()
hist=[list(map(int,line.split())) for line in lines[1:]]
expected=json.loads((OUT/'paired_windows.json').read_text())['rows'][6:]
assert len(hist)==6
summary=[]
for counts,prior in zip(hist,expected):
    assert len(counts)==76 and sum(counts)==prior[-1] and counts[0]==0
    summary.append([next(i for i,v in enumerate(counts) if v),sum(counts[:4]),sum(counts[:7])])
report=dict(controls=lines[0],hist=hist,summary=summary,seconds=time.monotonic()-start)
print(summary,lines[0],report['seconds'])
(OUT/'punctuation.json').write_text(json.dumps(report,indent=1)+'\n')
