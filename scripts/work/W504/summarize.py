"""Combine the two cost shards. Replay negatives via a separate pair join."""
from cost import *
from itertools import combinations


def alternate(rows,mask,w):
    # For every panel and pair of retained edges store the possible sets
    # of 3 altered endpoints. No role numbering or incidence index.
    tables={}
    for i,row in enumerate(rows):
        tab=defaultdict(set)
        for s in range(24,len(row)-w+1):
            if not mask[i].isdisjoint(range(s,s+w)):
                continue
            x=row[s:s+w]
            if not 2<=w-len(set(x))<=5:
                continue
            raw=[(a,b) for a,b in combinations(range(w),2) if x[a]==x[b]]
            for edits in combinations(range(w),3):
                left=frozenset(e for e in raw if e[0] not in edits and e[1] not in edits)
                if len(left)==2 and len(set().union(*left))==4:
                    tab[left].add(sum(1<<j for j in edits))
        if tab:
            tables[i]=tab

    def covers(missing,edits):
        return all(bool(edits>>a&1)!=bool(edits>>b&1) for a,b in missing)

    def visit(ids,legs,edges):
        if not ids:
            # At most 3 missing doubletons. Every new pair needs exactly
            # one endpoint among the first leg's still unspent edits.
            used=set().union(*edges)
            for h in legs[0][1]:
                need=[j for j in range(w) if h>>j&1 and j not in used]
                rest=[j for j in range(w) if not h>>j&1 and j not in used]
                for ends in permutations(rest,len(need)):
                    more=tuple(zip(need,ends))
                    if all(abs(a-b)>1 for a,b in more) and all(
                         any(covers(more,z) for z in holes) for _,holes in legs[1:]):
                        return True
            return False
        for fixed,options in tables[ids[0]].items():
            union=edges|fixed
            if len(union)>5 or len(set().union(*union))!=2*len(union):
                continue
            reduced=[]
            for pair,holes in legs+[(fixed,options)]:
                keep=[h for h in holes if covers(union-pair,h)]
                if not keep:
                    break
                reduced.append((pair,keep))
            else:
                if visit(ids[1:],reduced,union):
                    return True
        return False

    return any(visit(ids,[],frozenset()) for ids in combinations(sorted(tables,key=lambda i:len(tables[i])),4))


def main():
    start=time.perf_counter()
    rows,_,m=inputs()
    cases={}
    for j in (0,1):
        block=json.loads((OUT/f'cost{j}.json').read_text())
        assert set(map(int,block['records']))==set(range(j,999,2))
        cases.update({int(k):v for k,v in block['records'].items()})
    assert set(cases)==set(range(999))
    hist=Counter(v[0] for v in cases.values())
    failed=sorted(k for k,v in cases.items() if not v[0])
    for w in W:
        # Simple positive control with two retained and three added edges.
        x=bytes(range(w-2))+bytes([0,1])
        toy=[bytes(range(24))+x for _ in range(4)]
        assert alternate(toy,[set(range(24))]*4,w)
    for k in failed:
        x=draw(rows,m[1],rng('cost-N',k))
        assert not any(alternate(x,m[1],w) for w in W)
        print('checked',k,flush=True)
    successes=999-len(failed)
    lo=bound(successes,999)
    assert abs(sum(comb(999,i)*(1-lo)**i*lo**(999-i)
                   for i in range(len(failed)+1))-.05)<1e-10
    result=dict(hist=hist,failed=failed,lower=lo,p=(successes+1)/1000,
                seconds=time.perf_counter()-start)
    print(result)
    (OUT/'summary.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
