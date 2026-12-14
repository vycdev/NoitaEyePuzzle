"""Exact local two-fork projection. Counts are compatible paths, never key counts."""
from collections import Counter, defaultdict
from model import *
from independent import Reference, digits
import time


def local(tab,ys,m,at,gap,tail,counter,changes=False):
    n=1<<m
    def step(h,b):
        return n+(2*h+b)%n
    def dfs(j,a,b,zeros,ones,diff,edits):
        counter['nodes']+=1
        if counter['nodes']>CAP: raise OverflowError
        if j==gap+tail:
            assert a==b
            yield a-n,(diff+(edits<<gap) if changes else diff),zeros,ones
            return
        r=tab[a][ys[0][at+j]]
        s=tab[b][ys[1][at+j]]
        if j>=gap and r!=s: return
        for x,y in it.product((0,1),repeat=2):
            if r==s and x!=y:continue
            u,v=zeros,ones
            if x:v|=1<<r
            else:u|=1<<r
            if y:v|=1<<s
            else:u|=1<<s
            if u&v:continue
            yield from dfs(j+1,step(a,x),step(b,y),u,v,diff*2+(x^y) if j<gap else diff,
                           edits*2+(r!=s) if j<gap else edits)
    for h in range(n):
        for end,diff,u,v in dfs(0,n+h,n+h,0,0,0,0):
            yield h,end,diff,u,v


def explicit(ref,ws,at,gap,tail,counter,changes=False):
    # Enumerate whole event-bit strings in panel order, with shared tail bits.
    ys=[tuple(ref.y(w))[at:at+gap+tail] for w in ws]
    m=ref.m
    ranks = {(y,h):ref.rank(y,h) for y in set(ys[0]+ys[1])
             for h in it.product((0,1),repeat=m)}
    def pack(h):
        value=0
        for b in h:value=value+value+b
        return value
    for p in it.product((0,1),repeat=m+gap+gap+tail):
        counter['nodes']+=1
        if counter['nodes']>CAP:raise OverflowError
        h,x,y,t=p[:m],p[m:m+gap],p[m+gap:m+2*gap],p[-tail:]
        constraints={}
        first=[]
        unequal=[]
        legal=True
        for i,bits in enumerate((h+x+t,h+y+t)):
            for k,slot in enumerate(ys[i]):
                r=ranks[slot,bits[k:k+m]]
                if i==0:first.append(r)
                elif k<gap:unequal.append(int(r!=first[k]))
                elif r!=first[k]:
                    legal=False
                    break
                if constraints.setdefault(r,bits[k+m])!=bits[k+m]:
                    legal=False
                    break
            if not legal:break
        if legal:
            masks=[sum(1<<r for r in constraints if constraints[r]==v) for v in (0,1)]
            yield pack(h),pack(t[-m:]),(pack(x)^pack(y))+((pack(unequal)<<gap) if changes else 0),*masks


def count_join(a,b,counter,reverse=False):
    # Match the common middle history, then exclude all assignments with any bit conflict.
    bins=defaultdict(list)
    for start,end,d,z,o in (a if reverse else b):
        bins[end if reverse else start].append((d,z,o))
    index={}
    for h,block in bins.items():
        by_d=defaultdict(int)
        by_bit=defaultdict(int)
        for k,(d,z,o) in enumerate(block):
            by_d[d]|=1<<k
            for v,mask in enumerate((z,o)):
                while mask:
                    bit=mask&-mask
                    by_bit[v,bit]|=1<<k
                    mask-=bit
        index[h]=by_d,by_bit
    scores=Counter()
    for start,end,d,z,o in (b if reverse else a):
        counter['joins']+=1
        if sum(counter.values())>CAP:raise OverflowError
        h=start if reverse else end
        if h not in index:continue
        by_d,by_bit=index[h]
        excluded=0
        for v,mask in enumerate((o,z)):
            while mask:
                bit=mask&-mask
                excluded|=by_bit.get((v,bit),0)
                mask-=bit
        for e,flags in by_d.items():
            n=bin(flags&~excluded).count('1')
            if n:scores[(e,d) if reverse else (d,e)]+=n
    return scores


def test(c,ws,first=25,gap=4,length=4,toy=False,changes=False):
    events = [slots(c,w) for w in ws]
    ref=Reference(c,toy)
    left,right=Counter(),Counter()
    blocks=[]
    for at,tail in ((first-c.start,length),(first+gap+length-c.start,c.width)):
        a=list(local(tables(c),events,c.width,at,gap,tail,left,changes))
        b=list(explicit(ref,ws,at,gap,tail,right,changes))
        assert sorted(a)==sorted(b)
        blocks.append(a)
    out=count_join(*blocks,left)
    assert out==count_join(*blocks,right,reverse=True)
    return dict(blocks=list(map(len,blocks)),forward=left,backward=right,
                masks=[[i,j,n] for (i,j),n in sorted(out.items())])


def tiny(changes=False):
    counts=Counter()
    for p,q in it.product(it.permutations(range(3)),repeat=2):
        for m in (1,2):
            c=Cell('tiny','g',1,m,bytes(range(4)),(bytes(p),bytes(q)))
            # Equal, differing, and unequal stable slots on first returns.
            for pair in ((bytes([0,1,3,2,0,1,2]),bytes([0,2,3,2,3,1,2])),
                         (bytes([0,1,2,3,1,2,0]),bytes([0,2,1,3,0,2,0]))):
                blocks=test(c,pair,1,1,2,True,changes)
                direct=Counter()
                for h in it.product((0,1),repeat=m):
                    for z in it.product((0,1),repeat=3):
                        touched=set()
                        hist=[h,h]
                        mark=[]
                        ok=True
                        for j in range(1,5+m):
                            ranks=[physical(c,w[j-1],s).index(w[j]) for w,s in zip(pair,hist)]
                            touched.update(ranks)
                            if j in (1,4):
                                value=z[ranks[0]]^z[ranks[1]]
                                mark.append(value+2*int(changes and ranks[0]!=ranks[1]))
                            elif ranks[0]!=ranks[1]:
                                ok=False;break
                            hist=[(*s,z[r])[-m:] for s,r in zip(hist,ranks)]
                        if ok:direct[tuple(mark)]+=1<<(len(touched))
                assert direct=={(i,j):8*n for i,j,n in blocks['masks']}
                counts[bool(direct)]+=1
    return counts


def main():
    start=time.perf_counter()
    ct=tiny()
    ws=digits()[:2]
    assert ws==wires()[:2]
    records={}
    for c in cells():
        r=test(c,ws)
        records[c.name]=r
        x=r['masks']
        print(c.name,r['blocks'],len(x),sum(n for _,_,n in x),
              sorted(set(i for i,_,_ in x)),sorted(set(j for _,j,_ in x)),flush=True)
    save('local.json',dict(tiny=ct,records=records,seconds=time.perf_counter()-start))


if __name__=='__main__':main()
