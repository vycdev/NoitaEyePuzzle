"""Minimum shared internal restart locations. All windows remain on the same panels."""
from check import *
from audit import residues,group_list
import csv
B,C,_=load()

def physical_seams():
    raw=json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        csv_rows=list(csv.DictReader(f))
    out=[]
    for name,e in raw.items():
        labels=[int(r['row_pair']) for r in csv_rows if r['message']==name]
        rows=e['rows']
        expected=[]
        for i in range(0,len(rows),2):
            length=len(rows[i])+len(rows[i+1])
            assert length%3==0
            expected.extend([i//2]*(length//3))
        assert labels==expected
        out.append([0]+[j-1 for j in range(2,len(labels)) if labels[j]!=labels[j-1]]+[len(labels)-1])
    return out

@lru_cache(None)
def earliest(i,r):
    # For every right endpoint compute earliest legal start by advancing the
    # left end of a projected subword, never retracting it.
    w=B[i]
    ans=[0]
    start=0
    for j,x in enumerate(w):
        if x in r:
            while not phases(w[start:j+1],r,2):start+=1
        ans.append(start)
    return ans

def test(groups,i,seams):
    w=B[i]
    needed=[r for r in groups if len(r)>1]
    require=list(map(max,zip(*(earliest(i,r) for r in needed))))
    dist={0:0}
    for j in seams[1:]:
        dist[j]=1+min((v for a,v in dist.items() if a>=require[j]),default=9999)
    # Independent longest prefix greedy, using residue intersections.
    cuts=[0]
    while cuts[-1]<len(w):
        a=cuts[-1]
        z=next((x for x in reversed(seams) if x>a and
                all(residues(w[a:x],r,2) for r in needed)),None)
        if z is None:
            assert dist[len(w)]>=9999
            end=seams[seams.index(a)+1]
            r=next(r for r in needed if not phases(w[a:end],r,2))
            return dict(fail=[a,end,r])
        cuts.append(z)
    assert dist[len(w)]==len(cuts)-1
    return dict(cuts=cuts)

def evaluate(mask,seams,physical):
    edges=list(chain(*(c for i,c in enumerate(C) if mask>>i&1)))
    rows=components(edges,83)
    assert sorted(rows)==list(map(tuple,group_list(edges)))
    tests=[test(rows,i,s) for i,s in enumerate(seams)]
    if any('fail' in r for r in tests):return dict(tests=tests)
    parts=[w[x:y] for w,r in zip(B,tests) for x,y in zip(r['cuts'],r['cuts'][1:])]
    @lru_cache(None)
    def good(row):
        return all(residues(w,row,2) for w in parts)
    for trial in range(100):
        g=rng(f'reset{mask}-{int(physical)}',trial)
        left=rows.copy()
        while len(left)>27:
            g.shuffle(left)
            left.sort(key=len)
            for x,y in combinations(left,2):
                merged=tuple(sorted(x+y))
                if len(merged)<=5 and good(merged):
                    left.remove(x);left.remove(y);left.append(merged)
                    break
            else:break
        if len(left)==27:
            assert mismatches(left,[edges])==[[]]
            return dict(tests=tests,extra=len(parts)-9,cover=left,
                        trial=trial,cuts=stocks(parts,left))
    raise RuntimeError((mask,physical))

if __name__=='__main__':
    t=time.monotonic()
    phys=physical_seams()
    base=json.loads((OUT/'joint.json').read_text())['0']['maximal']
    masks=sorted({m for z in map(int,base) for m in range(1,z+1) if m&z==m})
    atlas=json.loads(A.read_text())['rows']
    out={}
    for m in masks:
        a=evaluate(m,[list(range(len(w)+1)) for w in B],False)
        b=evaluate(m,phys,True)
        local=None
        if m&(m-1)==0:
            local=[len(a['tests'][NAMES.index(n)]['cuts'])-2 for n in atlas[m.bit_length()-1]['bodies']]
        print(m,a['extra'],b.get('extra'),local,flush=True)
        out[m]=dict(free=a,physical=b,carrier=local)
    save('resets',dict(seams=phys,results=out))
    print(time.monotonic()-t)
