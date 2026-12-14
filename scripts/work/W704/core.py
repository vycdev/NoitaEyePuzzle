"""W704 inputs, projection, and existence (never key recovery). Run with python3 -B."""
import csv
import json
import sys
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent/'W672'))
from replay import draws, scatter  # independent Schrage arithmetic

OUT = ROOT/'results/work/W704'
TEMP = ROOT/'generated/work_W704/local704'
P, G, S = 2147483647, 16807, 234899046
STOPS = (9, 82, 83)
TARGETS = (27, 30, 37)
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
POLICIES = list(product((False, True), repeat=2))  # offset, skip
CAP = 2_000_000


def save(name, value):
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT/name).write_text(json.dumps(value, ensure_ascii=False, indent=1)+'\n')


def decks():
    # Forward swaps versus reverse tracking of destinations. Also verify the
    # alternate W671 inclusive draws, which do not enter the test menu.
    d = json.loads((ROOT/'results/work/W671/deck.json').read_text())
    assert (d['p'], d['multiplier'], d['initial_state']) == (P, G, S)
    b = list(range(83))
    inc = b[:]
    state = S
    other = draws(S)
    series = {}
    diff = []
    for k,i in enumerate(range(82,-1,-1), 1):
        state = state*G % P
        j = (state*i+P//2)//P
        assert j == other(i+1)
        if i:
            assert d['raw_draws'][k-1] == state and d['j'][k-1] == j
            q = state*(i+1)//P
            assert d['random_inclusive_j'][k-1] == q
            if q != j:
                diff.append(k)
            inc[i],inc[q] = inc[q],inc[i]
        b[i],b[j] = b[j],b[i]
        if k in STOPS:
            dest = list(range(83))
            for t in range(k,0,-1):
                m = 83-t
                z = S*pow(G,t,P)%P
                r = (2*m*z+P)//(2*P)
                dest[r],dest[m] = dest[m],dest[r]
            assert scatter(range(83),dest) == b
            assert b[74:] == d['c0_by_id']
            series[k] = (tuple(b),state)
    assert diff == d['differing_draw_numbers'] and inc[74:] == d['inclusive_tail']
    assert [v for _,v in series.values()] == [1465118639,278659395,1914101305]
    assert list(series[82][0]) == d['deck'] and series[82][1] == d['state_after_shuffle']
    assert series[83][0] == series[82][0] and d['match']
    return series


def from_csv():
    tmp = {k: [] for k in NAMES}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            row = tmp[record['message']]
            assert int(record['index']) == len(row)
            a,b,c = map(int,record['digits_base5'])
            v = 25*a + 5*b + c
            assert max(a,b,c)<5 and 0<=v<83 and v==int(record['value'])
            row.append(v)
    return list(tmp.values())


def packet():
    msg = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    rows = [msg[name]['values'] for name in NAMES]
    assert rows == from_csv()
    assert sum(map(len,rows)) == 1036
    for b,state in decks().values():
        assert all(r[:3]==[b[i+74],66,5] for i,r in enumerate(rows))
    return rows


def frame(rows,c):
    return [r[c:] for r in rows], (None if c==1 else 5)


def to_slots(bound, b):
    rows,prev = bound
    pos = {x:i for i,x in enumerate(b)}
    return [[pos[x] for x in r] for r in rows], pos.get(prev)


def intervals(n):
    for i in range(n):
        for j in range(i+1,n+1):
            yield tuple(range(i,j))


def sets(n):
    for k in range(1,5):
        yield from combinations(range(n),k)


def mask(group):
    return sum(1<<i for i in group)


class Projection:
    """Union occurrence bitmaps. First bad event is a flat, zero-based payload index."""
    def __init__(self,n,framed,state):
        rows,initial = framed
        occurs = [0]*n
        self.ev = []
        for j,row in enumerate(rows):
            p = initial
            for x in row:
                occurs[x] |= 1<<len(self.ev)
                self.ev.append((j,x,p))
                p = x
        self.occurs = occurs
        m = n+max(map(len,rows), default=0)+1
        self.pick = [[((k-1)*(state*pow(G,t+1,P)%P)+P//2)//P
                      for t in range(m)] for k in range(n+1)]

    def check(self,group,offset,skip):
        bits = 0
        for i in group:
            bits |= self.occurs[i]
        last = -1
        while bits:
            j = (bits & -bits).bit_length()-1
            r,x,p = self.ev[j]
            if last != r:
                t = group[0] if offset else 0
                last = r
            cut = p in group
            k = len(group)-cut
            if not k:
                return j
            a = self.pick[k][t]
            if cut and group[a]>=p:
                a += 1
            if group[a] != x:
                return j
            t += (k>1 or not skip)
            bits &= bits-1
        return -1


def boundaries(n,legal):
    # Bit j means that exactly j intervals reach this boundary.
    dp = [0]*(n+1)
    dp[0] = 1
    for g in sorted(legal):
        assert len(g)==g[-1]-g[0]+1
        dp[g[-1]+1] |= dp[g[0]] << 1
    return dp[n]


def reverse_check(n,legal):
    ends = [[] for _ in range(n+1)]
    for g in legal:
        ends[g[-1]+1].append(g[0])

    @lru_cache(None)
    def possible(end,k):
        if not end or not k or k>end:
            return end==k==0
        return any(possible(i,k-1) for i in ends[end])
    return possible


def cover(n,legal,k,cap=CAP):
    columns = [[] for _ in range(n)]
    for g in legal:
        row = mask(g)
        for i in g:
            columns[i].append(row)
    for col in columns:
        col.sort(key=lambda x:-x.bit_count() if hasattr(int,'bit_count') else -bin(x).count('1'))
    nodes = 0

    class Stop(Exception):
        pass

    @lru_cache(None)
    def decide(left,q):
        nonlocal nodes
        if nodes>=cap:
            raise Stop
        nodes += 1
        if not left:
            return q==0
        size = bin(left).count('1')
        if not q<=size<=4*q:
            return False
        best = None
        bits = left
        required = 0
        while bits:
            col = columns[(bits & -bits).bit_length()-1]
            avail = [r for r in col if r & left == r]
            if not avail:
                return False
            if len(avail)==1 and avail[0] & (avail[0]-1)==0:
                required += 1
            if best is None or len(avail)<len(best):
                best = avail
            bits &= bits-1
        if size-required>4*(q-required):
            return False
        return any(decide(left^r,q-1) for r in best)
    try:
        return decide((1<<n)-1,k), nodes
    except Stop:
        return None,nodes


def certificate(n,legal):
    """Disjoint pools save |g|-1 relative to singletons, bounded by the sum."""
    union = 0
    nontrivial = 0
    savings = 0
    for g in legal:
        union |= mask(g)
        if len(g)>1:
            nontrivial |= mask(g)
            savings += len(g)-1
    return dict(uncovered=n-bin(union).count('1'),
                forced_singletons=n-bin(nontrivial).count('1'),
                minimum_by_savings=max(0,n-savings))
