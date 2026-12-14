"""Second Hall check for event capacities. Construct only upper bounds on demand."""
from collections import Counter
from functools import lru_cache
from common import C,OUT,BOOKS,book,time,write,json
from free_spaces import supported,expand
from counts import histograms

@lru_cache(maxsize=200000)
def deficiency(groups):
    # Dynamic program over the letters themselves. For each union store
    # the maximum demand over subsets having that union.
    need={0:0}
    for _,weight,mask in groups:
        for before,n in list(need.items()):
            union=before|mask
            x=n+weight
            if x>bin(union).count('1'): return bin(union).count('1')
            need[union]=max(need.get(union,0),x)
    return -1

def demand(counts,bits):
    return tuple(sorted((bin(v).count('1'),x,v) for x,v in zip(counts,bits) if x))

def survivors(rows,proj):
    @lru_cache(None)
    def fits(shape):
        if shape[0]>=len(proj): return False
        return deficiency(demand(shape,[proj[k] for k in shape]))<0
    kept={}
    for h,m in rows.items():
        shape=tuple(sorted(h,reverse=True))
        if fits(shape): kept[h]=m
    return kept

def validate(data,bounds,expected):
    a,b,u,v,t=(bounds[k] for k in ('a','b','u','v','support'))
    left=survivors(data,u[::b])
    right=survivors(data,v[:b])
    assert [sum(left.values()),sum(right.values())]==list(map(sum,expected['local']))
    cap=2000000
    count=0
    witnesses=Counter()
    if left and right:
        l,r=expand(left),expand(right)
        size=len(next(iter(left)))
        pairs=(C.c_uint64*cap)()
        limits=bytes(sum(t[k:k+b])-1 for k in range(0,a*b,b))
        count=supported(size,l,len(l)//size,r,len(r)//size,limits,a,cap,pairs)
        assert count<=cap
        for num in pairs[:count]:
            x,y=(num>>32)*size,(num&0xffffffff)*size
            h,g=l[x:x+size],r[y:y+size]
            ids=[p*b+q for p,q in zip(h,g)]
            assert all(t[i] for i in ids)
            for label,seq,bits in [('E1',h,u),('E4',g,v)]:
                d=deficiency(demand(seq,[bits[i] for i in ids]))
                if d>=0:
                    witnesses[label]+=1
                    break
            else:
                witnesses['possible']+=1
    assert (count,witnesses['possible'])==(expected['nonempty'],expected['passing'])
    return dict(pairs=count,first_failure=witnesses)

def main():
    start=time.monotonic()
    prior=json.loads((OUT/'event_bounds.json').read_text())
    orig=json.loads((OUT/'event_test.json').read_text())
    records={}
    for lang in BOOKS:
        text,_=book(lang)
        size=len(BOOKS[lang][1])+1
        for form in ('book','free'):
            if form=='book':
                all_counts=histograms(text,size)
                rows={h:m for h,m in all_counts.items() if max(h)<=7}
                del all_counts
            else:
                # Direct counts on nonspace windows, no rolling state.
                plain=text.replace(bytes([size-1]),b'')
                rows=Counter()
                for s in range(8):
                    length=64-s
                    for i in range(len(plain)-length+1):
                        raw=plain[i:i+length]
                        h=bytes([raw.count(c) for c in range(size-1)]+[s])
                        if max(h)<=7: rows[h]+=1
            for tag,bounds in prior['eye'].items():
                key=f'{lang}-{tag}-{form}'
                records[key]=validate(rows,bounds,orig['eye'][key])
                print(key,records[key],flush=True)
    write('event_verify.json',dict(eye=records,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
