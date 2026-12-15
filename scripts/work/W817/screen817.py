"""Full W817 menu, comparisons before unmodified inputs."""
import time
from collections import Counter
from core import *


def packets(rows):
    for arm,n in [('labels',83),('head',74)]:
        for i in range(8):
            order=bytes(rng((arm,i)).sample(range(n),n))
            head=None
            rr=rows
            if arm=='labels':
                rr=[r[:1]+bytes(order[v] for v in r[1:]) for r in rows]
            else:
                head=order
            assert [r[0] for r in rr]==[r[0] for r in rows]
            for (r,x),(s,y) in itertools.combinations(zip(rr,rows),2):
                assert common.common(r[1:],s[1:])==common.common(x[1:],y[1:])
            yield arm+str(i),rr,head
    yield 'eyes',rows,None


def settings(rows,head):
    for name,b,s in menu():
        if head:
            b=bytes(b[i] for i in head)+b[74:]
        assert b[74:]==bytes(row[0] for row in rows)
        m=Rings(b,s)
        for f in [1,3]:
            wires=tuple(rows[i][f:f+64] for i in [0,6])
            yield name,f,m,wires


def filter_list(m,a,w,book,starts,length):
    before=time.process_time()
    u=local(0,m,a,w,book,starts,length)
    mid=time.process_time()
    v=local(1,m,a,w,book,starts,length)
    after=time.process_time()
    assert all((x<0)==(y<0) and bool(x)==bool(y) for x,y in zip(u,v))
    keep=[o for o,code in zip(starts,u) if not code]
    return keep,dict(n=length,incoming=len(starts),out=len(keep),A=Counter(u),B=Counter(v),
                     cpu=[mid-before,after-mid])


def cell(a,name,f,m,wires):
    book,starts,_=books()[a]
    fixed=[m.fixed(w) for w in wires]
    # Check fixed point directly and by membership.
    for w,hits in zip(wires,fixed):
        assert hits==[i for i,g in enumerate(w) if m.sizes[m.pos[g][0]]==1]
    result=dict(a=a,stop=name,frame=f,fixed=fixed,pairs=len(starts)**2,tiers=[])
    lists=[starts,starts]
    for tier in ((24,20),(40,40),(64,64)):
        report=[]
        for i,n in enumerate(tier):
            lists[i],record=filter_list(m,a,wires[i],book,lists[i],n)
            report.append(record)
        result['tiers'].append(report)
    count=math.prod(map(len,lists))
    result['before_join']=count
    if count>2_000_000:
        result['unknown']=count
    else:
        status=joins(m,a,book,wires,lists)
        result['joint']=status
        assert not any(fixed) or not status['safe']
        result['failed_equations']=len(starts)**2-sum(status[k] for k in ('distinct','safety','safe'))
        result['failed_before_safety']=len(starts)**2-status['safe']-status['safety']
    return result


def rename(rows):
    order=bytes(rng('rename').sample(range(83),83))
    for name,f,m,wires in settings(rows,None):
        other=Rings(bytes(order[v] for v in m.b),m.s)
        for w in wires:
            v=bytes(order[g] for g in w)
            assert m.fixed(w)==other.fixed(v)
            for a,(book,starts,_) in books().items():
                assert (local(0,m,a,w,book,starts[:1000],24)==
                        local(0,other,a,v,book,starts[:1000],24))


def main():
    start=time.process_time()
    rows,meta=common.messages()
    meta['deck_sha']=I.sha((BASE/'results/work/W671/deck.json').read_bytes())
    meta['books']={a:info for a,(_,_,info) in books().items()}
    meta['cycles']={name:Rings(b,s).sizes for name,b,s in menu()}
    meta['unique64']={a:len({book[i:i+64] for i in starts}) for a,(book,starts,_) in books().items()}
    rename(rows)
    meta['setup_cpu']=time.process_time()-start
    save('inputs.json',meta)
    print(meta,flush=True)
    data={}
    for tag,rr,head in packets(rows):
        if tag in ('labels0','eyes'):
            section=time.process_time()
        t=time.process_time()
        records=[]
        for name,f,m,wires in settings(rr,head):
            for a in books():
                assert time.process_time()-section < (1450 if tag=='eyes' else 565)
                records.append(cell(a,name,f,m,wires))
        data[tag]=dict(cpu=time.process_time()-t,cells=records)
        print(tag,round(time.process_time()-t,3),'max lists',
              [max(row['out'] for r in records for row in r['tiers'][i]) for i in range(3)],
              'joins',sum(r['before_join'] for r in records),flush=True)
        save('screen.json',data)


if __name__=='__main__':
    main()
