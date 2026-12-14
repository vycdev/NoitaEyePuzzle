"""Cross-move test over all known prefix moves on pairs 2 and 9."""
from collections import defaultdict,Counter
from itertools import combinations
from time import process_time as cpu
from unittest.mock import patch
import trial,transport,maps,rivals
from inputs import out,save
from solve import change,menu,timed
from continuations import project,canonical,cut
from expanded import allmoves
from screen640 import data

def oldrows(p,m):
    t=p['crib']
    short=[r[:30] for r in t]
    wire=[r[:30] for r in p['glyphs']]
    tab=transport.tables(t,m)
    old=set(sum(short,[]))
    return {canonical([d.get(tab[i][j][s[u]],83+tab[i][j][s[u]]) for i,r in enumerate(t)
                       for j,u in enumerate(r) if j>=30 and u in old])
            for s,d in transport.fits(short,wire,m,tab)}

def fwdold(p,m):
    short={k:[r[:30] for r in v] for k,v in p.items()}
    old=set(sum(short['crib'],[]))
    from multiple import facts
    boards=list(facts(p,m))
    sigs=set()
    for s in maps.maps(short,dict(move=m,witness_sites=list(range(27)))):
        root=list(range(83,166))
        for (i,j),t,d,g in boards:
            if j<30: root[d[s[t]]]=g
        sigs.add(canonical([root[d[s[t]]] for (i,j),t,d,g in boards if j>=30 and t in old]))
    return sigs

def possible(p,moves):
    old=set(t for r in p['crib'] for t in r[:30])
    keep=[6*i+j-30 for i,r in enumerate(p['crib']) for j,t in enumerate(r) if j>=30 and t in old]
    edit={6*i+j-30 for i,j in menu(p,27,30)}
    sigs=[]
    times=[]
    for rank,m in enumerate(moves,1):
        a,t=timed(oldrows,p,m)
        b,u=timed(fwdold,p,m)
        assert a==b and a
        times.append([t,u])
        sigs.extend((rank,x) for x in sorted(a))
    # Reverse-signature join after removing each editable old cell.
    pairs=defaultdict(set)
    for z in edit:
        buckets=defaultdict(set)
        for rank,sig in sigs:
            key=cut(sig,keep.index(z))[0] if z in keep else sig
            buckets[key].add(rank)
        for ranks in buckets.values():
            for a,b in combinations(sorted(ranks),2): pairs[a,b].add(z)
    # Independent pairwise comparison of named values and fresh equivalence.
    def pattern(sig):
        seen=defaultdict(list)
        for i,x in enumerate(sig):
            if x>=83: seen[x].append(keep[i])
        return bytes(min(x,83) for x in sig),set(e for v in seen.values() for e in combinations(v,2))
    check=defaultdict(set)
    for (a,(x,u)),(b,(y,v)) in combinations([(r,pattern(s)) for r,s in sigs],2):
        if a==b: continue
        hits=edit.copy()
        if x!=y:
            for i,(l,r) in enumerate(zip(x,y)):
                if l!=r: hits.intersection_update([keep[i]])
                if not hits: break
        if not hits: continue
        for e in u^v: hits.intersection_update(e)
        if hits: check[a,b].update(hits)
    assert pairs==check
    return pairs,len(sigs),times

def tests():
    for i in [2,9,5]:
        p,r=data()[i-1]
        if i==5:
            for a,b,x,y in trial.read(out/'correction.json')['pair5']['edits'][0]:
                p=change(p,(a,b,y))
        moves,status=allmoves(i,r)
        assert status=='EXHAUSTED'
        yield str(i) if i!=5 else 'control',p,moves

def main():
    start=cpu()
    rows={}
    for i,p,moves in tests():
        pairs,n,times=possible(p,moves)
        rows[i]=dict(times=times,n=n,pairs=[[a,b,sorted(z)] for (a,b),z in sorted(pairs.items())])
        print(i,n,len(pairs),sum(map(len,pairs.values())),Counter(map(len,pairs.values())),cpu()-start,flush=True)
        assert cpu()-start<900
        save('candidates.json',dict(cpu=cpu()-start,rows=rows))

if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
