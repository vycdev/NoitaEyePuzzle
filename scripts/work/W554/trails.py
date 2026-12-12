"""Count all-letter Euler trails. Use unchanged witnesses only if a count caps."""
from collections import Counter,defaultdict
from itertools import product
import math
import resource
import subprocess
import time
from draws import *
import euler_support


def cpu():
    c = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+c.ru_utime+c.ru_stime


def invoke(b,policy,start=24):
    budget = min(65,2600-cpu())
    if budget<=0:
        return None,dict(cap=True)
    data = ' '.join(map(str,[policy,len(b),start,budget,*b]))
    output = subprocess.check_output([BULK/'trails'],input=data,text=True).splitlines()
    info = output[0].split()
    meta = dict(cap=info[0]=='cap',nodes=int(info[-2]),cpu=float(info[-1]))
    if meta['cap']:
        return None,meta
    result = []
    for line,size in zip(output[1:],[26,29]):
        values = list(map(int,line.split()))
        hist = Counter({d:n for d,n in enumerate(values[:len(b)]) if n})
        best = values[len(b):]
        assert bool(hist)==bool(best)
        if hist:
            assert max(hist)==hamming([b],[best])
            assert best[:start+1]==b[:start+1] and best[-1]==b[-1]
            assert Counter(zip(b,b[1:]))==Counter(zip(best,best[1:]))
            assert max(running.ranks([best])[0])<size
        result.append((hist,best))
    assert len(result)==2
    return result,meta


def tiny():
    # Build small word groups rich in clock-compatible paths, including repeats.
    groups = defaultdict(list)
    for row in product([0,5,17,21,34,40,52,68],repeat=5):
        if all(a!=b for a,b in zip(row,row[1:])):
            groups[row[0],tuple(sorted(zip(row,row[1:])))].append(list(row))
    counts = Counter()
    for rows in groups.values():
        legal = [r for r in rows if max(running.ranks([r])[0])<29]
        label = 'negative' if not legal else 'multi' if len(legal)>1 else 'single'
        if counts[label]>=16:
            continue
        b = rows[0]
        assert euler_support.trail_count(b)==len(rows)
        f,_ = invoke(b,0,0)
        g,_ = invoke(b,1,0)
        assert f==g
        for (c,best),size in zip(f,[26,29]):
            ok = [r for r in legal if max(running.ranks([r])[0])<size]
            assert c==Counter(hamming([r],[b]) for r in ok)
            assert best==max(ok,default=[],key=lambda r:(hamming([r],[b]),r))
        counts[label]+=1
    assert counts['single'] and counts['negative']
    return counts


def packet(c,i,tables,replay):
    wire = c['wire']
    data = []
    meta = []
    denominators = []
    for j,b in enumerate(wire):
        f,m = invoke(b,0)
        g,n = invoke(b,1)
        if f is None or g is None:
            f = [(Counter({0:1}),b) if max(running.ranks([b])[0])<size else (Counter(),[])
                 for size in (26,29)]
        else:
            assert f==g
        den = euler_support.trail_count(b[24:])
        assert 0<=sum(f[0][0].values())<=sum(f[1][0].values())<=den
        denominators.append(den)
        data.append(f)
        print(i,j,sum(f[1][0].values()),den,m['cap'],n['cap'],round(cpu(),1),flush=True)
        meta.append(dict(forward=m,reverse=n,den=den,hist=[dict(h) for h,_ in f]))
    total = math.prod(denominators)
    records = []
    for k in range(2):
        totals = Counter({0:1})
        diffuse = 1
        upper = upper_diffuse = 1
        rows = []
        for b,f,m in zip(wire,data,meta):
            hist,x = f[k]
            new = Counter()
            for a,r in hist.items():
                for d,s in totals.items():
                    new[a+d]+=r*s
            totals = new
            local = sum(t for d,t in hist.items() if 4*d>=len(b)-26)
            diffuse *= local
            cap = m['forward']['cap'] or m['reverse']['cap']
            upper *= m['den'] if cap else sum(hist.values())
            upper_diffuse *= m['den'] if cap else local
            rows.append(x)
        qualified = sum(v for d,v in totals.items() if d>=199)
        assert diffuse<=qualified<=upper
        record = dict(qualified=qualified,maximum=max(totals,default=None),diffuse=diffuse,
                      diffuse_upper=upper_diffuse,total_upper=upper,all=sum(totals.values()))
        if qualified:
            assert samples.check_null(wire,rows)==max(totals)
            if k==int(c['language']=='FI'):
                o = running.solve(rows,tables)
                audit.verify(rows,o,replay)
                record.update(wire=rows,result=o)
        records.append(record)
    return dict(meta=meta,upper=min(1.,512*records[1]['total_upper']/total),
                total=total,records=records)


if __name__=='__main__':
    checks = tiny()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    report = [packet(c,i,tables,replay) for i,c in enumerate(generate(books,'development',False))]
    write(OUT/'trails.json',dict(cpu=cpu(),tiny=checks,cases=report))
