"""Necessary conditions for a genuine additive shift on each side."""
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
binary=BULK/'differences'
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
                    source[::13]=PROSE[30:32]
                wires.append([(source[i]+13*(i%5)+29*(t%5))%83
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
hist=[]
for line in lines:
    flat=list(map(int,line.split()))
    assert len(flat)==56
    hist.append([flat[j:j+8] for j in range(0,56,8)])
assert len(hist)==6
summary=[]
for matrix in hist:
    summary.append([sum(sum(r) for r in matrix),sum(sum(r[:4]) for r in matrix),
                    sum(sum(r[:7]) for r in matrix)])
report=dict(summary=summary,counts=hist,seconds=time.monotonic()-start)
print(summary,report['seconds'],flush=True)
(OUT/'differences.json').write_text(json.dumps(report,indent=1)+'\n')
prior=json.loads((OUT/'punctuation.json').read_text())['hist']
for m,r in zip(hist,prior):
    assert [sum(t) for t in m]==r[:7]
