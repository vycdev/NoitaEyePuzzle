"""A uniform unary identity penalty, using unchanged exhaustive legal rounding."""
from ip1319_common import *
def round_cap(soft,warm,k,seconds=90):
    assert 1<=k<=27
    beg=time.monotonic();calls=[];n,a=map(int,Path(soft).read_text().split()[:2])
    def once(penalty):
        env=os.environ.copy();env['IP1319_IDENTITY_PENALTY']=str(penalty)
        run_child([str(G/'search'),'--round',str(soft),str(warm)],max(.1,seconds-(time.monotonic()-beg)),'round_prior',env=env)
        key=warmkey(warm,n,a);assert legal(key,n,a)
        count=identities(key);calls.append(dict(penalty=penalty,identities=count));return count
    count=once(0.)
    if count>k:
        lo=0.;hi=1.
        while once(hi)>k:
            lo=hi;hi*=2;assert hi<=1048576
        # Fixed 12 bisections choose the least uniform penalty to this precision.
        # This changes only the move prior, never the candidate set or rounding.
        for _ in range(12):
            mid=(lo+hi)/2
            if once(mid)>k:lo=mid
            else:hi=mid
        count=once(hi)
    else:hi=0.
    assert count<=k
    return dict(k=k,penalty=hi,identities=count,calls=calls,seconds=time.monotonic()-beg)
