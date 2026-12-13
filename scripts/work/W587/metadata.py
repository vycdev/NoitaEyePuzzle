"""Test word-length markers while allowing arbitrary letter aliases."""
from main import *
META=c.CDLL(str(BULK/'metadata.dylib'))
META.meta.restype=None


def flags(x,y,mod,indices):
    codes=[(x[i]-128)%mod if x[i]>=128 else None for i in indices]
    a=[y[i] for i in indices]
    pure=single=unique=True
    for i,b in enumerate(codes):
        for j,h in enumerate(codes[:i]):
            if (b is None)!=(h is None) and a[i]==a[j]:pure=False
            if b is None or h is None:continue
            if b==h and a[i]!=a[j]:single=False
            if b!=h and a[i]==a[j]:unique=False
    return (1+2*single+4*unique+8*(single and unique)) if pure else 0


def scan(xs,y,mod):
    scores=(c.c_int*4)()
    solved=c.c_uint64()
    hits=[]
    for run,x in enumerate(xs,1):
        n=len(x)-len(y)+1
        status=(c.c_int*n)()
        META.meta(x,len(x),y,len(y),run,mod,scores,status,c.byref(solved))
        # Independent binary-purity bitset intersection.
        markers=int(''.join('1' if v>=128 else '0' for v in x[::-1]),2)
        eligible=(1<<n)-1
        first={}
        for i,v in enumerate(y):
            eligible&=~((markers>>first.setdefault(v,i))^(markers>>i))
        while eligible:
            start=(eligible&-eligible).bit_length()-1
            eligible&=eligible-1
            value=flags(x[start:start+len(y)],y,mod,range(len(y)))
            assert status[start]==value and value
            hits.append([run,start,value])
            status[start]=0
        assert not any(bytes(status))
    return dict(hits=hits,best=[256-scores[0],*scores[1:]],solved=solved.value)


def controls(sources):
    r=rng('metadata',0)
    for i in range(500):
        n=r.randint(2,9)
        x=bytes(r.choices([0,129,130,134],k=n))
        y=bytes(r.choices(range(4),k=n))
        mod=5 if i%2 else 127
        limit=max(len(js) for js in ([j for j in range(n) if mask>>j&1]
                                     for mask in range(1<<n)) if flags(x,y,mod,js)==15)
        assert scan([x],y,mod)['best'][0]==n-limit
    for i,row in enumerate(json.loads((OUT/'checks.json').read_text())['plants']):
        lang,rule,run,start,m=row[:5]
        runs,abc,codes=sources[lang]
        x=b''.join(codes[rule.rstrip('5')][w] for w in runs[run-1])[start:start+m]
        mod=5 if rule.endswith('5') else 127
        y=bytes((v-128)%mod+60 if v>=128 else r.randrange(60) for v in x)
        assert scan([x],y,mod)['best'][0]==0
        a=next(j for j,v in enumerate(x) if v>=128)
        b=next(j for j,v in enumerate(x) if v<128)
        bad=y[:b]+y[a:a+1]+y[b+1:]
        assert scan([x],bad,mod)['best'][0]==1


if __name__=='__main__':
    t=perf_counter()
    sources,_=prepare()
    controls(sources)
    packet,_=eyes()
    data={}
    for lang,(runs,abc,codes) in sources.items():
        for rule in RULES:
            code=codes[rule.rstrip('5')]
            xs=[b''.join(code[w] for w in run) for run in runs]
            result=[scan(xs,y,5 if rule.endswith('5') else 127) for y in packet]
            data[lang+'-'+rule]=result
            print(lang,rule,[r['best'][0] for r in result],Counter(a[2] for r in result for a in r['hits']),perf_counter()-t,flush=True)
    dump('metadata.json',dict(tiny=500,plants=24,results=data,seconds=perf_counter()-t))
