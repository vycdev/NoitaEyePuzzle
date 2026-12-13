"""Non-reserved length signs with unconstrained letters."""
from main import *
LIB=c.CDLL(str(BULK/'shared.dylib'))
LIB.shared.restype=None


def check(xs,y,mod):
    counts=Counter()
    for x in xs:
        out=c.create_string_buffer(len(x)-len(y)+1)
        LIB.shared(x,len(x),y,len(y),mod,out)
        for k in (0,1,3,5,7):counts[k]+=out.raw.count(k)
    assert sum(counts.values())==sum(len(x)-len(y)+1 for x in xs)
    return dict(counts)


if __name__=='__main__':
    t=perf_counter()
    sources,_=prepare()
    for i,row in enumerate(json.loads((OUT/'checks.json').read_text())['plants']):
        lang,rule,run,start,m=row[:5]
        runs,abc,codes=sources[lang]
        x=b''.join(codes[rule.rstrip('5')][w] for w in runs[run-1])[start:start+m]
        mod=5 if rule.endswith('5') else 127
        r=rng('shared',i)
        y=bytes((v-128)%mod if v>=128 else r.randrange(83) for v in x)
        assert check([x],y,mod)[7]==1
        a=next(j for j,v in enumerate(x) if v>=128 and any(u>=128 and (u-v)%mod==0 for u in x[:j]))
        bad=y[:a]+bytes([82])+y[a+1:]
        assert check([x],bad,mod)[0]==1
    packet,_=eyes()
    data={}
    for lang,(runs,abc,codes) in sources.items():
        for rule in RULES:
            code=codes[rule.rstrip('5')]
            xs=[b''.join(code[w] for w in run) for run in runs]
            result=[check(xs,y,5 if rule.endswith('5') else 127) for y in packet]
            data[lang+'-'+rule]=result
            print(lang,rule,[sum(a[k] for k in (1,3,5,7)) for a in result],perf_counter()-t,flush=True)
    dump('shared.json',dict(plants=24,results=data,seconds=perf_counter()-t))
