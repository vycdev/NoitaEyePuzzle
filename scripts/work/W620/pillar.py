"""From root run python3 -B scripts/work/W620/pillar.py."""
import hashlib
import json
import random
import re
import sys
import time
from functools import lru_cache
from pathlib import Path

sys.path[:0] = ['scripts/work','scripts/work/W372']
from W567.screen import load, legal, ALPHABET as A, LENGTHS
from samples import audit_books

OUT = Path('results/work/W620')
BULK = Path('generated/work_W620')
WORDS = ('GREED FRIENDSHIP FRIENDSHIP DARKCHEST CORALCHEST ENDOFEVERYTHING AVARICE '
         'SECRETFRUIT ALLESSENCES MEDITATION BURIEDEYE HOURGLASS EXPERIMENTALWAND '
         'EXPERIMENTALWAND NULLIFYINGALTAR').split()
MENU = [(m,d,s) for m in ('len','sum') for d in (1,-1) for s in range(15)]
SIZES = [n-1 for n in LENGTHS]
RUN = re.compile('[A-Za-zÅÄÖ ]+')
TABLE = bytes(int(x.isalpha() or x==' ') for x in A) + bytes(173)


def rng(tag,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W620|{tag}|{i}'.encode()).digest(),'big'))


def shuffle(wires,tag,i):
    g = rng(tag,i)
    packet = []
    for row in wires:
        while True:
            x = list(row)
            g.shuffle(x)
            if legal(x):
                packet.append(bytes(x))
                break
    return packet


@lru_cache(None)
def plan(n,arm):
    mode,d,s = arm
    w = [WORDS[(s+j*d)%15] for j in range(15)]
    v = [len(t) if mode=='len' else sum(ord(c)-64 for c in t) for t in w]
    plan = []
    for j in sorted(range(15),key=v.__getitem__):
        col = list(range(j,n,15))
        if col:
            k = v[j]%len(col)
            plan.extend((i,len(w[j])) for i in col[k:]+col[:k])
    return plan


def decode(w,arm):
    p = bytearray(len(w))
    for (i,k),x in zip(plan(len(w),arm),w):
        p[i] = (x-k)%83
    return bytes(p)


def addresses(n,arm,break_tie=None):
    # Independent route from the row-major side. Assign by total height
    # of preceding columns without sorting. Flip a single pair for controls.
    mode,d,s = arm
    slots = list(range(s,15))+list(range(s))
    if d==-1:
        slots = slots[:1]+slots[:0:-1]
    heights = [n//15+int(j<n%15) for j in range(15)]
    priorities = []
    for j,u in enumerate(slots):
        word = WORDS[u]
        weight = sum(A.index(c)+1 for c in word) if mode=='sum' else len(word)
        priorities.append((weight,j))
    if break_tie:
        a,b = [j for j,u in enumerate(slots) if WORDS[u]==break_tie]
        priorities[a],priorities[b] = priorities[b],priorities[a]
    starts = [sum(h for h,q in zip(heights,priorities) if q<p) for p in priorities]
    for i in range(n):
        r,j = divmod(i,15)
        yield starts[j]+(r-priorities[j][0])%heights[j],len(WORDS[slots[j]])


def encode(p,arm,broken=None):
    w = bytearray(len(p))
    for x,(t,k) in zip(p,addresses(len(p),arm,broken)):
        w[t] = (x+k)%83
    return bytes(w)


def controls():
    books = audit_books()
    counts = dict(ragged=0,constant=0,broken=0,natural=0,changed=0)
    for a in MENU:
        for n in range(1,136):
            pl = plan(n,a)
            assert sorted(i for i,_ in pl)==list(range(n))
            assert all(pl[t]==(i,k) for i,(t,k) in enumerate(addresses(n,a)))
            counts['ragged']+=1
        for x in range(83):
            p = bytes([x])*135
            assert decode(encode(p,a),a)==p
            counts['constant']+=1
        for n in SIZES:
            p = bytes(i%83 for i in range(n))
            for word in ('FRIENDSHIP','EXPERIMENTALWAND'):
                assert decode(encode(p,a,word),a)!=p
                counts['broken']+=1
            for b in books.values():
                p = b[1][:n]
                w = encode(p,a)
                assert decode(w,a)==p
                counts['natural']+=1
                for t,(i,k) in enumerate(plan(n,a)):
                    y,z = bytearray(w),bytearray(p)
                    y[t]=(y[t]+1)%83
                    z[i]=(z[i]+1)%83
                    assert decode(y,a)==z
                    counts['changed']+=1
    return counts


def render(p):
    return ''.join(A[v] for v in p)


def score(p):
    return max(map(len,p.translate(TABLE).split(b'\0')))


def scan(wires,actual=False):
    rows = []
    for a in MENU:
        pack = [decode(w,a) for w in wires]
        scores = [score(p) for p in pack]
        row = dict(arm=a,max=max(scores))
        if actual:
            row.update(scores=scores,digest=hashlib.sha256(b''.join(pack)).hexdigest())
        rows.append(row)
    return rows


def show(wires,a):
    return str(a)+'\n'+'\n'.join(render(decode(w,a)) for w in wires)+'\n'


def main():
    before=time.monotonic()
    ctrl=controls()
    raw,chart,wires=load()
    rows=scan(wires,True)
    for a in MENU:
        for r,w in zip(raw,wires):
            p=decode(w,a)
            assert p==bytes((w[t]-k)%83 for t,k in addresses(len(w),a))
            assert r[:2]+[chart[x] for x in encode(p,a)]==r
    null=[]
    for i in range(199):
        q=shuffle(wires,'N',i)
        best=max(scan(q),key=lambda x:x['max'])
        null.append(dict(i=i,**best))
    strong=max(null,key=lambda x:x['max'])
    packet=shuffle(wires,'N',strong['i'])
    best=max(rows,key=lambda x:x['max'])
    p=(1+sum(x['max']>=best['max'] for x in null))/200
    print(ctrl,best,strong,p)
    print([x['max'] for x in rows])
    BULK.mkdir(parents=True,exist_ok=True)
    file=BULK/'read.txt'
    file.write_text(''.join(show(wires,a) for a in MENU)+show(packet,strong['arm']))
    manifest=dict(size=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest())
    record=dict(controls=ctrl,actual=rows,N=null,p=p,read=manifest,seconds=time.monotonic()-before)
    (OUT/'trial.json').write_text(json.dumps(record,indent=1)+'\n')


if __name__=='__main__':
    main()
