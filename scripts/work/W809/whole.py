"""Last integer-capacity refinement of unresolved longer-word cases."""
from extend import Reader,checks,allcells
from domain import C,GEN,OUT,save,tape,old
from collections import Counter
import itertools,json,time,sys
from finish import read
from deep import prior

def tiny():
    total=0
    for n in range(2,8):
        profiles=set()
        for b in old.partitions(n):
            profiles.add(tuple(sorted(b.count(x) for x in b)))
        for ds in itertools.combinations_with_replacement(range(1,n+1),n):
            k=i=0
            while i<n:
                i+=ds[i];k+=1
            # A size profile can be permuted under sorted upper bounds
            # exactly when every order statistic fits.
            exact=min(sum(420//v for v in m)//420 for m in profiles
                      if all(a<=b for a,b in zip(m,ds)))
            assert k==exact
            total+=1
    return total

def completed(route,name):
    if name=='eye':
        best=read(route)
        for A,cap,l,i,f,s,z in json.loads((OUT/f'finish{route}.json').read_text())['rows']:
            if z['status']=='NO':best[l,i,f,s]=max(A,best[l,i,f,s])
    else:
        best=prior(route,name)
    return {k for k in best if best[k]==37}

def main(route,budget,comparisons):
    p=Reader(route,'whole')
    start=time.monotonic()
    stats=checks(p)
    stats['profiles']=tiny()
    print(route,stats,p.cpu,flush=True)
    records=[]
    for name,events in allcells():
        tag='eye' if name=='eye' else 'control'
        done=completed(route,name)
        rows=[]
        for l in range(14,28):
            for (i,f,s),ev in events.items():
                if (l,i,f,s) in done or ev is None:continue
                if name=='eye':
                    cap=min(86,budget-p.cpu[tag])
                    if cap<2:break
                else:
                    cap=.035
                    if p.cpu[tag]+cap>=comparisons:break
                z=p.trial(ev,tape(i),s,l,cap=cap,tag=tag)
                if name=='eye':
                    rows.append([l,i,f,s,z])
                    print(l,i,f,s,z['status'],z['cpu'],p.cpu,flush=True)
                else:
                    rows.append([l,i,f,s,z['status'],z['nodes'],z['digest']])
                if name=='eye':
                    save(f'whole{route}',dict(packets=[[name,rows]],practice=stats,cpu=p.cpu,elapsed=time.monotonic()-start))
        print(name,len(rows),p.cpu,flush=True)
        records.append([name,rows])
        save(f'whole{route}',dict(packets=records,practice=stats,cpu=p.cpu,elapsed=time.monotonic()-start))
    p.close()

if __name__=='__main__':main(*map(int,sys.argv[1:]))
