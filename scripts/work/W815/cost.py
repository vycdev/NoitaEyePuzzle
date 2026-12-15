"""Fresh matched test of the exchange cost contrast. Exposed eye thresholds."""
from collections import Counter
import math
from ctypes import c_int
from limits import lib,at
from data815 import ARMS,CELLS,select,packet,physical,model
from search import cap,extract,verify
from run import save, Timer, offset

N=4999


def decision(ct,anchors,loc,alt):
    cheap=any(at(ct,v,35,1,alt) for v in anchors)
    full={v for v in anchors if at(ct,v,35,2,alt)}
    assert not cheap or full
    hard=bool(full) and not cheap
    longer=hard and any(at(ct,v,39,2,alt) for v in full)
    same=any(offset(v)==offset(loc) for v in full)
    return dict(n=1,selected=bool(anchors),cheap=cheap,full=bool(full),hard=hard,longer=longer,
                same=same,hard_same=hard and same)


def one(text,loc,cuts,k,arm,i):
    ct=model.encode(text,k)
    anchors=select(ct)[0]
    info=decision(ct,anchors,loc,1)
    plant=arm in ('long','long39')
    audit=i<12 or (plant and info['hard'])
    if audit:
        assert physical(text,k)==ct
        assert info==decision(ct,anchors,loc,0)
    if plant:
        n=35 if arm=='long' else 39
        rows=extract(ct,loc,n)
        args=b''.join(rows),n
        assert lib.marked(*args,2,(c_int*4)(*cuts))==5
        info['truth_cheap']=lib.marked(*args,1,(c_int*4)(*cuts))==5
        info['place_cheap']=lib.check(*args,1,1,(c_int*4)())==1
        assert not info['truth_cheap'] or info['place_cheap']
        if audit:
            verify(rows,cuts)
    info['audit']=audit
    return info


def counter(cell,i):
    tx,loc,cuts,k,_=packet(*cell,i,'W815_cost')
    if i%2:
        tx['short']=[r[:] for r in tx['absent']]
        p,c=loc[0]
        template=tx['absent'][p][c+3:c+31]
        for q,a in loc:
            tx['short'][q][a+3:a+31]=template
    info={x:one(tx[x],loc,cuts,k,x,i) for x in ARMS}
    tx,loc,cuts,k,_=packet(*cell,i,'W815_cost39',39)
    info['long39']=one(tx['long'],loc,cuts,k,'long39',i)
    return info


def contrast(m):
    # Exact integer numerator over 2**(x+y), including both tails.
    x,y=m['short_only'],m['long_only']
    n=x+y
    v=min(2**n,2*sum(math.comb(n,j) for j in range(min(x,y)+1)))
    return dict(short_only=x,long_only=y,n=n,numerator=str(v),denominator_power=n,
                log10_adjusted=round(min(0,math.log10(4*v)-n*math.log10(2)),6))


def run():
    t=Timer()
    stats={l+str(a):{k:Counter() for k in (*ARMS,'long39','paired')} for l,a in CELLS}
    for i in range(N):
        for cell in CELLS:
            label=cell[0]+str(cell[1])
            info=counter(cell,i)
            data=stats[label]
            for arm,v in info.items():
                data[arm].update(v)
            a,b=info['short']['hard'],info['long']['hard']
            data['paired'].update(dict(short_only=a and not b,long_only=b and not a,both=a and b))
            data['paired']['short_offset_'+str(3+i%2)]+=a
        if (i+1)%200==0 or i in (0,49,N-1):
            save('cost',dict(cells=stats,done=i+1,
                             tests={k:contrast(v['paired']) for k,v in stats.items()} if i+1==N else {},
                             timing=t.end()))
            print(i+1,t.end(),flush=True)
            if t.end()['cpu']>1700:
                break


if __name__=='__main__':
    cap()
    run()
