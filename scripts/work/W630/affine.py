"""Generate shifts by the wire walk and independently by the source address."""
from trial import OUT,SIZE,inputs,path,reference
from collections import Counter
import time,os,json,subprocess,itertools
from pathlib import Path
G=Path('generated/work_W630').resolve()
G.mkdir(exist_ok=True,parents=True)
os.environ['TMPDIR']=str(G)

def vectors():
    # Keep linear terms H and C as sequences. Check each separately,
    # hence all combinations by linearity.
    slopes={}
    for w in range(1,136):
        for a,s in itertools.product((0,1),(1,-1,0)):
            base=[]
            for c in (0,1):
                k=(w,a,s,c)
                cells=[]
                for n in SIZE:
                    v=[z for _,z in path(n,k)]
                    assert v==[z for _,z in sorted(reference(n,k))]
                    cells.extend(v)
                base.append(bytes((x-cells[0])%83 for x in cells))
            slopes[tuple(base)]=slopes.get(tuple(base),0)+1
        path.cache_clear()
        reference.cache_clear()
    return slopes

def main():
    start=time.monotonic()
    subprocess.run(['clang++','-std=c++17','-O3','scripts/work/W630/affine.cpp','-o',G/'affine'],check=True)
    slopes=vectors()
    vec={}
    for (H,C),count in slopes.items():
        for r in range(83):
            v=bytes(33+(h*r+c)%83 for h,c in zip(H,C))
            vec[v]=vec.get(v,0)+count
    assert sum(vec.values())==135*6*83
    def audit(wire,items):
        header=(str(len(wire))+' '+' '.join(map(str,wire))+'\n').encode()
        raw=subprocess.run([G/'affine'],input=header+b'\n'.join(items)+b'\n',
                           capture_output=True,check=True)
        return [list(map(int,x.split())) for x in raw.stdout.splitlines()]
    # Noncontiguous 30-rank source, arbitrary wire mapping.
    for i,v in enumerate(list(vec)[::max(1,len(vec)//24)][:24]):
        wire=bytes((17*(x-33+9*((t+i)%30))+4)%83 for t,x in enumerate(v))
        # A supplied witness for each shift-set containment.
        A={(9*t)%83 for t in range(30)}
        assert all(((y-4)*44-(x-33))%83 in A for y,x in zip(wire,v))
    rows=inputs()[1]
    result=audit(b''.join(rows),vec)
    assert len(result)==len(vec)
    counts=Counter()
    for (ok,n,d,z),mult in zip(result,vec.values()):
        counts['status'+str(ok)]+=1
        counts['weighted'+str(ok)]+=mult
        counts['nodes']+=n
        counts['verify']+=z
        counts['depth'+str(d)]+=1
    summary=dict(seconds=time.monotonic()-start,slopes=len(slopes),vectors=len(vec),
                 max_nodes=max(x[1] for x in result),counts=counts)
    print(summary)
    (OUT/'affine.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':
    main()
