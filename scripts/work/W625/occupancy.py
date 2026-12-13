"""Count feasible cardinalities, without associating frequency vectors to ranks."""
from collections import Counter
import itertools
import json
from math import comb
import time
from mass import frequency
from screen import OUT, physical


def grouped(vectors,limits,target):
    # Sparse multivariate coefficient extraction with multiplicity.
    dp={(0,0,0,0):1}
    remaining=len(vectors)
    for (a,b,c),copies in sorted(Counter(vectors).items(),key=lambda z:-sum(z[0])):
        remaining-=copies
        new=Counter()
        for (degree,x,y,z),count in dp.items():
            for j in range(max(0,target-degree-remaining),min(copies,target-degree)+1):
                i1,i2,i3=x+a*j,y+b*j,z+c*j
                if i1>limits[0] or i2>limits[1] or i3>limits[2]:
                    break
                new[degree+j,i1,i2,i3]+=count*comb(copies,j)
        dp=new
    return sum(dp.values())


def unpacked(vectors,limits,target):
    # Independent descending degree recurrence. Pack three costs in
    # non-overlapping bytes, with no carry on panels shorter than 256.
    tabs=[Counter() for _ in range(target+1)]
    tabs[0][0]=1
    for i,(a,b,c) in enumerate(sorted(vectors,key=sum)):
        for j in range(min(i+1,target),max(0,target-len(vectors)+i),-1):
            dest=tabs[j]
            for packed,count in tabs[j-1].items():
                v=packed+(a<<16)+(b<<8)+c
                if (v&255)<=limits[2] and ((v>>8)&255)<=limits[1] and (v>>16)<=limits[0]:
                    dest[v]+=count
    return sum(tabs[target].values())


def main():
    start=time.monotonic()
    report=[]
    eyes=physical()[0]
    prior=json.loads((OUT/'resolve.json').read_text())['mass']
    windows=json.loads((OUT/'mass.json').read_text())['windows']
    for arm,key,indices,weight,left,right in prior:
        if left>right:
            continue
        limits=[17*len(eyes[i])//97 if arm else
                max(v[str(len(eyes[i]))][2] for v in windows.values()) for i in indices]
        vectors=sorted(zip(*(frequency(list(eyes[i]),key) for i in indices)))
        for small in (vectors[:12],vectors[14:26],vectors[51:63]):
            for n in (1,5,8):
                cap=[sum(t)//2 for t in zip(*small)]
                expected=sum(all(sum(v)<=b for v,b in zip(zip(*g),cap))
                             for g in itertools.combinations(small,n))
                assert grouped(small,cap,n)==unpacked(small,cap,n)==expected
        count=grouped(vectors,limits,38)
        assert count==unpacked(vectors,limits,38)
        report.append([arm,key,indices,limits,count])
    assert len(report)==2
    result=dict(counts=report,seconds=time.monotonic()-start)
    print(result)
    (OUT/'occupancy.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
