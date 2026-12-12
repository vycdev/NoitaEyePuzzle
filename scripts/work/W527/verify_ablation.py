"""Recount all reported ablations by whole-word branching. Verify the three contradictions."""
from certificate import *

def run():
    t=time.monotonic()
    sig=screen.inputs()[1][2]['core_signature']
    menu=list(shapes(sig))
    cls=sorted(k for k,v in Counter(sig).items() if v>1)
    report=json.loads((out/'ablation.json').read_text())
    res={}
    for j,key in enumerate(('plain','join')):
        rows=books(j)
        flat=[]
        index=[]
        for r,row in enumerate(rows,1):
            flat+=row+['']*28
            index.extend((r,i) for i in range(len(row)))
            index.extend([None]*28)
        def bits(seq):return int(''.join('1' if x else '0' for x in seq)[::-1],2)
        real=bits(flat)
        long=bits(len(w)>1 for w in flat)
        @lru_cache(None)
        def edge(a,b,d):
            if a==b==0:return bits(x==y for x,y in zip(flat,flat[d:]))
            if a==0:return bits(len(x)<len(y) and y.startswith(x) for x,y in zip(flat,flat[d:]))
            if b==0:return bits(len(x)>len(y) and x.startswith(y) for x,y in zip(flat,flat[d:]))
            assert a==b
            q=1-a
            return bits(x and y and x[q]==y[q] for x,y in zip(flat,flat[d:]))
        totals=Counter()
        loc=defaultdict(set)
        forced={}
        for g in menu:
            starts=real & (real>>(len(g)-1))
            slots=defaultdict(list)
            for i,chunk in enumerate(g):
                if len(chunk)==2:starts&=long>>i
                for pos,x in enumerate(chunk):slots[x].append((i,len(chunk)-1+pos))
            restrictions=[]
            for x in cls:
                use=starts
                for p,(i,a) in enumerate(slots[x]):
                    for y,b in slots[x][p+1:]:use&=edge(a,b,y-i)>>i
                restrictions.append(use)
            for mask in report[key]:
                h=int(mask)
                v=starts
                for a,m in enumerate(restrictions):
                    if h&(1<<a):v&=m
                if not v:continue
                active={x for a,x in enumerate(cls) if h&(1<<a)}
                new=iter(range(100,128))
                relaxed=[tuple(x if x in active else next(new) for x in z) for z in g]
                while v:
                    i=(v&-v).bit_length()-1
                    v^=1<<i
                    words=flat[i:i+len(g)]
                    if consistent(words,relaxed):
                        totals[mask]+=1
                        loc[mask].add(index[i])
                    if h==63:
                        u=[words[a] for a,t in slots[sig[12]] if t==1]
                        z=[words[a] for a,t in slots[sig[15]] if t==1]
                        assert len(u)==2 and len(z)==3
                        assert len({w[:2] for w in u})>1 and len({w[:2] for w in z})>1
                        assert slots[sig[13]]==[(slots[sig[12]][0][0],2),(slots[sig[15]][1][0],2)]
                        assert u[0][1:]!=z[1][1:]
                        rec=[u,z]
                        assert forced.setdefault(str(index[i]),rec)==rec
        for h,z in report[key].items():
            assert totals[h]==z['hits'] and len(loc[h])==z['locations']
        res[key]=dict(verified=len(report[key]),forced=forced)
    res['seconds']=time.monotonic()-t
    print(res)
    (out/'verify_ablation.json').write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':run()
