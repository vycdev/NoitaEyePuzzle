"""Small independent proof of the free-tape exclusion, standard library only.
Run python3 -B scripts/work/W734/short.py. No native solver or inferred text.
"""
import csv
from itertools import combinations
from pathlib import Path


def load():
    names='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    data={name:[] for name in names}
    path=Path(__file__).resolve().parents[3]/'data/derived/trigrams.csv'
    with path.open() as f:
        for record in csv.DictReader(f):
            v=data[record['message']]
            assert int(record['index'])==len(v)
            v.append(int(record['digits_base5'],5))
    return list(data.values())


def possible(rows,group):
    # Every compressed subsequence must be a prefix of one word.
    common=[]
    for row in rows:
        last=None
        i=0
        for x in row:
            if x not in group or x==last:
                continue
            if i==len(common):
                common.append(x)
            elif x!=common[i]:
                return False
            last=x
            i+=1
    return True


def short(rows,n=83):
    # A triple cannot pass if any of its pairs fails.
    pairs={g for g in combinations(range(n),2) if possible(rows,g)}
    triples=sum(possible(rows,g) for g in combinations(range(n),3)
                if all(h in pairs for h in combinations(g,2)))
    return len(pairs),triples,(n-triples+1)//2


def tape(rows,c,g):
    # A finite search on the uneaten suffixes of the required events.
    # A transition deleting no event cannot help with arbitrary tapes.
    first=None if c==1 else 5
    initial=tuple(tuple((x,r[t-1] if t>c else first)
                        for t,x in enumerate(r) if t>=c and x in g) for r in rows)
    stack=[initial]
    seen=set()
    while stack:
        state=stack.pop()
        if state in seen:
            continue
        seen.add(state)
        if not any(state):
            return True
        for z in g:
            nxt=[]
            for row in state:
                if not row or z==row[0][1]:
                    nxt.append(row)
                elif z==row[0][0]:
                    nxt.append(row[1:])
                else:
                    break
            else:
                stack.append(tuple(nxt))
    return False


def verify(data,c):
    words=[r[c-int(c==3):] for r in data]
    sizes=short(words)
    assert sizes[1]<4  # any four cards contain four distinct triples
    checked=[]
    for k in (1,2,3):
        live=[g for g in combinations(range(83),k) if possible(words,g)]
        if k>1:
            assert len(live)==sizes[k-2]
        checked.append(sum(tape(data,c,g) for g in live))
    assert checked==[83,0,0]
    return sizes,checked


if __name__=='__main__':
    data=load()
    for c in (1,3):
        print(c,verify(data,c))
