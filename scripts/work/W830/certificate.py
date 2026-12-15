"""Standalone space-only W830 proof. Standard library, run at repository root."""
import bisect
import csv
import functools
import json
from pathlib import Path
import random
import re
import time
import unicodedata

def deal(seed,calls):
    b=list(range(83))
    for j in range(82,82-calls,-1):
        seed=16807*seed%2147483647
        r=(2*j*seed+2147483647)//4294967294
        b[r],b[j]=b[j],b[r]
    return bytes(b),seed

def moves(stop,sign,steps):
    b,x=deal(234899046,stop)
    s,x=deal(x,82)
    q,_=deal(x,82)
    if sign=='-': q=bytes(sorted(range(83),key=q.__getitem__))
    p={0:bytes(range(83))}
    for i in range(1,129):
        p[i]=bytes(p[i-1][j] for j in s)
        p[-i]=bytes(sorted(range(83),key=p[i].__getitem__))
    return b,q,[[p[d] for d in range(n*steps[0],n*steps[1]+1,steps[1]-steps[0])]
                 for n in range(65)]

def masks(words):
    # A sorted sequence of space positions with an end marker. Cache
    # children of visited prefixes, not every prefix in the book.
    items=sorted({tuple(i for i,c in enumerate(w) if c==' ')+(64,) for w in words})
    @functools.lru_cache(None)
    def children(left,right,depth):
        result=[]
        while left<right:
            key=items[left]
            j=key[depth]
            after=bisect.bisect_left(items,key[:depth]+(j+1,),left,right)
            result.append((j,left,after))
            left=after
        return result
    return children,len(items)

def readers(index,wire,setting):
    children,n=index
    start,q,possible=setting
    ok={61:set(),62:set(),64:set()}
    def walk(b,lo,hi,k,i,r):
        for j,l,h in children(lo,hi,k):
            for length in ok:
                if j>=length:
                    ok[length].update(range(83) if r is None else [r])
            if j==64: continue
            u=b.index(wire[j])
            for p in possible[j-i]:
                slot=p.index(u)
                if r is None or r==slot:
                    after=bytes(b[p[x]] for x in q)
                    walk(after,l,h,k+1,j+1,slot)
    walk(start,0,n,0,0,None)
    return {i:sorted(v) for i,v in ok.items()}

def main():
    menu={(n,d,e):moves(n,d,e) for n in (9,82,83) for d in '+-' for e in [(1,2),(-1,1)]}
    rand=random.Random('W830/certificate')
    for setting in list(menu.values())*4:
        b,q,opts=setting
        slot=rand.randrange(83)
        w=''.join(rand.choices(' XXX',k=64))
        y=[]
        for c in w:
            y.append(b[slot] if c==' ' else rand.randrange(83))
            step=q if c==' ' else rand.choice(opts[1])
            b=bytes(b[i] for i in step)
        assert slot in readers(masks([w]),y,setting)[64]
    tic=time.process_time()
    body={'east1':[], 'east4':[]}
    with open('data/derived/trigrams.csv') as file:
        for row in csv.DictReader(file):
            if row['message'] in body:
                body[row['message']].append(int(row['digits_base5'],5))
    data={}
    for lang,book,alphabet in [(27,'english_pg5186','A-Z'),(30,'finnish_pg7000','A-ZÅÄÖ')]:
        u=Path('data/reference_texts/kalevala_'+book+'.txt').read_text()
        text=re.sub('[^'+alphabet+']+',' ',unicodedata.normalize('NFC',u).upper()).strip()
        offsets=[m.start() for m in re.finditer(r'\S+',text) if m.start()+64<=len(text)]
        index=masks(text[i:i+64] for i in offsets)
        for (n,d,e),setting in menu.items():
            stop={9:'D9',82:'D',83:'D1'}[n]
            for f in (1,3):
                name=f"{lang}/{stop}.{'12' if e[0]==1 else 'pm'}{d}/c{f}"
                x,y=[readers(index,w[f:f+64],setting) for w in body.values()]
                assert not set(x[62])&set(y[62]) and not set(x[64])&set(y[64])
                data[name]=[x,y]
                if time.process_time()-tic>55: raise TimeoutError
    live=[k for k,(x,y) in data.items() if set(x[61])&set(y[61])]
    assert len(live)==2
    result=dict(cpu=time.process_time()-tic,positive=48,at61=live,reader_sets=data)
    print(result['cpu'],live)
    Path('results/work/W830/certificate.json').write_text(json.dumps(result)+'\n')

if __name__=='__main__': main()
