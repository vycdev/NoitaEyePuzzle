"""Follow-up 16. Deterministic displacement applied on every row draw."""
from collections import Counter
import bisect
from model import S,P,M,MENU,Budget,base,save,pm,rewind,sha,pop_shuffle,holds
from bounds import Sliding
from changes import D


def cuts(single):
    return [(v*P+(D if v==63 or not single else 0)+82)//83 for v in range(1,83)]


def label(x,single):
    q,r=divmod(83*x,P)
    return q-int(q>0 and (q==63 or not single) and r<D)


def run():
    b=Budget()
    c0=base.check_deal()['c0']
    y=S
    states=[]
    for _ in range(25000):
        states.append(y)
        y=rewind(y)
    reports=[]
    for single in (True,False):
        bounds=cuts(single)
        assert sorted(set(bounds))==bounds
        for e in bounds:
            for v in (e-1,e):
                assert label(v,single)==bisect.bisect_right(bounds,v)
        seq=bytearray(label(x,single) for x in states)
        direct=bytearray(bisect.bisect_right(bounds,S*pow(M,-j,P)%P) for j in range(len(seq)))
        assert seq==direct
        audit=Sliding(S)
        audit.labels[83,0]=direct
        def date(e,h,f):
            seen={h}
            for i in range(e,e+4096):
                seen.add(seq[i])
                if len(seen)==83-f:
                    return i+1
            raise TimeoutError('suffix')
        depths=Counter()
        hits=[]
        trials=0
        all_seeds=set()
        all_rows=set()
        all_ranked=set()
        all_input=set()
        for i,cell in enumerate(MENU):
            a,k,h,r,f,m,s=cell
            if h=='plain' or r:
                continue
            trials+=1
            gap=m-1+s
            lo=hi=gap
            hs=holds(k,h)
            trace=[]
            for skip in hs[::-1]:
                lo,hi=date(lo,skip,f),date(hi+1,skip,f)-1
                if lo>hi:
                    break
                trace.append((lo,hi))
            assert trace==audit.trace(cell)
            depths[len(trace)]+=1
            if len(trace)<k:
                continue
            orders={}
            steps=[]
            offset=[]
            cache={}
            for d in range(lo,hi+1):
                seed=states[d]
                x=seed
                raw=[]
                lengths=[]
                for skip in hs:
                    key=(x,skip)
                    if key not in cache:
                        used={skip}
                        row=bytearray()
                        for n in range(1,4097):
                            x=pm(x)
                            j=bisect.bisect_right(bounds,x)
                            if j not in used:
                                row.append(j)
                                used.add(j)
                                if len(used)==83-f:
                                    if f:
                                        v,=set(range(83))-used
                                        row.append(v)
                                    break
                        else:
                            raise TimeoutError('forward')
                        cache[key]=x,n,bytes(row)
                    x,n,order=cache[key]
                    lengths.append(n)
                    raw.append(order)
                assert x==states[gap] and sum(lengths)+gap==d
                u,perm=pop_shuffle(x,m,s)
                assert u==S and base.deal(S)[2][74:]==c0
                table=tuple(bytes(v-(v>skip) for v in row) for row,skip in zip(raw,hs))
                all_seeds.add(seed)
                all_rows.add(tuple(raw))
                all_ranked.add(table)
                all_input.add((table,perm))
                steps.append([orders.setdefault(table,len(orders)),lengths])
                offset.append(sum(83*states[j]//P!=seq[j] for j in range(gap,d)))
            hits.append(dict(id=i,range=[lo,hi],first=states[lo],last=states[hi],
                 changes=[min(offset),max(offset)],ranked=[sha(b''.join(t)) for t in orders],
                 shuffle=sha(perm),calls=steps))
            b.report()
        rec=dict(single=single,trials=trials,depths=depths,
            seeds=len(all_seeds),raw=len(all_rows),ranked=len(all_ranked),paired=len(all_input))
        print(rec,[(v['id'],v['range'],v['changes']) for v in hits],b.report(),flush=True)
        reports.append(dict(**rec,hits=hits))
    save('partition',dict(tests=reports,time=b.report()))


if __name__=='__main__':
    run()
