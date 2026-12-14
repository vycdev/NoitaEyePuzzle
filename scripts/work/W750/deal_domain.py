"""Follow-up 6. Deal-compatible samplers and terminal-return certificates."""
from fractions import Fraction as F
import math
from model import S, M, P, Budget, base, save, pm, MENU
from geometry import leaves, values
from symmetric import dates


class Nodes(Budget):
    def __init__(self):
        super().__init__()
        self.nodes=0

    def check(self,extra=0):
        self.nodes+=extra
        if self.nodes>2_000_000:
            raise TimeoutError('node cap')
        self.report()


def domain(state):
    x=state
    poly=[(F(0),F(0)),(F(1),F(0)),(F(0),F(1))]
    c0=base.check_deal()['c0']
    pool=list(range(83))
    for k,j in zip(range(82,73,-1),reversed(c0)):
        x=pm(x)
        pos=pool.index(j)
        pool[pos]=pool[-1]
        pool.pop()
        q,r=divmod(k*x,P)
        assert pos in (q,q+1)
        poly=base.clip(poly,(x,P,P-r),pos==q+1)
    return poly


def convert(poly):
    ans=[]
    for a,b in poly:
        d=math.lcm(a.denominator,b.denominator)
        ans.append((int(d*a),int(d*b),d))
    return ans


def indices(a,b):
    return [int((k+a)*x/P+b) for k,x in zip(range(82,73,-1),base.deal(S)[0])]


def control(poly):
    need=base.deal(S)[1][:9]
    assert indices(0,F(1,2))==need
    assert indices(F(1),F(0))!=need
    bound=F(19429925,260917877)
    for a in (bound/2,bound,2*bound):
        assert (indices(a,(1-a)/2)==need)==(a<bound)
    assert indices(*base.center(poly))==need
    assert base.area(poly)>0


def traverse():
    b=Nodes()
    poly=domain(S)
    control(poly)
    states,idx,*_=base.deal(S)
    def load(_):
        return dict(post_advance_and_index=list(zip(states,idx)))
    sweep,=base.helpers('scripts/work/W681/rounding.py',('sweep',),
                        P=P,A=M,S=S,F=F,load=load,budget=b.check)
    memo={}
    def one(end,n):
        if (end,n) in memo:
            return memo[end,n]
        opts=set()
        found=set()
        peak=high=0
        for word,child in leaves(end,n,b,convert(poly)):
            found.add(word)
            seq=values(end,n,word)
            assert seq[-1]==seq[0] and seq[0] not in seq[1:-1]
            peak=max(peak,len(set(seq)))
            high=max(high,len(seq)-1)
            pair=dates(seq,n,82)
            if pair:
                opts.update(range(pair[0],pair[1]+1))
        paths,probes=sweep(end,n,high)
        assert found==paths
        # Independently locate the 80th non-terminal from last occurrence positions.
        expected=set()
        for code in paths:
            m=code.bit_length()-2
            rank={}
            for d in range(m-1,0,-1):
                y=end*pow(M,-d,P)%P
                rank[(n-1)*y//P+((code>>d)&1)]=d
            if len(rank)>=80:
                expected.update(range(1+sorted(rank.values())[79],m+1))
        assert opts==expected
        row=dict(paths=len(paths),sweep=probes,peak=peak,span=high,starts=base.ranges(opts))
        memo[end,n]=opts,row
        return opts,row
    plants=[]
    for n in (82,83):
        for i,point in enumerate([(F(0),F(1,2)),base.center(poly)]):
            seed=750+100*n+i
            x,d,row=base.forward(seed,n,point,i,None if n==82 else i)
            valid,rec=one(x,n)
            assert d in valid
            plants.append([n,seed,d,x,rec])
    report=[]
    for g in sorted({m-1+s for *_,m,s in MENU}):
        for n in (82,83):
            layer={g}
            track=[]
            # First try an even larger class allowing the pair to change
            # each row provided it could still deal all nine.
            for depth in (1,2):
                new=set()
                for e in sorted(layer):
                    state=S*pow(M,-e,P)%P
                    lengths,row=one(state,n)
                    new.update(e+d for d in lengths)
                    track.append([depth,e,row])
                layer=new
                if not layer or len(layer)>200:
                    break
            print(g,n,track[0],len(layer),b.nodes,b.report(),flush=True)
            report.append(dict(gap=g,n=n,layers=track,remain=base.ranges(layer)))
    save('deal_domain',dict(poly=[[str(a),str(c)] for a,c in poly],
        area=str(2*base.area(poly)),plants=plants,tests=report,nodes=b.nodes,time=b.report()))


if __name__=='__main__':
    traverse()
