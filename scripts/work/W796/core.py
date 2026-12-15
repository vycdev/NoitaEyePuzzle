"""Public inputs, W777 completion counts and two equivalent signed encoders."""
import hashlib
import itertools
import random
import types
from operator import itemgetter
from pathlib import Path

# Reuse W777's six allowlisted links, input checks and exact subset sampler.
# The W777 module creates paths on import, so redirect *before* execution.
path = Path("scripts/work/W777/model.py")
m = types.ModuleType("model796")
exec(compile(path.read_text().replace('work_W777"', 'work_W796"')
             .replace('work/W777"', 'work/W796"'), str(path), "exec"), vars(m))
W, V = m.W, m.V
BASE, I, TMP, OUT = m.BASE, m.I, m.TMP, m.OUT
assert TMP.name == "work_W796" and OUT.name == "W796"
MOVES = [m.CELLS[4*j][2] for j in range(3)]
STOPS = ['D9.9','D.82','D.83']
SIGNS = ['even','odd','low','high','plus','minus']
# Ordering also used in screen.cpp.
CELLS = [(j, d, f) for dset in [range(4), range(4,6)]
         for j in range(3) for d in dset for f in (1,3)]
LABELS = [f'{STOPS[j]}.{SIGNS[d]}.c{f}' for j,d,f in CELLS]
STRATA = list(itertools.product(('EN','FI'), (50,100)))


def seed(*parts):
    return random.Random('/'.join(map(str, (796,) + parts))).getrandbits(64)


def rng(*parts):
    return random.Random(seed(*parts))


def plus(x, d):
    return (x % 2 == 0, x < 41, True)[d//2] != bool(d % 2)


def actions(S, R, swaps):
    U = []
    for move in [m.H.inv(S), S]:
        gather = []
        for a,pair in enumerate(swaps):
            u = move.copy()
            if pair is not None:
                i,j = pair
                u[i],u[j] = u[j],u[i]
            assert all(u[x] != R[a] for x in R)
            gather.append(itemgetter(*u))
        U.append(gather)
    return U


def key(rand, S, bank, act):
    R = bank.draw(rand)
    tab = set(R)
    inv = m.H.inv(S)
    assert tab.isdisjoint(S[x] for x in R)
    swaps = []
    for r in R:
        pair = None
        if rand.random() < act/100:
            # S and S^-1 send a card at r to either neighbor. Both
            # start outside R. Only moving one into R can break the rule.
            nbr = {S[r], inv[r]}
            while True:
                i,j = rand.sample(I,2)
                if (i in nbr and j in tab) or (j in nbr and i in tab):
                    continue
                pair = (i,j)
                break
        swaps.append(pair)
    return R, swaps, actions(S,R,swaps)


def encode(text,B,d,keydata,trace=False):
    R,_,U = keydata
    deck = B
    out = []
    signs = [plus(B.index(g),d) for g in I]
    walk = [0]
    for a in text:
        g = deck[R[a]]
        out.append(g)
        positive = signs[g]
        deck = U[positive][a](deck)
        if trace:
            walk.append(walk[-1]+(1 if positive else -1))
    return out, list(deck), walk


def physical(text,B,d,S,keydata):
    R,swaps,_ = keydata
    loc = m.H.inv(B)
    out = []
    inv = m.H.inv(S)
    for a in text:
        g = loc.index(R[a])
        out.append(g)
        x = B.index(g)
        e = [1-2*(x&1),2*(x&1)-1,1 if x<=40 else -1,
             -1 if x<=40 else 1,1,-1][d]
        step = inv if e==1 else S
        loc = [step[y] for y in loc]
        if swaps[a] is not None:
            i,j = swaps[a]
            ia,ib = loc.index(i),loc.index(j)
            loc[ia],loc[ib] = j,i
    return out, m.H.inv(loc)


def packet(tag,lang,act,cell,unrelated=False):
    j,d,f = CELLS[cell]
    S = MOVES[j]
    B = BASE[j!=0]
    A = len(W.TEXT[lang][1])
    tx,_,_ = W.plaintext(rng(tag,'N'),lang,'N')
    assert W.shared_prefix([[0]+list(t) for t in tx]) == W.SPRE
    retries = 0
    if unrelated:
        rand = rng(tag,'move')
        while True:
            S = rand.sample(I,83)
            bank = m.Banks(S,A)
            if bank.total:
                break
            retries += 1
    else:
        bank = m.banks(tuple(S),A)
    assert bank.total
    K = key(rng(tag,'letters'),S,bank,act)
    rows = []
    for i,plain in enumerate(tx):
        text = plain[f-1:]
        glyphs,last,_ = encode(text,B,d,K)
        assert physical(text,B,d,S,K) == (glyphs,last)
        assert not V.has_double(glyphs)
        rows.append([m.TAIL[i],66,5][:f]+glyphs)
    assert W.shared_prefix(rows) == W.SPRE
    return rows, sum(p is not None for p in K[1]), retries


def cases():
    for s,(lang,act) in enumerate(STRATA):
        for i in range(200):
            yield f'T{s}-{i}',lang,act,(i+8*s)%24,False
    for i in range(500):
        s = i%4
        yield f'U{i}',*STRATA[s], (i//4+6*s)%24, True


def batch():
    for i in range(8):
        tag = 'body'+str(i)
        pi = rng(tag).sample(I,83)
        yield tag, [[r[0]]+[pi[g] for g in r[1:]] for r in W.EYES], BASE
    for i in range(8):
        tag = 'deck'+str(i)
        pi = rng(tag).sample(range(74),74)+I[74:]
        yield tag, W.EYES, [[B[j] for j in pi] for B in BASE]


def checks():
    files = m.check_input()
    files[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    assert W.EYES == m.scalar.load_trigrams()
    for i,stop in enumerate((9,82,83)):
        B,state = m.scalar.shuffle(stop)
        assert B==BASE[i!=0] and MOVES[i] == m.scalar.shuffle(82,state)[0]
    summary = []
    for S in MOVES:
        lens = [len(c) for c in m.cycles(S)]
        summary.append([lens,sum(n//2 for n in lens),*[m.banks(tuple(S),a).total for a in (27,30)]])
    # Function aliases in glyph coordinates require equal choice of
    # conjugated move for every possible emission.
    distinct = set()
    for j,d,f in CELLS:
        B,S = BASE[j!=0],MOVES[j]
        maps = [tuple(B[v[B.index(g)]] for g in I) for v in (m.H.inv(S),S)]
        distinct.add((f,tuple(maps[plus(B.index(g),d)] for g in I)))
    assert len(distinct)==36
    return dict(files=files,banks=summary,distinct=len(distinct))


if __name__ == '__main__':
    data = checks()
    data['toys'] = m.exhaust()
    print(data)
    m.dump('checks.json',data)
