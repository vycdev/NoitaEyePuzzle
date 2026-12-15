"""When can two spells alone name the same letter under a half draw?"""
import itertools, json, time, sys
from inputs import OUT, C, STOPS, save, packets
from returns import regions

def criterion(n,d,y,z,high):
    if not d:return True
    if high:return y>0 and z>0 and (y>=n-d or z>=d)
    return y<n-1 and z<n-1 and (n-1-y>=d or n-1-z>=n-d)

def check(n,d,y,z,high):
    # Capacity version, independent of the order/geometric argument.
    (a,b,c,e),p,q,k=regions(n,d,y,z)
    if not high:a,b,c,e,p,q=e,c,b,a,k-1-p,k-1-q
    possible=False
    for m in range(k,n+1):
        need=m//2
        # Reserve as many entries in both as can fit, then fill
        # any residual lower bounds from the disjoint regions.
        both=min(e,m-k)
        x=max(0,need-p-both);u=max(0,need-q-both)
        if x<=c and u<=b and x+u<=m-k-both:
            possible=True;break
    assert possible==criterion(n,d,y,z,high)
    return possible

def tiny():
    total=0;ok=0
    for n in range(3,9):
        for d,y,z in itertools.product(range(n),repeat=3):
            eligible=set()
            for v in range(1<<n):
                if not (v&1 and v>>d&1):continue
                g=[i for i in range(n) if v>>i&1]
                for high in (0,1):
                    def good(e,u):
                        r=sum(0<(e-i)%n<=u for i in g)
                        return (r if high else len(g)-1-r)>=len(g)//2
                    if good(0,y) and good(d,z):eligible.add(high)
            for high in (0,1):
                assert check(n,d,y,z,high)==(high in eligible)
                total+=1;ok+=high in eligible
    return dict(decisions=total,yes=ok)

def cover(rows):
    sets=[{k[0] for k in row if k[1]==0} for _,row in rows]
    if not all(sets):return None
    cols=sorted(set.union(*sets))
    for k in range(1,7):
        for choice in itertools.combinations(cols,k):
            if all(g.intersection(choice) for g in sets):return choice
    raise AssertionError

def run(scope):
    start=time.process_time()
    reference=json.loads((OUT/('return_'+scope+'.json')).read_text())['cells']
    out={}
    for name,ws,ds in packets():
        if (scope=='eye')!=(name=='eye'):continue
        rows=[]
        for (key,d,f),runs in reference:
            if key!=name:continue
            B=ds[d]
            # Compute b with a single arbitrary common increment (one)
            # throughout. The two increments cancel at every clock.
            def trace(msg):
                s=STOPS[d];b=0
                prev=B[0] if f==1 else msg[f-1]
                v={}
                for c in range(f,len(msg)):
                    s=C.nxt(s)
                    remaining=list(B)
                    remaining.remove(prev)
                    y=remaining.index(msg[c])
                    b=(b+1+y)%82
                    v[c]=(b,y,s)
                    prev=msg[c]
                return v
            traces={i:trace(ws[i]) for i in (0,1,6,8)}
            bad=[]
            for j,(delta,events) in enumerate(runs):
                u,v=(0,1) if j<2 else (6,8)
                for c,y,z,_,_,mix in events:
                    a,yy,s=traces[u][c];b,zz,t=traces[v][c]
                    assert s==t and yy==y and zz==z and (b-a)%82==delta
                    if not check(82,delta,y,z,s*2>C.M):
                        assert int(mix,16)==0
                        bad.append([c,u,delta,y,z,s])
            rows.append([[d,f],bad])
        assert len(rows)==6
        out[name]=dict(cells=rows,cover=cover(rows))
    return dict(packets=out,cpu=time.process_time()-start)
if __name__=='__main__':
    ctrl=tiny()
    save('local_tiny',ctrl)
    print(ctrl)
    for s in ['eye','comparisons']:
        result=run(s)
        save('local_'+s,result)
        print(s,result['cpu'],[x['cover'] for x in result['packets'].values()])
