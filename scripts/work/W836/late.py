"""A delayed released fork can separate a mistaken split from a shared row."""
from itertools import combinations
from time import process_time
from common import IDS, ROUTES, L, base, old, prepare, rng, clock, check, fmt, cuts, invoke, save

A=30


def force(c,row):
    live=set(range(A))
    ranks=[]
    while len(live)>1 and len(ranks)<4:
        choices=[]
        for v in c.Q[row]:
            if c.D[row][v]<0:
                continue
            keep={b for b in live if c.D[b][v]>=0}
            choices.append((len(keep),v,keep))
        _,v,live=min(choices)
        ranks.append(v)
    return ranks if live=={row} else []


def prefix(c,k,pi,r):
    head=[base.C0[0],66,5][:c.frame]
    def label(prev,y):
        return [v for v in c.B if v!=prev][y]
    for _ in range(1000):
        seq=[]
        js=[]
        a=A
        for t in range(3):
            if t:
                a=(pi[js[-1]]+k*c.tape[t])%A
            j=r.randrange(A)
            prev=seq[-1] if seq else c.B[0] if c.frame==1 else 5
            seq.append(label(prev,c.Q[a][c.C[j]]))
            js.append(j)
        if len(set(seq))!=3:
            continue
        z=seq+[seq[1+(i-3)%2] for i in range(3,74)]+[seq[0]]
        w=head+z
        ys=L.trace(c,w)
        if c.D[(pi[js[-1]]+k*c.tape[3])%A][ys[3]]<0:
            continue
        if all(any(c.D[b][v]>=0 for b in range(A)) for v in ys[4:]):
            return ys,set(seq),seq[0]
    raise RuntimeError('prefix construction')


def build(c,k):
    r=rng('release',c.cid,k)
    pi=r.sample(range(A),A)
    y,seen,first=prefix(c,k,pi,r)
    deck=[v for v in c.B if v!=first]
    rk=[force(c,b) for b in range(A)]
    def following(x):
        return (pi[x]+k*c.tape[76])%A
    for x in r.sample(range(A),A):
        same=following(x)
        if not rk[same]:
            continue
        for s,t in combinations(r.sample(range(A),A),2):
            a,b=c.Q[s][c.C[x]],c.Q[t][c.C[x]]
            if a==b or deck[a] in seen or deck[b] in seen:
                continue
            for u in range(A):
                j,l=c.D[u][a],c.D[u][b]
                if min(j,l)<0:
                    continue
                left,right=following(j),following(l)
                if not rk[left] or not rk[right]:
                    continue
                assert left!=right
                def arm(v,row):
                    return [y+[v,z] for z in rk[row]]
                one,two=arm(a,same),arm(b,same)
                yield 'left',one,pi
                yield 'right',two,pi
                yield 'together',one+two,pi
                yield 'legal',arm(a,left)+arm(b,right),pi
                return
    raise RuntimeError('fork construction')


def main():
    start=clock()
    t0=process_time()
    prepare()
    batch=[]
    for cid in IDS:
        c=old.cell(cid)
        for k in (0,1):
            for name,ys,pi in build(c,k):
                w=[old.sd.enc_sd(c.B,y,c.frame,[base.C0[p],66,5][:c.frame]) for p,y in enumerate(ys)]
                assert [L.trace(c,v) for v in w]==ys
                assert old.eyes.split_check_table(c,ys)[0] and old.eyes.split_check_physical(c,w)[0]
                ks=[cuts(c,z,k) for z in w]
                assert all(row[4:76]==[A]*72 and row[76]==k*c.tape[76] for row in ks)
                assert all(z[c.frame+74]==z[c.frame] and z[c.frame] not in z[c.frame+1:c.frame+74] for z in w)
                yes=name!='together'
                if yes:
                    check(c,w,ys,ks,[A]+pi)
                tag=f'p{cid}_{k}_{name}'
                batch.append(((fmt(tag,c,ys,ks),.05,-1),c,w,ys,ks,yes))
    result=dict(start=start,total=len(batch))
    for route in ROUTES:
        records=[]
        for (rec,wit),(_,c,w,ys,ks,yes) in zip(invoke(route,[z[0] for z in batch]),batch):
            assert rec['status']==('YES' if yes else 'NO'),rec
            if wit:
                check(c,w,ys,ks,wit)
            records.append(rec)
        cpu=sum(v['sec'] for v in records)
        assert len(records)==96 and cpu<=5
        print(route,cpu,max(r['branches'] for r in records))
        result[route]=records
    result.update(end=clock(),python=process_time()-t0)
    save('late',result)


if __name__=='__main__':
    main()
