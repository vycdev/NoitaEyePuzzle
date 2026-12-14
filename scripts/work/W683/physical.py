"""Literal forward replay and independent trace. Use Schrage arithmetic."""
import csv
from functools import lru_cache
from pathlib import Path


def csv_data():
    packets = {}
    path = Path(__file__).resolve().parents[3]/'data/derived/trigrams.csv'
    with path.open() as f:
        for record in csv.DictReader(f):
            v = int(record['digits_base5'],5)
            seq = packets.setdefault(record['message'],[])
            assert v == int(record['value']) and int(record['index']) == len(seq)
            seq.append(v)
    order = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    return tuple(tuple(packets[n]) for n in order)


def draw(s,n,mode):
    hi,lo = divmod(s,127773)
    s = 16807*lo - 2836*hi
    if s < 0:
        s += 2147483647
    if mode=='F':
        return s,divmod(s*n,2147483647)[0]
    q,r = divmod(s*(n-1),2147483647)
    return s,q+int(2*r>2147483647)


@lru_cache(65536)
def steps(s,n,mode,count):
    swaps = []
    for top in range(n,n-count,-1):
        s,j = draw(s,top,mode)
        swaps.append((top-1,j))
    return s,swaps


def shuffle(cards,s,mode,count=None):
    s,swaps = steps(s,len(cards),mode,len(cards)-1 if count is None else count)
    for i,j in swaps:
        cards[i],cards[j] = cards[j],cards[i]
    return s


def prepare(stop):
    cards = list(range(83))
    state = shuffle(cards,234899046,'R',stop)
    return cards,state


def play(key,panel,header,payload,reading=False):
    """payload holds ranks for encryption, emitted labels for decryption."""
    cards,s = prepare(key.stop)
    wire = [cards[74+panel]]
    assert wire[0] == header[0]
    if key.frame=='c3':
        assert header[1:] == (66,5)
        wire.extend(header[1:])
    else:
        assert len(header)==1
    table = {}
    log = []
    used = key.stop
    def allocate(g):
        nonlocal s,used
        items = cards.copy() if key.base=='D' else list(range(83))
        items.remove(g)
        log.append((g,used))
        s = shuffle(items,s,key.sampler)
        used += len(items)-1
        table[g] = items
    if key.order=='D':
        for g in cards:
            allocate(g)
    if key.order=='N':
        for g in range(83):
            allocate(g)
    ranks = []
    for event,a in enumerate(payload):
        special = (event==0 and key.frame in ('sent','skip'))
        if special:
            active = cards.copy()
        else:
            prev = wire[-1]
            if prev not in table:
                allocate(prev)
            active = table[prev]
        rank = active.index(a) if reading else a
        if not 0 <= rank < len(active):
            raise ValueError('invalid rank')
        wire.append(active[rank])
        ranks.append(rank)
        if special and key.frame=='skip':
            continue
        if key.update=='swap':
            active[rank],active[-1] = active[-1],active[rank]
        if key.update=='move':
            active.append(active.pop(rank))
        if key.update=='mix':
            s = shuffle(active,s,key.sampler)
            used += len(active)-1
    return tuple(wire),bytes(ranks),tuple(log),used,s
