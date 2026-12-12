"""Nonempty, multiply realizable checks for stream.cpp."""
import stream
from stream import *
from itertools import product


def group(seq,start):
    freq=Counter(zip(seq[start:],seq[start+1:]))
    out=defaultdict(list)
    for a,b in freq:
        out[a].append(b)
    def walk(prefix):
        a=prefix[-1]
        if len(prefix)==len(seq):
            yield prefix
        for b in out[a]:
            if freq[a,b]:
                freq[a,b]-=1
                yield from walk(prefix+[b])
                freq[a,b]+=1
    return list(walk(seq[:start+1]))


def check(b,start):
    choices=group(b,start)
    assert len(choices)==euler_support.trail_count(b[start:])
    results,meta=invoke(b,0,start)
    assert not meta['cap'] and results==invoke(b,1,start)[0]
    for k,(counts,best) in enumerate(results):
        if k==32:
            valid=[x for x in choices if max(running.ranks([x])[0])<30]
        else:
            d=k-15 if k<31 else 0
            valid=[]
            for x in choices:
                r=[(audit.CHART[a].index(z)-17*j)%82 for j,(a,z) in enumerate(zip(x,x[1:]),1)]
                if all(2*(y//2)+r[(j+d)%len(r)]%2<(26 if k==31 else 29) for j,y in enumerate(r)):
                    valid.append(x)
        assert counts==Counter(hamming([x],[b]) for x in valid)
        assert best==max(valid,key=lambda x:(hamming([x],[b]),x),default=[])
    return dict(words=len(choices),necessary=sum(results[32][0].values()),
                repeated=max(Counter(zip(b[start:],b[start+1:])).values())>1,
                partial=len({sum(c.values()) for c,x in results[:31]})>1)


if __name__=='__main__':
    start=cpu()
    stream.deadline=start+100
    rows=[check([9,26,45,63,77,9,26,46,64,78,9],0),
          check([9,26,45,63,77,9,27,46,64,78,9],0)]
    for c in generate(samples.load_books(),'development',False):
        for b in c['wire']:
            rows.append(check(b[:34],24))
    rng=rng_for('W533','positive')
    for i in range(64):
        walk=[66]
        for j in range(1,11):
            ys=[audit.CHART[walk[-1]][(x+17*j)%82] for x in range(30)]
            old=[x for x in ys if x in walk]
            walk.append(rng.choice(old or ys))
        rows.append(check(walk,0))
    stats=dict(groups=len(rows),positive=sum(r['necessary']>0 for r in rows),
               multiple=sum(r['necessary']>1 for r in rows),words=sum(r['words'] for r in rows),
               partial=sum(r['partial'] for r in rows),repeated=sum(r['repeated'] for r in rows))
    assert stats["multiple"] and stats["partial"] and stats["repeated"]
    print(stats)
    write(OUT/'positive.json',dict(cpu=cpu()-start,stats=stats,rows=rows))
