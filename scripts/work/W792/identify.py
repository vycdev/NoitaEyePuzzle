"""Prove uniqueness of the correction differences on practice cases only."""
from collections import Counter
import time

from common import frames, order_for, write
from practice import planted, english

G, RHS, EVENTS = 246, 329, 330
VARIABLES = (1 << RHS)-1


def add(x,y,z,w):
    # Positive planes x,z and negative planes y,w
    return (x & ~(z|w)) | (z & ~(x|y)) | (y&w), (y & ~(z|w)) | (w & ~(x|y)) | (x&z)


def indices(mask):
    while mask:
        value = mask & -mask
        yield value.bit_length()-1
        mask ^= value


def known(ev, d, book):
    classes,tags,prof = book
    bits = [prof[i][0] for i in classes]
    target = {}
    for t,a,s,o,g in ev:
        required = (tags[a] - d[t] - prof[classes[o]][1+bits[s]])%3
        assert target.setdefault(g, required) == required
    assert len(target)==83
    return bits, [(target[i]-target[82])%3 for i in range(83)]


def project(ev,d,order,target,seconds,fixed=None):
    """Prune on proof of the particular projected solution, never on a guess."""
    start=time.process_time()
    by={s:[] for s in order}
    for i,(_,a,s,o,g) in enumerate(ev):
        by[s].append(i)
    basis={}
    selectors={}
    stats=Counter()
    prefix=[]
    proofs=set()

    def insert(i):
        t,a,s,o,g=ev[i]
        x=(1<<a) | (1<<(EVENTS+i)) | ((d[t]==1)<<RHS)
        y=(1<<((1+selectors[s])*82+o)) | (1<<(G+g)) | ((d[t]==2)<<RHS)
        while True:
            variables=(x|y)&VARIABLES
            if not variables:
                if ((x|y)>>RHS)&1:
                    certify((x,y),None)
                    return False
                return True
            bit=variables&-variables
            k=bit.bit_length()-1
            if k not in basis:
                basis[k]=(x,y) if x&bit else (y,x)
                return True
            a1,a2=basis[k]
            x,y=add(x,y,a2,a1) if x&bit else add(x,y,a1,a2)

    def certify(row, pivot):
        # Independent direct sums from signed original events.
        plus,minus=row
        assert not plus&minus
        c=[0]*(RHS+1)
        for mask, sign in ((plus,1),(minus,-1)):
            for idx in indices(mask>>EVENTS):
                t,a,s,o,g=ev[idx]
                c[a]+=sign
                c[82*(1+selectors[s])+o]-=sign
                c[G+g]-=sign
                c[RHS]+=sign*d[t]
        assert all(v%3==(((plus>>i)&1)-((minus>>i)&1))%3 for i,v in enumerate(c))
        if pivot is None:
            assert all(v%3==0 for v in c[:RHS]) and c[RHS]%3!=0
        else:
            assert all(v%3==0 for v in c[:pivot]) and c[pivot]%3==1
            assert sum(v*w for v,w in zip(c[G:RHS],target))%3==c[RHS]%3

    def solved():
        # Translation of G against H is always free. If projected rank
        # reaches 82, the first 82 G columns pivot and the last is free.
        rows = [k for k in basis if k>=G]
        stats['max_G_rank']=max(stats['max_G_rank'],len(rows))
        if len(rows)<82:
            return False
        assert sorted(rows)==list(range(G,G+82))
        for k in rows:
            x,y=basis[k]
            residual=sum(target[j] for j in indices((x&VARIABLES)>>G))
            residual-=sum(target[j] for j in indices((y&VARIABLES)>>G))
            if (residual-(x>>RHS&1)+(y>>RHS&1))%3:
                return False
        for k in rows:
            # Even a repeated proof must be rechecked under this path's selector bits.
            certify(basis[k],k)
            proofs.add(basis[k])
        stats['G_rows_checked']+=82
        return True

    def walk(path):
        if time.process_time()-start>seconds:
            raise TimeoutError
        depth=len(path)
        if depth==len(order):
            stats['unresolved']+=1
            return False
        s=order[depth]
        for bit in ([fixed[s]] if fixed is not None else ([0] if not path else [0,1])):
            selectors[s]=bit
            here=path+str(bit)
            saved=len(basis)
            stats['nodes']+=1
            if not all(insert(i) for i in by[s]):
                stats['contradictions']+=1
                prefix.append(here)
            elif solved():
                stats['forced']+=1
                prefix.append(here)
            elif not walk(here):
                return False
            while len(basis)>saved:
                basis.popitem()
            del selectors[s]
        return True

    try:
        done=walk('')
    except TimeoutError:
        done=False
        stats['timeout']=1
    if done:
        assert fixed is None and stats['forced']
        paths=sorted(prefix)
        assert all(p.startswith('0') for p in paths)
        assert not any(b.startswith(a) for a,b in zip(paths,paths[1:]))
        assert sum(1<<(len(order)-len(p)) for p in paths)==1<<(len(order)-1)
        stats['max_depth']=max(map(len,prefix))
        stats['unique_rows']=len(proofs)
    stats['cpu']=time.process_time()-start
    return dict(status='FORCED' if done else 'UNKNOWN',**stats)


def main():
    bases,books=frames.decks(),english()
    cases=[]
    start=time.process_time()
    for i in range(36):
        info,packet,ev,d,book=planted(i,books,bases)
        bits,target=known(ev,d,book)
        order=order_for(ev)
        result=project(ev,d,order,target,10.)
        # Pick an entry different from the reference, with actual visits.
        drop=(37*i+17)%82
        short=[e for e in ev if e[-1]!=drop]
        test=project(short,d,order,target,10.,bits)
        assert test['status']=='UNKNOWN' and test['unresolved']==1 and test['max_G_rank']<82
        assert not test.get('contradictions')
        print(i,result['status'],result['nodes'],result.get('forced'),test['max_G_rank'],flush=True)
        cases.append(dict(seed=info['seed'],cell=info['cell'],removed=drop,
                          reduced_rank=test['max_G_rank'],**result))
    write('identification.json',dict(cpu=time.process_time()-start,cases=cases))


if __name__=='__main__':
    main()
