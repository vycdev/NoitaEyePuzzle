"""Reassemble an internally placed check as the low-degree end."""
from columns import ix,fast
from run import read,OUT,register_value,rng,json,time,legal
from checks import register
from subsets import witness
from itertools import product


def assemble(data,key):
    cut,w,t,right,back,flip=key
    result=[]
    for i in ix:
        v=data[i][cut:]
        j=len(v)-t-w if right else t
        payload=v[:j]+v[j+w:]
        field=v[j:j+w]
        result.append((payload[::-1] if back else payload)+(field[::-1] if flip else field))
    return result


def control(data):
    # Check inverse wiring without relying on assemble. Choose g=x^w-2^w.
    R=rng('placement',0)
    broken=0
    for i,(right,back,flip,where) in enumerate(product(range(2),range(2),range(2),range(3))):
        cut=R.randrange(25)
        w=R.randrange(1,40)
        t=[0,98-cut-w,R.randrange(1,98-cut-w)][where]
        key=cut,w,t,right,back,flip
        records=assemble(data,key)
        assert fast(records,0)==fast(records,1)==witness(records)[0]
        g=((-pow(2,w,83))%83,)+(0,)*(w-1)+(1,)
        s=(5,)
        r=(16,)+(0,)*(w-1)
        packed=[]
        original=[]
        for full in data:
            n=len(full)-cut
            positions=list(range(n))
            if right:positions.reverse()
            checks=sorted(positions[t:t+w],reverse=bool(flip))
            sources=sorted(set(positions)-set(checks),reverse=bool(back))
            for _ in range(10000):
                plain=bytes(R.randrange(83) for _ in sources)
                residual=register(plain+bytes(w),g,s,83)+(0,)*w
                tail=bytes((a-b)%83 for a,b in zip(r,residual))[::-1]
                row=plain+tail
                wire=list(full[:cut])+[0]*n
                for pos,y in zip(sources+checks,row):wire[cut+pos]=y
                if legal(wire) and wire[0]==66:break
            else:raise AssertionError
            packed.append(bytes(wire))
            original.append(row)
        rows=assemble(packed,key)
        assert rows==[original[j] for j in ix]
        assert all(register(t,g,s,83)==(16,) and register_value(t,5)==16 for t in rows)
        assert fast(rows,0)==fast(rows,1)==3
        wire=bytearray(packed[-1])
        for delta in [1,2,3]:
            wire[cut+checks[-1]]=(packed[-1][cut+checks[-1]]+delta)%83
            if legal(wire):break
        packed[-1]=bytes(wire)
        rows=assemble(packed,key)
        assert register(rows[ix.index(8)],g,s,83)!=(16,)
        v=fast(rows,0)
        assert v==fast(rows,1)
        if v:assert witness(rows)[0]==v
        broken+=not v
    return dict(plants=24,changed_no_factor=broken,spot_checks=24)


def main():
    start=time.perf_counter()
    data=[bytes(t) for t in read()[0]]
    out=control(data)
    print(out,flush=True)
    total=0
    hits=[]
    for cut in range(25):
        n=98-cut
        for w in range(1,n):
            for t,right,back,flip in product(range(n-w+1),range(2),range(2),range(2)):
                key=cut,w,t,right,back,flip
                rows=assemble(data,key)
                result=fast(rows,0)
                assert result==fast(rows,1)
                total+=1
                if result:
                    v,example=witness(rows)
                    assert v==result
                    hits.append((key,v,example))
        if cut%4==0:print(cut,total,len(hits),time.perf_counter()-start,flush=True)
    assert total==8*sum(n*(n+1)//2-1 for n in range(74,99))
    out.update(total=total,hits=hits,seconds=time.perf_counter()-start)
    (OUT/'placement.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':main()
