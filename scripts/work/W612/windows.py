"""Find longest compatible aligned intervals and certify upper bounds locally."""
from check import *
from audit import group_list,residues
from tight import pace
from itertools import groupby

def longest(b,c,i):
    @lru_cache(None)
    def legal(row):
        return all(residues(w,row,2) for w in b)
    for length in range(len(c),0,-1):
        negatives=[]
        for start in range(len(c)-length+1):
            edges=c[start:start+length]
            rows=components(edges,83)
            fail=next((r for r in rows if len(r)>5 or not legal(r)),None)
            if fail:
                negatives.append(fail)
                continue
            for trial in range(100):
                left=rows.copy()
                g=rng(f'window{i}-{start}-{length}',trial)
                while len(left)>27:
                    g.shuffle(left)
                    left.sort(key=len)
                    for x,y in combinations(left,2):
                        union=tuple(sorted(x+y))
                        if len(union)<=5 and legal(union):
                            left.remove(x);left.remove(y);left.append(union)
                            break
                    else:break
                if len(left)==27:
                    assert mismatches(left,[edges])==[[]]
                    assert len(previous)==len(c)-length
                    for j,r in enumerate(previous):
                        assert list(r) in group_list(c[j:j+length+1])
                        assert len(r)>5 or any(not phases(w,r,2) for w in b)
                    return dict(start=start,length=length,cover=left,
                                cuts=stocks(b,left),next_failed=previous,trial=trial)
            raise RuntimeError('completion needed')
        previous=negatives
    raise AssertionError('no matched cell')

if __name__=='__main__':
    t=time.monotonic()
    b,c,covers=load()
    offsets=json.loads((OUT/'sparse.json').read_text())['offsets']
    out=[]
    for i,edges in enumerate(c):
        def best(seq):
            return max([0]+[len(list(g)) for k,g in groupby(seq) if k])
        s=[best(j not in errs[i] for j in range(len(edges))) for errs in offsets]
        assert s==[best(any(x in row and y in row for row in cover) for x,y in edges)
                   for cover in covers]
        r=longest(b,edges,i+1)
        print(i+1,max(s),r['start'],r['length'])
        out.append(dict(sparse=s,**r))
        pace()
    save('windows',out)
    print(time.monotonic()-t)
