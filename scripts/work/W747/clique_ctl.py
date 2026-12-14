from clique import *

def tiny():
    rng=Random(747)
    stats=Counter()
    for i in range(60):
        m=i%3+2
        n=8 if m!=3 else 9
        length=1+i//3%4
        rows=[[rng.randrange(n) for _ in range(length)] for _ in range(i%4+1)]
        opt=0
        # Directly enumerate complete tapes, then pack disjoint groups
        # that physically produce their observed members on that tape.
        for tape in itertools.product(range(m),repeat=length):
            sizes={0}
            for u in itertools.combinations(range(n),m):
                if any(brute(rows,p,tape) for p in itertools.permutations(u)):
                    bits0=mask(u)
                    sizes.update({v|bits0 for v in sizes if v&bits0==0})
            opt=max(opt,max(map(bits,sizes))//m)
        rec=invoke(task(n,rows,m),1)
        assert rec[0]=='OK' and int(rec[4])==max(1,opt)
        stats['cases']+=1
        stats['tapes']+=m**length
        stats['opt'+str(opt)]+=1
    return stats

if __name__=='__main__':
    t=time.monotonic()
    out=tiny()
    out['seconds']=time.monotonic()-t
    save('clique_ctl',out)
    print(out)
