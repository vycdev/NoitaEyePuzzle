"""E: certify log intervals, check finite fixtures and average exact ranks."""
from collections import defaultdict
from itertools import product
from math import prod, fsum
import json
import subprocess
import time

import audit665 as audit
import primary as p
from triples import size


def logfloor(z):
    # Bound fixed point repeated squaring outwards. Tests every output bit.
    scale = 1<<128
    ans = z.bit_length()-1
    lo = hi = z*scale >> ans
    for _ in range(30):
        lo = lo*lo//scale
        hi = (hi*hi+scale-1)//scale
        ans *= 2
        if lo>=2*scale:
            lo,hi = lo//2,(hi+1)//2
            ans += 1
        else:
            assert hi<2*scale
    return ans


def tiny(model):
    frames = defaultdict(list)
    for n in range(4,9):
        for letters in product('THE',repeat=n):
            x = ''.join(letters)
            frames[(x[0],x[-1],tuple(sorted(zip(x,x[1:]))))].append(x)
    rows = []
    for group in frames.values():
        probabilities = [audit.rational(x,model) for x in group]
        for x,v in zip(group,probabilities):
            rows.append((x,[len(group),sum(q>v for q in probabilities),probabilities.count(v)]))
    return rows


def main():
    before = time.process_time()
    book = audit.parse()
    model = audit.model(book)
    limit = max(model[1].values())+26
    values = [0]+[logfloor(i) for i in range(1,limit+1)]
    fixtures = tiny(model)
    pairs = json.loads((p.BULK/'pairs32.json').read_text())
    windows = [book[i][j:j+32] for i,j,*_ in pairs]
    sizes = [size(x,1) for x in windows]
    lines = [str(limit),' '.join(map(str,values))]+[book[i] for i in range(1,17)]
    lines.extend(f'{-i-1} {x}' for i,(x,_) in enumerate(fixtures))
    lines.extend(f'{i} {windows[i]}' for i in sorted(range(256),key=sizes.__getitem__))
    data = subprocess.run([p.BULK/'short'],input='\n'.join(lines)+'\n',
                          stdout=subprocess.PIPE,text=True,check=True)
    records = {}
    seen = 0
    for line in data.stdout.splitlines():
        i,t,b,e,c,left,right = map(int,line.split())
        if i<0:
            assert fixtures[-1-i][1]==[t,b,e]
            seen += 1
        else:
            assert t==sizes[i] and t>=b+e and e>=1
            records[i]=dict(size=t,better=b,equal=e,borderline=c,
                            forward_nodes=left,reverse_nodes=right)
    assert seen==len(fixtures)
    report = dict(complete=len(records),tiny=seen,possible=sum(sizes),
                  visited=sum(row['size'] for row in records.values()))
    missing = (256-len(records))/256
    for key in ('better','equal','at_least','changed_at_least','identity'):
        def mass(r):
            return dict(better=r['better'],equal=r['equal'],at_least=r['better']+r['equal'],
                        changed_at_least=r['better']+r['equal']-1,identity=1)[key]
        probabilities = [mass(r)/r['size'] for r in records.values()]
        report[key] = dict(one=fsum(probabilities)/256,
                           bank=fsum(1-(1-z)**1024 for z in probabilities)/256,
                           missing=missing)
        if not missing:
            report[key]['zero'] = prod(1-z for z in probabilities)
    print(report,'Python CPU',time.process_time()-before)
    p.save(p.OUT/'short.json',dict(report=report,rows=records,sizes=sizes))


if __name__ == '__main__':
    main()
