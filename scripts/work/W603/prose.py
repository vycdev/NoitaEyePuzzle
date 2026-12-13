"""Simultaneous-window obstruction with non-contiguous allowed ranks."""
from functools import lru_cache
import itertools
import json
import time

from deal import ALPHABET, D, OUT, route, pile, inputs, audit_books
from replay603 import from_csv

ORDERS = list(itertools.permutations(range(5)))
KEYS = list(itertools.product(ORDERS,range(1,5),(False,True),(False,True)))
PRINTED = [k for k in KEYS if k[0]==D]
LETTERS = list(range(30))
PROSE = LETTERS+[ALPHABET.index(c) for c in ".,:;!?'\"-()"]


def table(allowed):
    word = sum(1<<(-x%83) for x in allowed)
    return [((word<<v)|(word>>(83-v))) & ((1<<83)-1) for v in range(83)]


def tapes(wires,key,tab):
    order,d,inv,before=key
    seq=[]
    for wire in wires:
        read=route(len(wire),d,not inv,order)
        seq.append([((i if before else t)%5,tab[wire[t]]) for i,t in enumerate(read)])
    return seq


def windows(row,n):
    for start in range(len(row)-n+1):
        m=[(1<<83)-1]*5
        for phase,bits in row[start:start+n]:
            m[phase]&=bits
            if not m[phase]:
                break
        else:
            yield m


def compatible(bank,early):
    total=0
    for a,b,c in itertools.combinations((v for v in bank if v),3):
        for x,y in itertools.product(a,b):
            z=[i&j for i,j in zip(x,y)]
            if all(z):
                for w in c:
                    if all(i&j for i,j in zip(z,w)):
                        if early:
                            return 1
                        total+=1
    return total


def independent(wires,key,allowed,n):
    order,d,inv,before=key
    palette=set(allowed)

    @lru_cache(None)
    def single(group):
        if not group:
            return True
        anchor=group[0]
        return any(all((v-anchor+a)%83 in palette for v in group[1:]) for a in allowed)

    def valid(groups):
        return all(single(tuple(g)) for g in groups)

    bank=[]
    for wire in wires:
        row=pile(list(enumerate(wire)),d,not inv,order)
        # Reuse each interval's bad prefixes via failure at its first bad phase.
        candidates=[]
        for start in range(len(row)-n+1):
            groups=[[] for _ in range(5)]
            for i in range(start,start+n):
                t,v=row[i]
                groups[(i if before else t)%5].append(v)
            if valid(groups):
                candidates.append(groups)
        if candidates:
            bank.append(candidates)
    total=0
    for a,b,c in itertools.combinations(bank[::-1],3):
        for x,y in itertools.product(a,b):
            xy=[i+j for i,j in zip(x,y)]
            if valid(xy):
                total+=sum(valid([i+j for i,j in zip(xy,z)]) for z in c)
    return total


def check():
    count=0
    for book in audit_books().values():
        for key in PRINTED:
            order,d,inv,before=key
            wires=[]
            for j in range(3):
                source=list(book[j+1][:25])
                source[::2]=(PROSE[30:]+PROSE[30:32])
                wire=[]
                for t,i in enumerate(route(25,d,inv,order)):
                    wire.append((source[i]+[0,82,35,3,44][(i if before else t)%5])%83)
                wires.append(wire)
            bank=[list(windows(r,25)) for r in tapes(wires,key,table(PROSE))]
            assert compatible(bank,False)==independent(wires,key,PROSE,25)==1
            count+=1
    return count


def census(wires,other,allowed,menu,initial):
    tab=table(allowed)
    peak=initial
    for k in menu:
        rows=tapes(wires,k,tab)
        while compatible([list(windows(r,peak+1)) for r in rows],True):
            peak+=1
    print('checking',len(menu),len(allowed),peak,flush=True)
    counts=[]
    for k in menu:
        rows=tapes(wires,k,tab)
        for length in (peak,peak+1):
            count=compatible([list(windows(r,length)) for r in rows],False)
            assert count==independent(other,k,allowed,length)
            if length==peak:
                counts.append(count)
            else:
                assert not count
    assert sum(counts)>0
    return dict(peak=peak,triples=sum(counts),passing=sum(v>0 for v in counts),counts=counts)


def main():
    start=time.monotonic()
    report=dict(controls=check(),prose=''.join(ALPHABET[i] for i in PROSE))
    wires=inputs()[2]
    other=from_csv()
    prior=json.loads((OUT/'windows.json').read_text())
    for allowed in [LETTERS,PROSE]:
        name=str(len(allowed))
        short=census(wires,other,allowed,PRINTED,9)
        if allowed==LETTERS:
            for before,d,inv,_,_,n,c in prior['rows']:
                k=(D,d,inv,before)
                rows=tapes(wires,k,table(allowed))
                assert compatible([list(windows(r,n)) for r in rows],False)==c
                assert not compatible([list(windows(r,n+1)) for r in rows],True)
        full=census(wires,other,allowed,KEYS,short['peak'])
        print(name,short,{k:v for k,v in full.items() if k!='counts'},flush=True)
        report[name]=dict(sprite=short,all=full)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (OUT/'prose.json').write_text(json.dumps(report,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
