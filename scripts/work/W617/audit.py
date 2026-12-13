"""Small independent check of the principal W617 results from CSV and receipts.
No solver imports, no output files. Run at repository root with assertions on.
"""
import csv
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import re
import random
import time

ROOT = Path("results/work/W617")
BULK = Path("generated/work_W617")
HEAD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
CHARS = (HEAD + ''.join(chr(i) for i in range(32,127) if chr(i) not in HEAD))[:83]


def read(name):
    return json.loads((ROOT/(name+'.json')).read_text())


def payloads():
    with open('data/derived/trigrams.csv') as file:
        rows = list(csv.DictReader(file))
    by_name = {}
    for r in rows:
        a = by_name.setdefault(r['message'],[])
        assert len(a)==int(r['index'])
        assert int(r['digits_base5'],5)==int(r['value'])
        a.append(int(r['value']))
    raw = [by_name[p+str(k)] for k in range(1,6) for p in ('east','west') if (p,k)!=('west',5)]
    chart = sorted({x for row in raw for x in row[1:]})
    assert len(chart)==83 and all(p[1]==66 for p in raw)
    return [[chart.index(v) for v in b[2:]] for b in raw]


def rebuilt(packet,j,actual):
    word,f,d=actual[j][:3]
    lines=[f'{j} {word} {f} {d}']
    for row in packet:
        stream=list(word.encode())
        x=[]
        for i,v in enumerate(row):
            a=(v-stream[i+int(d[i%4])-1])%83
            x.append(CHARS[a])
            stream.append(v if f=='y' else a)
        lines.append(''.join(x))
    return lines


def check_bulk(name,lines):
    raw=('\n'.join(lines)+'\n').encode()
    assert [len(raw),hashlib.sha256(raw).hexdigest()]==read('manifest')['bulk'][name]
    if (BULK/name).exists():
        assert raw==(BULK/name).read_bytes()


def shuffled(w,arm,r):
    rng=random.Random(int(hashlib.sha256(f'W617|{arm}|{r}'.encode()).hexdigest(),16))
    k=0 if arm=='N' else 23
    packet=[]
    for b in w:
        while True:
            tail=b[k:]
            rng.shuffle(tail)
            z=b[:k]+tail
            if all(x!=y for x,y in zip([66]+z,z)):
                packet.append(z)
                break
    return packet


def readback(w):
    # Check every displayed character, not only the runs that set a score.
    actual = read('actual')
    lines = [s for j in range(96) for s in rebuilt(w,j,actual)]
    check_bulk('actual.txt',lines)
    assert len(lines)==960 and len(actual)==96
    for j,(word,f,d,u,v,digest) in enumerate(actual):
        assert lines[10*j]==f'{j} {word} {f} {d}'
        plain = lines[10*j+1:10*j+10]
        for x,y in zip(plain,w):
            assert len(x)==len(y)
            for i,ch in enumerate(x):
                parent = i+int(d[i%4])-8
                if parent<0:
                    add = ord(word[parent])
                else:
                    add = y[parent] if f=='y' else CHARS.index(x[parent])
                assert (CHARS.index(ch)+add)%83==y[i]
        chars = ''.join(plain)
        assert hashlib.sha256(bytes(map(CHARS.index,chars))).hexdigest()==digest
        for allowed,expected in [(HEAD,u),(HEAD+CHARS[68:],v)]:
            assert max(len(s) for p in plain for s in re.split('[^'+allowed+']',p))==expected
    assert len(set(row[5] for row in actual))==96
    best = [max(row[3] for row in actual if row[2]==''.join(order))
            for order in itertools.permutations('1234')]
    print('orders',best,'printed',best[0],Counter(best))
    for arm in ['N','P23']:
        matrix = read(arm)
        assert len(matrix)==199 and all(len(r)==96 for r in matrix)
        maxima = list(map(max,matrix))
        r = maxima.index(max(maxima))
        j = matrix[r].index(max(maxima))
        text = rebuilt(shuffled(w,arm,r+1),j,actual)
        check_bulk('best.txt' if arm=='N' else 'P23.txt',text)
        assert len(text)==10 and text[0]==lines[j*10]
        assert max(len(s) for p in text[1:] for s in re.split('[^'+HEAD+']',p))==max(maxima)
        print(arm,'strongest',r+1,j,'reached Eye maximum',sum(v>=max(best) for v in maxima))


def simple_bound(w):
    labels = len({v for b in w for v in b[7:]})
    assert labels==83
    print('tail support',labels,'x width required',(labels+2)//2)
    for d,count,anchor in ((d,c[0],c[1]) for d,c,*_ in read('nonlinear')):
        # All children whose parent also produced the anchor.
        arcs = [(b[t+int(d[t%4])-8],b[t]) for b in w for t in range(len(b))
                if t+int(d[t%4])>=8]
        parents = {u for u,v in arcs if v==anchor}
        ends = {v for u,v in arcs if u in parents}
        assert len(ends)==count and count>59
        if d=='1234':
            print('1234 anchor',anchor,'parents',sorted(parents),'endpoints',len(ends))
    # Independently recompute the short affine contradiction via direct
    # Cartesian ranges of allowed starting source symbol for each split.
    passed = []
    for scale in range(1,83):
        for i,col in enumerate(zip(*w)):
            children = {}
            for b,c in zip(w,col):
                children.setdefault(tuple(b[:i]),set()).add(c)
            if any(not any(all((scale*y+k)%83<30 for y in g) for k in range(83))
                   for g in children.values()):
                break
        else:
            passed.append(scale)
    assert passed==read('trie')[1]==[15,68]
    print('trie survivors',passed)


if __name__=='__main__':
    start = time.perf_counter()
    wire = payloads()
    readback(wire)
    simple_bound(wire)
    print(time.perf_counter()-start)
