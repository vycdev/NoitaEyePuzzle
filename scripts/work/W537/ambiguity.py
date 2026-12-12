"""Count move completions along the actual opening paths, with no suffix fitting."""
from itertools import combinations, permutations
from functools import cache
from math import comb,factorial
from random import Random
from time import process_time
from screen import G,R,read,write,audit,packets,utc,digest
from audit import apply_key,shape_legal
from grade import decode


def width(row):
    return sum(i!=v for i,v in enumerate(row))


def rook(n,d,k):
    if not 0<=k<=d:
        return 0
    return comb(d,k)*sum((-1)**i*comb(d-k,i)*factorial(n-k-i) for i in range(d-k+1))


@cache
def recurrence(n,d,k):
    if not 0<=k<=d:
        return 0
    if not d:
        return factorial(n)
    return (recurrence(n-1,d-1,k-1)+(d-1)*recurrence(n-1,d-2,k)
            +(n-d)*recurrence(n-1,d-1,k))


def count(row,free,sites):
    available={row[i] for i in free}
    n=len(free)
    common=free&available
    k=sum(row[i]==i for i in free)
    banned=(sites[-1]-1)%len(row)
    by_rook=rook(n,len(common),k)
    if banned in available:
        # Distinct forbidden placements of one output are disjoint.
        by_rook-=sum(rook(n-1,len(common-{banned,s}),k-int(s==banned))
                     for s in free.intersection(sites))
        by_rec=sum(recurrence(n-1,len((free-{s})&(available-{banned})),k-int(s==banned))
                   for s in free.difference(sites))
    else:
        by_rec=recurrence(n,len(common),k)
    assert by_rook==by_rec>=1
    return by_rook


def tiny():
    rng=Random(537)
    stats=[]
    for n in range(4,9):
        trials=0
        for _ in range(100):
            sites=[2,0]
            row=rng.sample(range(n),n)
            while not shape_legal(n,row,sites,range(n+1)):
                row=rng.sample(range(n),n)
            free=set(rng.sample(range(n),rng.randrange(n+1)))
            found=0
            for values in permutations(row[i] for i in free):
                alt=row[:]
                for i,x in zip(free,values):
                    alt[i]=x
                found+=shape_legal(n,alt,sites,[width(row)])
                trials+=1
            assert found==count(row,free,sites)
        stats.append([n,trials])
    return stats


def trace(key,plain,wire,horizon):
    row,sites,deck=key['row'],key['sites'],key['physical']
    used=set()
    used2=0
    for text,glyphs in zip(plain,wire,strict=True):
        depends=[0]*83
        for t,token in enumerate(text[:horizon]):
            s=sites[token]
            used2|=depends[s]
            for earlier in reversed(text[:t]):
                if earlier==26:
                    used.add(s)
                    s=row[s]
                s=(s+1)%83
            assert deck[s]==glyphs[t]
            depends=depends[1:]+depends[:1]
            if token==26:
                depends=[depends[r]|(1<<p) for p,r in enumerate(row)]
    assert used=={i for i in range(83) if used2>>i&1}
    return set(range(83))-used


def alternatives(row,free,sites):
    for size in (2,3):
        for indexes in combinations(sorted(free),size):
            for shift in range(1,size):
                alt=row[:]
                for i,p in enumerate(indexes):
                    alt[p]=row[indexes[(i+shift)%size]]
                if shape_legal(83,alt,sites,[width(row)]):
                    yield alt


def study(a,wire,h):
    key,plain=a['key'],a['plain']
    row,sites=key['row'],key['sites']
    free=trace(key,plain,wire,h)
    total=count(row,free,sites)
    result=dict(free=sorted(free),changed=sum(row[i]!=i for i in free),count=total,
                tried=0,alternative=None)
    if total==1:
        return result
    for alt in alternatives(row,free,sites):
        result['tried']+=1
        other=audit.forward_wire(key['physical'],alt,sites,plain)
        assert all(x[:h]==y[:h] for x,y in zip(other,wire))
        if packets.frame_ok(other):
            second=key|dict(row=alt)
            assert apply_key(key['physical'],alt,sites,plain)==other
            assert decode(second,other)==plain
            assert audit.independent_replay(second,plain,other,range(8,17))==1027
            result['alternative']=dict(changes=[[i,row[i],v] for i,v in enumerate(alt) if v!=row[i]],
                full_hash=digest(other),held_differences=sum(a!=b for x,y in zip(wire,other)
                    for a,b in zip(x[24:30],y[24:30])),
                total_differences=sum(a!=b for x,y in zip(wire,other) for a,b in zip(x,y)))
            break
        if result['tried']>=256:
            break
    return result


def main(root,out):
    start=process_time()
    rows={}
    for ticket,a in read(root/'reveal.json')['answers'].items():
        if a['role']!='plant':
            continue
        wire=read(root/'main'/ticket/'packet.json')['glyphs']
        result={h:study(a,wire,h) for h in (24,30)}
        assert set(result[30]['free'])<=set(result[24]['free'])
        assert result[30]['count']<=result[24]['count']
        rows[a['group']]=result
    write(out/'ambiguity.json',dict(utc=utc(),cpu=process_time()-start,rows=rows))


if __name__=='__main__':
    import sys
    if 'tiny' in sys.argv:
        write(R/'tiny_counts.json',tiny())
    elif 'repeat' in sys.argv:
        main(G/'repeat',R/'repeat')
    else:
        main(G,R)
