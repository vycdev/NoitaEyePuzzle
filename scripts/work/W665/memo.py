"""Final cross-check and capped-window resolution."""
from collections import Counter, defaultdict
from itertools import product
import json
import subprocess
import sys
import time
import primary as p
from audit665 import parse
from exchange import grams


def verify(x,y):
    n=len(x)
    assert len(y)==n and x[:3]==y[:3] and x[-3:]==y[-3:]
    assert sum(a!=b for a,b in zip(x,y))>=n//4
    assert Counter(grams(x,4))==Counter(grams(y,4))
    assert set(grams(x,n//4+1)).isdisjoint(grams(y,n//4+1))


def run(cases):
    response=subprocess.run([p.BULK/'memo'],input='\n'.join(cases)+'\n',
                            text=True,stdout=subprocess.PIPE,check=True)
    for x,line in zip(cases,response.stdout.splitlines()):
        state,calls,size,y=line.split()
        if state=='Y':
            verify(x,y)
        else:
            assert state in ('N','C') and y=='-'
        yield state,int(calls),int(size),y


def tiny():
    cases=[''.join(t) for t in product('AB',repeat=16)]
    groups=defaultdict(list)
    for x in cases:
        key=(x[:3],x[-3:],tuple(sorted(grams(x,4))))
        groups[key].append(x)
    allowed=set()
    for words in groups.values():
        sub={x:set(grams(x,5)) for x in words}
        for x in words:
            if any(not sub[x].intersection(sub[y]) and sum(a!=b for a,b in zip(x,y))>=4
                   for y in words):
                allowed.add(x)
    rows=list(run(cases))
    assert len(rows)==len(cases)
    assert all(row[0]==('Y' if x in allowed else 'N') for x,row in zip(cases,rows))
    print(len(cases),len(allowed))
    p.save(p.OUT/'memo_tiny.json',dict(word_count=len(cases),positive=len(allowed)))


def main():
    before=time.process_time()
    if sys.argv[1:]==['tiny']:
        tiny()
    else:
        book=parse()
        decisions=defaultdict(list)
        for mode in '01':
            for line in (p.BULK/f'paths{mode}.txt').open():
                if line.startswith('m'):
                    _,n,r,seq,_=line.split()
                    decisions[int(n),int(r)].append(seq)
        h={}
        for line in (p.BULK/'replayH.txt').open():
            if line.startswith('m'):
                _,r,n,_,seq=line.split()
                h[int(n),int(r)]=seq
        queries=[]
        totals={n:Counter() for n in p.N}
        for n in p.N:
            for r in range(17,51):
                f,g=decisions[n,r]
                for i,(l,m) in enumerate(zip(f,g)):
                    known='Y' if 'Y' in (l,m) else 'N' if l in 'BN' or m in 'BN' else '?'
                    totals[n][known]+=1
                    if l in '?C' or m in '?C':
                        queries.append((known!='?',n,r,i,known))
        queries.sort()
        texts=[book[r][i:i+n] for _,n,r,i,_ in queries]
        audit=json.loads((p.OUT/'paths.json').read_text())
        for n in p.N:
            assert totals[n]['?']==audit['results'][str(n)]['counts'].get('UNKNOWN',0)
        data=[]
        witnesses={}
        for row,(_,n,r,i,known) in zip(run(texts),queries):
            state,calls,size,y=row
            assert known=='?' or state in ('C',known)
            if (ord(h[n,r][i])-65)&4:
                assert state!='N'
            if state=='Y':
                witnesses.setdefault((n,r),[n,r,i,y])
            if known=='?' and state!='C':
                totals[n]['?']-=1
                totals[n][state]+=1
            data.append([n,r,i,known,state,calls,size])
        print(len(queries),len(data),Counter((row[3],row[4]) for row in data),totals)
        p.save(p.OUT/'memo.json',dict(combined=totals,requested=len(queries),
                                     rows=data,witnesses=list(witnesses.values())))
    print('Python CPU',time.process_time()-before)


if __name__=='__main__':
    main()
