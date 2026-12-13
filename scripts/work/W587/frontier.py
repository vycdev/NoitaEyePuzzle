"""Framing robustness. All source crops and all contiguous payload intervals."""
from itertools import accumulate
from main import *
from metadata import flags
LIB=c.CDLL(str(BULK/'frontier.dylib'))
LIB.frontier.restype=LIB.dictionaries.restype=None


def intervals(xs,packet,replay=False):
    lengths=list(accumulate(map(len,xs)))
    ends=(c.c_int*len(xs))(*lengths)
    stream=b''.join(xs)
    rows=[]
    for y in packet:
        m=len(y)
        out=c.create_string_buffer(2*m)
        LIB.frontier(stream,len(stream),ends,len(xs),y,m,out)
        if replay:
            ref=c.create_string_buffer(2*m)
            for x in xs:
                LIB.dictionaries(x,len(x),y,m,ref)
            assert out.raw==ref.raw
        rows.append([list(out.raw[:m]),list(out.raw[m:])])
    return rows


def tiny():
    r=rng('frontier',0)
    count=0
    for i in range(500):
        xs=[bytes(r.choices([1,2,3,129,130,131],k=r.randint(1,12))) for _ in range(3)]
        y=bytes(r.choices(range(5),k=r.randint(1,10)))
        rows=intervals(xs,[y],True)[0]
        for j in range(len(y)):
            for k in range(1,j+2):
                v=y[j+1-k:j+1]
                windows=[x[p:p+k] for x in xs for p in range(len(x)-k+1)]
                full=any(all((a[h]==a[l])==(v[h]==v[l]) for h in range(k) for l in range(h)) for a in windows)
                meta=any(flags(a,v,127,range(k))==15 for a in windows)
                assert [z[j]>=k for z in rows]==[full,meta]
                count+=1
    return count


def summary(data,kind,full):
    best=[]
    for cell,values in data.items():
        rows=[entry[kind] for entry in values]
        # At a fixed right trim each panel requires a minimal left trim.
        options=[]
        for right in range(min(WIDTHS)):
            left=max(len(row)-right-row[-1-right] for row in rows)
            if left+right<min(WIDTHS):
                options.append((left+right,left,right))
        best.append(dict(cell=cell,trim=min(options,default=None),longest=[max(row) for row in rows],
                         clock24=sum(row[-1]>=len(row)-23 for row in rows)))
    trims=[r['trim'] for r in best if r['trim'] is not None]
    result=dict(trim=min(trims,default=None),longest=max(max(r['longest']) for r in best),
                clock24=max(r['clock24'] for r in best))
    if full:
        result['cells']=best
        union=[]
        for i,m in enumerate(WIDTHS):
            z=[max(v[i][kind][j] for v in data.values()) for j in range(m)]
            shortest=min(((a+1,j-a,j+1) for j,a in enumerate(z) if a<j+1),default=None)
            longest=max(z)
            starts=[max([j+1 for j in range(k,m) if z[j]>=j+1-k],default=k)-k for k in range(m)]
            union.append(dict(longest=[z.index(longest)+1-longest,z.index(longest)+1],
                              shortest=shortest,starts=starts))
        result['union']=union
    return result


if __name__=='__main__':
    t=perf_counter()
    tests=tiny()
    sources,_=prepare()
    packet,_=eyes()
    draws=[]
    print('tiny',tests,flush=True)
    for case in range(-1,39):
        data={}
        for lang,(original,abc,codes) in sources.items():
            runs=[list(run) for run in original]
            if case>=0:
                r=rng('words-'+lang,case)
                for run in runs:r.shuffle(run)
            for rule in RULES:
                xs=[b''.join(codes[rule][w] for w in run) for run in runs]
                data[lang+'-'+rule]=intervals(xs,packet,case<0)
                if case<0:print(lang,rule,perf_counter()-t,flush=True)
        pair=[summary(data,i,case<0) for i in range(2)]
        if case<0:
            dump('frontier.json',dict(tiny=tests,results=data,summary=pair,seconds=perf_counter()-t))
        else:
            draws.append(pair)
        print(case,[(v['trim'],v['longest'],v['clock24']) for v in pair],perf_counter()-t,flush=True)
    dump('frontier_shuffles.json',dict(draws=draws,totalSeconds=perf_counter()-t))
