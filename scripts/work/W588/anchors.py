"""Block attribution on unsorted CSV values, independent of the C scanner."""
import csv
from collections import Counter
import json
from pathlib import Path
from time import perf_counter

out = Path('results/work/W588')


def main():
    start = perf_counter()
    x = {}
    with open('data/derived/trigrams.csv') as f:
        for line in csv.DictReader(f):
            if int(line['index'])>=1:
                x.setdefault(line['message'],[]).append(int(line['value']))
    primary = json.loads((out/'screen.json').read_text())
    res = []
    for c,n in enumerate([4,1]):
        stats = Counter()
        full = []
        prefix = []
        for k in range(1,5):
            a,b = x['east'+str(k)],x['west'+str(k)]
            same = next((i for i,(l,r) in enumerate(zip(a,b)) if l!=r),min(len(a),len(b)))
            prefix.append(same)
            for left,right,p in [(a,b,'E'),(b,a,'W')]:
                # 28 letters before EYES in A, 12 before and 32 after in B.
                for i in range(29,len(left)-n+1):
                    for j in range(13,len(right)-n-32+1):
                        z = left[i:i+n]
                        if z!=right[j:j+n]:
                            continue
                        stats['total']+=1
                        stats['equal_clock']+=i==j
                        stats['same_prefix']+=i==j and i+n<=same
                        stats['both_in_24']+=max(i,j)+n<=24
                        if n==4:
                            stats['E_repeat']+=z[0]==z[2]
                            stats['other_repeat']+=any(z[u]==z[v] for u in range(4) for v in range(u)
                                                       if (u,v)!=(2,0))
                            full.append([p+str(k),i,j,z])
        assert stats['total']==primary['details'][c]['shared'][0]['aligned']
        res.append(dict(n=n,stats=stats,letters=full,common_prefix=prefix))
        print(stats,prefix)
    (out/'anchors.json').write_text(json.dumps(dict(results=res,seconds=perf_counter()-start),indent=2)+'\n')


if __name__=='__main__':
    main()
