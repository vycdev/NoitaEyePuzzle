"""Small standalone W834 replay. Python standard library, no repository imports.
Run from anywhere. Reads just trigrams.csv and the W834 claims being checked.
No word vectors, row assignments or recovered text are written.
"""
import csv
import json
from collections import defaultdict, Counter
from itertools import product, combinations
from pathlib import Path
from time import monotonic

ROOT=Path(__file__).resolve().parents[3]
RESULTS=ROOT/'results/work/W834'
NAMES='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
WORDS='NOITA SAMPO LUMIKKI SALAKIELI KIRJOKANSI TAIVAANNUPPI KORTITRIIMUJA EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE'.split()


def data():
    wires=[[] for _ in NAMES]
    with (ROOT/'data/derived/trigrams.csv').open() as stream:
        for record in csv.DictReader(stream):
            panel=wires[NAMES.index(record['message'])]
            assert int(record['index'])==len(panel)
            panel.append(int(record['digits_base5'],5))
    return wires


def stream():
    p=2147483647
    s=234899046
    while True:
        s=16807*s%p
        yield s


def rounded(s,k):
    return (2*s*k+2147483647)//4294967294


def shuffle(draws,n,count):
    # Remove one selected element on each draw, moving the former last
    # element into the vacancy. Selected cards form the tail in reverse.
    pool=list(range(n))
    tail=[]
    for _ in range(count):
        j=rounded(next(draws),len(pool)-1)
        tail.insert(0,pool[j])
        pool[j]=pool[-1]
        pool.pop()
    return pool+tail


def bank(stop,inverse,m,spread):
    draws=stream()
    deck=shuffle(draws,83,min(82,stop))
    if stop==83:
        next(draws)
    rows=[]
    for j in range(m+1):
        order=shuffle(draws,82,81)
        cols=[i*82//m if spread else i for i in range(m)]
        rows.append([order.index(c) if inverse else order[c] for c in cols])
    tape=[rounded(next(draws),m-1) for t in range(136)]
    return deck,rows,tape


def check_cost(M,groups,n):
    """First check for a direct contradiction. Otherwise find the least support
    of a digit vector about zero by explicit intersections on the changed places.
    This data set needs at most three positions. Return -1 on a local failure.
    """
    lines=[]
    hits=[]
    single_choices=1
    for line in groups.values():
        merged={}
        for t,s in line.items():
            pos=t%n
            merged[pos]=merged.get(pos,s)&s
        if not all(merged.values()):
            return -1
        if len(merged)==1:
            single_choices*=len(next(iter(merged.values())))
        else:
            lines.append(merged)
            if not set.intersection(*merged.values()):
                hits.append(tuple(merged))
    assert hits and single_choices>2**2637
    possible={frozenset(choices) for choices in product(*hits)}
    tried=0
    for cost in range(1,4):
        for essential in possible:
            if len(essential)>cost:
                continue
            for extra in combinations(sorted(set(range(n))-essential),cost-len(essential)):
                sites=sorted(essential.union(extra))
                allowed={i:set(range(1,M)) for i in sites}
                together=[]
                for line in lines:
                    active=line.keys() & allowed.keys()
                    if not active:
                        continue
                    if len(active)>1:
                        together.append(line)
                    fixed=[s for i,s in line.items() if i not in active]
                    if not fixed:
                        continue
                    base=set.intersection(*fixed)
                    for i in active:
                        allowed[i]&={(x-u)%M for x in line[i] for u in base}
                    if not all(allowed.values()):
                        break
                else:
                    for assignment in product(*allowed.values()):
                        tried+=1
                        assert tried<=1000000
                        y=dict(zip(sites,assignment))
                        if all(set.intersection(*({(r-y.get(i,0))%M for r in s}
                                                  for i,s in row.items())) for row in together):
                            return cost
    raise AssertionError('No correction of size at most three')


def run():
    assert __debug__
    w=data()
    literals=json.loads((RESULTS/'literal.json').read_text())
    claimed=json.loads((RESULTS/'periods.json').read_text())['eyes']
    long=json.loads((RESULTS/'departures.json').read_text())['eyes']
    short=json.loads((RESULTS/'main.json').read_text())['eyes']
    totals=Counter()
    for cid,(stop,inv,m,spread,f) in enumerate(product((9,82,83),(0,1),(27,30),(0,1),(1,3))):
        deck,rows,d=bank(stop,inv,m,spread)
        assert deck[74:]==[msg[0] for msg in w]
        rank={v:i for i,v in enumerate(deck)}
        begins=defaultdict(list)
        panels=[]
        groups=defaultdict(dict)
        for msg in w:
            seq=[deck[0] if f==1 else msg[2]]+msg[f:]
            history=[]
            for t,x in enumerate(seq[1:]):
                g,h=seq[t],seq[t-1] if t else None
                assert g!=x
                y=rank[x]-int(rank[g]<rank[x])
                history.append((g,h,y))
                legal={r for r in range(m+(t==0)) if y in rows[r]}
                begins[tuple(seq[:t+1])].append(legal)
                if t:
                    choices={(r-d[t])%m for r in legal}
                    pair=groups[g,h]
                    pair[t]=pair.get(t,choices)&choices
            panels.append(history)
        # Entire literal menu, including cells failing an opening split.
        actual=[]
        for word,sign in product(WORDS,(1,-1)):
            alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if m==30 else '')+' '
            key=''.join(dict.fromkeys(c for c in word+alphabet if c in alphabet))
            def code(i):
                return ord(word[i%len(word)])
            texts=[]
            for history in panels:
                text=''
                for t,(g,h,y) in enumerate(history):
                    r=m if not t else (code(rank[g])+sign*code(rank[h])+d[t]+code(t))%m
                    if y not in rows[r]:
                        break
                    text+=key[rows[r].index(y)]
                assert len(text)<len(history)
                texts.append(text)
                totals['prefixes']+=1
            actual.append([word,sign,texts,[]])
        assert ['eyes',cid,actual]==literals[cid]
        if any(not set.intersection(*s) for s in begins.values()):
            totals['split']+=1
            assert str(cid) not in claimed
            continue
        z=claimed[str(cid)]
        report=next(r for r in short if r['cid']==cid)
        for word in WORDS:
            ok=all(set.intersection(*({(x-ord(word[t%len(word)]))%m for x in s}
                                      for t,s in line.items())) for line in groups.values())
            assert ok==(report['tests'][word]['status']=='yes')
            totals['fixed']+=ok
        for n in range(2,14):
            table={}
            for (g,h),line in groups.items():
                for t,s in line.items():
                    entry=rank[g]%n,rank[h]%n,t%n
                    table[entry]=table.get(entry,s)&s
            assert not all(table.values())
            totals['slot']+=1
        T=max(map(len,panels))-1
        assert T==z['T']
        for n in range(1,T+1):
            cost=check_cost(m,groups,n)
            if n in z['bad']:
                assert cost<0
            elif n<=12:
                assert cost==z['decisions'][str(n)][1]
            else:
                assert cost==long[str(cid)][str(n)][0]
            totals[str(cost)]+=1
    return totals


if __name__=='__main__':
    t=monotonic()
    print(run(),monotonic()-t)
