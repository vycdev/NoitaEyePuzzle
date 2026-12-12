"""Enumerate layouts from the right, intersect repeated-sign string domains."""
from verify_anywhere import *
from functools import lru_cache

def backwards(sig):
    def go(end,roles,layout):
        if not end:
            t=[roles[x]+str(x) for x in sig]
            if verify(t,sig):yield layout
            return
        for w in [2,1]:
            if end<w:continue
            chunk=sig[end-w:end]
            add=dict(zip(chunk,'S#'))
            if any(roles.get(x,y)!=y for x,y in add.items()):continue
            yield from go(end-w,{**roles,**add},[chunk]+layout)
    yield from go(len(sig),{},[])

def literal(words,shape):
    domains={}
    for w,chunk in zip(words,shape):
        for j,x in enumerate(chunk):
            if len(chunk)==1:values={w}
            elif j:values={'#'+w[k:] for k in range(1,len(w))}
            else:values={w[:k] for k in range(1,len(w))}
            domains.setdefault(x,values.copy()).intersection_update(values)
            if not domains[x]:return False
    def solve(d):
        if any(not v for v in d.values()):return False
        for w,chunk in zip(words,shape):
            if len(chunk)==2:
                a,b=chunk
                if not any(w==u+v[1:] for u in d[a] for v in d[b]):return False
        if all(len(v)==1 for v in d.values()):return len({next(iter(v)) for v in d.values()})==len(d)
        x=min((x for x in d if len(d[x])>1),key=lambda x:len(d[x]))
        for val in d[x]:
            if solve({y:({val} if x==y else vals-{val}) for y,vals in d.items()}):return True
        return False
    return solve(domains)

def check(rows,menu):
    starts=[]
    words=[]
    for r,row in enumerate(rows,1):
        starts.extend((r,i,len(row)-i) for i in range(len(row)))
        words.extend(row)
    @lru_cache(None)
    def occurrences(d,j):
        return [i for i in range(len(words)-d) if words[i][j]==words[i+d][j]]
    hits=[]
    count=0
    for shape in menu:
        n=len(shape)
        count+=sum(len(row)-n+1 for row in rows)
        edges=[]
        seen={}
        for i,chunk in enumerate(shape):
            for j,x in enumerate(chunk):
                a=seen.setdefault(x,i)
                if a<i:edges.append((a,i,-j))
        edges.sort(key=lambda e:len(occurrences(e[1]-e[0],e[2])))
        a,b,j=edges[0]
        for p in occurrences(b-a,j):
            k=p-a
            if k<0 or starts[k][2]<n:continue
            if any(words[k+i][u]!=words[k+h][u] for i,h,u in edges[1:]):continue
            if any(len(w)<len(c) for w,c in zip(words[k:k+n],shape)):continue
            hits.append([*starts[k][:2],''.join(map(str,map(len,shape))),literal(words[k:k+n],shape)])
    return count,sorted(hits)

def run():
    t=time.monotonic()
    report=json.loads((out/'unrestricted.json').read_text())
    sig=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows'][2]['core_signature']
    menu=list(backwards(sig))
    assert len(menu)==report['layouts']
    for shape in menu:
        synthetic=[''.join(chr(65+x) for x in c) for c in shape]
        assert literal(synthetic,shape)
        # Repeated sign at 22 must share either first or last character with 5.
        new=[''.join('Z' if y==22 else chr(65+sig[y]) for y in range(sum(map(len,shape[:j])),sum(map(len,shape[:j+1])))) for j in range(len(shape))]
        assert not literal(new,shape)
    rows=[[u+v for u,v in row] for row in book()]
    joined=[]
    for s in Path('data/reference_texts/kalevala_finnish_pg7000.txt').read_text().splitlines()[94:23194]:
        if s.strip().endswith(' runo'):joined.append([])
        else:joined[-1].extend(''.join(c for c in w if c.isalpha()) for w in re.findall("[A-ZÄÖÅ]+(?:['-][A-ZÄÖÅ]+)*",s.upper()))
    result={}
    for key,source in [('plain',rows),('join',joined)]:
        n,hits=check(source,menu)
        assert n==report[key]['counts']['in_bounds']
        assert hits==sorted(report[key]['edge_pass'])
        result[key]=[n,len(hits),sum(row[-1] for row in hits)]
    result['seconds']=time.monotonic()-t
    print(result)
    (out/'verify_unrestricted.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':run()
