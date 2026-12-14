"""W750. Integer PM model, physical replay, and local references. Run at repo root."""
import hashlib
import itertools
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, 'scripts/work/W718')
import base
import verify

P, M, S, LIMIT = base.P, base.A, base.S, base.LIMIT
OUT = Path('results/work/W750')
if not __debug__:
    raise RuntimeError('Assertions required')
pm, rewind = base.helpers('scripts/work/W681/common.py', ('pm', 'rewind'))
inverse, = base.helpers('scripts/work/W681/retry_inverse.py', ('inverse',), P=P, A=M)
held_direct, held_explicit, held_end = base.helpers(
    'scripts/work/W681/held.py', ('direct','explicit','ends'),
    P=P, A=M, MAX=LIMIT, rewind=rewind, pm=pm)
POLICIES = ('plain','zero','top','row','reflected')
MENU = [(a,a+extra,h,r,f,m,s)
        for a,extra,h,r,f in itertools.product((27,30,37), range(2),POLICIES,(1,0),range(2))
        for m,s in itertools.product((a,82),range(2))]
assert len(MENU)==len(set(MENU))==480
FORMAT = ['A','rows','hold','rounded','force','shuffle_size','singleton']


def holds(k, policy, w=82):
    return [dict(plain=None,zero=0,top=w,row=j,reflected=w-j)[policy] for j in range(k)]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, value):
    data = (json.dumps(value,separators=(',',':'))+'\n').encode()
    assert len(data) < 1<<20
    (OUT/(name+'.json')).write_bytes(data)


class Budget:
    def __init__(self):
        self.cpu, self.wall = time.process_time(), time.monotonic()

    def report(self):
        dt = time.process_time()-self.cpu
        if dt >= 1500:
            raise TimeoutError('Traversal reached 25 CPU minutes')
        return dict(cpu=dt, elapsed=time.monotonic()-self.wall)


def shuffle(x,m,s,p=P,mult=M):
    idx = list(range(m))
    for i in range(m-1,-s,-1):
        x = x*mult%p
        j = (i*x+p//2)//p
        idx[i],idx[j] = idx[j],idx[i]
    return x,bytes(idx)


def make(seed, cell, w=82, p=P, mult=M):
    """Physical forward analogue of retry_forward.py/retry.cpp with held bins."""
    a,k,policy,r,f,m,s = cell
    orders, lengths = [], []
    x, leading = seed, 0
    for h in holds(k,policy,w):
        n = w+(h is not None)
        seen = bytearray(n)
        if h is not None:
            seen[h] = 1
        seq = bytearray()
        for d in range(1,min(p-1,LIMIT)+1):
            x = x*mult%p
            j = ((n-r)*x+r*(p//2))//p
            if seen[j]:
                leading += not seq
                continue
            seen[j] = 1
            seq.append(j)
            if len(seq)==w-f:
                if f:
                    seq.append(seen.index(0))
                break
        else:
            if p-1<=LIMIT:
                return None
            raise TimeoutError('forward row capped')
        orders.append(bytes(seq))
        lengths.append(d)
    end,perm = shuffle(x,m,s,p,mult)
    return end,x,perm,lengths,tuple(orders),leading


def pop_shuffle(seed,m,s):
    removed = []
    pool = list(range(m))
    x = seed
    while len(pool)>1-s:
        x = pm(x)
        q,t = divmod((len(pool)-1)*x,P)
        slot = q+(2*t>=P)
        removed.append(pool[slot])
        pool[slot] = pool[-1]
        pool.pop()
    return x,bytes(pool+removed[::-1])


def audit(seed,cell,physical):
    """Compare every arrival, row boundary, shuffle and deal to other forward code."""
    a,k,policy,r,f,m,s = cell
    end,target,perm,lengths,orders,leading = physical
    assert len(lengths)==len(orders)==k
    x = seed
    ranks = []
    for j,(d,seq) in enumerate(zip(lengths,orders)):
        h = [None,0,82,j,82-j][POLICIES.index(policy)]
        n = 82+int(h is not None)
        x1,d1,other = base.forward(x,n,('0','1/2') if r else (1,0),f,h)
        assert (d1,bytes(other))==(d,seq)
        assert sorted(other)==[b for b in range(n) if b!=h]
        ranks.append(bytes(b-(h is not None and b>h) for b in seq))
        x = x1
    assert x==target and pop_shuffle(target,m,s)==(end,perm)
    assert end==seed*pow(M,sum(lengths)+m-1+s,P)%P
    states,_,d9,d = base.deal(end)
    assert pop_shuffle(end,83,0)==(states[-1],bytes(d))
    assert d[74:]==d9[74:]
    return tuple(ranks)
