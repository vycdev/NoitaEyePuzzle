"""Larger blind-only experiment conditional on original sign matrices."""
from sim import *
from audit import columns, tail, validate

def run_precision(n=30000):
    tic=time.monotonic()
    report={}
    groups=[[] for _ in range(n)]
    for tag in CELLS:
        start=time.monotonic()
        bits=flips(tag)
        cols=columns(tag)
        data=[]
        for key,v in graphs(tag):
            c,r=v['D']
            data.append((key,c,r,v['E'][1],list(edges(c,r))))
        assert len(data)==64
        raw=[]
        for d in range(n):
            x=[]
            checkgroups=[]
            for i,(key,c,r,e,pool) in enumerate(data):
                lab=labels(key,tag,i,d,'precision')
                lst=blind(pool,lab)
                if d<2: assert [list(p) for p in lst]==fresh.blind(lab,c,r)
                a=[e[p]-e[q] for p,q in lst]
                if d<20: checkgroups.append(a)
                x.append(sum(a)*(M//(len(a) or 1)))
            assert sum(map(abs,x))<2**63
            ge=lib.tail(bits,X(*x))
            if d<20: assert (ge,sum(x))==tail(checkgroups,cols)
            raw.append(ge)
            groups[d].append(ge)
        report[tag]=dict(seconds=time.monotonic()-start,
                         grid={k:sum(ge<k for ge in raw) for k in (1,10,50,62,100,500,1000)},
                         digest=hashlib.sha256(str(raw).encode()).hexdigest())
        print(tag,report[tag],flush=True)
    calls=decide(groups)
    for row,call in zip(groups,calls):
        mask=0
        for j,(ge,h) in enumerate(sorted((x,i) for i,x in enumerate(row))):
            if (ge+1)*(8-j)>500: break
            mask|=1<<h
        assert mask==call
    info=summarize(calls,1)
    validate(info['k'],n,info['interval'],1)
    report.update(family=info,seconds=time.monotonic()-tic)
    save('precision',report)
    print(info)

if __name__=='__main__': run_precision()
