"""Independent integer verification of the path bounds."""
import itertools, json, time, sys
from trial import OUT, BULK, load
U = 10000
BAD = [int(x>=30)*U for x in range(83)]

def packets():
    with (BULK/'in.txt').open() as f:
        for line in f:
            tag,r,h,d,k = line.split()
            yield tag,[list(map(int,next(f).split()))[1:] for i in range(int(r))],k

def matrix(rows,f,q=None,fixed=False):
    n=max(map(len,rows))
    if f=='Q':
        assert all(min(cell)==0 and len(cell)==83 for row in q for cell in row)
    w=[]
    for t in range(n):
        live = [(i,row[t]) for i,row in enumerate(rows) if len(row)>t]
        if f=='Q':
            seed=min(sum(BAD[(x-s)%83]-q[i][t][(x-s)%83] for i,x in live) for s in range(83))
        else:
            seed=min(sum((x-s)%83>=30 for i,x in live) for s in range(83))*(U if f=='C' else U//2)
        row = [None]*n+[seed]*45
        for u in range(t-8):
            if f=='C':
                row[u]=U*sum((x-rows[i][u])%83>=30 for i,x in live)
            elif f=='P':
                # 0..29 + 0..29 is exactly 0..58. One exception always suffices.
                row[u]=(U//2)*sum(x>58 for i,x in live)
            else:
                row[u]=sum(min(BAD[y]-q[i][t][y]+q[i][u][(x-y)%83] for y in range(83)) for i,x in live)
        if fixed:
            assert f in 'CP'
            row[n:]=[sum((x-ord(s))%83>=30 for i,x in live)*(U if f=='C' else U//2)
                     for ch in 'abcde' for s in 'eyespot_'+ch]
        w.append(row)
    return w

def dual(w,score,a,b):
    # Square completion using zero-cost terminal rows. Perfect matching
    # supported on tight edges proves equality for this relaxation.
    assert sum(a)+sum(b)==score and max(b)<=0
    n=len(b)
    assert n>=len(a)
    edges=[]
    for row,h in zip(w+[[0]*n]*(n-len(a)),a+[0]*(n-len(a))):
        assert all(v is None or h+b[j]<=v for j,v in enumerate(row))
        edges.append([j for j,v in enumerate(row) if h+b[j]==v])
    matched={}
    def add(t,used):
        for j in edges[t]:
            if j not in used:
                used.add(j)
                if j not in matched or add(matched[j],used):
                    matched[j]=t
                    return True
        return False
    for t in sorted(range(n),key=lambda i:len(edges[i])):
        assert add(t,set())

def tiny():
    for m in range(3):
        rows=[[((t+1)*(i+13)+37*i+m*t*t)%83 for t in range(12)] for i in range(3)]
        for f in ('C','P'):
            w=matrix(rows,f)
            # Enumerate distinct predecessor choices for the last three vertices.
            choices=[[-1]+list(range(t-8)) for t in range(9,12)]
            exact=min(sum(row[-1] for row in w[:9])+sum(w[t+9][u] for t,u in enumerate(pred))
                      for pred in itertools.product(*choices)
                      if len(set(pred)-{-1})==sum(u>=0 for u in pred))
            for pred in itertools.product(*choices):
                if len(set(pred)-{-1})!=sum(u>=0 for u in pred):
                    continue
                total=0
                for u in range(9):
                    succ=9+pred.index(u) if u in pred else None
                    total+=min(sum(int((x[u]-s)%83>=30)+(0 if succ is None else
                                   int((x[succ]-(x[u] if f=='C' else (x[u]-s)%83))%83>=30))
                                   for x in rows) for s in range(83))
                total+=sum(min(sum((x[t+9]-s)%83>=30 for x in rows) for s in range(83))
                           for t,p in enumerate(pred) if p==-1)
                assert total*U>=exact

def run(fixed=False):
    start=time.perf_counter()
    tiny()
    cases={tag:(rows,k) for tag,rows,k in packets()}
    assert cases['012345678'][0]==[x[1:] for x in load().values()]
    result={}
    for line in (OUT/('fixed.txt' if fixed else 'duals.txt')).read_text().splitlines():
        tag,f,*nums=line.split()
        rows,k=cases[tag]
        n=max(map(len,rows))
        val,*v=map(int,nums)
        q=None
        if f=='Q':
            inp=iter((OUT/'prices.txt').read_text().splitlines())
            q=[[list(map(int,next(inp).split())) for c in row] for row in rows]
            assert next(inp,None) is None
        dual(matrix(rows,f,q,fixed),val,v[:n],v[n:])
        if k==f:
            assert val<=0
        result[tag,f]=((val+U-1)//U,sum(map(len,rows)))
    for f in ('CP' if fixed else 'CPQ'):
        print(f,result['012345678',f])
        if f=='Q':continue
        triples=[(v/n,tag,v,n) for (tag,g),(v,n) in result.items() if g==f and tag.isdigit() and len(tag)==3]
        assert len(triples)==84
        print(min(triples),max(triples),[sum(v*100<=k*n for _,_,v,n in triples) for k in (0,5,10)])
    print(len(result),time.perf_counter()-start)
if __name__=='__main__':
    run(len(sys.argv)>1)
