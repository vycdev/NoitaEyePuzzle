"""Run from repository root with python3 -B scripts/work/W630/trial.py."""
import csv, hashlib, itertools, json, random, re, sys, time
from pathlib import Path
from functools import lru_cache
from collections import Counter
sys.path.insert(0,'scripts')
import corpus
from work.W060.solver import ALPHABET as ABC
sys.path.insert(0,'scripts/work/W372')
from samples import audit_books
OUT=Path('results/work/W630')
WIDTHS=(5,6,11,15,22,33)
MENU=list(itertools.product(WIDTHS,(0,1),(1,-1,0),(False,True)))
SIZE=(97,101,116,100,135,122,117,118,112)

def inputs():
    data=json.loads(Path('data/derived/messages.json').read_text())['messages']
    raw=[]
    with open('data/derived/trigrams.csv') as f:
        reader=csv.DictReader(f)
        for name in corpus.NAMES:
            rows=data[name]['rows']
            digits=[]
            for a,b in zip(rows[::2],rows[1::2]):
                for i in range((len(a)+len(b))//3):
                    j=3*(i//2)
                    digits.append([b[j+2],b[j+1],a[j+2]] if i%2 else [a[j],a[j+1],b[j]])
            seq=[]
            for i,t in enumerate(corpus.triangles(rows)):
                row=next(reader)
                assert (row['message'],int(row['index']),row['type'],int(row['row_pair']))==(name,i,t['type'],t['row_pair'])
                assert digits[i]==t['digits']==list(map(int,row['digits_base5']))
                assert t['value']==int(row['value'])==int(row['digits_base5'],5)
                seq.append(t['value'])
            assert len(seq)==len(digits) and seq[1]==66
            raw.append(seq)
        assert not list(reader)
    chart=sorted(set(x for row in raw for x in row[1:]))
    assert chart==list(range(83)) and tuple(len(x)-2 for x in raw)==SIZE
    return raw,[bytes(row[2:]) for row in raw]

@lru_cache(None)
def path(n,k):
    w,a,s,c=k
    cols=[list(range(i,n,w)) for i in range(w)]
    h=list(map(len,cols))
    d=[h[(i+a)%w]-h[i-1] for i in range(w)]
    steps=[]
    total=0
    for i in sorted(range(w),key=lambda j:s*d[j]):
        total+=h[i]
        if d[i]<0:
            cols[i].reverse()
        steps.extend((j,total if c else h[i]) for j in cols[i])
    return steps

@lru_cache(None)
def reference(n,k):
    # For each source cell independently count prior columns by class,
    # then address the cell by distance from the appropriate end.
    w,a,s,c=k
    q,r=divmod(n,w)
    height=lambda j:q+int(j<r)
    def sign(j):
        if not r:
            return 0
        if not a:
            return int(j==0)-int(j==r)
        return int((j+1)%w<r)-int((j+w-1)%w<r)
    order=[(s*sign(j),j) for j in range(w)]
    base=[sum(height(i) for i in range(w) if order[i]<order[j]) for j in range(w)]
    cells=[]
    for p in range(n):
        y,x=divmod(p,w)
        offset=height(x)-1-y if sign(x)<0 else y
        cells.append((base[x]+offset,height(x)+base[x]*int(c)))
    return cells

def encode(p,k):
    wire=bytearray(len(p))
    for value,(t,delta) in zip(p,reference(len(p),k)):
        wire[t]=(value+delta)%83
    return bytes(wire)

def decode(wire,k):
    plain=bytearray(len(wire))
    for y,(i,b) in zip(wire,path(len(wire),k)):
        plain[i]=(y-b)%83
    return bytes(plain)

def checks():
    books=audit_books()
    shapes=mutations=0
    for k in MENU:
        for n in list(range(4*k[0]))+list(SIZE):
            route=path(n,k)
            assert sorted(i for i,_ in route)==list(range(n))
            assert sorted((i,b,t) for t,(i,b) in enumerate(route))==[(i,b,t) for i,(t,b) in enumerate(reference(n,k))]
            shapes+=1
        for j,n in enumerate(SIZE,1):
            for lang in ('EN','FI'):
                p=books[lang][j][:n]
                assert decode(encode(p,k),k)==p
            for z in range(83):
                p=bytes([z])*n
                assert decode(encode(p,k),k)==p
            wire=bytearray(encode(p,k))
            for t,(i,b) in enumerate(path(n,k)):
                old=wire[t]
                wire[t]=(old+1)%83
                changed=decode(wire,k)
                assert changed==p[:i]+bytes([0])+p[i+1:] and encode(p,k)!=wire
                wire[t]=old
                mutations+=1
    return shapes,mutations

def shuffle(packet,arm,i,keep=0):
    rng=random.Random(int.from_bytes(hashlib.sha256(f'W630|{arm}|{i}'.encode()).digest(),'big'))
    out=[]
    for x in packet:
        tail=list(x[keep:])
        while True:
            rng.shuffle(tail)
            z=x[:keep]+bytes(tail)
            if all(a!=b for a,b in zip(bytes([66])+z,z)):
                assert Counter(z)==Counter(x)
                out.append(z)
                break
    return out

patterns=[re.compile(b'[\x00-\x1d]+'),re.compile(b'[\x00-\x1d\x44-\x52]+')]
def score(rows,pat):
    return max(((m.end()-m.start(),-j,-m.start()) for j,row in enumerate(rows)
                for m in pat.finditer(row)),default=(0,0,0))

def inspect(packet,actual=False):
    results=[]
    for ix,k in enumerate(MENU):
        rows=[decode(x,k) for x in packet]
        assert [encode(p,k) for p in rows]==packet
        a,j,t=score(rows,patterns[0])
        b=score(rows,patterns[1])[0]
        results.append(dict(id=ix,key=k,run=a,panel=-j,start=-t,extended=b,
                            text=[''.join(ABC[x] for x in p) for p in rows]))
    return results

def run(arm='N',keep=0):
    start=time.monotonic()
    validations=checks()
    raw,packet=inputs()
    actual=inspect(packet,True)
    assert ABC[68:]=='abcdefghijklmno'
    for k,row in zip(MENU,actual):
        for x,y in zip(raw,row['text']):
            assert x[:2]+list(encode(bytes(map(ABC.index,y)),k))==x
    null=[]
    best=None
    for i in range(1,200):
        trial=inspect(shuffle(packet,arm,i,keep))
        top=max(trial,key=lambda x:x['run'])
        null.append([top['run'],max(x['extended'] for x in trial),top['id']])
        if not best or top['run']>best['run']:
            best=dict(top,rep=i)
    info=dict(checks=validations,c0=[r[0] for r in raw],actual=actual,null=null,best=best,seconds=time.monotonic()-start)
    (OUT/(arm+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=1))
    print(validations,info['seconds'],len(set(tuple(x['text']) for x in actual)))
    for i,key in enumerate(('run','extended')):
        high=max(x[key] for x in actual)
        print(key,high,[x['id'] for x in actual if x[key]==high],Counter(x[i] for x in null),sum(x[i]>=high for x in null))
    print(best)
if __name__=='__main__':
    run()
