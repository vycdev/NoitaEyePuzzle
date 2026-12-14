"""Feedback by the rank before/after deletion at every post-deal stop."""
from collections import Counter
import itertools
from common import P,G,DM,FB,save,run,wires,L,Q
from difference import bound,compare


def paths(rows,B,kind):
    pos={c:i for i,c in enumerate(B)}
    out=[]
    for row in rows[:2]:
        path=[]
        for t in range(25,50):
            g,c=row[t-1:t+1]
            i,j=pos[g],pos[c]
            if kind=='slot':
                physical=B
                rank=j
            elif kind=='lin':
                physical=list(B)
                physical.remove(g)
                rank=j-int(j>i)
            else:
                physical=B[i+1:]+B[:i]
                rank=(j-i-1)%83
            assert g!=c and physical.index(c)==rank
            path.append(1+rank)
        out.append(tuple(path))
    assert out[0][13:]==out[1][13:]
    return tuple(out)


def main():
    data,rebuilt=wires()
    groups={}
    by_kind={}
    banks=[]
    identity=list(range(83))
    for k in range(9,83):
        B,state=L.shuffle_states(k)
        assert Q.deck(k)==(B,state) and B[74:]==L.C0
        banks.append(tuple(B))
        for kind in ('slot','lin','cyc'):
            z=paths(data,B,kind)
            assert z==paths(rebuilt,B,kind)
            groups.setdefault(z,[]).append([k,kind])
            by_kind.setdefault(kind,set()).add(z)
    stats=[]
    slopes={}
    tests=[]
    for pair,names in groups.items():
        first=[w[:13] for w in pair]
        check={fb:compare(first,fb) for fb in FB}
        sig=tuple(z*G for z in pair[0][13:-1])
        if sig not in slopes: slopes[sig]=len(slopes)
        stats.append(dict(names=names,comparison=check,slope_id=slopes[sig]))
    additive=(G,)*11
    slopes.setdefault(additive,len(slopes))
    for slope in slopes:
        for dm in DM:
            tests.append([P,bound(P,dm),12]+list(slope))
    counts,dt=run('difference',tests)
    verified=Counter()
    fail=[]
    for item in stats:
        for fb,dm in itertools.product(FB,DM):
            idx=item['slope_id'] if fb=='mul' else slopes[additive]
            if item['comparison'][fb]['merged'] or counts[2*idx+DM.index(dm)][-1]:
                fail.append([item['names'],fb,dm])
            else:
                verified[fb+'/'+dm]+=len(item['names'])
    endpoints=Counter(next((38+i for i,v in enumerate(row) if v==0),50) for row in counts)
    label=paths(data,identity,'slot')
    summary=dict(banks=len(set(banks)),per_kind={key:len(v) for key,v in by_kind.items()},
                 paths=len(groups),label_alias=label in groups,slope_lists_including_add=len(slopes),
                 distinct_transition_pairs=len({(c['comparison']['add']['shift'],c['comparison']['mul']['ratio']) for c in stats}),
                 c37_diff=sum(len(keys) for (a,b),keys in groups.items() if a[12]!=b[12]),
                 verified=verified,unresolved=fail,first_empty=endpoints,seconds=dt)
    print(summary)
    save('ranks',dict(summary=summary,paths=stats,slopes=list(slopes),counts_R_mod_interleaved=counts))


if __name__=='__main__': main()
