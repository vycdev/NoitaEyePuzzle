"""Recast test on unique aligned path components."""
from collections import defaultdict, Counter
from itertools import product
from pathlib import Path
import re
import json
from time import perf_counter
import screen as sc
import recast as rc

LABELS='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
TARGET=rc.MENU.index((1,6))
VIEWS=['raw','first','last','single']


def atlas():
    doc=Path('notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md').read_text()
    matches=re.findall(r'\| P\d\d \| (\w\d) \[(\d+),(\d+)\) / (\w\d) \[(\d+),(\d+)\)',doc)
    assert len(matches)==18
    for a,l,r,b,x,y in matches:
        assert int(r)-int(l)==int(y)-int(x)
        yield LABELS.index(a),int(l),int(r),LABELS.index(b),int(x)


def hit(a,i,d):
    return int(a[i]==a[i+d] and a[i] not in a[i+1:i+d])


def components(bodies,d):
    linked=defaultdict(set)
    words=defaultdict(list)
    for b,a in enumerate(bodies):
        for i in range(24,len(a)-d):
            w=(b>=3,i,tuple(a[i:i+d+1]))
            linked[b,i].update(words[w])
            for t in words[w]:
                linked[t].add((b,i))
            words[w].append((b,i))
    for a,l,r,b,x in atlas():
        for i in range(l,r-d):
            p,q=(a,i),(b,i-l+x)
            linked[p].add(q)
            linked[q].add(p)
    seen=set()
    out=[]
    for seed in linked:
        if seed in seen:
            continue
        members={seed}
        todo=[seed]
        while todo:
            for t in linked[todo.pop()]-members:
                members.add(t)
                todo.append(t)
        seen.update(members)
        facts={(int(b>=3),hit(bodies[b],i,d)) for b,i in members}
        assert len(facts)==1
        g,k=facts.pop()
        out.append((g,k,sorted(members)))
    assert len(seen)==sum(len(a)-24-d for a in bodies)
    return out


def viewrows(groups,view):
    for g,k,points in groups:
        if view=='single' and len(points)>1:
            continue
        for b,i in (points[:1] if view=='first' else points[-1:] if view=='last' else points):
            yield g,k,i


def tables(groups,view):
    table=[[[] for _ in range(546)] for _ in range(2)]
    for j,m in rc.MENU:
        widths=[w for bit,w in enumerate(rc.W) if (m>>bit)&1]
        d=j+2
        for block in (0,1):
            rows=[(k,i) for g,k,i in viewrows(groups[d],view) if g==block]
            counts=Counter(i for k,i in rows)
            hits=Counter(i for k,i in rows if k)
            n,k=len(rows),sum(hits.values())
            period=1
            from math import lcm
            for w in widths:
                period=lcm(period,w)
            data=[]
            for h in range(period):
                residues={r for r in range(period) if all((r-h+(w==26))%w>=w-d for w in widths)}
                cross=[i for i in counts if i%period in residues]
                data.append((n,sum(counts[i] for i in cross),k,sum(hits[i] for i in cross)))
            for h in range(546):
                table[block][h].append(data[h%period])
    return table


def exact(table):
    def combined(a,b):
        return tuple(x+y for x,y in zip(a,b))
    observed=[combined(a,b) for a,b in zip(table[0][0],table[1][0])]
    ranks=list(map(lambda row: rc.rank(*row),observed))
    target=ranks[TARGET]
    # Each bit represents a phase pair, OR across menu cells to retain ties and dependence.
    flags=[0]*546
    marginal=[]
    for i in range(33):
        left,right=[defaultdict(int),defaultdict(int)]
        for t,block in zip((left,right),table):
            for h,row in enumerate(block):
                t[row[i]] |= 1<<h
        count=0
        for a,bits in left.items():
            mask=0
            for b,other in right.items():
                if rc.rank(*combined(a,b))<=target:
                    mask|=other
            count+=sc.pop(bits)*sc.pop(mask)
            while bits:
                low=bits & -bits
                flags[low.bit_length()-1]|=mask
                bits-=low
        marginal.append(count)
    tail=sum(map(sc.pop,flags))
    return dict(observed=observed[TARGET],blocks=[t[0][TARGET] for t in table],
                rank=float(target),winner=rc.MENU[ranks.index(min(ranks))],marginal=marginal[TARGET],
                tail=tail,total=546**2,p=tail/546**2)


def independent(groups,view,table,bodies):
    # Rebuild using interval membership, union by relabelling, literal comparisons.
    labels={(b,i):(b,i) for b,a in enumerate(bodies) for i in range(24,len(a)-3)}
    def merge(p,q):
        old=labels[p]
        new=labels[q]
        if old!=new:
            for t in labels:
                if labels[t]==old:
                    labels[t]=new
    for b,i in labels:
        for a,l,r,c,x in atlas():
            if b==a and l<=i and i+3<r:
                merge((b,i),(c,x+i-l))
        for c in range(b):
            if (b<3)==(c<3) and bodies[c][i:i+4]==bodies[b][i:i+4]:
                merge((b,i),(c,i))
    compact=defaultdict(list)
    for p,label in labels.items():
        compact[label].append(p)
    assert sorted(compact.values())==sorted(t[2] for t in groups[3])
    for g in range(2):
        paths=[]
        for points in compact.values():
            if view=='single' and len(points)>1:
                continue
            for b,i in points:
                if (b>=3)!=g or (view=='first' and (b,i)!=min(points)) or (view=='last' and (b,i)!=max(points)):
                    continue
                a=bodies[b]
                paths.append((i,a[i+1:i+4].index(a[i])==2 if a[i] in a[i+1:i+4] else False))
        for h in range(546):
            cross=[v for i,v in paths if (i-h)//6!=(i+3-h)//6 and (i-h)//7!=(i+3-h)//7]
            assert table[g][h][TARGET]==(len(paths),len(cross),sum(v for _,v in paths),sum(cross))


def main():
    start=perf_counter()
    bodies,_=sc.load()
    groups={d:components(bodies,d) for d in sc.D}
    info=dict(paths=[[(LABELS[b],i) for b,i in pts] for g,k,pts in groups[3] if k])
    for view in VIEWS:
        table=tables(groups,view)
        independent(groups,view,table,bodies)
        info[view]=exact(table)
    info['seconds']=perf_counter()-start
    print(info)
    (sc.OUT/'dependence.json').write_text(json.dumps(info,indent=1)+'\n')


if __name__=='__main__':
    main()
