"""Generate independent inputs from physical cards and verify the pool predicates."""
import csv
import json
import subprocess
from collections import Counter
from itertools import product
from math import gcd
from time import perf_counter

from rows import (DEAL,NUM,BOOKS,EN,FI,OUT,GEN,save,receipt,json_data)
from physical import csv_data,prepare,shuffle

STOPS = (9,82)
BASES = ('N','D')
DRAWS = ('R','F')
STARTS = (1,2,3,16,25)
STEPS = tuple(i for i in range(1,41) if gcd(i,82)==1)
ALL = (1<<(82*len(STEPS)))-1


def book_bits():
    bits = [0]*82
    for j,d in enumerate(STEPS):
        for x in range(82):
            for i in range(37):
                bits[(x+d*i)%82] |= 1<<(j*82+x)
    assert len(STEPS)==20 and all(bin(v).count('1')==740 for v in bits)
    return bits


def bank(stop,base,mode):
    d,s = prepare(stop)
    labels = d if base=='D' else NUM
    states = []
    for _ in NUM:
        states.append(s)
        s = shuffle(list(range(82)),s,mode)
    pool = []
    for g in NUM:
        init = [x for x in labels if x!=g]
        group = []
        for before in states:
            cards = init.copy()
            shuffle(cards,before,mode)
            group.append(cards)
        pool.append(group)
    return pool


def observations(wires,start,first):
    needed = [set() for _ in NUM]
    for wire in wires:
        last = start-1
        for g in NUM:
            hits = [i for i in range(last,len(wire)-1) if wire[i]==g]
            for i in (hits[:1] if first else hits):
                needed[g].add(wire[i+1])
    return needed


def avail(pool,needed,bits):
    possible = []
    for g,targets in enumerate(needed):
        choices = 0
        for row in pool[g]:
            options = ALL
            for x in targets:
                options &= bits[row.index(x)]
                if not options:
                    break
            choices |= options
        possible.append(choices)
    return possible


def mock(pool,book,text,step,offset):
    alphabet = [(offset+j*step)%82 for j in range(len(book))]
    wires = []
    for m in range(9):
        line = [DEAL[m]]
        for x in text:
            g = line[-1]
            cards = pool[g][(19*g+32)%83]
            line.append(cards[alphabet[book.index(x)]])
        wires.append(line)
    return wires


def primary():
    bits = book_bits()
    counts = Counter()
    for stop,base,mode in product(STOPS,BASES,DRAWS):
        pool = bank(stop,base,mode)
        for book,text,step,offset in ((BOOKS['ENfirst'],EN,1,71),(BOOKS['FIlast'],FI,37,29)):
            w = mock(pool,book,text,step,offset)
            for first in (True,False):
                a = avail(pool,observations(w,1,first),bits)
                assert all(x>>(STEPS.index(step)*82+offset)&1 for x in a)
                counts['prose'] += 1
    return bits,counts


def emit(bits):
    wires = json_data()
    assert wires==csv_data()
    sets = {(c,f):observations(wires,c,f) for c in STARTS for f in (True,False)}
    with (GEN/'pool.txt').open('w') as stream:
        for w in wires:
            print(len(w),*w,file=stream)
        for stop,base,mode in product(STOPS,BASES,DRAWS):
            pool = bank(stop,base,mode)
            for c,f in sets:
                a = avail(pool,sets[c,f],bits)
                for x in a:
                    print(format(x,'01640b'),file=stream)


def main():
    before = perf_counter()
    bits,counts = primary()
    then = perf_counter()
    emit(bits)
    done = perf_counter()
    binary = GEN/'pools'
    with (GEN/'pool.txt').open() as f, (OUT/'pools.csv').open('w') as out:
        r = subprocess.run([binary],stdin=f,stdout=out,stderr=subprocess.PIPE,check=True)
    stats = json.loads(r.stderr)
    results = list(csv.DictReader((OUT/'pools.csv').open()))
    assert len(results)==100
    stats.update(controls=counts,seconds=[then-before,done-then,perf_counter()-done],
                 bulk=receipt(GEN/'pool.txt'))
    save('pools.json',stats)
    print(stats)


if __name__=='__main__':
    main()
