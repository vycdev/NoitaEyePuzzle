"""Supply S for forced held-card cut and transposition laws."""
import screen as s
import replay as r
from timing import DIR,generate

def bases(audit):
    yield 'deal',s.D
    if audit:
        for i in range(83):
            yield f'row{i}',bytes(r.shuffled(r.T*r.J(82*i)%r.M))
        for sched,state in r.schedules():
            yield sched,bytes(r.shuffled(state(0,0)))
    else:
        for i,q in enumerate(s.rows('continue',[s.I]*83)):
            yield f'row{i}',q
        for sched in s.SCHEDULES:
            yield sched,next(s.rows(sched,[s.I]))
    with (DIR/('legal'+str(int(audit))+'.in')).open() as f:
        for _ in range(10):
            next(f)
        for desc in f:
            tag,mode,n,nr=desc.split()
            rows=[next(f) for _ in range(int(n))]
            next(f)
            if tag.endswith('_class1'):
                assert len(set(rows))==1
                yield tag,bytes(map(int,rows[0].split()))

def hold(audit):
    seen=set()
    count=0
    for name,q in bases(audit):
        for suffix,p in (('',q),('_inv',bytes(q.index(j) for j in s.I) if audit else s.inverse(q))):
            count+=1
            if p not in seen:
                seen.add(p)
                yield name+suffix,0,[p],[]
    print('nominal',count,'distinct',len(seen))
    assert count==2*(1+83+17+17*2*2)

if __name__=='__main__':
    generate('hold',hold)
