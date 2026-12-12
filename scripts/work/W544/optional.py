import json
import random
import subprocess
import time
from pool import row
from screen import BULK, OUT, eyes, verse, write, digest
from replay import parse


def packet(q):
    def code(c):
        return ord(c) if q else ord(c)+(0 if c in 'AEIOU' else 128 if c=='Y' else 0 if c in 'ÄÖ' else 256)
    for i in range(24):
        rng=random.Random(int(digest(f'W544|optional|{i}'.encode()),16))
        s='BAK'+''.join(rng.choices('AEIOUYÄÖKTRS',k=47))
        a=[]
        for j,c in enumerate(s):
            if c in 'AEIOU' or (c in 'YÄÖ' and rng.randrange(2)):
                a.append(80)
            a.append(j)
        b=a[:]
        b[0],b[1]=b[1],b[0]
        assert all(x!=z for x,z in zip([66]+b,b))
        yield row(list(map(code,s)))
        yield row(a)
        yield row(b)
    yield from map(row,eyes())
    yield ' '.join(str(a[0]) for a in json.loads((OUT/'demand.json').read_text())['FIV'])
    if q:
        for tags in parse('FI'):
            yield row([ord(c) for c,j in tags])
    else:
        for s in verse('FI'):
            yield row([code(chr(x//4)) for x in s])


if __name__=='__main__':
    tic=time.perf_counter()
    wire='\n'.join(r for q in range(2) for r in packet(q))+'\n'
    output=subprocess.check_output([BULK/'optional'],text=True,input=wire)
    print(output,time.perf_counter()-tic)
    rows=[list(map(int,r.split())) for r in output.splitlines()]
    assert len(rows)==2 and rows[0][:-1]==rows[1][:-1]
    write('optional',rows)
