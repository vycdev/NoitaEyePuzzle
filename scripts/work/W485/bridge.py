"""Inject matched single links, switched links and coherent whole-cell switches."""
from common import *
from itertools import combinations

def connected(edges):
    nbr=defaultdict(set)
    for e in edges:
        nbr[e[:2]].add(e[2:])
        nbr[e[2:]].add(e[:2])
    comp={}
    for v in nbr:
        if v in comp: continue
        queue=[v]
        comp[v]=v
        for a in queue:
            for b in nbr[a]:
                if b not in comp:
                    comp[b]=v
                    queue.append(b)
    return comp

def deg(edges):
    return Counter(v for e in edges for v in (e[:2],e[2:]))

def blocks(edges):
    return Counter((e[0],e[2]) for e in edges)

def generate():
    data=[]
    path=WORK/'rank.json'
    assert sha256(path.read_bytes()).hexdigest()==read(OUT/'seal.json')['rank']['sha256']
    for rec in read(path):
        if rec['arm']!='plant': continue
        master=rec['master']
        graph={tuple(r[1:5]) for r in rec['rows']}
        n=deg(graph)
        comp=connected(graph)
        buckets=defaultdict(list)
        for st,i,x,j,y,v,k,h in rec['rows']:
            if v: buckets[st,i,j,n[j,y]].append((i,x,j,y))
        options=sorted((e,f) for g in buckets.values() for e,f in combinations(sorted(g),2)
                       if comp[e[:2]]!=comp[f[:2]])
        if not options:
            data.append([master,0])
            continue
        a,b=rng('bridge',master).choice(options)
        perm={a[2:]:b[2:],b[2:]:a[2:]}
        def move(e): return perm.get(e[:2],e[:2])+perm.get(e[2:],e[2:])
        p,q=move(a),move(b)
        one=graph-{a}|{p}
        two=graph-{b}|{q}
        swapped=graph-{a,b}|{p,q}
        coherent=set(map(move,graph))
        assert not {p,q}&graph and deg(swapped)==deg(coherent)==n
        assert blocks(graph)==blocks(swapped)==blocks(coherent)
        assert swapped-{p,q}==graph-{a,b} and {p,q}<=coherent
        scores=[]
        for g in [graph,one,two,swapped,coherent]:
            sc=paths(g)
            assert sc==boolean(g)
            scores.append(sc)
        for edge,g in [(p,one),(q,two)]:
            reach=connected(g-{edge})
            assert reach.get(edge[:2],edge[:2])!=reach.get(edge[2:],edge[2:])
        assert scores[1][p]==scores[2][q]==scores[3][p]==scores[3][q]==0
        assert all(scores[4][move(e)]==scores[0][e] for e in graph)
        data.append([master,len(options),a,b,[scores[0][a],scores[0][b]],
                     [scores[1][p],scores[2][q]],[scores[3][p],scores[3][q]],
                     [scores[4][p],scores[4][q]],len(graph-coherent)])
    seal=save(OUT/'switches.json',data)
    save(OUT/'switch_seal.json',seal)
    print(seal)

def grade():
    path=OUT/'switches.json'
    assert sha256(path.read_bytes()).hexdigest()==read(OUT/'switch_seal.json')['sha256']
    counts=defaultdict(Counter)
    books=[book(l) for l in ('EN','FI')]
    truth=[]
    for master,n,*rest in read(path):
        i=(master-BASE)%2
        t=counts[['EN','FI'][i]]
        t['options']+=n
        if not n:
            t['abstain']+=1
            continue
        t['selected']+=1
        a,b,v,single,both,coherent,lost=rest
        text=s.graph_copy(s.tree_source(books[i],s.derive(master,'source'),'P')[0],s.FULL)
        def ok(e): return int(text[e[0]][e[1]]==text[e[2]][e[3]])
        labels=list(map(ok,[a,b,a[:2]+b[2:],b[:2]+a[2:]]))
        truth.append([master,*labels])
        t['false_original']+=2-sum(labels[:2])
        t['false_changed']+=2-sum(labels[2:])
        if labels==[1,1,0,0]:
            t['paired']+=1
            assert v==coherent and single==both==[0,0]
            t['original_votes']+=sum(v)
            t['coherent_votes']+=sum(coherent)
            t['lost_edges']+=lost
    save(OUT/'switch_grade.json',dict(counts=counts,truth=truth))
    print(counts)
if __name__=='__main__':
    start=time.monotonic()
    if sys.argv[1]=='generate': generate()
    else: grade()
    print(time.monotonic()-start)
