"""Conditional stationary rank pools. No name or message reconstruction."""
import csv
import json
from random import Random
from time import perf_counter
from rows import OUT,ROOT,PANELS,json_data,receipt,save
from bags import packets
from homophone_probe import stationary_probe

ATLAS=ROOT/'results/eye_passage_context_atlas_20261029/ATLAS.json'
CAPS=(1,3,4,8)


def windows():
    data=json.loads(ATLAS.read_text())['rows']
    assert len(data)==18
    wires=json_data()
    pairs=[]
    for row in data:
        a,b=map(PANELS.index,row['bodies'])
        (x,z),(y,u)=row['coordinates']
        assert z-x==u-y and min(x,y)>=2
        left,right=wires[a][x+1:z+1],wires[b][y+1:u+1]
        assert len(left)==len(right)==z-x
        matches=set(zip(left,right))
        assert len(matches)==len(set(left))==len(set(right))
        pairs.append(tuple(((a,x+i-2),(b,y+i-2)) for i in range(z-x)))
    return pairs


def merge(parts,x,y,cap):
    # Component masks maintained for each vertex.
    if parts[x]==parts[y]:
        return True
    new=parts[x]|parts[y]
    if bin(new).count('1')>cap:
        return False
    bits=new
    while bits:
        b=bits&-bits
        parts[b.bit_length()-1]=new
        bits-=b
    return True


def sizes(groups):
    return sorted((bin(x).count('1') for x in set(groups)),reverse=True)


def mask_walk(pairs,lines):
    all_parts=[1<<r for r in range(82)]
    rank_sets=[]
    for window in pairs:
        constraints=set()
        for (i,c),(j,d) in window:
            x,y=lines[i][c],lines[j][d]
            assert merge(all_parts,x,y,82)
            if x!=y:
                constraints.add((min(x,y),max(x,y)))
        rank_sets.append(sorted(constraints))
    accepted={cap:set() for cap in CAPS}
    def visit(next_idx,mask,parts):
        peak=max(sizes(parts))
        for cap in CAPS:
            if cap>=peak:
                accepted[cap].add(mask)
        for i in range(next_idx,len(pairs)):
            other=parts.copy()
            if all(merge(other,x,y,8) for x,y in rank_sets[i]):
                visit(i+1,mask|1<<i,other)
    visit(0,0,[1<<r for r in range(82)])
    return sizes(all_parts),accepted


def by_size(pairs,lines):
    # Enumerate in increasing cardinality. A subset can pass only if
    # every immediate subfamily passes. Check by flooding the rank graph.
    def peak(mask):
        adj={}
        for i,window in enumerate(pairs):
            if mask>>i&1:
                for (m,t),(j,u) in window:
                    x,y=lines[m][t],lines[j][u]
                    adj.setdefault(x,set()).add(y)
                    adj.setdefault(y,set()).add(x)
        found=set()
        best=1
        for v in adj:
            if v in found:
                continue
            todo=[v]
            before=len(found)
            while todo:
                u=todo.pop()
                if u not in found:
                    found.add(u)
                    todo.extend(adj[u])
            best=max(best,len(found)-before)
        return best
    tests={0:1}
    last={0}
    while last:
        candidates={m|1<<i for m in last for i in range(len(pairs)) if not (m>>i&1)}
        last=set()
        for m in candidates:
            if all(tests.get(m^(1<<i),83)<=8 for i in range(len(pairs)) if m>>i&1):
                tests[m]=peak(m)
                if tests[m]<=8:
                    last.add(m)
    return {cap:{m for m,x in tests.items() if x<=cap} for cap in CAPS}


def metrics(lines,pairs):
    parts,subsets=mask_walk(pairs,lines)
    assert subsets==by_size(pairs,lines)
    reference=stationary_probe(dict(enumerate(lines)),sum((list(p) for p in pairs),[]),82)
    assert parts==list(map(len,reference['components']))
    row=[parts[0],len(parts),sum((n-1)//4 for n in parts)]
    for cap,allowed in subsets.items():
        counts=[bin(m).count('1') for m in allowed]
        events=max(len({p for i,w in enumerate(pairs) if m>>i&1 for p in w}) for m in allowed)
        row.extend([counts.count(1),len(allowed),max(counts),events])
    return row


def checks():
    rng=Random(6838)
    # Disjoint pools, different choices at aligned repeated letters.
    for i in range(48):
        cap=CAPS[i%4]
        names=list(range(82))
        rng.shuffle(names)
        pools=[names[j:j+cap] for j in range(0,82,cap)]
        choices=[rng.choice(pools) for _ in range(60)]
        lines=[[rng.choice(b) for b in choices] for m in range(2)]
        pairs=[[((0,j), (1,j)) for j in range(10*k,10*k+10)] for k in range(6)]
        data=metrics(lines,pairs)
        offset=3+4*(i%4)
        assert data[offset:offset+4]==[6,64,6,60] and data[0]<=cap
    assert metrics([range(8),range(1,9)],[[((0,j),(1,j)) for j in range(8)]])[-4:]==[0,1,0,0]


def main():
    before=perf_counter()
    checks()
    pairs=windows()
    distinct={p for window in pairs for p in window}
    unique={p for edge in distinct for p in edge}
    assert len(unique)==363
    results=[]
    with (OUT/'passages.csv').open('w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['setting','largest','classes_at_most','breaks4']+
                        [s+str(k) for k in CAPS for s in ('singles','subsets','joint','pairs')])
        for k,start,payload in packets():
            texts=[s[3-start:] for s in payload]
            assert set(b''.join(texts))==set(range(82))
            stats=metrics(texts,pairs)
            writer.writerow([k.name(),*stats])
            results.append(stats)
    info=dict(atlas=receipt(ATLAS),positions=len(unique),unique_pairs=len(distinct),
              events=sum(map(len,pairs)),settings=len(results),
              minimum=list(map(min,zip(*results))),maximum=list(map(max,zip(*results))),
              controls=49,seconds=perf_counter()-before)
    print(info)
    save('passages.json',info)


if __name__=='__main__':
    main()
