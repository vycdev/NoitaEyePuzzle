"""Both rank and class differences, official projection unchanged."""
import time
from collections import Counter
from model import *
from independent import digits
from rejoin import tiny, test


def main():
    start=time.perf_counter()
    ct=tiny(True)
    records={}
    ws=digits()[:2]
    base=json.loads((OUT/'local.json').read_text())['records']
    for c in cells():
        r=test(c,ws,changes=True)
        xor=Counter()
        edits=Counter()
        for a,b,n in r['masks']:
            xor[a%16,b%16]+=n
            edits[a//16,b//16]+=n
            assert not ((a%16)&~(a//16) or (b%16)&~(b//16))
        assert base[c.name]['masks']==[[a,b,n] for (a,b),n in sorted(xor.items())]
        r['changes']=[[a,b,n] for (a,b),n in sorted(edits.items())]
        records[c.name]=r
        if c.start==1: print(c.name,r['changes'])
    save('changes.json',dict(records=records,tiny=ct,seconds=time.perf_counter()-start))


if __name__=='__main__':main()
