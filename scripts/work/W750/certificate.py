"""Small independent W750 proof. Python standard library, no saved results needed.
Run from the root with python3 -B scripts/work/W750/certificate.py.
"""
from functools import lru_cache
import csv
import hashlib
from pathlib import Path
import json

P,M,S=2147483647,16807,234899046
NAMES='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
C0=[50,80,36,76,63,34,27,77,33]


@lru_cache(None)
def predecessors(e,n,r):
    """Allow ANY hold and either final policy, independently on every row."""
    other=set()
    out=[]
    for j in range(4097):
        x=S*pow(M,-e-j,P)%P
        v,rem=divmod((n-r)*x,P)
        v+=r and rem*2>P
        if not j:
            terminal=v
            continue
        # The predecessor at e+j is not part of the row's draws.
        if len(other)>=80:
            out.append(e+j)
        if v==terminal:
            return len(other)+1,out
        other.add(v)
    raise RuntimeError('unproved lag')


def exclusion():
    for g in (26,27,29,30,36,37,81,82):
        layer={g}
        widths=[]
        peaks=[]
        for depth in range(3):
            previous=set()
            for e in layer:
                for n,r in ((82,1),(82,0),(83,1),(83,0)):
                    peak,starts=predecessors(e,n,r)
                    if depth==0:
                        peaks.append(peak)
                    previous.update(starts)
            widths.append(len(previous))
            layer=previous
            if not layer:
                break
        assert not layer
        print('gap',g,'last-row peaks',peaks,'relaxed boundary counts',widths)


def example(seed,k,policy,a,b,den,common):
    # floor(((n-1)+a/den)*x/p+b/den) throughout the rows.
    x=seed
    orders=bytearray()
    lengths=[]
    for j in range(k):
        h={'zero':0,'top':82,'reflected':82-j}[policy]
        order={}
        for count in range(1,4097):
            x=x*M%P
            v=((82*den+a)*x+b*P)//(den*P)
            if v!=h:
                order[v]=None
            if len(order)==81:
                missing,=set(range(83))-order.keys()-{h}
                order[missing]=None
                break
        assert len(order)==82
        lengths.append(count)
        orders.extend(v-(v>h) for v in order)
    assert x==1649875756
    if not common:
        a,b,den=0,1,2
    for m in (30,83):
        pool=list(range(m))
        for i in range(m-1,-1 if m==30 else 0,-1):
            x=x*M%P
            y=((den*i+a)*x+b*P)//(P*den)
            pool[i],pool[y]=pool[y],pool[i]
            if m==83 and i==74:
                assert pool[74:]==C0 and x==1465118639
            if m==83 and i==71:
                assert y==(19 if common else 20)
        if m==30:
            assert x==S
            permutation=bytes(pool)
        else:
            assert pool[74:]==C0 and x==278659395
    print(seed,policy,sum(lengths),hashlib.sha256(orders).hexdigest(),
          hashlib.sha256(permutation).hexdigest())


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    js=json.loads(Path('data/derived/messages.json').read_text())['messages']
    with open('data/derived/trigrams.csv') as stream:
        first={r['message']:int(r['digits_base5'],5) for r in csv.DictReader(stream)
               if r['index']=='0'}
    assert C0==[js[name]['values'][0] for name in NAMES]==[first[name] for name in NAMES]
    exclusion()
    example(1426586550,30,'zero',2,1,4,False)
    example(833735531,30,'top',7,6,21,True)
    example(1553746165,31,'top',7,6,21,True)
    example(1535475011,31,'reflected',7,8,25,True)
