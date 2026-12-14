"""One-based hit positions, cursors count consumed proposals. Run with python3 -B."""
import bisect
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W727'
TMP = ROOT / 'generated/work_W727'
sys.path.insert(0, str(ROOT / 'scripts/work/W682'))
from bounds import Index
from screen import primary, initial, C0
import scalar

P = 2147483647
S = 234899046
STOPS = {9:1465118639, 82:278659395, 83:1914101305}
BITS = [1<<i for i in range(83)]
WIDTH = (27,30,37)
LIMIT = 4096
pop = int.bit_count if hasattr(int, 'bit_count') else lambda x: bin(x).count('1')


def save(name, value):
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / (name+'.json')).write_text(json.dumps(value, indent=1)+'\n')


def decks():
    ref = json.loads((ROOT/'results/work/W671/deck.json').read_bytes())
    d = list(range(83))
    state, steps, indices = S, [], []
    for i in range(82, -1, -1):
        state = state*16807%P
        j = (state*i + P//2)//P
        d[i], d[j] = d[j], d[i]
        n = 83-i
        if n in STOPS:
            assert state == STOPS[n] == scalar.state(n)
            assert d == scalar.deck(n) and d[74:] == C0
            if i:
                assert initial(n) == (bytes(d), state)
        if i:
            steps.append(state)
            indices.append(j)
    assert (P,S,16807) == (ref['p'],ref['initial_state'],ref['multiplier'])
    assert steps == ref['raw_draws'] and indices == ref['j']
    assert steps[-1] == ref['state_after_shuffle'] and d == ref['deck']
    assert ref['c0_by_id'] == C0 and ref['match']
    # W671's negative control uses an inclusive integer draw by truncation.
    floor=[(83-j)*state//P for j,state in enumerate(steps)]
    other=list(range(83))
    for i,j in zip(range(82,0,-1),floor):
        other[i],other[j]=other[j],other[i]
    assert ref['i']=='82 down to 1' and floor==ref['random_inclusive_j']
    assert other[74:]==ref['inclusive_tail'] and other[74:]!=C0
    assert ref['differing_draw_numbers']==[u for u,(a,b) in enumerate(zip(indices,floor),1) if a!=b]
    return dict(stops=STOPS, deal=C0, steps=len(steps))


def panels():
    rows = primary()
    assert rows == scalar.rows() and all(a!=b for row in rows for a,b in zip(row[1:],row[2:]))
    for group, k in [(rows[:3],24),(rows[6:],20)]:
        assert len({tuple(row[1:k+1]) for row in group}) == 1
        assert len({row[k+1] for row in group}) > 1
    return rows


def proposals(n, pack, size):
    base, state = initial(min(n,82))[0], STOPS[n]
    m, cards, tape = 0, None, bytearray()
    for _ in range(size):
        if not m:
            m, cards = 83, bytearray(base)
        state = state*16807%P
        j = ((m-1)*state + P//2)//P
        tape.append(cards[j])
        if pack:
            m -= 1
            cards[j] = cards[m]
    return bytes(tape)


def independent(n, pack, size):
    # Store cards by original slot. Each physical deletion fills the hole
    # with the current last slot. Jump to the RNG state for each proposal.
    d = scalar.deck(n)
    out = bytearray()
    if not pack:
        stream = scalar.Stream(n, 'R', True)
        return bytes(stream[t] for t in range(size))
    for base in range(0,size,83):
        slots = list(range(83))
        for i in reversed(range(83)):
            j = round(i*scalar.state(n+base+83-i)/P)
            out.append(d[slots[j]])
            slots[j], slots[i] = slots[i], slots[j]
        assert sorted(out[-83:]) == list(range(83))
    return bytes(out[:size])


class Indexed:
    """W682 A occurrence lists plus idempotent interval unions for skips."""
    def __init__(self,tape):
        self.hits = Index(tape).hits
        self.level = [[BITS[x] for x in tape]]
        k = 1
        while k*2 <= min(LIMIT,len(tape)):
            a = self.level[-1]
            self.level.append([x|y for x,y in zip(a,a[k:])])
            k *= 2

    def event(self,i,prev,x):
        if x == prev:
            raise ValueError('bar')
        hits = self.hits[x]
        k = bisect.bisect_right(hits,i)
        if k == len(hits) or hits[k]-i > LIMIT:
            raise OverflowError('wait')
        end = hits[k]
        j = end-1
        if i == j:
            return end,0
        level = (j-i).bit_length()-1
        arr = self.level[level]
        seen = arr[i] | arr[j-(1<<level)]
        return end, seen if prev < 0 else seen & ~BITS[prev]


def sequential(tape,i,prev,x):
    if x == prev:
        raise ValueError('bar')
    seen = set()
    for j in range(i,min(i+LIMIT,len(tape))):
        y = tape[j]
        if y == x:
            return j+1,sum(1<<a for a in seen)
        if y != prev:
            seen.add(y)
    raise OverflowError('wait')


def vertices(mask):
    while mask:
        b = mask & -mask
        yield b.bit_length()-1
        mask ^= b


def undirected(directed):
    g = list(directed)
    for x,m in enumerate(directed):
        for y in vertices(m):
            g[y] |= BITS[x]
    return tuple(g)


def trace(step,i,prev,word):
    for x in word:
        j,s = step(i,prev,x)
        assert not s & BITS[x]
        yield x,j,s
        i,prev = j,x


def graph(step,delay,prev,words,size=83):
    g = [0]*size
    for word in words:
        for x,j,m in trace(step,delay,prev,word):
            g[x] |= m
    return undirected(g)


def clique(g):
    """Delete an endpoint of maximum missing degree until complete."""
    left = (1<<len(g))-1
    while True:
        bad = -1
        for x in vertices(left):
            non = left & ~(g[x] | BITS[x])
            if non:
                w = pop(non)
                if w > bad:
                    bad,worst = w,x
        if bad < 0:
            return left
        left ^= BITS[worst]


def proof(g,k,seed,cap=2000000):
    """Canonical color introduction. A no proof lists the chosen vertices
    in preorder. Children in increasing color order are implicit."""
    if pop(seed)>k:
        return 'no',b''
    paint = [0]*len(g)
    left = (1<<len(g))-1
    for i,x in enumerate(vertices(seed)):
        paint[x] = 1<<i
        left ^= BITS[x]
    log = bytearray()
    def visit(left,count):
        if not left:
            assert all(paint) and len(set(paint)) <= k
            assert all(paint[x]!=paint[y] for x in range(len(g)) for y in vertices(g[x]))
            return True
        score = (-1,-1)
        for v in vertices(left):
            forbidden = 0
            for y in vertices(g[v] & ~left):
                forbidden |= paint[y]
            rank = (pop(forbidden),pop(g[v]&left))
            if rank > score:
                score,x,bad = rank,v,forbidden
        choices = ((1<<min(count+1,k))-1) & ~bad
        if len(log)>=cap:
            raise OverflowError
        log.append(x)
        for c in vertices(choices):
            paint[x] = 1<<c
            if visit(left^BITS[x],max(count,c+1)):
                return True
        paint[x] = 0
        return False
    try:
        yes = visit(left,pop(seed))
    except OverflowError:
        return 'unknown',bytes(log)
    return ('yes' if yes else 'no'), bytes(log)


def verify(g,k,seed,log):
    """Check all branches via lists of independent color classes."""
    active = list(vertices(seed))
    assert all(0<=x<len(g) and (g[x]&seed)==seed-(1<<x) for x in active)
    if len(active)>k:
        assert not log
        return
    classes = [[x] for x in active]
    it = iter(log)
    def walk():
        x = next(it,None)
        assert x is not None and 0<=x<len(g) and x not in active
        active.append(x)
        for group in classes:
            if all(not (g[y]>>x)&1 for y in group):
                group.append(x)
                walk()
                group.pop()
        if len(classes)<k:
            classes.append([x])
            walk()
            classes.pop()
        active.pop()
    walk()
    assert next(it,None) is None
