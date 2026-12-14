"""Propose and independently check capacity certificates without assigning pools."""
import time
import subprocess
import csv
from collections import Counter
from boundary import GEN,OUT,save


def main():
    before=time.perf_counter()
    with (GEN/'pool.csv').open() as f:
        partial={r['setting']:int(r['lower']) for r in csv.DictReader(f) if r['rule']=='partial'}
    feed=[]
    for line in (GEN/'packets.txt').read_text().splitlines():
        key,_,*panels=line.split()
        if partial[key]<=37:
            feed.append(' '.join([key,*panels]))
    assert len(feed)==1145
    with (OUT/'weights.csv').open('w') as stream:
        subprocess.run([GEN/'weighted'],input='\n'.join(feed)+'\n',text=True,stdout=stream,check=True)
    counts=Counter()
    peak=Counter()
    crossing=0
    with (OUT/'weights.csv').open() as f:
        for i,row in enumerate(csv.DictReader(f)):
            key=row['key']
            assert feed[i].split()[0]==key
            counts[row['status']]+=1
            if row['status']!='checked':
                continue
            w=list(map(int,row['weights'].split()))
            M=int(row['M'])
            assert len(w)==82 and min(w)>=0 and sum(w)==int(row['sum'])
            assert (sum(w)+M-1)//M==int(row['lower'])
            new=max(partial[key],int(row['lower']))
            crossing+=new>37
            partial[key]=new
            for field in ('extensions','leaves','nodes','rounds','pivots'):
                peak[field]=max(peak[field],int(row[field]))
    assert i+1==len(feed)
    result=dict(counts=counts,peak=peak,improved_past37=crossing,all_bounds=Counter(partial.values()),
                remaining=sum(x<=37 for x in partial.values()),seconds=time.perf_counter()-before)
    print(result)
    save('weighted',result)


if __name__=='__main__':
    main()
