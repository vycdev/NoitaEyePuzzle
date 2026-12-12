"""Refine the integer certificate by counting each priced cover once."""
from replay import BIN,subprocess,t,OUT,Counter,Random,perf_counter,combinations
import sys


def solve(n,c,lo,hi,target):
    lines=[f'{n} {len(c)} {lo} {hi} {target}']
    for mask,price in c.items():
        vertices=[j for j in range(n) if (mask>>j)&1]
        lines.append(' '.join(map(str,[price,len(vertices),*vertices])))
    report=subprocess.check_output([BIN.with_name('union')],input='\n'.join(lines).encode())
    rows=[]
    for line in report.decode().splitlines():
        status,k,v,seconds,*chosen=line.split()
        cells=list(map(int,chosen))
        mask=sum(1<<j for j in cells)
        payment=sum(val for row,val in c.items() if mask&row)
        assert status!='sat' or (len(cells)<=int(k) and payment>=target)
        rows.append(dict(status=status,k=int(k),visits=int(v),seconds=float(seconds),
                         cells=cells,value=payment))
    return rows


def main(which):
    start=perf_counter()
    d=t.load(OUT/('nodes_'+which+'.json'))
    slack=d['rounds'][-1]['residual']
    target=((9*d['D']+9)//10)*1000000-slack
    c=Counter()
    for line in (OUT/(which+'.tsv')).read_text().splitlines():
        i,v,m=line.split()
        c[int(m,0)]+=int(v)
    assert sum(sorted((sum(v for m,v in c.items() if m>>j&1)
                       for j in range(116)),reverse=True)[:12])+slack < ((9*d['D']+9)//10)*1000000
    rng=Random(49617)
    for _ in range(8):
        picked=rng.sample(range(116),8)
        small=Counter()
        for m,v in c.items():
            mask=sum(1<<j for j,i in enumerate(picked) if m>>i&1)
            if mask:
                small[mask]+=v
        for k in range(1,9):
            best=max(sum(v for m,v in small.items() if m&z)
                     for z in range(256) if z.bit_count()==k)
            assert solve(8,small,k,k,best)[0]['status']=='sat'
            assert solve(8,small,k,k,best+1)[0]['status']=='unsat'
    result=solve(116,c,13,16,target)
    print(which,result,flush=True)
    t.save(OUT/('union_'+which+'.json'),dict(rows=result,unique=len(c),
                  target=target,seconds=perf_counter()-start))


if __name__=='__main__':
    main(sys.argv[1])
