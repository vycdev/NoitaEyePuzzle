"""Recompute all 398 threshold booleans. Reverse search and Hall subsets."""
from time import monotonic
from subprocess import Popen,PIPE
import json
import sys
from weave import OUT,panels,TEXT
from quick import packet,TMP


def main(arm):
    start=monotonic()
    p=panels()
    data=json.loads((OUT/(arm+'.json')).read_text())['rows']
    assert len(data)==199
    with Popen([str(TMP/'audit')],stdin=PIPE,stdout=PIPE,text=True) as proc:
        def check(tracks,values):
            args=[*tracks]
            for v in values.values():
                args.extend((len(v)-1,*v[1:]))
            proc.stdin.write(' '.join(map(str,args))+'\n')
            proc.stdin.flush()
            return tuple(map(int,proc.stdout.readline().split()))
        assert check(TEXT,p)==(5744,1)
        yes=[]
        for i,row in enumerate(data,1):
            size,hit=check(*packet(arm,i,p))
            assert size==row[0] and hit==bool(row[-1]),(i,size,hit,row)
            if hit:
                yes.append(i)
            if i%50==0 or i in (1,5,199):
                print(arm,i,len(yes),monotonic()-start,flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    (OUT/('audit-'+arm+'.json')).write_text(json.dumps(dict(checked=len(data),hits=yes,
                                             seconds=monotonic()-start),indent=2)+'\n')


if __name__=='__main__':
    main(sys.argv[1])
