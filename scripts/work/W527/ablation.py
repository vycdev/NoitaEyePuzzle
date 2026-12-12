"""Direct domains on reversed layouts, with ablations and explicit word cuts."""
from verify_unrestricted import *

def solve(words,groups,active):
    # Assign a cut in each word. Intersect all active sign domains to a fixed point.
    table=[]
    for w,g in zip(words,groups):
        if len(g)==1:table.append([(w,)])
        else:table.append([(w[:i],w[i:]) for i in range(1,len(w))])
    occ=defaultdict(list)
    for i,g in enumerate(groups):
        for j,x in enumerate(g):
            if x in active:occ[x].append((i,j))
    def rec(table):
        changed=True
        while changed:
            changed=False
            for positions in occ.values():
                ok=set.intersection(*[{p[j] for p in table[i]} for i,j in positions])
                if not ok:return None
                for i,j in positions:
                    rem=[v for v in table[i] if v[j] in ok]
                    if len(rem)!=len(table[i]):
                        changed=True
                        table[i]=rem
        for i,g in enumerate(groups):
            if len(table[i])>1 and len(active.intersection(g))>=2:
                for v in table[i]:
                    ans=rec(table[:i]+[[v]]+table[i+1:])
                    if ans:return ans
                return None
        return [len(row[0][0]) for row in table]
    answer=rec(table)
    if answer:
        emitted=[]
        for w,k,g in zip(words,answer,groups):
            assert 0<k<=len(w) and (len(g)==1)==(k==len(w))
            emitted.extend([w[:k]]+([w[k:]] if k<len(w) else []))
        signature=[x for g in groups for x in g]
        for x in active:assert len({v for v,a in zip(emitted,signature) if a==x})==1
    return answer

def run_book(rows,menu,report,classes):
    flat=[]
    index=[]
    for r,row in enumerate(rows,1):
        flat+=row+['']*28
        index.extend((r,i) for i in range(len(row)))
        index.extend([None]*28)
    @lru_cache(None)
    def domain(w):
        return ({w} if w else set(),{w[:i] for i in range(1,len(w))},{w[i:] for i in range(1,len(w))})
    tokens=[domain(w) for w in flat]
    def bits(it):
        packed=bytearray((len(flat)+7)//8)
        for i,v in enumerate(it):
            if v:packed[i//8]|=1<<(i%8)
        return int.from_bytes(packed,'little')
    @lru_cache(None)
    def support(offsets):
        if len(offsets)==2:
            (_,a),(d,b)=offsets
            return bits(not u[a].isdisjoint(v[b]) for u,v in zip(tokens,tokens[d:]))
        (_,a),(d,b),(e,c)=offsets
        return bits(u[a]&v[b]&w[c] for u,v,w in zip(tokens,tokens[d:],tokens[e:]))
    intact=bits(t[0] for t in tokens)
    cut=bits(t[1] for t in tokens)
    masks=[]
    hist=[0]*64
    for g in menu:
        slots=defaultdict(list)
        ok=intact & (intact>>(len(g)-1))
        for i,chunk in enumerate(g):
            if len(chunk)==2:ok &= cut>>i
            for j,x in enumerate(chunk):slots[x].append((i,len(chunk)-1+j))
        conditions=[]
        for x in classes:
            first=slots[x][0][0]
            conditions.append(support(tuple((i-first,t) for i,t in slots[x]))>>first)
        masks.append((g,ok,conditions))
        # Partition starts by exact satisfaction mask.
        parts={0:ok}
        for b,cond in enumerate(conditions):
            nxt={}
            for h,v in parts.items():
                if v&cond:nxt[h+(1<<b)]=v&cond
                if v&~cond:nxt[h]=v&~cond
            parts=nxt
        for h,v in parts.items():hist[h]+=bin(v).count('1')
    assert [sum(v for j,v in enumerate(hist) if j&i==i) for i in range(64)]==report['counts']
    tested={}
    def evaluate(h):
        active={x for j,x in enumerate(classes) if h>>j&1}
        locations=set()
        seen=[]
        count=0
        first=None
        for g,v,conditions in masks:
            for j,m in enumerate(conditions):
                if h>>j&1:v &= m
            while v:
                i=(v&-v).bit_length()-1
                v^=1<<i
                ans=solve(flat[i:i+len(g)],g,active)
                record=[*index[i],''.join(str(len(s)) for s in g)]
                if h==63:seen.append(record+[bool(ans)])
                if ans:
                    locations.add(index[i])
                    count+=1
                    if first is None:first=record+[ans]
        if h==63:assert sorted(seen)==report['full']
        tested[h]=dict(hits=count,locations=len(locations),example=first)
        if not count:
            for j in range(6):
                if h>>j&1 and h^(1<<j) not in tested:evaluate(h^(1<<j))
    evaluate(63)
    return tested

def run():
    t=time.monotonic()
    report=json.loads((out/'certificate.json').read_text())
    sig=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows'][2]['core_signature']
    menu=list(backwards(sig))
    cls=[sig[g[0]] for g in report['classes']]
    rows=[[u+v for u,v in row] for row in book()]
    joined=[]
    for s in Path('data/reference_texts/kalevala_finnish_pg7000.txt').read_text().splitlines()[94:23194]:
        if s.strip().endswith(' runo'):joined.append([])
        else:joined[-1].extend(''.join(c for c in w if c.isalpha()) for w in re.findall("[A-ZÄÖÅ]+(?:['-][A-ZÄÖÅ]+)*",s.upper()))
    result={}
    for key,source in [('plain',rows),('join',joined)]:
        result[key]=run_book(source,menu,report[key],cls)
        print(key,[(h,d['hits'],d['locations']) for h,d in result[key].items()],flush=True)
    result['seconds']=time.monotonic()-t
    (out/'ablation.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':run()
