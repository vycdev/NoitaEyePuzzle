"""Run from repository root with python3 -B scripts/work/W658/trial.py."""
from collections import Counter
import hashlib
from itertools import accumulate, product
import json
from pathlib import Path
import random
import re
import string
import sys
import time

sys.path.insert(0, 'scripts')
from work.W649.screen import eyes, books, NAMES, ALPHABET, LENGTHS, legal

OUT = Path('results/work/W658')
U = ''.join(dict.fromkeys('BADMAGICK'))
V = ''.join(c for c in string.ascii_uppercase if c not in U)
assert (U, V) == ('BADMGICK', 'EFHJLNOPQRSTUVWXYZ')
MENU = [''.join(a) for a in product('FR','UV','1a','+-')]
RUN = re.compile('[A-Za-zÅÄÖ ]+')


def rng(tag, i):
    return random.Random(int.from_bytes(hashlib.sha256(
        f'W658|{tag}|{i}'.encode()).digest(), 'big'))


def stream(key, v=V):
    orientation, fast, code, sign = key
    v = v if orientation == 'F' else v[::-1]
    a,b = (U,v) if fast=='U' else (v,U)
    def val(c):
        return ord(c)-64 if code=='1' else ord(c.lower())
    return [(1 if sign=='+' else -1)*val(a[t%len(a)])*val(b[t//len(a)]) % 83
            for t in range(144)]


def transform(row, k, inverse=False):
    prev = 66
    result = []
    for t,x in enumerate(row):
        change = prev + k[t%144]
        y = (x-change if inverse else x+change)%83
        result.append(y)
        prev = x if inverse else y
    return result


def rectangle(key, v=V):
    # Independent numeric construction, always build rows indexed by U.
    u = [2,1,4,13,7,9,3,11]
    w = [string.ascii_uppercase.index(c)+1 for c in v]
    if key.startswith('R'):
        w.reverse()
    offset = 96 if 'a' in key else 0
    table = [[((x+offset)*(y+offset))%83 for y in w] for x in u]
    if key[1]=='U':
        table = zip(*table)
    return [(-n if key.endswith('-') else n)%83 for row in table for n in row]


def replay(rows, key, v=V):
    table = rectangle(key,v)
    plain, wires = [], []
    for row in rows:
        mask = (table*((len(row)+143)//144))[:len(row)]
        d = [(b-a)%83 for a,b in zip([66]+row,row)]
        x = [(a-b)%83 for a,b in zip(d,mask)]
        wire = [n%83 for n in accumulate([66]+[a+b for a,b in zip(x,mask)])][1:]
        assert wire==row
        plain.append(x)
        wires.append(wire)
    return plain,wires


def audit():
    tests = []
    for lang,runos in books():
        tests.append([r[:n-1] for n,r in zip(LENGTHS,runos)])
    tests.append([[i]*288 for i in range(83)])
    for key in MENU:
        k = stream(key)
        assert k==rectangle(key)
        for packet in tests:
            wire = [transform(x,k) for x in packet]
            assert replay(wire,key)[0]==packet==[transform(y,k,True) for y in wire]
        for packet in tests[:2]:
            for x in packet:
                wire = transform(x,k)
                for i in range(len(x)):
                    wire[i] = (wire[i]+1)%83
                    z = transform(wire,k,True)
                    assert z!=x
                    assert z[i]==(x[i]+1)%83
                    if i+1<len(x):
                        assert z[i+1]==(x[i+1]-1)%83
                    assert z[:i]==x[:i] and z[i+2:]==x[i+2:]
                    wire[i] = (wire[i]-1)%83


def shuffle(rows,i):
    g = rng('N',i)
    out = []
    for row in rows:
        tmp = row[:]
        while True:
            g.shuffle(tmp)
            if legal(tmp,66):
                break
        assert Counter(row)==Counter(tmp)
        out.append(tmp)
    return out


def evaluate(rows,key,v=V,verify=None):
    k = stream(key,v)
    packet = [transform(row,k,True) for row in rows]
    alt,wire = replay(rows,key,v)
    assert packet==alt
    if verify:
        verify(wire)
    lines = [''.join(ALPHABET[x] for x in r) for r in packet]
    best = max(((len(m[0]),name,m.start(),m[0]) for name,line in zip(NAMES,lines)
                for m in RUN.finditer(line)),key=lambda a:a[0])
    longest = 0
    for r in alt:
        n = 0
        for x in r:
            c = ALPHABET[x]
            n = n+1 if c.isalpha() or c==' ' else 0
            longest = max(longest,n)
    assert longest==best[0]
    return dict(score=longest,witness=best[1:],key=key,v=v,lines=lines)


def main():
    start = time.monotonic()
    audit()
    rows,h,verify = eyes()
    assert h==66
    actual = [evaluate(rows,key,verify=verify) for key in MENU]
    assert len({tuple(a['lines']) for a in actual})==16
    maxima = {label:[] for label in ('N','V','Vreverse','Vboth')}
    controls = {}
    orders = []
    for i in range(1,200):
        sh = shuffle(rows,i)
        v = ''.join(rng('V',i).sample(V,len(V)))
        orders.append(v)
        draws = [evaluate(sh,key) for key in MENU]
        same = [evaluate(rows,key,v) for key in MENU]
        for label,group in zip(maxima,[draws,same[:8],same[8:],same]):
            win = max(group,key=lambda x:x['score'])
            maxima[label].append(win['score'])
            if label not in controls or win['score']>controls[label]['score']:
                controls[label]=dict(win,i=i)
    assert len(set(orders))==199
    f,r = [max(x['score'] for x in group) for group in (actual[:8],actual[8:])]
    hits = {label:sum(x>=threshold for x in maxima[label])
            for label,threshold in [('N',max(f,r)),('V',f)]}
    tails = {k:(1+n)/200 for k,n in hits.items()}
    a,b = sorted(tails,key=tails.get)
    holm = {a:min(1,2*tails[a]), b:min(1,max(2*tails[a],tails[b]))}
    summary = dict(f=f,r=r,hits=hits,tails=tails,holm=holm,
                   hist={k:dict(sorted(Counter(v).items())) for k,v in maxima.items()},
                   seconds=time.monotonic()-start)
    print(summary)
    for x in actual:
        print(x['key'],x['score'],x['witness'])
    for k,x in controls.items():
        print(k,x['i'],x['key'],x['score'])
    (OUT/'trial.json').write_text(json.dumps(dict(summary=summary,actual=actual,
        maxima=maxima,controls=controls,orders=orders),ensure_ascii=False,indent=1)+'\n')


if __name__=='__main__':
    main()
