"""Per-packet threshold search with vertex covers and exhaustive small checks."""
from replay import BIN,read,subprocess,np,t,OUT,perf_counter
from nodes import NODES
from bound import cover
from transfer import kills
from curve import packed
from study import killed,combinations
import struct
import sys


def solve(src,rows,cells,target,upper):
    a=src[cells]
    b=rows[:,cells]
    _,left=np.unique(a,return_inverse=True)
    mask=np.zeros(b.shape,dtype=np.uint8)
    for i,r in enumerate(b):
        _,right=np.unique(r,return_inverse=True)
        mask[i,cover(27*left+right,np.ones(len(cells)))]=1
    order=np.argsort(-mask.sum(axis=0).astype(int),kind='stable')
    data=struct.pack('<HHHH',len(cells),len(rows),target,upper)
    data+=a[order].tobytes()+b[:,order].tobytes()+mask[:,order].tobytes()
    output=subprocess.check_output([BIN.with_name('single')],input=data).decode()
    trace=[]
    for line in output.splitlines():
        status,n,visits,time,*tail=line.split()
        record=dict(status=status,n=int(n),visits=int(visits),seconds=float(time))
        if tail:
            s=[cells[order[int(i)]] for i in tail[1:]]
            assert len(s)==int(n)
            assert kills(src,rows,s)==int(tail[0])>=target
            record.update(cells=s,hits=int(tail[0]))
        trace.append(record)
    return trace


def oracle(which):
    start=perf_counter()
    d=t.load(OUT/(which+'.json'))
    curve=t.load(OUT/('curve_'+which+'.json'))
    records=[]
    for r,h in zip(d['records'],curve['records']):
        _,src,rows=read(r['index'])
        sub=r['reduction']
        m=packed(src,rows)
        small=[max(killed(m,s).bit_count() for s in combinations(sub,k)) for k in range(9)]
        assert small==r['optimal']
        # At every increase ask for one more than the preceding optimum.
        for k in range(2,9):
            if small[k]>small[k-1]:
                a=solve(src,rows,sub,small[k-1]+1,k)
                assert a[-1]['status']=='sat' and a[-1]['n']==k
        target=(9*len(rows)+9)//10
        ub=next(i for i,v in enumerate(h['oracle']) if v>=target)
        trace=solve(src,rows,NODES,target,min(ub,len(NODES)))
        assert trace[-1]['status'] in ('sat','cap')
        records.append(dict(rune=r['rune'],trace=trace,upper=ub,target=target))
        print(r['rune'],ub,trace[-1],flush=True)
        t.save(OUT/('single_'+which+'.json'),dict(records=records,seconds=perf_counter()-start))


if __name__=='__main__':
    oracle(sys.argv[1])
