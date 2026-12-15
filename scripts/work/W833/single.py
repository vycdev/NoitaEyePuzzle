"""Follow-up 1. Count all relative affine alignments on one panel."""
from collections import Counter
import decision as D
from model import *
import subprocess

def join(rows):
    lines=[str(len(rows))]+[' '.join(map(str,(a,b,len(vals),*sorted(vals)))) for a,b,vals in rows]
    data=subprocess.run([G/'join'],input=('\n'.join(lines)+'\n').encode(),check=True,
                        stdout=subprocess.PIPE).stdout.split()
    assert len(data)==41
    return int(data[0]),list(map(float,data[1:3])),list(map(int,data[3:]))

def oracle(rows):
    k=0
    hist=[0]*38
    for i,(a,b,v) in enumerate(rows):
        for c,d,w in rows[i+1:]:
            if math.gcd(a*d-b*c,82)>1: continue
            k+=1
            for u in UNITS:
                x=[u*t%82 for t in w]
                for r in range(82):
                    size=len(set(v).union((y+r)%82 for y in x))
                    if size<=37: hist[size]+=1
    return k,hist

def validate():
    r=rng('single')
    results=[]
    for n in (27,30,34,35,36,37):
        base=r.sample(range(82),n)
        other=[(19*x+9)%82 for x in base]
        modified=other[:-1]+[next(i for i in range(82) if i not in other)]
        cases=[(2,41,base),(41,2,other),(41,2,modified),(6,41,base),
               (1,0,r.sample(range(82),n)),(1,1,r.sample(range(82),n-2)),
               (1,4,base[:n//2])]
        k,_,hist=join(cases)
        assert hist[n]>0 and (k,hist)==oracle(cases)
        results.append(dict(n=n,pairs=k,counts=hist))
    return results

def collect(z,h,hits):
    dirs,_=D.representatives(h)
    ids=np.flatnonzero(hits[:,2]==0)
    co=np.array([[*dirs[idx//6724],*divmod(idx%6724,82)] for idx in ids.tolist()],dtype='i4').reshape(-1,4)
    values=co@np.asarray(events([z]),dtype='i4').T%82
    # Second evaluation: current rank dot products and preceding dot products
    # on the flat wire, adding one shifted pair. No shared tuples.
    raw=np.array(z,dtype='i4').reshape(-1,2).T
    again=co[:,:2]@raw
    again[:,1:]+=co[:,2:]@raw[:,:-1]
    assert np.array_equal(again%82,values)
    bank=[(row[0],row[1],set(x)) for row,x in zip(co.tolist(),values.tolist(),strict=True)]
    assert all(len(s)<=37 for _,_,s in bank)
    return bank

def experiment(kind):
    start=time.perf_counter()
    fixed=json.loads((R/(kind+'.json')).read_bytes())
    totals=np.array(fixed['native_cpu_s'])+fixed['timing']['cpu_s']
    limit=1800 if kind=='eyes' else 600
    results={}
    timing=np.zeros(2)
    costs=np.zeros(2)
    for tag,msgs,order,perm in packets(kind):
        cases={}
        for cell in CELLS:
            B=[cell.deck[i] for i in order]+cell.deck[74:]
            zs,bars=trace(cell,B,[msgs[4]])
            if bars:
                cases[cell.tag]=dict(bars=bars)
                continue
            z=zs[0]
            assert len(z) in (134,136)
            h,hits,dur=D.both(zs)
            costs+=dur
            rows=collect(z,h,hits)
            k,cpu,hist=join(rows)
            timing+=cpu
            counts=Counter(len(s) for _,_,s in rows)
            assert all(sum(counts[v] for v in range(l+1))==(hits[:,i]==0).sum()
                       for i,l in enumerate(LIMITS))
            if sum(hist):
                for l in LIMITS:
                    w=D.restore(D.candidates(zs,h,hits),[],82,l)
                    assert bool(w)==bool(sum(hist[:l+1]))
                    if w: D.replay(zs,w,82,l)
            cases[cell.tag]=dict(sizes=dict(sorted(counts.items())),pairs=k,
                                 hits={i:n for i,n in enumerate(hist) if n})
            if max(totals+timing+costs)+time.process_time()>limit-3:
                raise TimeoutError
        results[tag]=cases
        print(tag,sum(bool(s.get('hits')) for s in cases.values()),
              'joins',timing,'scans',costs,'total',totals+timing+costs+time.process_time(),flush=True)
    save('single_'+kind+'.json',dict(trials=results,join_cpu_s=timing.tolist(),scan_cpu_s=costs.tolist(),
                                    child_s=D.child(),**timed(start)))

if __name__=='__main__':
    if sys.argv[1]=='control':
        save('single_check.json',validate())
    else:
        assert sys.argv[1] in ('eyes','comparisons')
        experiment(sys.argv[1])
