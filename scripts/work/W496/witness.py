"""Upper witnesses, selected in hindsight. No generalization credit."""
from curve import packed,reps,direct,read,t,OUT,perf_counter,Random
from study import killed, combinations,union

N=sorted(reps())


def climb(s,m):
    v=killed(m,s)
    for _ in range(25):
        # For each incoming cell cache its combined gain with each retained prefix/suffix.
        outside=sorted(set(N)-set(s))
        best=v.bit_count()
        move=None
        base=[killed(m,s[:i]+s[i+1:]) for i in range(len(s))]
        for x in outside:
            edges=[m[min(x,j),max(x,j)] for j in s]
            before=[0]
            for a in edges:
                before.append(before[-1]|a)
            after=0
            for i in reversed(range(len(s))):
                y=base[i]|before[i]|after
                if y.bit_count()>best:
                    best=y.bit_count()
                    move=i,x,y
                after|=edges[i]
        if move is None:
            break
        i,x,v=move
        s[i]=x
    assert killed(m,s)==v
    return sorted(s),v


def search(which,seed):
    start=perf_counter()
    d=t.load(OUT/(which+'.json'))
    data=[]
    m={ij:0 for ij in combinations(N,2)}
    for r in d['records']:
        st,src,rows=read(r['index'])
        bits=packed(src,rows)
        shift=8*((len(rows)+7)//8)
        for ij in m:
            m[ij]=(m[ij]<<shift)|bits[ij]
        data.append((src,rows,shift))
    rng=Random(seed)
    trace=[]
    g=list(max(m,key=lambda ij:m[ij].bit_count()))
    for n in range(12,31):
        while len(g)<n:
            x=max((x for x in N if x not in g),key=lambda j:killed(m,g+[j]).bit_count())
            g.append(x)
        best=-1
        success=None
        for a in range(32):
            s,v=climb(g.copy() if a==0 else rng.sample(N,n),m)
            count=v.bit_count()
            good=0
            for src,rows,shift in reversed(data):
                good+=10*(v&((1<<shift)-1)).bit_count()>=9*len(rows)>0
                v>>=shift
            if count>best:
                best=count
                chosen=s
            if good>=9 and 10*count>=9*d['D'] and success is None:
                success=s
        def verify(cells):
            vals=[direct(src,rows,cells+[x for x in N if x not in cells])[len(cells)]
                  for src,rows,_ in data]
            assert sum(vals)==killed(m,cells).bit_count()
            return dict(cells=cells,kills=sum(vals),values=vals,
                        good=sum(10*v>=9*r['D']>0 for v,r in zip(vals,d['records'])))
        result=dict(n=n,best=verify(chosen),success=verify(success) if success else None)
        print(which,n,best,result['best']['good'],bool(success),flush=True)
        trace.append(result)
        if success:
            assert result['success']['good']>=9 and result['success']['kills']*10>=9*d['D']
            break
    t.save(OUT/('witness_'+which+'.json'),dict(trace=trace,seconds=perf_counter()-start))


if __name__=='__main__':
    search('train',4969)
    search('test',4970)
