"""Wrong-setting controls on supplied-key verse and exact two-arm feasibility."""
from trial import OUT, MENU, M, ABC, verses, data
from itertools import combinations, permutations
import time
import subprocess
import json


def main():
    start=time.perf_counter()
    _,_,pkt=data()
    lengths=list(map(len,pkt))
    tags=[a[0] for a in MENU]
    inputs=[]
    for _,order,mode in MENU:
        inputs.extend(['FRI'.index(mode),*order])
        for n in range(1,4):
            for m in M[n,mode]:
                for row in m:
                    inputs.extend(row)
    inputs.extend(lengths)
    for book in verses():
        inputs.extend([len(book),*map(ABC.index,book)])
    lines=iter(subprocess.check_output(['generated/work_W478/discriminate'],
               input=' '.join(map(str,inputs)),text=True).splitlines())
    records={}
    finite={}
    for a,b in combinations(tags,2):
        v=list(map(int,next(lines).split()))
        assert len(v)==9
        finite[a+'_'+b]=v
    for same in (True,False):
        vals=[x for k,x in finite.items() if (k[3]==k[-1])==same]
        legal=[sum(x) for x in vals if min(x)>=0]
        print('same',same,len(vals),len(legal),min(legal,default=None),max(legal,default=None))
    for language in ('EN','FI'):
        case={}
        for a,b in permutations(tags,2):
            v=list(map(int,next(lines).split()))
            assert len(v)==18 and all(i>=j>=0 for i,j in zip(v[:9],v[9:]))
            case[a+'_'+b]=v
        records[language]=case
        for same in (True,False):
            vals=[x for k,x in case.items() if (k[3]==k[-1])==same]
            print(language,same,[(sum(sum(x[i:i+9]) for x in vals),sum(min(x[i:i+9])>0 for x in vals))
                                  for i in [0,9]])
    assert next(lines,None) is None
    (OUT/'discriminate.json').write_text(json.dumps(dict(finite=finite,verse=records,
        seconds=time.perf_counter()-start))+'\n')


if __name__=='__main__':
    main()
