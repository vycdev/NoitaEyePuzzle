"""W625. Run from repository root with python3 -B."""
import csv
import hashlib
import itertools
import json
import random
import re
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, 'scripts')
import corpus
from work.W060.solver import ALPHABET, LENGTHS

OUT = Path('results/work/W625')
BULK = Path('generated/work_W625')
MENU = [(*abc,d,f) for sign in (-1,1)
        for abc in itertools.permutations((3,20,sign*33))
        for d in (3,5) for f in 'PC']
GOOD = {i for i,ch in enumerate(ALPHABET) if ch.isalpha() or ch==' '}
assert len(ALPHABET)==len(set(ALPHABET))==83


def physical():
    messages = corpus.load()
    with open('data/derived/trigrams.csv') as fp:
        records = iter(list(csv.reader(fp))[1:])
    bodies, raw = [], []
    for name in corpus.NAMES:
        m = messages[name]
        rows = m['rows']
        assert corpus.triangles(rows)==m['trigrams']
        values = []
        for j in range(0,len(rows),2):
            u,v = rows[j:j+2]
            # Interleave two digit strings per block, clipping only empty tails.
            for k in range(0,len(u),3):
                for kind,triple in [('up',u[k:k+2]+v[k:k+1]),
                                    ('down',v[k+1:k+3][::-1]+u[k+2:k+3])]:
                    if not triple:
                        continue
                    assert len(triple)==3
                    digits=''.join(map(str,triple))
                    val=int(digits,5)
                    assert next(records)==[name,str(len(values)),str(j//2),kind,digits,str(val)]
                    values.append(val)
        assert values==m['values']
        raw.append(values[0])
        bodies.append(values[1:])
    assert next(records,None) is None
    chart=sorted(set(itertools.chain.from_iterable(bodies)))
    ranks=[bytes(map(chart.index,row)) for row in bodies]
    assert len(chart)==83 and tuple(map(len,ranks))==LENGTHS
    assert all(r[0]==66 and legal(r[1:]) for r in ranks)
    return [r[1:] for r in ranks],chart,raw,messages


def legal(row):
    return row[0]!=66 and all(a!=b for a,b in zip(row,row[1:]))


def book(lang):
    path={'EN':'english_pg5186','FI':'finnish_pg7000'}[lang]
    text=Path(f'data/reference_texts/kalevala_{path}.txt').read_text(encoding='utf-8-sig')
    text=re.split(r'(?m)^EPILOGUE$|^\*\*\* END OF THE PROJECT GUTENBERG',text)[0]
    sections=re.split(r'(?m)^RUNE [IVXL]+\.[ \t]*$\n[^\n]+' if lang=='EN' else
                      r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$',text)[1:]
    assert len(sections)==50, (lang,len(sections))
    for section in sections:
        runs=re.findall('[A-ZÅÄÖ]+',unicodedata.normalize('NFC',section).upper())
        yield bytes(map(ALPHABET.index,' '.join(runs)))


def tables():
    forward, inverse={},{}
    for d in (3,5):
        row=[]
        for i in range(83):
            z=1
            for _ in range(d):
                z=z*i%83
            row.append(z)
        assert sorted(row)==list(range(83))
        forward[d]=row
        inverse[d]=[row.index(i) for i in range(83)]
        assert inverse[d]==[pow(i,pow(d,-1,82),83) for i in range(83)]
    return forward,inverse


F,I=tables()


def encode(row,key):
    a,b,c,d,feedback=key
    p=66
    wire=bytearray()
    for t,x in enumerate(row):
        y=(a+b*F[d][(x-p)%83]+c*t)%83
        wire.append(y)
        p=x if feedback=='P' else y
    return bytes(wire)


def decode(row,key):
    a,b,c,d,feedback=key
    inv=pow(b,-1,83)
    p=66
    plain=bytearray()
    for t,y in enumerate(row):
        x=(p+I[d][(y-a-c*t)*inv%83])%83
        plain.append(x)
        p=x if feedback=='P' else y
    return bytes(plain)


def edits(row,wire,key):
    counts=Counter()
    for i,y in enumerate(wire):
        alt=wire[:i]+bytes([(y+1)%83])+wire[i+1:]
        got=decode(alt,key)
        bad=[j for j,(x,z) in enumerate(zip(row,got)) if x!=z]
        assert bad==list(range(i,len(row) if key[-1]=='P' else min(i+2,len(row))))
        counts[len(bad)]+=1
    return counts


def score(packet):
    longest=0
    for row in packet:
        n=0
        for x in row:
            n=n+1 if x in GOOD else 0
            longest=max(n,longest)
    return longest


def draw(packet,arm,i):
    seed=int.from_bytes(hashlib.sha256(f'W625|{arm}|{i}'.encode()).digest(),'big')
    rng=random.Random(seed)
    for row in packet:
        v=list(row)
        while True:
            rng.shuffle(v)
            if legal(v):
                yield bytes(v)
                break


def show(fp,label,packet):
    print(label,file=fp)
    for row in packet:
        print(''.join(ALPHABET[x] for x in row),file=fp)


def main():
    start=time.monotonic()
    stats={'alphabet':ALPHABET,'inverse':I,'menu':MENU,'edits':{}}
    for lang in ('EN','FI'):
        source=[r[:n-1] for n,r in zip(LENGTHS,book(lang))]
        assert sum(map(len,source))==1018
        for key in MENU:
            counts=Counter()
            for row in source+[bytes(range(83))]:
                wire=encode(row,key)
                assert decode(wire,key)==row
                if len(row)!=83:
                    counts.update(edits(row,wire,key))
            assert stats['edits'].setdefault(key[-1],counts)==counts
    stats['K_seconds']=time.monotonic()-start
    eyes,chart,raw,msg=physical()
    stats.update(chart=chart,raw=raw)
    seen=set()
    actual=[]
    with (BULK/'read.txt').open('w') as fp:
        for j,key in enumerate(MENU):
            packet=tuple(decode(r,key) for r in eyes)
            counts=Counter()
            for row,wire in zip(packet,eyes):
                assert encode(row,key)==wire
                counts.update(edits(row,wire,key))
            assert stats['edits'][key[-1]]==counts
            actual.append(score(packet))
            if packet not in seen:
                show(fp,j,packet)
                seen.add(packet)
        stats.update(distinct=len(seen),actual=actual)
        null=[]
        top=(-1,None,None)
        for i in range(199):
            wires=list(draw(eyes,'N',i))
            scores=[]
            for j,key in enumerate(MENU):
                packet=[decode(r,key) for r in wires]
                s=score(packet)
                scores.append(s)
                if s>top[0]:
                    top=s,[i,j],packet
            null.append(scores)
        show(fp,top[1],top[2])
    stats.update(null=null,best=top[1],p=(1+sum(max(l)>=max(actual) for l in null))/200,
                 seconds=time.monotonic()-start)
    (OUT/'screen.json').write_text(json.dumps(stats,ensure_ascii=False)+'\n')
    print({k:v for k,v in stats.items() if k not in ('edits','null','menu','inverse','chart')})
    print(Counter(map(max,null)))


if __name__=='__main__':
    main()
