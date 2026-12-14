"""Direct jump-ahead arithmetic, destination permutations and rank decoding."""
import csv
import json
import itertools
from model import ROOT, STOPS, NAMES

P = 2**31-1


def value(draw):
    return 234899046*pow(16807,draw,P)%P


def swap_index(i, k):
    q, rem = divmod(i*value(k), P)
    return q + (2*rem>P)


def positions(n, start, count):
    # Apply the same swaps in reverse order to the identity.
    loc = list(range(n))
    for off in range(count,0,-1):
        i = n-off
        j = swap_index(i, start+off)
        loc[i], loc[j] = loc[j], loc[i]
    return bytes(loc)


def check_deal():
    ref = json.loads((ROOT/'results/work/W671/deck.json').read_bytes())
    assert ref['raw_draws'] == [value(i+1) for i in range(82)]
    assert ref['i'] == '82 down to 1'
    assert ref['j'] == [swap_index(82-i,i+1) for i in range(82)]
    loc = positions(83,0,82)
    assert ref['deck'] == sorted(range(83),key=loc.__getitem__)
    assert ref['deck'][-9:] == ref['c0_by_id']
    assert [value(k) for k in (9,82,83)] == [1465118639,278659395,1914101305]


def digits():
    seqs = {n:bytearray() for n in NAMES}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            row = seqs[record['message']]
            assert int(record['index']) == len(row)
            a,b,c = map(int,record['digits_base5'])
            v = (5*a+b)*5+c
            assert v == int(record['value'])
            row.append(v)
    return list(map(bytes,seqs.values()))


class Reference:
    def __init__(self,cell,toy=False):
        self.frame, self.m = cell.start, cell.width
        n = len(cell.B)-1
        if toy:
            self.pos = bytes(cell.B.index(i) for i in range(n+1))
            self.dst = [bytes(row.index(i) for i in range(n)) for row in cell.rows]
        else:
            k = STOPS[cell.stop]
            self.pos = positions(83,0,min(82,k))
            self.dst = []
            for t in (k,k+81):
                perm = positions(82,t,81)
                if cell.direction=='s':
                    perm = bytes(sorted(range(82),key=perm.__getitem__))
                self.dst.append(perm)
        assert all(self.pos[c]==i for i,c in enumerate(cell.B))
        assert all(self.dst[b][j]==i for b in (0,1) for i,j in enumerate(cell.rows[b]))

    def y(self,wire):
        hole = 0 if self.frame==1 else self.pos[5]
        for c in wire[self.frame:]:
            p = self.pos[c]
            assert p!=hole
            yield p-(p>hole)
            hole = p

    def rank(self,y,hist):
        for b in hist:
            y = self.dst[b][y]
        return y

    def tables(self):
        return (b'',)+tuple(bytes(self.rank(y,h) for y in range(len(self.pos)-1))
                           for i in range(self.m+1) for h in itertools.product((0,1),repeat=i))

    def literal(self,wire,alpha,keyword,offset):
        keyed = []
        for c in keyword:
            if c in alpha and c not in keyed:
                keyed.append(c)
        bound = len(keyed)
        keyed.extend(c for c in alpha if c not in keyed)
        out = ''
        h = []
        for y in self.y(wire):
            r = self.rank(y,h)
            d = (r-offset)%82
            x = ((d+1)*len(alpha)-1)//82
            if (x*82)//len(alpha)!=d:
                return out,r
            out += keyed[x]
            h = h[1-self.m:] if self.m>1 else []
            h.append(int(x<bound))
        return out,None
