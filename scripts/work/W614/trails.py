"""Generate and validate restricted Euler tests. Class and alphabetical tests are separate."""
from draws import *
import subprocess, time, itertools, random
from collections import Counter

def classes(b):
    return [(v%2,v%41==0) for v in running.ranks([b])[0]]
def errors(w,t):
    return sum(hamming([classes(u)],[classes(v)]) for u,v in zip(w,t))
jobs=[]
def queue(b,s,k,p):
    jobs.append(' '.join(map(str,[s,k,p,len(b),*b])))
    return len(jobs)-1

def tiny():
    rng=random.Random(614)
    expected=[]
    for j in range(100):
        b=[66]
        while len(b)<9:
            x=rng.choice([66,17,34,51])
            if x!=b[-1]:b.append(x)
        edges=lambda x:Counter(zip(x,x[1:]))
        bag=edges(b)
        options=[[66,*v,b[-1]] for v in set(itertools.permutations(b[1:-1])) if edges([66,*v,b[-1]])==bag]
        for k in [-1,j%64]:
            queue(b,0,k,0)
            if k<0: keep=[v for v in options if classes(v)==classes(b)]
            else: keep=[v for v in options if max(running.restore(running.ranks([v])[0],running.PAIRS[k]))<29]
            expected.append((max((hamming([b],[v]) for v in keep),default=-1),len(keep)))
    return expected

def main():
    start=time.process_time()
    expected=tiny()
    cases=generate(sources()[0],'development',False)
    packets=[]
    for i,c in enumerate(cases):
        for a,pair in enumerate(running.PAIRS):
            w=emit(c['plain'],(*pair,c['key'][2]))
            if not samples.full(w):continue
            prefixes=running.ranks([b[:25] for b in w])
            tests={-1:[queue(b,24,-1,0) for b in w]}
            for k,q in enumerate(running.PAIRS):
                decoded=[running.restore(z,q) for z in prefixes]
                if max(map(max,decoded))>=29:continue
                assert decoded==[audit.scan(z,*q,True) for z in prefixes]
                tests[k]=[queue(b,24,k,l[-1]) for b,l in zip(w,decoded)]
            assert a in tests
            packets.append((i,a,tests))
    lines=subprocess.check_output([str(BULK/'trails')],text=True,input='\n'.join(jobs)+'\n').splitlines()
    native=float(lines.pop())
    values=[tuple(map(int,l.split())) for l in lines]
    assert len(values)==len(jobs) and [v[1:] for v in values[:len(expected)]]==expected
    records=[]
    for i,a,tests in packets:
        info={}
        for k,ids in tests.items():
            runs=[values[j] for j in ids]
            if any(r[0]>2000000 for r in runs):info[str(k)]=None
            else:
                count=running.math.prod(r[2] for r in runs)
                info[str(k)]=[sum(r[1] for r in runs) if count else -1,count]
        records.append([i,a,info])
    result=dict(records=records,tiny=len(expected),nonempty=sum(v>0 for _,v in expected),
        nodes=sum(v[0] for v in values),peak=max(v[0] for v in values),jobs=len(jobs),
        caps=sum(v[0]>2000000 for v in values),cpu=[time.process_time()-start,native],
        lower=[[errors(c['wire'],t['wire']) for t in c['twins']] for c in cases])
    write(OUT/'trails.json',result)
    del result['records']
    print(result)
    for i in range(4):
        rows=[(a,d) for j,a,d in records if i==j]
        print(i,len(rows),sum(len(d)-2 for a,d in rows))
        for mode in [True,False]:
            best=[d['-1' if mode else str(a)] for a,d in rows]
            print(sum(v is None for v in best),max(v for v in best if v),sum(v[1] for v in best if v))
if __name__=='__main__':main()
