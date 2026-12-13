from common import *
from math import comb
from words import spread

def run(alt):
    start=time.monotonic()
    b=csv_bodies() if alt else physical_bodies()
    raw=''.join(' '.join(map(str,[len(w),*w]))+'\n' for w in b)
    cmd=[BULK/'obstructions',BULK/'arm0',BULK/'arm1']+(['alt'] if alt else [])
    lines=subprocess.check_output(cmd,input=raw.encode()).splitlines()
    out=[]
    for line in lines:
        n,*v=map(int,line.split())
        assert sum(v[:8])==comb(83,n)
        z,f,s=v[7],v[6]+v[7],v[4]+v[6]+v[7]
        assert z==read_json(OUT/'arm0.json')['sizes'][str(n)]
        assert f==read_json(OUT/'arm1.json')['sizes'][str(n)]
        item=dict(k=n,zero=z,free=f,spread=s,minimal=[])
        for arm in range(3):
            for h in range(2):
                count,c=v[8+arm*4+h*2:10+arm*4+h*2]
                if not count:continue
                row=sorted(labels(c))
                def valid(w,r):
                    if arm<2:return bool(pads(w,r,arm))
                    return spread([r.index(x) for x in w if x in r],len(r)) is not None
                assert all(valid(w,row[:i]+row[i+1:]) for i in range(n) for w in b)
                failed=[i for i,w in enumerate(b) if not valid(w,row)]
                assert failed
                assert all(spread([row.index(x) for x in w if x in row],n) is not None for w in b)==bool(h)
                item['minimal'].append(dict(arm=arm,spread=h,count=count,row=row,failed=failed,
                                            projection=[x for x in b[failed[0]] if x in row]))
        print(item,flush=True)
        out.append(item)
    return out,time.monotonic()-start

if __name__=='__main__':
    a,t=run(False)
    b,r=run(True)
    assert a==b
    save('obstructions',dict(rows=a,seconds=t+r))
