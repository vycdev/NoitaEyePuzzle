"""Descriptive disclosure curves and matched controls."""
from replay import read, np, OUT, t, perf_counter, edges, Random, Counter
from study import killed, CELLS, combinations


def packed(src,rows):
    a,b=edges.T
    eq=src[a]==src[b]
    bits=np.packbits((rows[:,a]==rows[:,b])!=eq,axis=0)
    return {ij:int.from_bytes(col,'big') for ij,col in zip(combinations(CELLS,2),bits.T)}


def extend(m):
    # Maintain all marginal incident unions, including already covered bits.
    best=max(m,key=lambda ij:m[ij].bit_count())
    selected=list(best)
    survivors=set(CELLS)-set(best)
    covered=m[best]
    trace=[0,0,covered.bit_count()]
    gains=[0]*225
    for i in best:
        for j in survivors:
            gains[j]|=m[min(i,j),max(i,j)]
    while survivors:
        x=max(sorted(survivors),key=lambda j:(covered|gains[j]).bit_count())
        covered|=gains[x]
        trace.append(covered.bit_count())
        survivors.remove(x)
        selected.append(x)
        for j in survivors:
            gains[j]|=m[min(x,j),max(x,j)]
    return selected,trace


def direct(src,rows,order):
    # Scan for first violation of either functional dependence.
    fails=Counter()
    for row in rows.tolist():
        f,g={},{}
        for k,i in enumerate(order,1):
            a,b=src[i],row[i]
            if f.setdefault(a,b)!=b or g.setdefault(b,a)!=a:
                fails[k]+=1
                break
        else:
            raise AssertionError('missing violation')
    return np.cumsum([fails[k] for k in range(226)]).tolist()


def reps():
    lengths,trie,depths,_=t.w.load_inputs()
    return [next(i for i in range(9) if trie[clock][i]==node)*25+clock
            for clock in range(25) for node in sorted(set(trie[clock].values()))]


def controls(m,s):
    sizes=Counter(i%25 for i in s)
    rng=Random(4961)
    clocks=[]
    for _ in range(999):
        a=[25*j+c for c in sorted(sizes) for j in rng.sample(range(9),sizes[c])]
        clocks.append(killed(m,a).bit_count())
    rng=Random(4962)
    nodes=reps()
    rnd=[killed(m,rng.sample(nodes,12)).bit_count() for _ in range(999)]
    return dict(clock=clocks,nodes=rnd)


def run(which,order=None):
    start=perf_counter()
    d=t.load(OUT/(which+'.json'))
    s=d['selected']
    m=Counter()
    cases=[]
    nodes=reps()
    for r in d['records']:
        st,src,rows=read(r['index'])
        assert st==Counter(r['stages']) and len(rows)==r['D']
        bits=packed(src,rows)
        a,b=extend(bits)
        assert killed(bits,nodes).bit_count()==len(rows)
        assert killed(bits,s).bit_count()==r['kills']
        modes=[]
        for equal in (True,False):
            total=0
            for i,j in combinations(sorted(s),2):
                if (src[i]==src[j])==equal:
                    total|=bits[i,j]
            modes.append(total.bit_count())
        for ij,v in bits.items():
            m[ij]=(m[ij]<<(8*((len(rows)+7)//8)))|v
        cases.append((src,rows,dict(rune=r['rune'],oracle=b,oracle_order=a,
                                    equal=modes[0],different=modes[1])))
    if order is None:
        order,trace=extend(m)
        assert order[:12]==s and trace[:13]==d['trace']
    else:
        trace=[0]
        covered=0
        for i,j in enumerate(order):
            for x in order[:i]:
                covered|=m[min(x,j),max(x,j)]
            trace.append(covered.bit_count())
    for src,rows,r in cases:
        r['fixed']=direct(src,rows,order)
        assert r['oracle']==direct(src,rows,r['oracle_order'])
    assert trace==np.sum([r['fixed'] for _,_,r in cases],axis=0).tolist()
    good=[sum(a['fixed'][i]*10>=9*len(rows)>0 for _,rows,a in cases) for i in range(226)]
    ninety=next(i for i,n in enumerate(trace) if 10*n>=9*d['D'])
    joint=next(i for i in range(ninety,226) if good[i]>=9)
    exact=trace.index(d['D'])
    summary=dict(ninety=ninety,joint=joint,exact=exact,nodes=len(nodes),D=d['D'])
    print(which,summary,flush=True)
    t.save(OUT/('curve_'+which+'.json'),dict(summary=summary,order=order,trace=trace,
            records=[r for _,_,r in cases],good=good,controls=controls(m,s),
            seconds=perf_counter()-start))
    return order


if __name__=='__main__':
    run('test',run('train'))
