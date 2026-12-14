"""Audit-friendly matching certificates using first ordinary exits only."""
from collections import Counter
import csv
from itertools import product
import json
from time import perf_counter
from rows import DEAL,OUT,GEN,NUM,json_data,menu,save
from bags import packets
from first import track
from physical import csv_data

MASKS=('all','late','even','odd')


def solve(edges):
    match={}
    def augment(g,seen):
        for r in sorted(edges[g]):
            if r in seen:
                continue
            seen.add(r)
            if r not in match or augment(match[r],seen):
                match[r]=g
                return True
        return False
    for g in edges:
        augment(g,set())
    # Konig certificate from alternating reachability. Verify independently
    # only via the two inequalities: matching edges and covering vertices.
    left=set(edges)-set(match.values())
    right=set()
    while True:
        extra={r for g in left for r in edges[g]}-right
        if not extra:
            break
        right.update(extra)
        left.update(match[r] for r in extra)
    cover=set(edges)-left
    assert len(set(match.values()))==len(match)
    assert all(r in edges[g] for r,g in match.items())
    assert len(cover)+len(right)==len(match)
    assert all(g in cover or r in right for g in edges for r in edges[g])
    return match,cover,right


def finite():
    words=[w for w in product(range(4),repeat=5) if all(x!=y for x,y in zip(w,w[1:]))]
    tests=0
    best=0
    for parity in (0,1):
        all_edges=[]
        for w in words:
            e={}
            for c in range(1,len(w)):
                g=w[c-1]
                if c%2==parity and g not in w[:c-1]:
                    e[g]={(w[c]-g-1)%4:c}
            all_edges.append(e)
        for before,e in zip(words,all_edges):
            match,_,_=solve(e)
            for after,new in zip(words,all_edges):
                changes=sum(a!=b for a,b in zip(before,after))
                broken=sum(new.get(g,{}).get(r)!=e[g][r] for r,g in match.items())
                assert broken<=2*changes
                tests+=1
                if changes==1:
                    best=max(best,broken)
    assert best==2
    return tests


def graphs(k,wires):
    choices={mask:{g:{} for g in NUM} for mask in MASKS}
    for panel,w in enumerate(wires):
        for c,r in track(k,w):
            g=w[c-1]
            use=['all','odd' if c%2 else 'even']
            if c>=25 and g not in DEAL and w[c] not in DEAL:
                use.append('late')
            for tag in use:
                choices[tag][g].setdefault(r,(panel,c))
    return choices


def verify_row(row,wires,ordinary,ranks):
    left={int(x) for x in row['cover_g'].split()}
    right={int(x) for x in row['cover_r'].split()}
    sources=set()
    seen=set()
    positions=set()
    tag=row['mask']
    def allows(w,c):
        if tag=='late':
            return c>=25 and all(x not in DEAL for x in w[c-1:c+1])
        return tag=='all' or c%2==int(tag=='odd')
    for cell in row['witnesses'].split():
        m,c,r=map(int,cell.split('/'))
        w=wires[m]
        g=w[c-1]
        assert c>=ordinary and g not in w[ordinary-1:c-1] and allows(w,c)
        assert r==ranks[m][c-ordinary]
        assert g not in sources and r not in seen
        sources.add(g)
        seen.add(r)
        if tag in ('odd','even'):
            for q in (c-1,c):
                assert (m,q) not in positions
                positions.add((m,q))
    assert len(seen)==int(row['matching'])==len(left)+len(right)
    for m,w in enumerate(wires):
        used=set()
        for c in range(ordinary,len(w)):
            g=w[c-1]
            if g not in used and allows(w,c):
                assert g in left or ranks[m][c-ordinary] in right
            used.add(g)


def main():
    before=perf_counter()
    toy=finite()
    first=json.loads((OUT/'first.json').read_text())['aliases']
    wires=csv_data()
    assert wires==json_data()
    def labels(v):
        return ' '.join(map(str,sorted(v)))
    sizes={}
    with (OUT/'robust.csv').open('w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['setting','mask','matching','cover_g','cover_r','witnesses'])
        for k in menu():
            if first[k.name()]!=k.name():
                continue
            sizes[k.name()]={}
            for tag,edges in graphs(k,wires).items():
                solution,a,b=solve(edges)
                values=[]
                for r,g in sorted(solution.items()):
                    m,c=edges[g][r]
                    values.append(f'{m}/{c}/{r}')
                writer.writerow([k.name(),tag,len(solution),labels(a),labels(b),' '.join(values)])
                sizes[k.name()][tag]=len(solution)
    witnesses={(r['setting'],r['mask']):r for r in csv.DictReader((OUT/'robust.csv').open())}
    assert len(witnesses)==416
    by={}
    for k,start,payload in packets():
        name=first[k.name()]
        for tag in MASKS:
            verify_row(witnesses[name,tag],wires,start,payload)
        by.setdefault('lazy' if k.order=='L' else 'eager',[]).append(sizes[name])
    stats=dict(tiny=toy,replayed=4*len(first))
    for mode,cases in by.items():
        stats[mode]={tag:[min(x[tag] for x in cases),max(x[tag] for x in cases)] for tag in MASKS}
        if mode=='eager':
            m=[max(x['even'],x['odd']) for x in cases]
            stats[mode]['better_parity']=[min(m),max(m)]
            stats[mode]['substitution_lower']=Counter((v-37+1)//2 for v in m)
    stats['seconds']=perf_counter()-before
    save('robust.json',stats)
    print(stats)


if __name__=='__main__':
    main()
