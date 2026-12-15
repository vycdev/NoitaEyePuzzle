"""One-location projections, previous selection and universal reader checks."""
from timing import *
from projection import projections

CELL=(83,1,1)

def extensions(first,tr,pre,post,E):
    # For every distinct covering start just outside the active interval,
    # return an extension and its full multiplicity.
    a=tr[0]
    b=tr[-1]
    end=first+len(tr)
    h=len(E)-1
    prefixes=([([a],pre[a])] if a<first else
              [([s,a],pre[s]) for s in range(a) if pre[s] and a in E[s]])
    suffixes=defaultdict(list)
    for e in E[b]:
        if e>=end and post[e]:suffixes[end if e==end else b].append(e)
    for (x,n),(v,after) in it.product(prefixes,suffixes.items()):
        s=x[0]
        before=[]
        while s:
            j=next(k for k in range(s) if pre[k] and s in E[k])
            before.append(j)
            s=j
        following=[]
        e=after[0]
        while e<h:
            following.append(e)
            e=next(y for y in E[e] if post[y])
        seq=rhythm.fill(before[::-1]+x[:-1]+sorted(set(tr))+following,h)
        assert tuple(seq[first:end])==tr and seq[end]==v
        assert rhythm.valid(rhythm.bits(seq),E)
        yield seq,n*sum(post[e] for e in after)

def mismatches(z):
    pairs=[]
    for p,a,q,b,m in runs(1,1):
        for i,k in it.combinations(range(m),2):
            l=z[p][a+i]==z[p][a+k]
            r=z[q][b+i]==z[q][b+k]
            if l!=r:
                pairs.append((p,a+i+1,a+k+1,q,b+i+1,b+k+1,1 if l else 2))
    assert pairs
    return tuple(pairs)

def safety(z,parts,graph,labels):
    # Inspect the member dictionary for every post-move card, including
    # cards emitted just before the tied region and terminal boundaries.
    v=flatten(z)
    a=set()
    contact=set()
    for i,x in v.items():
        assert v.get(i+1)!=x
        for k,y in parts.get((i+1,x),{}).items():
            if v.get(k)==y:a.add((i,k))
        if i in labels:
            for k,y in parts.get((i,x),{}).items():
                if k in labels and v[k]==y and labels[i]!=labels[k] and (i-k)%2==0:
                    contact.add((i,k))
    # Reverse query using the explicit saturated graph. A read slot
    # can meet many previous cards. Read the prior clock for each.
    b=set()
    other=set()
    for j,y in v.items():
        for u in graph.get(j*83+y,()):
            k,x=divmod(u,83)
            if v.get(k-1)==x:b.add((k-1,j))
            if k in labels and j in labels and v[k]==x and labels[k]!=labels[j] and k%2==j%2:
                other.add((k,j))
    assert a==b and contact==other
    return bool(a),any((i+1-k)%2==0 for i,k in a),bool(contact)

def audit():
    start=time.monotonic()
    t=time.process_time()
    rows=inputs()
    B=w.DECKS[83]
    g=c.body(rows,1)
    h=max(map(len,g))
    masks=c.masks(83,1,h)
    pre,post,E=seam(g,B[0],masks)
    # Head aliases can affect only the initial bar. The changed initial
    # permutation still maps equal card names to the same reset slots.
    for tag,wire,decks in controls(rows):
        if tag.startswith('heads'):
            assert all(row[0]!=masks[0][decks[83][0]] for row in g)
    older=dict(projections(rows,w.DECKS,CELL))
    assert len(older)==782
    active={}
    summary=[]
    for pos in (22,53):
        d=project(rows,w.DECKS,CELL,pos)
        seen=unpack(d)
        assert d['first']==32 and d['last']==103
        choices,_=locations(1)
        holes=set(choices[pos])
        history=Counter()
        weighted=Counter()
        ext=Counter()
        overlap={}
        clocks=Counter()
        for index,tr in enumerate(sorted(seen)):
            items=list(extensions(d['first'],tr,pre,post,E))
            path=items[0][0]
            c.check_path(path,h)
            z=undo(rows,CELL,path)
            assert not c.failures(z,B[0]) and ok(z,runs(1,1),holes)
            assert extend(z,1)
            old=ok(z,c.links(1),set())
            assert old==(tr in older)
            mismatch=mismatches(z)
            for route in ROUTES:
                m,ans=c.solve(route,g,runs(1,2),83,1,B[0],fixed=path)
                assert m['status']==1 and ans==path
            total=sum(x[1] for x in items)
            assert total==pre[tr[0]]*sum(post[e] for e in E[tr[-1]] if e>=104)
            if old:
                assert older[tr]==total
                overlap[tr]=total
            history[mismatch]+=1
            weighted[mismatch]+=total
            if tr in active:assert active[tr]==total
            active[tr]=total
            def inspect(parts,graph,labels):
                for seq,num in items:
                    other=z if seq==path else undo(rows,CELL,seq)
                    assert not c.failures(other,B[0])
                    key=''.join('1' if x else '0' for x in safety(other,parts,graph,labels))
                    clocks[key]+=num
                    ext[key]+=1
            s=check_slots(z,edges(1),1,holes=holes,inspect=inspect)
            assert s
            if index%200==199:print(pos,index+1,round(time.process_time()-t,2),flush=True)
        assert sum(clocks.values())==sum(weighted.values())==d['ways']
        summary.append(dict(pos=pos,ways=d['ways'],projections=len(seen),old=len(overlap),
                          old_ways=sum(overlap.values()),contacts=clocks,halos=ext,
                          mismatches=[dict(pairs=x,paths=weighted[x],n=n) for x,n in history.items()]))
        print(pos,len(overlap),clocks,ext,len(history),flush=True)
        save('overlap',dict(records=summary,union=len(active),union_paths=sum(active.values()),
                         old_union=len(active.keys()&older.keys()),old_paths=sum(older.values()),
                         cpu=time.process_time()-t,elapsed=time.monotonic()-start))

if __name__=='__main__':audit()
