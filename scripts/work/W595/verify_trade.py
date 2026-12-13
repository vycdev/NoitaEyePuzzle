"""Validate the three steps of the pool/cell tradeoff, without a numerical solver."""
from verify import *

def run():
    t=time.monotonic()
    b=physical_bodies()
    data=load('pareto')['data']
    out=[]
    for q,obj in [(4,17),(5,16),(6,15)]:
        cert=data[str(q)]
        assert cert['tax']>=0
        y=np.array([0,*cert['weights']],dtype=np.int64)
        price=cert['scale']
        assert price>0
        cap=-10**15
        raw=np.memmap(BULK/'ranks2',dtype='<u8',mode='r')
        for i in range(0,len(raw),100000):
            c=raw[i:i+100000]
            mask=c>>54
            usage=sum((mask>>j)&1 for j in range(9)).astype(np.int64)
            score=sum(y[(c>>j)&127] for j in range(0,35,7))
            cap=max(cap,int((score-usage*price-(usage>0)*cert['tax']).max()))
        assert cap==cert['capacity']
        total=int(y.sum())-q*cert['tax']-27*cap
        assert total==cert['numerator'] and total>(obj-1)*price
        item=load(f'trade_{q}_{obj}_595')
        assert len(item['cover'])==27
        check_padding(b,item['cover'],item['padded'])
        cuts=native_cuts(b,item['cover'])
        assert all(all(row) for row in cuts)
        need=[[i for i,c in enumerate(row) if 0 not in c] for row in cuts]
        assert need==item['cuts'] and sum(map(bool,need))==q and sum(map(len,need))==obj
        out.append(dict(q=q,cost=obj,numerator=total,scale=price,max=cap,tax=cert['tax']))
    item=load('residual_cells15')
    check_padding(b,item['cover'],item['padded'])
    assert sum(0 not in c for row in native_cuts(b,item['cover']) for c in row)==15
    print(out)
    save('trade_audit',dict(certificates=out,seconds=time.monotonic()-t))

if __name__=='__main__':run()
