"""Empirical distribution of oracle class sizes on fixed K texts, balanced widths."""
from collections import defaultdict,deque
from itertools import chain,combinations,permutations
from operator import itemgetter
from random import Random
from time import process_time
from unittest.mock import patch
from statistics import mean
from screen import G,R,read,write,utc,packets,audit
from ambiguity import count,trace,width
from audit import shape_legal

NS='W537/20261212/path-v1'


def completions(row,free,sites):
    common=sorted(free.intersection(row[i] for i in free))
    k=sum(row[i]==i for i in free)
    forbidden=(sites[-1]-1)%len(row)
    for diag in combinations(common,k):
        dest=sorted(free.difference(diag))
        src=sorted({row[i] for i in free}.difference(diag))
        # Permute the off-diagonal part only, applying no-double immediately.
        alt=row[:]
        for j in diag:
            alt[j]=j
        def extend(i,values):
            if i==len(dest):
                yield alt[:]
                return
            d=dest[i]
            for j,s in enumerate(values):
                if s!=d and (s!=forbidden or d not in sites):
                    alt[d]=s
                    yield from extend(i+1,values[:j]+values[j+1:])
        yield from extend(0,src)


def tiny():
    rng=Random(3537)
    checked=total=0
    for n in range(4,9):
        sites=[2,0]
        for _ in range(40):
            row=rng.sample(range(n),n)
            while not shape_legal(n,row,sites,range(n+1)):
                row=rng.sample(range(n),n)
            free=set(rng.sample(range(n),rng.randrange(n+1)))
            found=[tuple(x) for x in completions(row,free,sites)]
            expected=set()
            for values in permutations(row[i] for i in free):
                alt=row[:]
                for i,x in zip(free,values):
                    alt[i]=x
                if shape_legal(n,alt,sites,[width(row)]):
                    expected.add(tuple(alt))
            assert set(found)==expected and len(found)==count(row,free,sites)==len(expected)
            checked+=1
            total+=len(found)
    return dict(cases=checked,completions=total)


def emit(plain,key,row):
    get=itemgetter(*row)
    sites=key['sites']
    result=[]
    for body in plain:
        q=deque(key['physical'])
        wire=[]
        for t in body:
            wire.append(q[sites[t]])
            q.rotate(-1)
            if t==26:
                q=deque(get(q))
        result.append(wire)
    return result


def estimate(plain,key,wire,h):
    row=key['row']
    free=trace(key,plain,wire,h)
    total=count(row,free,key['sites'])
    passed=tried=1
    if total>1:
        for alt in completions(row,free,key['sites']):
            if row==alt:
                continue
            other=emit(plain,key,alt)
            tried+=1
            assert all(x[:h]==y[:h] for x,y in zip(wire,other))
            if len(set(chain.from_iterable(other)))==83:
                if passed==1:
                    assert shape_legal(83,alt,key['sites'],[width(row)])
                    assert packets.frame_ok(other)
                    assert audit.forward_wire(key['physical'],alt,key['sites'],plain)==other
                passed+=1
            if passed==128 or tried==10000:
                break
        else:
            assert tried==total
    assert 1<=passed<=tried<=total
    return [len(free),total,tried,passed,passed+total-tried]


def one(a,cohort,w,j):
    label=f"{cohort}/{a['group']}/{w}/{j}"
    plain=a['plain']
    for attempt in range(1,129):
        key,raw,_=packets.draw_cipher(plain,NS,f'{label}/{attempt}',w,align_glyph=False)
        wire,key,_=packets.rename_wire(raw,key)
        if packets.frame_ok(wire):
            break
    else:
        raise RuntimeError(label)
    assert emit(plain,key,key['row'])==wire
    short,long=[estimate(plain,key,wire,h) for h in (24,30)]
    assert short[1]>=long[1] and short[-1]>=long[-2]
    return [cohort,a['group'],w,j,attempt,short,long]


def summarize(rows):
    result={}
    for h,k in [(24,5),(30,6)]:
        table=[r[k] for r in rows]
        result[h]=dict(n=len(rows),ambiguous=sum(t[-2]>1 for t in table),
            exact=sum(t[-2]==t[-1] for t in table),unique=sum(t[-1]==1 for t in table),
            preframe_ambiguous=sum(t[1]>1 for t in table),tested=sum(t[2] for t in table),
            limits={m:[mean(min(1,m/t[j]) for t in table) for j in [-1,-2]] for m in [1,8]})
    return result


def main():
    start=process_time()
    check=tiny()
    rows=[]
    with patch('cd2089_run.check',lambda:None):
        for cohort,root in [('primary',G),('repeat',G/'repeat')]:
            for a in read(root/'reveal.json')['answers'].values():
                if a['role']!='plant':
                    continue
                rows.extend(one(a,cohort,w,j) for w in range(8,17) for j in range(8))
                print(utc(),cohort,a['group'],len(rows),process_time()-start,flush=True)
    stats={w:summarize([r for r in rows if r[2]==w]) for w in range(8,17)}
    assert len(rows)==1152
    write(R/'ceiling.json',dict(utc=utc(),cpu=process_time()-start,tiny=check,
          widths=stats,overall=summarize(rows),rows=rows))


if __name__=='__main__':
    main()
