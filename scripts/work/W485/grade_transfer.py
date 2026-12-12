from transfer import *
from math import comb
from fractions import Fraction

def expected(b,n,k):
    assert 0<=b<=n and 0<=k<=n
    # Mean by the complete hypergeometric distribution, checked against inclusion probability.
    a=Fraction(sum(j*comb(b,j)*comb(n-b,k-j) for j in range(max(0,k-n+b),min(k,b)+1)),comb(n,k))
    assert a==Fraction(b*k,n)
    return a

def grade(rec,books):
    master,t,kept,pairs=rec
    idx=master-BASE-70000
    base,_=s.tree_source(books[idx%4],s.derive(master,'source'),'P')
    text=s.graph_copy(base,s.FULL)
    bad={(i,x,j,y) for i,x,j,y in kept if text[i][x]!=text[j][y]}
    exact=defaultdict(list)
    bands=defaultdict(list)
    flags=Counter()
    sides=[[0]*3 for _ in range(2)]
    both=0
    for row in pairs:
        a,b,h,sign=tuple(row[:4]),tuple(row[4:8]),row[8],row[9]
        assert a<b and h<4
        for direction,e in enumerate((a,b)):
            key=(e[0],e[2],h,direction)
            exact[key].append(int(e in bad))
            bands[h].append(int(e in bad))
            if sign==2*direction-1:
                flags[key]+=1
                sides[direction][0]+=1
                sides[direction][1]+=int(e in bad)
                sides[direction][2]+=int((a if direction else b) in bad)
                both+=int(a in bad and b in bad)
    q=sum(flags.values())
    match=sum(expected(sum(v),len(v),flags[k]) for k,v in exact.items())
    shallow=0
    remain=q
    for h,v in sorted(bands.items()):
        n=min(len(v),remain)
        shallow+=expected(sum(v),len(v),n)
        remain-=n
    assert remain==0
    w,same=[sum(x[k] for x in sides) for k in (1,2)]
    return [idx,len(kept),len(bad),len(pairs),q,w,same,both,float(match),float(shallow),*sum(sides,[])]

def totals(rows):
    x=[sum(v) for v in zip(*rows)]
    _,_,b,_,n,w,s,both,m,d=x[:10]
    return [w/n,w/b,(w-both)/(w+s-2*both),(w-s)/n,(w-m)/n,(w-d)/n]

def summary(data,lang):
    groups=[data[::2],data[1::2]]
    assert all(len(set(r[0]%4 for r in g))==1 for g in groups)
    r=rng('transfer/'+lang,'boot')
    samples=[totals(r.choices(groups[0],k=len(groups[0]))+r.choices(groups[1],k=len(groups[1])))
             for _ in range(1999)]
    limits=[[v[49],v[1949]] for v in map(sorted,zip(*samples))]
    delta=[row[5]-row[6] for row in data if row[5]!=row[6]]
    target=sum(delta)
    r=rng('transfer/'+lang,'flip')
    p=(1+sum(sum(x if r.getrandbits(1) else -x for x in delta)>=target for _ in range(9999)))/10000
    return dict(n=len(data),discordant=sum(row[5]+row[6]>2*row[7] for row in data),
                sums=[sum(v) for v in list(zip(*data))[1:]],metrics=totals(data),intervals=limits,
                segments=[dict(sums=[sum(v) for v in list(zip(*g))[1:]],metrics=totals(g)) for g in groups],p=p)

def main():
    start=time.monotonic()
    books=segments()
    paths=[WORK/f'transfer{h}.json' for h in range(2)]
    for h,p in enumerate(paths):
        assert sha256(p.read_bytes()).hexdigest()==read(OUT/f'transfer_seal{h}.json')['rank']['sha256']
    rows=[grade(rec,books) for path in paths for rec in read(path)]
    assert [r[0] for r in rows]==list(range(2400))
    sums={lang:summary(rows[i::2],lang) for i,lang in enumerate(['EN','FI'])}
    v=min(1,2*min(x['p'] for x in sums.values()))
    for t in sums.values(): t['holm']=max(v,t['p'])
    save(OUT/'transfer.json',dict(summary=sums,rows=rows,seconds=time.monotonic()-start))
    print(sums)
if __name__=='__main__': main()
