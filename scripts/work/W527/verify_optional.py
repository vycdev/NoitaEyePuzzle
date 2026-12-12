"""Represent all possible verse starts by bitsets, and all layouts by word widths."""
from recheck import *
from itertools import product
from functools import lru_cache

def layouts(n):
    if n==0:
        yield ()
    for w in [1,2]:
        if w<=n:
            for tail in layouts(n-w):yield (w,)+tail

def verify(join):
    rows=book()
    if join:
        lines=Path('data/reference_texts/kalevala_finnish_pg7000.txt').read_text().splitlines()
        rows=[]
        pairs={u+v:(u,v) for row in book() for u,v in row}
        for line in lines[94:23194]:
            if line.strip().endswith(' runo'):
                rows.append([])
                continue
            for piece in re.findall(r"[A-ZÄÖÅ]+(?:[-'][A-ZÄÖÅ]+)*",line.upper()):
                w=piece.replace('-','').replace("'",'')
                if w not in pairs:
                    cuts=[j for j in range(3,len(w)) if w[j:] in 'SSA SSÄ STA STÄ LLA LLÄ LTA LTÄ LLE NA NÄ N'.split()]
                    j=min(cuts+[len(w)])
                    pairs[w]=w[:j],w[j:]
                rows[-1].append(pairs[w])
    import optional
    assert [[u+v for u,v in row] for row in rows]==optional.books(join)
    flat=[]
    for row in rows:
        flat.extend((u+v,u if v else None,'#'+v if v else None) for u,v in row)
        flat.extend([(None,)*3]*28)
    def bits(seq):
        return int(''.join('1' if x else '0' for x in seq)[::-1],2)
    real=bits(x[0] for x in flat)
    split=bits(x[1] for x in flat)
    @lru_cache(None)
    def same(a,b,gap):
        return bits(x[a] and x[a]==y[b] for x,y in zip(flat,flat[gap:]))
    def materialize(shape):
        return [(i,c) for i,w in enumerate(shape) for c in ((0,) if w==1 else (1,2))]
    target=json.loads(Path("results/eye_passage_context_atlas_20261029/ATLAS.json").read_text())['rows'][2]['core_signature']
    edges=[(target.index(v),i) for i,v in enumerate(target) if target.index(v)<i]
    def candidates(shape,n):
        slots=materialize(shape)
        mask=real>>(len(shape)-1)
        for l,r in edges:
            if r>=n:break
            i,a=slots[l]
            j,b=slots[r]
            if (a==2)!=(b==2):return 0
            mask &= same(a,b,j-i)>>i
            if not mask:return 0
        for i,w in enumerate(shape):
            if w==2:mask &= split>>i
        return mask
    counts=Counter(words=sum(map(len,rows)))
    contradictions=Counter()
    for base in [*layouts(18),*(s+(2,) for s in layouts(17))]:
        hits=candidates(base,18)
        if not hits:continue
        while hits:
            k=(hits&-hits).bit_length()-1
            hits^=1<<k
            counts['train']+=1
            values=[flat[k+i][c] for i,c in materialize(base)[:18]]
            assert all(values)
            if matrix(values)==matrix(target[:18]):counts['exact_train']+=1
            else:
                bad=next((i,j) for j in range(18) for i in range(j)
                         if values[i]==values[j] and target[i]!=target[j])
                contradictions[str(bad)]+=1
        for tail in layouts(28-sum(base)):
            counts['full']+=bin(candidates(base+tail,28)).count('1')
    return counts,contradictions

def run():
    t=time.monotonic()
    prior=json.loads((out/'optional.json').read_text())
    res={}
    for i,name in enumerate(['plain','join']):
        c,d=verify(i)
        assert not c['full'] and +c==Counter(prior[name]['counts'])
        res[name]=dict(counts=c,first_extra=d)
    res['seconds']=time.monotonic()-t
    print(res)
    (out/'verify_optional.json').write_text(json.dumps(res,indent=2)+'\n')
if __name__=='__main__':run()
