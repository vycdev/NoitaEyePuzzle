"""A small necessary condition on the Finnish cycle, ordinary arithmetic only."""
from base import *
from cycles import actual

def middle(ev):
    clocks=defaultdict(list)
    for g,y,t in ev:clocks[t].append(y)
    forced=defaultdict(dict)
    for g,y,t in ev:
        lo,hi=min(clocks[t]),max(clocks[t])
        if lo<22 and hi>=60 and 30<=y<52:
            forced[g].setdefault(y,(t+3,lo,hi))
    return forced

def small(word):
    return sum(1<<(y%30) for y in word)
def shifts(word):
    b=small(word)
    return [((b<<i)|(b>>(30-i)))&((1<<30)-1) for i in range(30)]
def enough(vectors,start,h=1):
    if h==len(vectors):return True
    for v in vectors[h]:
        y=v|start
        if bin(y).count('1')<=8 and enough(vectors,y,h+1):return True
    return False

def obstruction(forced):
    rows=sorted((g for g,v in forced.items() if len(v)>=3),key=lambda g:(-len(forced[g]),g))
    trans={g:shifts(forced[g]) for g in rows}
    for size in range(1,6):
        for group in itertools.combinations(rows,size):
            vectors=[trans[g] for g in group]
            if not enough(vectors,vectors[0][0]):return group

def check(ws,B,forced,group):
    # Rebuild the specific ranks by physical deletion, independently of trace().
    for g in group:
        for y,(c,lo,hi) in forced[g].items():
            visits=[(w[c-1],[x for x in B if x!=w[c-1]].index(w[c])) for w in ws if c<len(w)]
            assert (g,y) in visits and min(y0 for _,y0 in visits)==lo and max(y0 for _,y0 in visits)==hi
    # Cartesian enumeration using sets rather than bit masks or partial pruning.
    hist=Counter()
    for offsets in itertools.product(range(30),repeat=len(group)-1):
        union=set()
        for g,delta in zip(group,(0,)+offsets):
            union.update((y+delta)%30 for y in forced[g])
        hist[len(union)]+=1
    assert min(hist)>8
    return hist

def controls():
    r=rng('columns')
    tested=0
    for i in range(48):
        _,B,f,_,_,a,N=sample('free',1,i,r)
        omitted=r.sample(range(30),8)
        word=actual(1,sum(1<<j for j in omitted))
        book=''.join(W.ALPHA[1][x] for x in word)
        ws=[]
        for j,n in enumerate(M.old.P.LENS):
            letters=r.choices(W.ALPHA[1],k=n-f)
            xs=encode(B,f,book,a,N,letters)
            ws.append([W.C0[j],66,5][:f]+xs)
        ev,_=M.ranks(ws,B,f)
        forced=middle(ev)
        for g,ranks in forced.items():
            pos=[(a[g]+y)%82 for y in ranks]
            assert max(pos)-min(pos)<=21 and max(pos)<60
            assert all(p%30 in omitted for p in pos)
            assert any(all((y+z)%30 in omitted for y in ranks) for z in range(30))
            tested+=len(ranks)
        # One 5-row group per case. Its true shifts must certify compatibility.
        gs=sorted(forced,key=lambda g:-len(forced[g]))[:5]
        assert enough([shifts(forced[g]) for g in gs],small(forced[gs[0]]))
    return tested

if __name__=='__main__':
    t=time.monotonic();tested=controls()
    out=[]
    for name,ws,D in packets():
        for deck,B in D.items():
            start=time.process_time()
            _,ev,_=traces(ws,B)
            forced=middle(ev)
            group=obstruction(forced)
            hist=check(ws,B,forced,group) if group else {}
            proof={g:forced[g] for g in group} if group else {}
            out.append([name,deck,proof,hist,time.process_time()-start])
            print(name,deck,group,min(hist,default=None),flush=True)
    save('columns',dict(controls=48,forced_visits=tested,fields='packet deck g_to_y_to_raw_c_low_high union_sizes cpu',
        rows=out,elapsed=time.monotonic()-t))
