"""H: audit the full C census by intervals, then check restricted moves."""
from collections import Counter
import json
import subprocess
import time

import primary as p
import audit665 as a
from exchange import grams, spell, moves, classify


def check(x,cut,tables):
    n = len(x)
    i,j,k,l = cut
    y = spell(x,2,cut)
    if max(i,j-i,k-j,l-k,n-2-l)+2>n//4:
        return 0
    bits = classify(x,2,cut,tables,a.rational(x,tables))
    if not bits&2 or set(grams(x,n//4+1)).intersection(grams(y,n//4+1)):
        return 1
    return bits


def main():
    before = time.process_time()
    book = a.parse()
    tables = a.model(book)
    data = subprocess.run([p.BULK/'blocks'],input='\n'.join(book.values())+'\n',
                          text=True,stdout=subprocess.PIPE,check=True)
    records = {n:{} for n in p.N}
    witness = {n:[] for n in p.N}
    for line in data.stdout.splitlines():
        arm,r,n,*vals = line.split()
        r,n = int(r),int(n)
        if arm=='m':
            flags,restricted = vals
            records[n][r] = ([ord(c)-65 for c in flags],[ord(c)-65 for c in restricted])
        else:
            t,s,*cut = map(int,vals)
            assert check(book[r][s:s+n],cut,tables)&(1<<t)
            witness[n].append([r,s,t,*cut])
    result = {}
    for n,runs in records.items():
        tallies = Counter()
        for line in (p.BULK/f'exchange{n}.txt').read_text().splitlines():
            if line.startswith('f'):
                _,r,flags = line.split()
                first,second = runs[int(r)]
                assert first==[(ord(z)-33)&31 for z in flags]
                assert len(first)==len(second)
                assert all(not ((b&30)&~u) for u,b in zip(first,second))
                tallies.update(second)
        pairs = json.loads((p.BULK/f'pairs{n}.json').read_text())
        for r,s,*_ in pairs[:16]:
            x = book[r][s:s+n]
            bits = 0
            for cut in moves(x,2):
                bits |= check(x,cut,tables)
            assert bits==runs[r][1][s]
        counts = [sum(v for k,v in tallies.items() if k&(1<<t)) for t in range(5)]
        result[n] = dict(counts=counts,tally=tallies,witness=witness[n])
        print(n,counts,len(witness[n]))
    p.save(p.OUT/'blocks.json',result)
    print('Python CPU',time.process_time()-before)


if __name__ == '__main__':
    main()
