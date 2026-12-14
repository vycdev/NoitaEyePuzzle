"""F. Census of distinct single-exchange alternatives on primary starts."""
from collections import Counter
import json
from math import fsum
import subprocess
import time

import primary as p
import audit665 as audit
from exchange import grams, moves
from short import logfloor


def check(text,d,tables):
    # Reconstruct from the arriving characters (the C++ uses departing
    # characters) and check every distinct output against its n-gram table.
    tally = Counter()
    for i,j,k,l in moves(text,d):
        a,b,c,e = i+d,j+d,k+d,l+d
        y = text[:a]+text[c:e]+text[b:c]+text[a:b]+text[e:]
        if 4*sum(u!=v for u,v in zip(y,text))>=len(text):
            tally[y] += 1
    unique,weighted = [0]*3,[0]*3
    source = audit.rational(text,tables)
    gramset = sorted(grams(text,d+1))
    for seq,multiplicity in tally.items():
        assert sorted(grams(seq,d+1))==gramset
        z = audit.rational(seq,tables)
        pos = 1+(source>z)-(source<z)
        unique[pos] += 1
        weighted[pos] += multiplicity
    return unique+weighted


def aggregate(n,rows):
    eligible = [(rid,c) for rid,c in rows if sum(c)]
    def rate(j):
        return fsum((v[j+2]+.5*v[j+1])/sum(v[j:j+3]) for _,v in eligible)/len(eligible)
    pairs = [(r,[(2*v[2]+v[1])/sum(v[:3])]) for r,v in eligible]
    estimate = p.summarize(pairs,n,['move'])['move']
    assert abs(rate(0)-estimate['rate'])<1e-12
    return dict(eligible=len(eligible),unique=sum(sum(v[:3]) for _,v in eligible),
                cuts=sum(sum(v[3:]) for _,v in eligible),
                tie=fsum(v[1]/sum(v[:3]) for _,v in eligible)/len(eligible),
                win=rate(0),win_by_cut=rate(3),ci=estimate['ci'])


def main():
    before = time.process_time()
    book = audit.parse()
    tables = audit.model(book)
    limit = max(tables[1].values())+26
    lines = [str(limit),'0 '+' '.join(str(logfloor(i)) for i in range(1,limit+1))]
    lines.extend(book[i] for i in range(1,17))
    inputs = {}
    for n in p.N:
        data = json.loads((p.BULK/f'pairs{n}.json').read_text())
        inputs[n] = [(r,s,book[r][s:s+n]) for r,s,*_ in data]
        lines.extend(x for r,s,x in inputs[n])
    result = subprocess.run([p.BULK/'random_move'],input='\n'.join(lines)+'\n',
                            text=True,capture_output=True)
    print(result.stderr,flush=True)
    result.check_returncode()
    rows = iter(result.stdout.splitlines())
    output = {}
    for n,items in inputs.items():
        flags = {}
        for line in (p.BULK/f'exchange{n}.txt').read_text().splitlines():
            if line.startswith('f'):
                _,r,values = line.split()
                flags[int(r)] = values
        tally = {1:[],2:[]}
        for i,(r,s,x) in enumerate(items):
            for d in (1,2):
                counts = list(map(int,next(rows).split()))
                if i<2:
                    assert check(x,d,tables)==counts
                if d==2:
                    mask = ord(flags[r][s])-33
                    assert bool(sum(counts))==bool(mask&2)
                    assert bool(counts[0])==bool(mask&16)
                    assert bool(counts[1])==bool(mask&8)
                tally[d].append((r,counts))
        stats = {d:aggregate(n,v) for d,v in tally.items()}
        output[n] = dict(stats=stats,rows=tally)
        print(n,stats,flush=True)
    assert next(rows,None) is None
    p.save(p.OUT/'moves.json',output)
    print('Python CPU',time.process_time()-before)


if __name__ == '__main__':
    main()
