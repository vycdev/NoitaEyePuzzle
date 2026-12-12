"""Simultaneous threshold witnesses using explicit per-packet penalties."""
from witness import N,packed,read,t,OUT,perf_counter,Random,killed,combinations,direct
from heapq import nsmallest
import sys


def solve(which):
    start=perf_counter()
    d=t.load(OUT/(which+'.json'))
    data=[]
    for r in d['records']:
        _,src,rows=read(r['index'])
        bits=packed(src,rows)
        data.append((src,rows,{ij:bits[ij] for ij in combinations(N,2)}))
    m=[x[2] for x in data]
    sizes=[len(x[1]) for x in data]
    total=sum(sizes)
    edges={ij:[a[ij] for a in m] for ij in combinations(N,2)}
    def penalty(y):
        return max(0,9*total-10*sum(y))/total+sum(sorted(
            max(0,9*n-10*v)/n for n,v in zip(sizes,y))[:9])
    def improve(s):
        for _ in range(25):
            counts=[killed(a,s).bit_count() for a in m]
            value=penalty(counts)
            if value==0:
                break
            move=None
            outside=sorted(set(N)-set(s))
            base=[[killed(a,s[:i]+s[i+1:]) for a in m] for i in range(len(s))]
            for x in outside:
                # A packet receives no more than the entire augmented set.
                neigh=[edges[min(x,j),max(x,j)] for j in s]
                before=[[0]*12]
                for a in neigh:
                    before.append([u|v for u,v in zip(before[-1],a)])
                after=[0]*12
                for i in reversed(range(len(s))):
                    score=penalty([(a|b|c).bit_count() for a,b,c in zip(base[i],before[i],after)])
                    if score<value:
                        value=score
                        move=i,x
                    after=[u|v for u,v in zip(after,neigh[i])]
                    if value==0:
                        break
                if value==0:
                    break
            if move is None:
                break
            s[move[0]]=move[1]
        return sorted(s),penalty([killed(a,s).bit_count() for a in m])
    rng=Random(4979 if which=='train' else 4980)
    old=t.load(OUT/('witness_'+which+'.json'))['trace']
    records=[]
    for n in range(13,19):
        loss=100.
        for j in range(64):
            s,v=improve(old[n-12]['best']['cells'].copy() if j==0 else rng.sample(N,n))
            if v<loss:
                loss=v
                best=s
            if loss==0:
                break
        order=best+[x for x in N if x not in best]
        vals=[direct(src,rows,order)[n] for src,rows,_ in data]
        assert penalty(vals)==loss
        record=dict(n=n,cells=best,values=vals,hits=sum(vals),loss=loss,starts=j+1,
                    good=sum(10*v>=9*sizes[i] for i,v in enumerate(vals)))
        print(which,record,flush=True)
        records.append(record)
        t.save(OUT/('joint_'+which+'.json'),dict(records=records,seconds=perf_counter()-start))
        if loss==0:
            break


if __name__=='__main__':
    solve(sys.argv[1])
