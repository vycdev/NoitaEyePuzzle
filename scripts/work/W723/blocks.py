import time
import subprocess
import csv
from collections import Counter
from boundary import OUT,GEN,save


def main():
    before=time.perf_counter()
    totals=[1,255,3025,7770,6951,2646,462,36,1]
    expected=Counter()
    for line in (OUT/'types.txt').read_text().splitlines()[18:]:
        key,_,_,_,*closed=line.split()
        for j in (6,7,8):
            expected[key,j]=totals[j-1]-int(closed[j-1])
    keys={k for k,_ in expected}
    feed=[]
    for line in (GEN/'packets.txt').open():
        key,_,*panels=line.split()
        if key in keys:
            feed.append(' '.join([key,*panels]))
    assert len(feed)==572
    with (GEN/'blockweights.csv').open('w') as stream:
        subprocess.run([GEN/'blocks'],input='\n'.join(feed)+'\n',text=True,stdout=stream,check=True)
    actual=Counter()
    closed=Counter()
    status=Counter()
    with (GEN/'blockweights.csv').open() as f:
        for r in csv.DictReader(f):
            key,n=r['key'].split('/')
            index=(key,int(n))
            actual[index]+=1
            status[r['status']]+=1
            if r['status']=='checked':
                w=list(map(int,r['weights'].split()))
                assert len(w)==82 and min(w)>=0 and sum(w)==int(r['sum'])
                closed[index]+=sum(w)>37*int(r['M'])
    assert all(actual[i]==v for i,v in expected.items()) and not set(actual)-set(expected)
    left={k:[expected[k,j]-closed[k,j] for j in (6,7,8)] for k in sorted(keys)}
    summary=dict(status=status,seconds=time.perf_counter()-before,
                 cases=[sum(v) for v in zip(*left.values())],
                 packets=[sum(x>0 for x in v) for v in zip(*left.values())])
    print(summary)
    save('block_bounds',dict(summary,remaining=left))


if __name__=='__main__':
    main()
