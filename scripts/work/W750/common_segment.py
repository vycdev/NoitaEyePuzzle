"""One symmetric rule across each complete program. Exact point and open-cell checks."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from model import P,M,S,Budget,base,save,MENU,LIMIT,shuffle,holds,sha,rewind
from bounds import Sliding


class More(Exception):
    pass


class Check(Sliding):
    def grow(self,*args):
        raise More

    def layer(self,bounds,f,h,n):
        if h is None and n==83:
            # 83 raw bins, wanting 81 or 82. The superclass takes
            # fixed w=82, so use w=83 and one more label forced.
            self.w=83
            f+=1
        else:
            self.w=82
        key = *bounds,0,f,h
        if key not in self.memo:
            self.memo[key]=self.slide(*key)
        return self.memo[key]


def words(n,size):
    # First implementation: update the short word at all rational crossings.
    seq = bytearray()
    change=defaultdict(list)
    xs=[]
    x=S
    for _ in range(size):
        xs.append(x)
        x=rewind(x)
    for i in range(size):
        y=S*pow(M,-i,P)%P
        q=((n-1)*y+P//2)//P
        seq.append(q)
        if q!=n*y//P:
            t=F(2*P*max(q,n*y//P)-P-2*(n-1)*y,2*y-P)
            change[t].append((i,n*y//P))
    # Second implementation: regenerate the projected labels at the probe.
    def check(a):
        u,d=a.numerator,a.denominator
        other=bytearray(((2*d*(n-1)+2*u)*x+(d-u)*P)//(2*d*P) for x in xs)
        assert other==seq
        audit=Check(S)
        audit.labels[n,0]=other
        return audit
    left=F(0)
    yield left,seq,check(left),True
    for right in sorted(change)+[F(1)]:
        a=(left+right)/2
        yield a,seq,check(a),False
        for i,v in change[right]:
            seq[i]=max(seq[i],v)
        yield right,seq,check(right),True
        for i,v in change[right]:
            seq[i]=v
        left=right


def cut(seq,t,f,h,cache):
    # Track the raw arrivals once per endpoint. Removing one bin moves
    # a cutoff back by one raw arrival exactly when that bin was counted.
    if t not in cache:
        first={}
        for i in range(t,min(len(seq),t+LIMIT)):
            first.setdefault(seq[i],i+1)
            if len(first)==83:
                break
        cache[t]=first,list(first.values())
    first,ds=cache[t]
    k=82-f
    if len(ds)>=k and h in first and first[h]<=ds[k-1]:
        k+=1
    if len(ds)<k:
        if len(seq)-t<LIMIT:
            raise More
        raise TimeoutError('4096')
    return ds[k-1]


def one(seq,t,f,h,cache,n,audit):
    low=cut(seq,t[0],f,h,cache)
    high=cut(seq,t[1]+1,f,h,cache)
    assert low<=high
    pair=None if low==high else (low,high-1)
    assert pair==audit.layer(t,f,h,n)
    return pair


def replay(a,n,g,end,m,s,policy,k,f,d):
    pt=(a,(1-a)/2)
    seed=S*pow(M,-d,P)%P
    x=seed
    orders=[]
    lengths=[]
    for h in holds(k,policy):
        x,l,seq=base.forward(x,n,pt,f,h)
        lengths.append(l)
        orders.append(bytes(seq))
    assert x==end and sum(lengths)+g==d
    u,perm=shuffle(x,m,s)
    assert u==S and base.deal(u)[2][74:]==base.check_deal()['c0']
    return [str(a),seed,lengths,sha(b''.join(orders)),sha(perm)]


def single(n,size,b,menu):
    starts=Counter()
    maxdepth=Counter()
    maxfree=Counter()
    checks=high=look=points=ties=0
    witnesses={}
    gaps=sorted({m-1+s for *_,m,s in menu.values()})
    for a,seq,audit,tie in words(n,size):
        points+=1
        ties+=tie
        cache={}
        for gap in gaps:
            pair=(gap,gap)
            depth=0
            for _ in range(38):
                v=[one(seq,pair,f,None,cache,n,audit) for f in (1,0)]
                v=[u for u in v if u]
                if not v:
                    break
                assert len(v)==1 or v[0][1]+1>=v[1][0]
                pair=(v[0][0],v[-1][1])
                depth+=1
            maxfree[gap]=max(maxfree[gap],depth)
        for i,(alphabet,k,h,_,f,m,s) in menu.items():
            gap=m-1+s
            t=(gap,gap)
            depth=0
            for hold in reversed(holds(k,h)):
                val=one(seq,t,f,hold,cache,n,audit)
                if val is None:
                    break
                depth+=1
                t=val
            maxdepth[i]=max(maxdepth[i],depth)
            if depth==k:
                starts[i]+=1
                if i not in witnesses:
                    end=S*pow(M,-gap,P)%P
                    witnesses[i]=replay(a,n,gap,end,m,s,h,k,f,t[0])
        checks+=len(audit.memo)
        look=max(look,audit.max_scan)
        high=max(high,max(cache))
        b.report()
    return dict(n=n,word=size,high=high,max_window=look,points=points,
                points_on_boundaries=ties,checks=checks,max_free=maxfree,
                by_cell=maxdepth,hit_probes=starts,examples=witnesses)


def run():
    b=Budget()
    alltests=[]
    for n in (82,83):
        menu={i:c for i,c in enumerate(MENU) if c[3] and n==82+(c[2]!='plain')}
        size=1024
        while True:
            try:
                ans=single(n,size,b,menu)
                break
            except More:
                print('extend',n,size,b.report(),flush=True)
                if size>=38*4096+83:
                    raise
                size=min(2*size,38*4096+83)
        print(n,size,ans['max_free'],Counter(ans['by_cell'].values()),b.report(),flush=True)
        alltests.append(ans)
    save('common_segment',dict(tests=alltests,time=b.report()))


if __name__=='__main__':
    run()
