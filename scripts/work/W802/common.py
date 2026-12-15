"""Public inputs, matched rows, W773 packets, two physical encoders. Run from repository root with -B."""
import hashlib
import random
import time
import types
from functools import lru_cache
from operator import itemgetter
from pathlib import Path

SRC = Path('scripts/work')
# Reuse W777's allowlist, W773 loader and checks without creating any W777 files.
def adapted(path, edits, end=None):
    text = path.read_text().split(end)[0] if end else path.read_text()
    for old, new in edits:
        assert old in text
        text = text.replace(old, new)
    module = types.ModuleType(path.stem)
    module.__file__ = str(path)
    exec(compile(text, str(path), 'exec'), vars(module))
    return module


m = adapted(SRC/'W777/model.py', [('work/W777','work/W802'), ('work_W777','work_W802')])
machine = adapted(SRC/'W721/w721lib.py', [('import numpy as np','')], 'def enc_sd')
# System Python lacks NumPy. Keep W735's scalar shuffle arithmetic verbatim,
# using a list as the output container. Import only the required constants and routine.
w735 = adapted(SRC/'W735/w735lib.py', [
    ('import numpy as np',''), ('import w720lib as L', 'class L:\n    P,G,HALF=2147483647,16807,1073741823\n    STOP9,STOP82,SINGLE=1465118639,278659395,1914101305\n    PANELS=()'),
    ('np.empty((n, NL), np.int64)', '[None]*n')], 'def shuffles_independent')
W, V = m.W, m.V
P, G, START = m.P,m.M,m.START
TMP, OUT = m.TMP, m.OUT
I = m.I
BASE = m.BASE
TAIL = m.TAIL
OFF = [9,82,83]
CELLS = [(d,sg,f) for d in OFF for sg in '+-' for f in (1,3)]
LABELS = [f'{d}{sg}.c{f}' for d,sg,f in CELLS]
N = max(W.LENS)-1
ROOT = Path('scripts/work/W802')


def rng(*tag):
    return random.Random(random.Random('/'.join(map(str,(802,)+tag))).getrandbits(64))


def base(j, decks=BASE):
    return decks[int(CELLS[j][0] != 9)]


def moves(j, root=START, length=N):
    d, sign, _ = CELLS[j]
    stop = root * pow(G,d,P) % P
    qs = w735.shuffles(stop,length)
    return [[0]+[v+1 for v in (p if sign=='+' else m.H.inv(p))] for p in qs]


def by_power(j,root=START,length=N):
    # Reverse the individual exchanges. Produces old -> new tail slot.
    d, sign, _ = CELLS[j]
    result = []
    for t in range(length):
        q = I.copy()
        for i in range(1,82):
            s = root*pow(G,d+t*81+82-i,P) % P
            a,b = divmod(i*s,P)
            u = a + int(2*b>P)
            q[i+1],q[u+1] = q[u+1],q[i+1]
        result.append(q if sign=='+' else m.H.inv(q))
    return result


@lru_cache(6)
def fixed(index):
    rows = moves(2*index)
    rev = by_power(2*index)
    assert all(m.H.inv(p)==q for p,q in zip(rows,rev))
    return ops(rows)


def ops(rows):
    return [(itemgetter(*p),bytes(m.H.inv(p))+bytes(173)) for p in rows]


def key(rand, size, act):
    readers = rand.sample(range(1,83),size)
    changes = [tuple(rand.sample(range(1,83),2)) if rand.random()<act else (0,0) for _ in readers]
    return readers,changes


def reset(B, head):
    deck = list(B)
    if len(head)==3:
        i = deck.index(head[-1])
        deck[i],deck[0] = deck[0],deck[i]
    return deck


def encode(tx, B, head, K, table, check=True):
    readers,changes = K
    deck = reset(B,head)
    out = list(head)
    for a,(gather,_) in zip(tx,table):
        r = readers[a]
        out.append(deck[r])
        deck[0],deck[r] = deck[r],deck[0]
        deck = list(gather(deck))
        u,v = changes[a]
        deck[u],deck[v] = deck[v],deck[u]
    assert len(out)==len(tx)+len(head)
    if check:
        pos = bytearray(m.H.inv(B))
        if len(head)==3:
            h = head[2]
            pos[B[0]],pos[h] = pos[h],0
        for g,a,(_,step) in zip(out[len(head):],tx,table):
            assert pos[g]==readers[a]>0
            top = pos.index(0)
            pos[top],pos[g] = pos[g],0
            pos = pos.translate(step)
            u,v = changes[a]
            x,y = pos.index(u),pos.index(v)
            pos[x],pos[y] = v,u
        assert m.H.inv(pos)==deck
    return out


def draw_packet(tag,lang,act,j,version='N'):
    tx,_,_ = W.plaintext(rng(tag,'text'),lang,version)
    assert W.shared_prefix([[0]+t for t in tx])==W.SPRE
    size = len(W.TEXT[lang][1])
    rand = rng(tag,'key')
    f = CELLS[j][2]
    bodies = [t[f-1:] for t in tx]
    heads = [r[:f] for r in W.EYES]
    B = base(j)
    for skipped in range(1000):
        K = key(rand,size,act)
        if all(reset(B,h)[K[0][b[0]]]!=h[-1] for h,b in zip(heads,bodies)):
            return bodies,heads,K,skipped
    raise RuntimeError('seam redraw')


def pair(tag,lang,act,j):
    bodies,heads,K,skipped = draw_packet(tag,lang,act,j)
    other = rng(tag,'other').randrange(1,P)
    assert other!=START
    for arm,table in [('T',fixed(j//2)),('U',ops(moves(j,other)))]:
        rows = [encode(b,base(j),h,K,table) for h,b in zip(heads,bodies)]
        assert all(not V.has_double(r) for r in rows) and W.shared_prefix(rows)==W.SPRE
        yield arm,rows,sum(i!=v for i,v in K[1]),skipped


def batch():
    for i in range(8):
        tag = 'body'+str(i)
        pi = rng(tag).sample(I,83)
        yield tag,[[r[0]]+[pi[g] for g in r[1:]] for r in W.EYES],BASE
    for i in range(8):
        tag = 'deck'+str(i)
        pi = rng(tag).sample(range(74),74)+I[74:]
        yield tag,W.EYES,[[B[j] for j in pi] for B in BASE]


if __name__=='__main__':
    tic = time.monotonic()
    files = m.check_input()
    for file in ('W777/model.py','W777/screen.cpp','W777/verify.py','W735/w735lib.py'):
        files[str(SRC/file)] = hashlib.sha256((SRC/file).read_bytes()).hexdigest()
    assert machine.load_trigrams()==W.EYES
    assert [s for _,s in w735.STOPS]==[START*pow(G,d,P)%P for d in OFF]
    assert all(not V.has_double(r) for r in W.EYES)
    assert len(set((tuple(moves(j)[0]),CELLS[j][2]) for j in range(12)))==12
    for j in range(0,12,2):
        fixed(j//2)
        r = rng('test',j).randrange(1,P)
        assert [m.H.inv(q) for q in moves(j,r)]==by_power(j,r)
    m.dump('checks.json',dict(inputs=files,settings=LABELS,alphabet={l:abc for l,(_,abc) in W.TEXT.items()},
                              sizes=W.LENS,stops=w735.STOPS,seconds=time.monotonic()-tic))
    print('input checks ok',time.monotonic()-tic)
