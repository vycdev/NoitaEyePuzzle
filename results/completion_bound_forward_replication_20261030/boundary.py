#!/Users/vycdev/eyeloop/venv/bin/python
"""Literal multiset oracle and independent whole-row count recurrence."""
import collections, functools, itertools, json, math, pathlib

def literal(source, known):
    residual=collections.Counter(source)
    residual.subtract(x for x in known if x is not None)
    if any(x<0 for x in residual.values()): return [], []
    letters=sorted(residual.elements())
    orders=sorted(set(itertools.permutations(letters)))
    legal=[]
    for seq in orders:
        it=iter(seq); row=tuple(next(it) if v is None else v for v in known)
        if (collections.Counter(row)==collections.Counter(source)
            and all(a is None or a==b for a,b in zip(known,row))
            and all(a!=b for a,b in zip(row,row[1:]))): legal.append(row)
    return orders,legal

def dp(source,known):
    residual=collections.Counter(source); residual.subtract(x for x in known if x is not None)
    if any(x<0 for x in residual.values()): return 0
    labels=sorted(residual); initial=tuple(residual[x] for x in labels)
    @functools.lru_cache(None)
    def visit(i,counts,prev):
        if i==len(known): return int(not any(counts))
        v=known[i]
        if v is not None: return 0 if v==prev else visit(i+1,counts,v)
        total=0
        for j,x in enumerate(labels):
            if counts[j] and x!=prev:
                c=list(counts); c[j]-=1; total+=visit(i+1,tuple(c),x)
        return total
    return visit(0,initial,None)

def main():
    fixtures=[('01012','?1?1?'),('010','?10'),('001','?1?'),('01010','??1??'),('010','010'),('010','01?'),('001','00?'),('001','1?1'),('001','???')]
    result=[]
    for s,k in fixtures:
        source=tuple(map(int,s)); known=tuple(None if x=='?' else int(x) for x in k)
        orders,legal=literal(source,known)
        print(s,k,'residual words:', [''.join(map(str,x)) for x in orders], 'legal completed words:', [''.join(map(str,x)) for x in legal])
        assert len(legal)==dp(source,known)
        result.append({'source':s,'known':k,'residual_words':[''.join(map(str,x)) for x in orders], 'legal_words':[''.join(map(str,x)) for x in legal]})
    checks=0
    for n in range(0,7):
        for source in itertools.product(range(2),repeat=n):
            for known in itertools.product((None,0,1),repeat=n):
                orders,legal=literal(source,known)
                assert len(legal)==dp(source,known),(source,known)
                checks+=1
    print('exhaustive binary rows:',checks)
    pathlib.Path(__file__).with_name('BOUNDARY.json').write_text(json.dumps({'fixtures':result,'exhaustive_rows':checks,'floor_zero_bin_example':{'M':2,'n':3,'counts':[1,1,0]}},indent=2)+'\n')
if __name__=='__main__': main()
