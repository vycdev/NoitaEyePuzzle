"""Run from repository root with python3 -B scripts/work/W529/test.py."""
import hashlib
import json
import math
import random
import re
import sys
import time
from functools import cache
from pathlib import Path

sys.path.insert(0,'scripts')
from work.W519.trial import read, ABC, NAMES, SIZES

OUT = Path('results/work/W529')
A, B = 'UROSSILMÄNLUONTIANSA', 'SYLTÄOLISILMIENVÄLITSE'
MENU = {role+tag+suffix:(step,word[::sign])
        for role,first,word in [('AB',A,B),('BA',B,A)]
        for tag,step in [('+',len(first)),('-',-len(first)),('1',1)]
        for suffix,sign in [('',1),('R',-1)]}
RUN = re.compile('[a-zA-ZÅÄÖ ]+')

def verse(lang):
    f,lo,hi = ('finnish_pg7000',450,830) if lang=='FI' else ('english_pg5186',1520,1949)
    lines = Path(f'data/reference_texts/kalevala_{f}.txt').read_text().splitlines()
    if lang=='FI':
        assert [''.join(c for c in lines[i-1].upper() if c.isalpha()) for i in [577,606]]==[A,B]
    s = ' '.join(re.findall('[A-ZÅÄÖ]+',' '.join(lines[lo-1:hi]).upper()))
    assert len(s)>=sum(SIZES)
    return s

@cache
def walk(n,d):
    seen = set()
    order = []
    for i in range(n):
        while i not in seen:
            order.append(i)
            seen.add(i)
            i = (i+d)%n
    return order

def decode(row,d,key):
    return ''.join(ABC[(row[j]-ABC.index(key[t%len(key)]))%83]
                   for t,j in enumerate(walk(len(row),d)))

def framed(raw,chart,d,key):
    if raw[1]!=66:
        raise ValueError('bad head')
    return decode([chart.index(x) for x in raw[2:]],d,key)

def scatter(s,d,key):
    n = len(s)
    size = n//math.gcd(n,d)
    row = [None]*n
    for t,(a,b) in enumerate(zip(s,key*(1+n//len(key)))):
        cycle,r = divmod(t,size)
        j = (cycle+r*d)%n
        assert row[j] is None
        row[j] = (ABC.index(a)+ABC.index(b))%83
    assert None not in row
    return row

def plant():
    for step,wire in [(6,[1,5,5,9,3,7,3,7]),(-6,[1,5,3,7,3,7,5,9])]:
        assert scatter('ABCDEFGH',step,'BC')==wire
        assert decode(wire,step,'BC')=='ABCDEFGH'
    for lang in ['EN','FI']:
        s = verse(lang)
        for args in MENU.values():
            k = 0
            for n in SIZES:
                text = s[k:k+n]
                assert decode(scatter(text,*args),*args)==text
                k += n
            assert decode(scatter(ABC,*args),*args)==ABC
            assert scatter(decode(list(range(83)),*args),*args)==list(range(83))

def shuffled(rows,marker,i,keep=0,label='N'):
    rng = random.Random(int.from_bytes(hashlib.sha256(f'W529|{label}|{i}'.encode()).digest(),'big'))
    out = []
    for row in rows:
        while True:
            tail = row[keep:]
            rng.shuffle(tail)
            x = [marker]+row[:keep]+tail
            if all(a!=b for a,b in zip(x,x[1:])):
                assert sorted(x[1:])==sorted(row)
                out.append(x[1:])
                break
    return out

def packet(rows,chart,frames,actual=False):
    texts,table = {},{}
    for arm,(d,key) in MENU.items():
        lines,scores = [],[]
        for head,row in zip(frames,rows):
            raw = head+[chart[x] for x in row]
            s = framed(raw,chart,d,key)
            assert [head[0],66]+[chart[x] for x in scatter(s,d,key)]==raw
            if actual:
                try:
                    framed([head[0],67]+raw[2:],chart,d,key)
                except ValueError:
                    pass
                else:
                    raise AssertionError
                for t,j in enumerate(walk(len(row),d)):
                    y = row.copy()
                    for delta in range(1,83):
                        y[j] = (row[j]+delta)%83
                        if y[j] not in [(y[j-1] if j else chart.index(66)),*y[j+1:j+2]]:
                            break
                    changed = framed(head+[chart[x] for x in y],chart,d,key)
                    assert changed==s[:t]+ABC[(ABC.index(s[t])+delta)%83]+s[t+1:]
                    assert scatter(changed,d,key)==y
            lines.append(s)
            scores.append(max(map(len,RUN.findall(s)),default=0))
        texts[arm],table[arm] = lines,scores
    high = max(map(max,table.values()))
    ties = [(a,NAMES[i],m.start(),m.group()) for a in MENU for i,s in enumerate(texts[a])
            for m in RUN.finditer(s) if len(m.group())==high]
    return high,ties,table,texts

def main():
    start = time.perf_counter()
    plant()
    frames,chart,rows = read()
    h,t,table,texts = packet(rows,chart,frames,True)
    out = dict(menu=MENU,alphabet=ABC,lengths=SIZES,table=table,texts=texts,high=h,ties=t)
    print(MENU,ABC,SIZES,table,h,t)
    scores = []
    for i in range(99):
        r = shuffled(rows,chart.index(66),i)
        v,ties,_,tx = packet(r,chart,frames)
        if v>max(scores,default=-1):
            best = dict(index=i,ties=ties,lines=tx[ties[0][0]])
        scores.append(v)
    p = (1+sum(v>=h for v in scores))/100
    out.update(null=scores,best=best,p=p,seconds=time.perf_counter()-start)
    print(best['index'],best['ties'],p,out['seconds'])
    (OUT/'test.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')

if __name__=='__main__':
    main()
