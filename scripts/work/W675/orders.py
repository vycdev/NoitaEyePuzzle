"""Re-pair the fixed readers and actions with known order lists."""
import screen as s
import replay as r
from timing import FREQ,generate

def orders(audit):
    for (sched,book,kind),read,qs in (r.banks() if audit else s.primary()):
        if kind in ('mod3','thirds','Q_green','Q_blue','nearAll','nearHalf'):
            tag=sched+'_'+str(len(book))+'_'+('first' if book[0]==' ' else 'last')+'_'+kind
            yield row(tag,read,qs,audit)
    from timing import DIR
    with (DIR/('legal'+str(int(audit))+'.in')).open() as f:
        for i in range(10):
            next(f)
        for meta in f:
            tag,mode,n,nr=meta.split()
            assert mode=='0' and nr=='1'
            qs=[bytes(map(int,next(f).split())) for _ in range(int(n))]
            read=bytes(map(int,next(f).split()))
            if tag.split('_')[-1].startswith(('class','swap','cycle','cut')):
                yield row(tag,read,qs,audit)

def row(tag,read,qs,audit):
    n=len(read)
    alpha=s.LETTERS+('ÅÄÖ' if n==30 else '')+' '
    freq=FREQ[n==30]
    if not audit:
        perms=[s.I[:n],sorted(range(n),key=lambda j:read[j]),
               [j for j in s.D if j<n],[j for j in s.fy(s.H)[0] if j<n],
               s.fy(s.H,s.I[:n])[0]]
        for x,y in [(alpha,freq+' '),(freq+' ',alpha),(alpha,' '+freq)]:
            perms.append([y.index(c) for c in x])
    else:
        perms=[list(range(n)),[read.index(x) for x in sorted(read)]]
        for q in (r.D,r.shuffled(r.T)):
            perms.append(sorted(range(n),key=q.index))
        perms.append(r.shuffled(r.T,r.X[:n]))
        ranks=[alpha.index(x) for x in freq+' ']
        perms.extend([s.inverse(ranks),ranks,s.inverse([n-1]+ranks[:-1])])
    assert len(perms)==8 and all(sorted(p)==list(range(n)) for p in perms)
    return tag,0,qs,[read]+perms

if __name__=='__main__':
    generate('orders',orders)
