"""Variable trims. 0 none, 2 only affine chart via root 1, 3 raw and affine."""
from run import OUT,read,F,rng,ctypes,json,time,Counter
from itertools import combinations
from checks import register

lib = ctypes.CDLL('generated/work_W593/subsets.dylib')
lib.subset.argtypes = [ctypes.c_char_p,ctypes.POINTER(ctypes.c_int),ctypes.c_int,ctypes.c_int]
order = sorted(range(9),key=[98,102,117,101,136,123,118,119,113].__getitem__)
groups = {k:list(combinations(order,k)) for k in range(4,10)}


def test(rows,alt):
    return lib.subset(b''.join(rows),(ctypes.c_int*len(rows))(*map(len,rows)),len(rows),alt)


def witness(rows):
    z=F.check(rows,True)
    if z.get('infinite'):return 3,{'infinite':True}
    for v in z['factors']:
        if v['ok']:
            assert all(register(t,v['f'],v['s'],83)==v['r'] for t in rows)
            return 3,{k:v[k] for k in ['f','s','r']}
    for b in range(1,83):
        vals={(sum(t)+len(t)*b)%83 for t in rows}
        if len(vals)==1:
            return 2,dict(offset=b,r=vals.pop())
    return 0,{}


def screen(data,alt):
    hits={}
    counts=Counter()
    for a in range(97):
        for b in range(97-a):
            rows=[bytes(t[a:len(t)-b]) for t in data]
            live=set()
            for k,subsets in groups.items():
                nxt=set()
                for sub in subsets:
                    if k>4 and not all(s in live for s in combinations(sub,k-1)):continue
                    counts[k]+=1
                    status=test([rows[i] for i in sub],alt)
                    if status:
                        hits[a,b,sub]=status
                        nxt.add(sub)
                if len(nxt)<k+1:break
                live=nxt
    return hits,counts


def main():
    start=time.perf_counter()
    data,_=read()
    R=rng('subset',0)
    for i in range(64):
        sub=R.choice(groups[R.randrange(4,10)])
        a=R.randrange(97)
        b=R.randrange(97-a)
        rows=[bytes(data[j][a:len(data[j])-b]) for j in sub]
        assert test(rows,0)==test(rows,1)==witness(rows)[0]
    hits,counts=screen(data,0)
    print('forward',counts,len(hits),time.perf_counter()-start,flush=True)
    again,other=screen(data,1)
    assert hits==again and counts==other
    out=dict(direct_tests=counts,python_samples=64)
    for key,bit in [('raw',1),('affine',2)]:
        cells=[c for c,v in hits.items() if v&bit]
        hist=Counter(len(s) for a,b,s in cells)
        best=max(hist)
        winners=[]
        for a,b,s in cells:
            if len(s)!=best:continue
            val,w=witness([data[j][a:len(data[j])-b] for j in s])
            assert val==hits[a,b,s]
            winners.append([a,b,s,w])
        out[key]=dict(hist=hist,best=best,examples=winners[:10],max_verified=len(winners),
                      whole=[s for a,b,s in cells if a==b==0],payload=[s for a,b,s in cells if a==1 and b==0])
    out.update(seconds=time.perf_counter()-start)
    print(out)
    (OUT/'subsets.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':main()
