"""Partial Euler witnesses, independent of gate generation."""
from draws import *
import subprocess,resource,time
from collections import Counter
import trails

def visit(b,n,d):
    print(len(b),24,n,d,*b,file=worker.stdin,flush=True)
    data=iter(map(int,worker.stdout.readline().split()))
    nodes=next(data)
    hist=[]
    best=[]
    for _ in range(2):
        counter=Counter()
        for _ in range(next(data)):
            distance,count=next(data),next(data)
            counter[distance]=count
        hist.append(counter)
        best.append((max(counter),tuple(next(data) for _ in b)) if counter else None)
    assert next(data,None)==None
    return nodes,hist,best

def sample(c,idx,p):
    key=[*p,c['key'][2]]
    wire=emit(c['plain'],key)
    n=26 if idx<2 else 29
    rows=[[],[]]
    nodes=[]
    checks=0
    partial=[]
    for b in wire:
        candidates=[visit(b,n,d) for d in range(2)]
        nodes.append([v[0] for v in candidates])
        partial.append([[dict(h) for h in hs] for _,hs,_ in candidates])
        if max(nodes[-1])<=100000:
            assert candidates[0][1:]==candidates[1][1:]
            if key==c['key'] and max(nodes[-1])<15000:
                for d in range(2):
                    audit_result=trails.enumerate_body(b,p,n,24,d)
                    if audit_result[1]!=None:
                        assert audit_result[1:]==candidates[d][1:]
                        checks+=1
        for arm in range(2):
            distance,t=max([(0,tuple(b))]+[opt[arm] for _,_,opt in candidates if opt[arm]])
            assert sum(x!=y for x,y in zip(t,b))==distance
            assert tuple(b[:25])==t[:25] and b[-1]==t[-1]
            assert Counter(zip(t,t[1:]))==Counter(zip(b,b[1:]))
            rows[arm].append(list(t))
    records=[]
    for arm,w in enumerate(rows):
        decoded=audit.invert(w,key)
        assert max(map(max,decoded))<(n if arm else 29)
        assert emit(decoded,key)==audit.forward(decoded,key)==w
        rec=dict(distance=hamming(wire,w),sha=digest(dumps(w)))
        if rec['distance']>=199:
            samples.check_null(wire,w)
            if key==c['key'] and (not arm or w!=rows[0]):
                result=running.solve(w,tables)
                audit.verify(w,result,replay)
                rec.update(output=result,wire=w)
        records.append(rec)
    return dict(case=idx,key=key,arms=records,nodes=nodes,checks=checks),partial

if __name__=='__main__':
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    worker=subprocess.Popen([BULK/'partial'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    records=[]
    hist=[]
    for i,c in enumerate(generate(books,'development',False)):
        for p in running.PAIRS:
            rec,h=sample(c,i,p)
            records.append(rec)
            hist.append(h)
        print(i,flush=True)
    worker.stdin.close()
    assert worker.wait()==0
    path=BULK/'partial.json'
    path.write_bytes(dumps(hist))
    write(OUT/'witnesses.json',dict(records=records,bulk=pin(path),cpu=time.process_time()-start,
          native=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
