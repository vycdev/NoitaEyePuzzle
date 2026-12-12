"""Distance histograms in both directions. Slot 31 = EN, 32 = necessary bound."""
import subprocess
import math
import time
import resource
from trails import *
import euler_support


def cpu():
    c = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+c.ru_utime+c.ru_stime


def invoke(b,rev,start=24):
    budget = min(60,deadline-cpu())
    if budget<=0:
        return None,dict(cap=True)
    s = ' '.join(map(str,[rev,len(b),start,budget,*b]))
    raw = subprocess.check_output([BULK/'stream'],input=s,text=True).splitlines()
    info = raw[0].split()
    meta = dict(cap=info[0]=='cap',nodes=int(info[-2]),cpu=float(info[-1]))
    if meta['cap']:
        return None,meta
    result = []
    for line in raw[1:]:
        numbers = list(map(int,line.split()))
        c = Counter({i:v for i,v in enumerate(numbers[:len(b)]) if v})
        best = numbers[len(b):]
        assert bool(c)==bool(best)
        if c:
            assert max(c)==hamming([b],[best])
            assert best[:start+1]==b[:start+1] and best[-1]==b[-1]
            assert Counter(zip(b,b[1:]))==Counter(zip(best,best[1:]))
        result.append((c,best))
    assert len(result)==33
    return result,meta


def tiny_tests():
    groups = defaultdict(list)
    for row in product([0,13,35,70],repeat=5):
        if all(a!=b for a,b in zip(row,row[1:])):
            groups[row[0],tuple(sorted(zip(row,row[1:])))].append(list(row))
    # check every nonempty <30 group plus 10 negative groups
    checks = negatives = 0
    for rows in groups.values():
        legal = [r for r in rows if max(running.ranks([r])[0])<30]
        if not legal:
            if negatives>=10:
                continue
            negatives+=1
        b = rows[0]
        assert euler_support.trail_count(b)==len(rows)
        f,_ = invoke(b,0,0)
        g,_ = invoke(b,1,0)
        assert f==g
        for k,(cnt,best) in enumerate(f):
            ok = [r for r in legal if k==32 or admitted(r,26 if k==31 else 29,k-15 if k<31 else 0)]
            assert cnt==Counter(hamming([r],[b]) for r in ok)
            assert best==max(ok,default=[],key=lambda r:(hamming([r],[b]),r))
        checks+=1
    return checks,negatives


def packet(c,idx):
    wire = c['wire']
    data = []
    meta = []
    ratios = []
    for j,b in enumerate(wire):
        f,m = invoke(b,0)
        g,n = invoke(b,1)
        if f is None or g is None:
            f = [(Counter({0:1}),b) if k==32 or admitted(b,26 if k==31 else 29,k-15 if k<31 else 0)
                 else (Counter(),[]) for k in range(33)]
            m['cap'] = True
        else:
            assert f==g
        for k,(cnt,x) in enumerate(f[:32]):
            if x:
                assert admitted(x,26 if k==31 else 29,k-15 if k<31 else 0)
        den = euler_support.trail_count(b[24:])
        num = den if m['cap'] else sum(f[32][0].values())
        ratios.append(num/den)
        data.append(f)
        print(idx,j,num,den,m,n,flush=True)
        meta.append(dict(f=m,g=n,num=num,den=den,hist=digest(dumps([[sorted(a.items()),v] for a,v in f]))))
    records = []
    for k in range(32):
        totals = Counter({0:1})
        rows = []
        for f in data:
            hist,x = f[k]
            new = Counter()
            for a,r in hist.items():
                for b,s in totals.items():
                    new[a+b]+=r*s
            totals = new
            rows.append(x)
        record = dict(qualified=sum(v for d,v in totals.items() if d>=199),maximum=max(totals,default=None))
        if record['qualified']:
            assert samples.check_null(wire,rows)==max(totals)
        records.append(record)
    item = dict(meta=meta,upper=min(1.,512*math.prod(ratios)),records=records)
    ks = [k for k in range(31) if records[k]['qualified']]
    if ks:
        k = max(ks,key=lambda k:(all(max(f[k][0])>0 for f in data),records[k]['maximum']))
        w = [f[k][1] for f in data]
        o = running.solve(w,tables)
        audit.verify(w,o,replay)
        item.update(wire=w,d=k-15,result=o,changes=[hamming([a],[b]) for a,b in zip(w,wire)])
    write(OUT/f'stream_{idx}.json',item)


if __name__=='__main__':
    start = cpu()
    deadline = start+1500
    tests = tiny_tests()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    for i,c in enumerate(generate(books,'development',False)):
        packet(c,i)
    write(OUT/'stream.json',dict(cpu=cpu()-start,tiny=tests))
