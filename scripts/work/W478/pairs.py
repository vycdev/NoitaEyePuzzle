from itertools import product, permutations, combinations
import subprocess
import time
from trial import OUT, data, json, MENU


def finite():
    n=5
    sets=[{j for j in range(n) if (mask>>j)&1} for mask in range(1,2**n)]
    tests=0
    for g in combinations(sets,3):
        def translate(a,d):
            return {(x+d)%n for x in a}
        bounds=[min(len(a|translate(b,d)) for d in range(n)) for a,b in combinations(g,2)]
        for m in (2,3):
            lower=max(sum(max(0,len(a)-m) for a in g),
                      (sum(max(0,u-m) for u in bounds)+1)//2)
            for i,j in product(range(n),repeat=2):
                moved=[g[0],translate(g[1],i),translate(g[2],j)]
                assert max(bounds)<=len(set.union(*moved))
                # Best m ranks for the shifted sets are those with highest multiplicity.
                freq=sorted(sum(x in a for a in moved) for x in range(n))
                assert lower<=sum(freq[:-m])
                tests+=1
    return tests


def main():
    start=time.perf_counter()
    tests=finite()
    _,_,pkt=data()
    stream=''.join(f'{j//3} {a[j]} {a[j+1]} {a[j+2]}\n' for a in pkt for j in range(0,len(a)-2,3))
    lines=subprocess.check_output(['generated/work_W478/pairs'],input=stream,text=True).splitlines()
    native=float(lines.pop())
    tab=[list(map(int,line.split())) for line in lines]
    assert len(tab)==30
    def totals(mode,ps):
        groups=[tab[27+p-5 if mode=='all' else 9*'FRI'.index(mode)+3*i+p-5] for i,p in enumerate(ps)]
        return [max(x[0] for x in groups),sum(x[1] for x in groups),sum(x[2] for x in groups)]
    result={mode:[min(totals(mode,ps)[j] for ps in permutations([5,6,7])) for j in range(3)]
            for mode in ('F','R','I','all')}
    s=json.loads((OUT/'read.json').read_text())
    for tag,order,mode in MENU:
        actual=''.join(a[:len(a)//3*3] for a in s[tag])
        vals=totals(mode,list(map(len,order)))
        assert vals[0]<=len(set(actual))
        from collections import Counter
        for j,m in enumerate([30,45],1):
            assert vals[j]<=len(actual)-sum(v for k,v in Counter(actual).most_common(m))
    print(result,tab[-3:],native)
    (OUT/'pairs.json').write_text(json.dumps(dict(bounds=result,rows=tab,checks=tests,
        seconds=[native,time.perf_counter()-start]),indent=1)+'\n')


if __name__=='__main__':
    main()
