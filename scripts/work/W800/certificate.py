"""Rebuild the implied intervals by a third route. Test strong certificates."""
from joint import *
from collections import deque
import csv

def expanded():
    # Build equality components by merging sets, with a chain to explain each
    # implied equality in terms of actual supplied windows.
    classes=[]
    graph=defaultdict(set)
    for num,(p,a,q,b,n) in enumerate(w.TIES['trim_windows'],1):
        for d in range(1,n+1):
            u,v=(p,a+d),(q,b+d)
            graph[u].add((v,num))
            graph[v].add((u,num))
            link={u,v}
            for S in list(classes):
                if link&S:
                    link.update(S)
                    classes.remove(S)
            classes.append(link)
    diag=defaultdict(list)
    for S in classes:
        for (p,a),(q,b) in it.combinations(sorted(S),2):
            diag[p,q,b-a].append(a)
    out=[]
    for (p,q,d),aa in diag.items():
        for _,group in it.groupby(enumerate(sorted(aa)),lambda kv:kv[1]-kv[0]):
            vals=[x for _,x in group]
            out.append((p,vals[0],q,vals[0]+d,len(vals)))
    out.sort()
    assert out==[(i//160,i%160,j//160,j%160,n) for i,j,n in SPANS]
    assert sum(x[-1] for x in out)==333
    return out,graph

EXPANDED,GRAPH=expanded()

def all_runs(frame):
    return [(p,a-frame,q,b-frame,n) for p,a,q,b,n in EXPANDED]

def proof_chain(u,v):
    opened={u}
    todo=deque([(u,[])])
    while todo:
        x,path=todo.popleft()
        if x==v:return path
        for y,num in sorted(GRAPH[x]):
            if y not in opened:
                todo.append((y,path+[(num,*y)]))
                opened.add(y)
    raise AssertionError('missing chain')

def from_csv():
    data=defaultdict(dict)
    with open('data/derived/trigrams.csv') as f:
        for row in csv.DictReader(f):
            data[row['message']][int(row['index'])]=int(row['digits_base5'],5)
    return [[data[name][i] for i in range(len(data[name]))] for name in w.v.NAMES]

def other_values(rows,cell):
    stop,frame,inv=cell
    st=234899046*pow(16807,stop,2147483647)%2147483647
    back=[]
    for _ in range(max(map(len,rows))-frame):
        swaps=[]
        for i in range(82,0,-1):
            st=16807*(st%127773)-2836*(st//127773)
            if st<0:st+=2147483647
            swaps.append((i,round(i*st/2147483647)))
        output=list(range(83))
        for i,j in swaps if inv else swaps[::-1]:
            output[i],output[j]=output[j],output[i]
        back.append(output)
    return [[{c:back[s][g[c]] for c in range(33,min(105,len(g)))} for g in rows] for s in range(len(back))]

def conflict_profiles(rows,cell,seen):
    vals=other_values(rows,cell)
    out=[]
    for k,(p,a,q,b,n) in enumerate(EXPANDED,1):
        freq=Counter()
        failures=0
        for tr in seen:
            L=[vals[tr[c-33]][p][c] for c in range(a,a+n)]
            R=[vals[tr[c-33]][q][c] for c in range(b,b+n)]
            if len(set(L))==len(set(R))==len(set(zip(L,R))):continue
            failures+=1
            for i,j in it.combinations(range(n),2):
                if (L[i]==L[j])!=(R[i]==R[j]):
                    freq[i,j,1+(R[i]==R[j])]+=1
        if not failures:continue
        forced=[(i,j,freq[i,j,1],freq[i,j,2]) for i,j in it.combinations(range(n),2)
                if freq[i,j,1]+freq[i,j,2]==len(seen)]
        chains=[]
        if failures==len(seen):
            chains=[proof_chain((p,a+j),(q,b+j)) for j in range(n)]
        out.append(dict(id=k,range=[p,a,q,b,n],failed=failures,forced=forced,
                        histogram=[(*x,v) for x,v in freq.items() if v],chains=chains))
    return out

def tiny_more():
    # Explicit same-run contradictions, including an implication through
    # a third row. Check against all six possible maps per side.
    cases=Counter()
    edges=[(0,160),(1,161),(160,320),(161,321),(2,322)]
    labs=components(edges)
    pairs=set(close(labs))
    spans=implied(edges)
    for vals in it.product(range(3),repeat=8):
        z=dict(zip((0,1,2,160,161,320,321,322),vals))
        ok=all(any(all(perm[z[i+d]]==z[j+d] for d in range(n))
                   for perm in it.permutations(range(3))) for i,j,n in spans)
        s=outcome(z,edges,labs,pairs,spans)
        assert ok==(s!='run conflict')
        cases[s]+=1
    assert cases['run conflict']>0
    return cases

def full_truth(z,frame):
    spans=all_runs(frame)
    assert not any(w.conflicts(z,0,spans))
    assert positions.valid(positions.pairs(z,spans),set())

def verify_expanded(rows):
    # Re-generate the exact plates and run the compiled expanded checks at
    # the supplied path, without inferring any timings from the truth.
    total=0
    for lang,cell,k in it.product(['EN','FI'],CELLS,range(2)):
        stop,frame,inv=cell
        r=rng('practice',lang,stop,frame,inv,k)
        B=w.DECKS[stop]
        texts,_=w.packet(lang,frame,list(map(len,rows)),r)
        z,_,_=w.internal(texts,lang,B,frame,r)
        full_truth(z,frame)
        h=max(map(len,z))
        while True:
            tr,over=uneven(h,r)
            if over and len(set(list(Counter(tr).values())[:-1]))>=2 and all(
                    tr[a-frame]!=tr[b-frame] for a,b in [(36,52),(79,98)]):break
        qs=masks(stop,inv,h)
        g=w.print_cards(B,frame,z,83,[qs[i] for i in tr])
        for route in ROUTES:
            m,_=solve(route,g,all_runs(frame),stop,inv,bar(B,frame),fixed=tr)
            assert m['status']==1
        total+=1
    return total

def pair_decision(g,spans,cell,blocked,usage):
    stop,frame,inv=cell
    records=[]
    for route in ROUTES:
        m,tr=solve(route,g,spans,stop,inv,blocked,count=True,budget=2.5)
        usage[route]+=m['cpu']
        if tr:
            z=w.undo(w.DECKS[stop],frame,g,83,[masks(stop,inv,len(tr))[s] for s in tr])
            assert not any(w.conflicts(z,0,spans))
            if blocked!=83:assert not failures(z,blocked)
        records.append(m)
    assert records[0]['ways']==records[1]['ways'] and records[0]['ways'] is not None
    return records[0]['ways']

def main():
    tic=time.process_time()
    tiny=tiny_more()
    orig=from_csv()
    assert orig==w.inputs()
    controls=verify_expanded(orig)
    out=[]
    subset=[]
    costs=defaultdict(Counter)
    cache={}
    for tag,rows,decks in packets():
        menu=[]
        for cell in CELLS:
            stop,frame,inv=cell
            g=body(rows,frame)
            b=bar(decks[stop],frame)
            results=[]
            for blocked in (83,b):
                bad=any(masks(stop,inv,max(map(len,g)))[0].index(r[0])==blocked for r in g)
                key=('eyes' if tag.startswith('heads') else tag,cell,blocked==83,bad)
                if key not in cache:
                    cache[key]=pair_decision(g,all_runs(frame),cell,blocked,costs[tag])
                results.append(cache[key])
            menu.append(results)
        out.append(dict(tag=tag,counts=menu))
        print(tag,sum(x[0] for x in menu),dict(costs[tag]),flush=True)
    for tag,rows,decks,cell,seen in passing():
        stop,frame,inv=cell
        certs=conflict_profiles(orig if tag=='eyes' else rows,cell,seen)
        for obj in certs:
            if obj['failed']==len(seen):
                extended=links(frame)+[all_runs(frame)[obj['id']-1]]
                obj['copy_only_left']=pair_decision(body(rows,frame),extended,cell,83,costs[tag])
        print(tag,[(x['id'],x['failed'],x['forced'],x.get('copy_only_left')) for x in certs],flush=True)
        subset.append(dict(tag=tag,cell=cell,projections=len(seen),tests=certs))
    dump('certificate.json',dict(tiny=tiny,practice=controls,cells=CELLS,runs=EXPANDED,
        expanded=out,certificates=subset,costs=costs,cpu=time.process_time()-tic))

if __name__=='__main__':main()
