"""Measure necessary sorted-suffix lengths without identifying any order."""
import sys
from itertools import combinations
from collections import Counter
from time import process_time
from common import IDS, ROUTES, L, base, old, prepare, save, rng, clock, read, fmt, cuts, practice, tiny
from edits import emit
from suffix import cases, finite, physical, invoke


def validate():
    t0=process_time()
    start=clock()
    book=base.book('FI30')
    report={}
    for k in (3,4,5,9,12,16):
        batch=[]
        if k<=5:
            for kind,c,ys,rule,pre,first in finite():
                if kind!='mixed' or c.A<k:
                    continue
                ks=[cuts(c,tiny.body(y,c.B),rule) for y in ys]
                ok=any(physical(c,None,ys,ks,sum(1<<j for j in v),first)
                       for v in combinations(range(c.A),k))
                data=fmt(f't{len(batch)}',c,ys,ks)
                batch.append(((data,.1,first),c,None,ys,ks,ok))
                if len(batch)==600:
                    break
        else:
            for cid in IDS:
                c=old.cell(cid)
                for rule in (0,1):
                    tag=f'p{cid}_{rule}'
                    r=rng('ladder',k,cid,rule)
                    front=r.sample(range(30),k)
                    order=front+[x for x in range(30) if x not in front]
                    pi=[order.index(j) for j in range(30)]
                    js=practice.patterns(c,r,book)
                    rr={}
                    first=r.randrange(31)
                    w=[emit(c,[base.C0[p],66,5][:c.frame],first,pi,rule,j,rr,r)[0]
                       for p,j in enumerate(js)]
                    ys=[L.trace(c,v) for v in w]
                    ks=[cuts(c,v,rule) for v in w]
                    assert physical(c,w,ys,ks,sum(1<<j for j in front),first)
                    # Ensure both opposite set enumeration directions encounter
                    # their own first complete set on a known legal packet.
                    for side in range(2):
                        fixed=list(range(k)) if side==0 else list(range(30-k,30))
                        r.shuffle(fixed)
                        oi=fixed+[j for j in range(30) if j not in fixed]
                        q=[oi.index(j) for j in range(30)]
                        rows={}
                        z=[emit(c,[base.C0[p],66,5][:c.frame],first,q,rule,j,rows,r)[0]
                           for p,j in enumerate(js)]
                        vs=[L.trace(c,v) for v in z]
                        offsets=[cuts(c,v,rule) for v in z]
                        item=(fmt(tag,c,vs,offsets),.5,-1)
                        rec,wit=next(invoke(side,k,[item],k))
                        assert rec['status']=='YES' and physical(c,z,vs,offsets,wit)
                        rec,_=next(invoke(side,k,[item],k-1))
                        assert rec['status']=='CAP'
            report[k]=dict(random_fronts=24,endpoint_checks=48,cap_checks=48)
            continue
        summary=dict(total=len(batch),yes=sum(b[-1] for b in batch))
        for side in range(2):
            recs=[]
            for (rec,wit),((_,_,first),c,w,ys,ks,ok) in zip(invoke(side,k,[b[0] for b in batch]),batch):
                if rec['status']=='YES':
                    assert physical(c,w,ys,ks,wit,first)
                assert rec['status']==('YES' if ok else 'NO'),rec
                recs.append(rec)
            summary[str(side)]=dict(cpu=sum(r['sec'] for r in recs),counts=Counter(r['status'] for r in recs))
        report[k]=summary
    print(report,flush=True)
    save('ladder_tests',dict(start=start,end=clock(),data=report,python=process_time()-t0))


def main(group):
    start=clock()
    t0=process_time()
    assert len(read('ladder_tests')['data'])==6
    if group=='eyes':
        assert len(read('ladder_null')['results'])==180
    packet=list(cases(group))
    previous=[read('suffix_'+group+str(i)) for i in [0,1]]
    assert all(r['status']=='NO' for s in previous for r in s['records'])
    budgets=[26. if group=='null' else min(240.,1755-read('eyes_'+rt)['cpu']-prev['cpu'])
             for rt,prev in zip(ROUTES,previous)]
    assert min(budgets)>0
    spent=[0.,0.]
    results={}
    for i,(data,c,obs,ys,ks) in enumerate(packet):
        tag=data.partition(' ')[0]
        cutoff=[spent[j]+(budgets[j]-spent[j])/(len(packet)-i) for j in range(2)]
        hits=[p['records'][i] for p in previous]
        assert all(r['tag']==tag for r in hits)
        br=[5000000-r['branches'] for r in hits]
        seq=[]
        results[tag]=seq
        for k in range(8,17):
            pair=[]
            for j in [0,1]:
                limit=cutoff[j]-spent[j]
                assert limit>0
                rec,wit=next(invoke(j,k,[(data,limit,-1)],br[j]))
                assert rec['branches']<=br[j]
                br[j]-=rec['branches']
                spent[j]+=rec['sec']
                del rec['tag']
                if rec['status']=='YES':
                    assert physical(c,obs,ys,ks,wit)
                    rec['physical']=True
                pair.append(rec)
            assert {r['status'] for r in pair}!={'YES','NO'}
            seq.append(pair)
            if any(r['status']!='NO' or r['sec']>=r['limit'] for r in pair) or not min(br):
                break
        if group=='eyes' or (i+1)%20==0:
            print(clock(),tag,k,[r['status'] for r in pair],list(map(lambda x:round(x,3),spent)),flush=True)
            save('ladder_'+group,dict(start=start,end=clock(),results=results,cpu=spent,budget=budgets,
                                      python=process_time()-t0))
    assert all(t<=b for t,b in zip(spent,budgets))


if __name__=='__main__':
    group=sys.argv[1]
    prepare(group!='tests')
    if group=='tests':
        validate()
    else:
        main(group)
