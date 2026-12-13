"""Replays both alphabets. Python control and E checks, then C++ census."""
import json
import os
from pathlib import Path
import subprocess
import time
from prose import (LETTERS, PROSE, PRINTED, tapes, compatible, check, table, windows)
from deal import OUT,BULK,inputs,audit_books,route,ALPHABET
from replay603 import from_csv

start=time.monotonic()
tmp=BULK/'tmp'
tmp.mkdir(exist_ok=True,parents=True)
binary=BULK/'prose_native'
subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17',
                '-O3',str(Path(__file__).with_suffix('.cpp')),'-o',str(binary)],
               env=dict(os.environ,TMPDIR=str(tmp),CLANG_MODULE_CACHE_PATH=str(tmp)),check=True)
report={'controls':check(),'prose':''.join(ALPHABET[i] for i in PROSE)}
rows=inputs()[2]
assert rows==from_csv()
prior=json.loads((OUT/'windows.json').read_text())
for before,d,inv,_,_,n,c in prior['rows']:
    k=(PRINTED[0][0],d,inv,before)
    seq=tapes(rows,k,table(LETTERS))
    assert compatible([list(windows(r,n)) for r in seq],False)==c
    assert not compatible([list(windows(r,n+1)) for r in seq],True)
packets=[]
for book in audit_books().values():
    for order,d,inv,before in PRINTED:
        wires=[]
        for j in range(3):
            source=list(book[j+1][:25])
            source[::2]=PROSE[30:]+PROSE[30:32]
            wires.append([(source[i]+[0,82,35,3,44][(i if before else t)%5])%83
                          for t,i in enumerate(route(25,d,inv,order))])
        packets.append(wires)
s=' '.join(map(str,PROSE))+'\n'
for p in packets+[rows]:
    s+=str(len(p))+'\n'+''.join(' '.join(map(str,[len(row)]+row))+'\n' for row in p)
lines=subprocess.check_output([binary],input=s,text=True).splitlines()
for line in lines:
    w,size,peak,*counts=map(int,line.split())
    assert len(counts)==size*16 and sum(counts)>0
    key='sprite' if size==1 else 'all'
    summary=dict(peak=peak,triples=sum(counts),passing=sum(v>0 for v in counts))
    print(w,key,summary)
    report.setdefault(str(w),{})[key]=dict(summary,counts=counts)
assert len(lines)==4
report['seconds']=time.monotonic()-start
print(report['seconds'])
(OUT/'prose.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
