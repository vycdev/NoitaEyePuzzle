"""Standalone restricted proof for W816. Run from anywhere with Python 3."""
import csv
import json
from itertools import product
from pathlib import Path
from time import process_time

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/work/W816'
P=2147483647
PANELS='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
KEYS=('NOITA','SAMPO','LUMIKKI','SALAKIELI','KIRJOKANSI','TAIVAANNUPPI',
      'KORTITRIIMUJA','EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE')
IDS=(6,7,12,13,20,21,22,23,38,39,46,47)
SHORT=[(0,85),(7,91),(8,33),(1,84),(5,58),(3,6),(4,6),(5,6),(8,69),
       (3,70),(4,104),(5,44),(4,83),(7,57),(8,65)]
FULL=SHORT+[(6,21),(7,21),(8,21)]

def wires():
    w=[[] for _ in PANELS]
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            v=w[PANELS.index(record['message'])]
            assert len(v)==int(record['index'])
            v.append(int(record['digits_base5'],5))
    return w

def draw(n,i):
    a=234899046*pow(16807,i,P)%P
    q,r=divmod(a*(n-1),P)
    return q+int(2*r>P)

def positions(n,start,count):
    swaps=[(n-1-j,draw(n-j,start+j+1)) for j in range(count)]
    def end(x):
        for a,b in swaps:
            if x==a:x=b
            elif x==b:x=a
        return x
    return [end(i) for i in range(n)]

def rowbank(stop,inverse,m):
    loc=positions(83,0,min(82,stop))
    B=sorted(range(83),key=loc.__getitem__)
    Q=[]
    for r in range(m+1):
        where=positions(82,stop+81*r,81)
        Q.append(where if inverse else sorted(range(82),key=where.__getitem__))
    K=[draw(m,stop+(m+1)*81+t+1) for t in range(136)]
    return B,Q,K

def check(w):
    used=set()
    by_id=[]
    first=[]
    prefixes=[]
    for cid,(stop,inv,m,spread,f) in enumerate(product((9,82,83),(False,True),(27,30),(False,True),(1,3))):
        B,Q,K=rowbank(stop,inv,m)
        assert B[74:]==[msg[0] for msg in w]
        C=[82*j//m if spread else j for j in range(m)]
        def letters(g,r):
            deck=B[:]
            deck.remove(g)
            return [deck[Q[r][x]] for x in C]
        def requirement(p,i):
            g,h=w[p][i-1],w[p][i-2]
            return (g,h),{v for v in range(m) if w[p][i] in letters(g,(v+K[i-f])%m)}
        conflicts=[]
        groups={}
        for p,i in SHORT if cid in IDS else FULL:
            key,S=requirement(p,i)
            groups.setdefault(key,set(range(m))).intersection_update(S)
        for key,S in groups.items():
            if not S:conflicts.append(key)
        assert conflicts
        by_id.append(conflicts)
        if cid not in IDS:continue
        available={}
        for i in range(f+1,max(map(len,w))):
            for p,msg in enumerate(w):
                if i>=len(msg):continue
                if i==2:
                    key=(msg[1],B[0])
                    S={v for v in range(m) if msg[2] in letters(msg[1],(v+K[1])%m)}
                else:key,S=requirement(p,i)
                left=available.setdefault(key,set(range(m)))
                left&=S
                if not left:break
            else:continue
            first.append([cid,i,*key])
            break
        for word,e in product(KEYS,(1,-1)):
            alphabet=''.join(dict.fromkeys(word+'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '))
            H=[ord(word[B.index(g)%len(word)])%30 for g in range(83)]
            function=bytes((a+e*b)%30 for a in H for b in H)
            used.add((cid,alphabet,function))
            texts=[]
            for msg in w:
                current=B[0] if f==1 else msg[2]
                older=None
                text=''
                for t,value in enumerate(msg[f:]):
                    r=30 if t==0 else (function[current*83+older]+K[t])%30
                    outputs=letters(current,r)
                    if value not in outputs:break
                    text+=alphabet[outputs.index(value)]
                    older,current=current,value
                assert len(text)<len(msg)-f
                texts.append(text)
            prefixes.append([word,e,texts,[]])
    return by_id,first,prefixes,len(used)

def main():
    t=process_time()
    w=wires()
    conflicts,first,prefixes,n=check(w)
    assert len(first)==12 and n==192
    # Compare only after completing the standalone calculation.
    report=json.loads((OUT/'main.json').read_text())['packets']['eyes']
    assert prefixes==[lit for row in report for lit in row['literal']]
    compact=json.loads((OUT/'compact.json').read_text())['eyes']
    for section in ('twelve','all'):
        for row in compact[section]['evidence']:
            assert (row['g'],row['h']) in conflicts[row['cid']]
    result=dict(conflicts=conflicts,first=first,unique=n,attempts=len(prefixes)*9)
    dest=OUT/'proof.json'
    if dest.exists():
        old=json.loads(dest.read_text());old.pop('cpu')
        assert old==json.loads(json.dumps(result))
    else:
        dest.write_text(json.dumps(dict(**result,cpu=process_time()-t))+'\n')
    print('All checks passed.',first,process_time()-t)

if __name__=='__main__':main()
