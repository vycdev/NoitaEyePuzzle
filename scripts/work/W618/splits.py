from test import *
from collections import Counter

def main():
    raw=[list(map(int,x.split())) for x in (B/'split.out').read_text().splitlines()]
    assert len(raw)==900
    census=Counter()
    records={}
    with (B/'splitcheck.out').open() as f,(B/'refine.out').open() as a,(B/'verify.out').open() as b:
        for original,left,right in itertools.zip_longest(f,a,b):
            assert left==right
            r,p,s=map(int,original.split())
            u,v,t,k=map(int,left.split())
            assert (r,p,s)==(u,v,t)
            if p==-1:
                assert r==len(records)
                records[r]=True
                continue
            assert k in (0,1,2)
            census[r,p,k]+=1
        assert len(records)==100
    out=[]
    for l in range(2):
        for p in range(9):
            counts=[0]*6
            for r in range(50):
                row=raw[l*450+r*9+p]
                assert row[:3]==[l,r+1,p]
                stages=[census[l*50+r,p,k] for k in range(3)]
                assert sum(stages)==row[6]
                counts=[a+b for a,b in zip(counts,row[3:6]+stages)]
            out.append(dict(lang=['EN','FI'][l],panel=base.names[p],counts=counts))
            print(l,p,counts)
    print([sum(d['counts'][j] for d in out) for j in range(6)])
    (O/'splits.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
