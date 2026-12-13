"""Minimum exceptions over all primary K windows."""
from main import *
LIB=c.CDLL(str(BULK/'distance.dylib'))
LIB.distance_scan.restype=None


def optimum(xs,y):
    scores=(c.c_int*12)()
    solved=c.c_uint64()
    total=0
    for run,x in enumerate(xs,1):
        LIB.distance_scan(x,len(x),y,len(y),run,scores,c.byref(solved))
        total+=len(x)-len(y)+1
    return dict(total=total,solved=solved.value,
                best=[[len(y)-scores[i],*scores[i+1:i+4]] for i in range(0,12,4)])


def deletion(x,y):
    costs=[len(y)]*3
    for mask in range(1<<len(y)):
        keep=[i for i in range(len(y)) if mask>>i&1]
        a=all(x[i]!=x[j] or y[i]==y[j] for i in keep for j in keep)
        b=all(y[i]!=y[j] or x[i]==x[j] for i in keep for j in keep)
        for k,ok in enumerate((a and b,a,b)):
            if ok:costs[k]=min(costs[k],len(y)-len(keep))
    return costs


def test():
    count=0
    for n in range(1,5):
        seq=[bytes(v) for v in product(range(3),repeat=n)]
        for x,y in product(seq,repeat=2):
            assert [r[0] for r in optimum([x],y)['best']]==deletion(x,y)
            count+=1
    r=rng('deletion',0)
    for i in range(500):
        n=r.randint(5,10)
        xs=[bytes(r.choices(range(5),k=n+2))]
        y=bytes(r.choices(range(5),k=n))
        rows=[deletion(xs[0][j:j+n],y) for j in range(3)]
        assert optimum(xs,y)['best']==[[min(v),v.count(min(v)),1,v.index(min(v))] for v in zip(*rows)]
        count+=3
    return count


if __name__=='__main__':
    t=perf_counter()
    tiny_count=test()
    sources,_=prepare()
    checks=json.loads((OUT/'checks.json').read_text())
    for lang,rule,run,start,m,j,*_ in checks['plants']:
        runs,abc,code=sources[lang]
        x=b''.join(code[rule][w] for w in runs[run-1])[start:start+m]
        x=bytes(sorted(set(x)).index(v) for v in x)
        y=x[:j]+bytes([82])+x[j+1:]
        assert optimum([x],y)['best'][0][0]==1
    print('verified',tiny_count,flush=True)
    packet,_=eyes()
    data={}
    for lang,(runs,abc,codes) in sources.items():
        for rule in RULES:
            code=codes[rule]
            symbols=sorted(set(b''.join(code.values())))
            table=bytes(symbols.index(i) if i in symbols else 255 for i in range(256))
            xs=[b''.join(code[w] for w in run).translate(table) for run in runs]
            result=[optimum(xs,y) for y in packet]
            data[lang+'-'+rule]=result
            print(lang,rule,[r['best'][0][0] for r in result],perf_counter()-t,flush=True)
    dump('distance.json',dict(tiny=tiny_count,plants=24,results=data,seconds=perf_counter()-t))
