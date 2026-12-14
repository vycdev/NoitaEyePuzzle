import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import corpus


def rng(arm,i):
    return Random(int.from_bytes(sha256(f'W661|{arm}|{i}'.encode()).digest(),'big'))


def legal(row):
    return all(a!=b for a,b in zip(row,row[1:]))


def load():
    msgs = corpus.load()
    names = corpus.NAMES
    assert [s[0].upper()+s[-1] for s in names]=='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
    raw = {name:[] for name in names}
    with open('data/derived/trigrams.csv') as f:
        for t in csv.DictReader(f):
            arr = raw[t['message']]
            assert int(t['index'])==len(arr)
            arr.append(t)
    for name in names:
        m = msgs[name]
        tri = corpus.triangles(m['rows'])
        assert tri==m['trigrams'] and m['values']==[int(t['value']) for t in raw[name]]
        assert len(tri)==len(raw[name])
        for i,(u,t) in enumerate(zip(tri,raw[name])):
            j = int(t['row_pair'])*2
            k = i-sum(map(len,m['rows'][:j]))//3
            col = k//2*3
            coords = ([(j,col),(j,col+1),(j+1,col)] if k%2==0 else
                      [(j+1,col+2),(j+1,col+1),(j,col+2)])
            digits = ''.join(str(m['rows'][r][c]) for r,c in coords)
            assert t['type']==('down' if k%2 else 'up')==u['type']
            assert digits==t['digits_base5'] and int(digits,5)==int(t['value'])==u['value']
            assert u['coordinates']==[list(v) for v in coords]
    bodies = [[int(t['value']) for t in ts[1:]] for ts in raw.values()]
    assert all(t[0]==66 and legal(t) for t in bodies)
    assert sum(map(len,bodies))==1027
    return [int(ts[0]['value']) for ts in raw.values()],bodies


def shuffle(rows,i,fixed=1,arm='N'):
    R = rng(arm,i)
    packet = []
    for row in rows:
        tail = row[fixed:]
        while True:
            R.shuffle(tail)
            if legal(row[:fixed]+tail):
                packet.append(row[:fixed]+tail)
                break
    return packet


def menu(rows):
    labels = sorted(set().union(*map(set,rows)))
    assert len(labels)==83
    for drop,rev,kind,low in product([0,1],[0,1],['rank','value','digits'],[0,1]):
        name = '-'.join([['B','P'][drop],['F','R'][rev],kind,['hi','lo'][low]])
        tab = {}
        for j,x in enumerate(labels):
            fields = [x//25,x//5%5,x%5] if kind=='digits' else [j if kind=='rank' else x]
            w = 3 if kind=='digits' else 7
            tab[x] = ''.join(format(y,f'0{w}b')[::1-2*low] for y in fields)
        yield name,[''.join(tab[x] for x in t[drop:][::1-2*rev]) for t in rows]


def alternative(rows,name):
    f,o,k,b = name.split('-')
    labels = sorted({x for t in rows for x in t})
    for t in rows:
        out = ''
        for x in (t[int(f=='P'):] if o=='F' else reversed(t[int(f=='P'):])):
            y = labels.index(x) if k=='rank' else x
            w = 7
            a = [y]
            if k=='digits':
                w = 3
                a = []
                for _ in range(3):
                    y,r = divmod(y,5)
                    a.insert(0,r)
            for z in a:
                for h in (range(w) if b=='lo' else reversed(range(w))):
                    out += str(z>>h&1)
        yield out
